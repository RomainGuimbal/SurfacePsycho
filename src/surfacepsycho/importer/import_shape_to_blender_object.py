import math
from math import isclose

import bpy
import numpy as np
from mathutils import Matrix, Vector  # type: ignore
from OCP import GeomAbs, TopAbs
from OCP.BRepAdaptor import (
    BRepAdaptor_Curve,
    BRepAdaptor_Curve2d,
    BRepAdaptor_Surface,
)
from OCP.GeomConvert import GeomConvert_BSplineSurfaceToBezierSurface
from OCP.GeomToStep import GeomToStep_MakeCurve, GeomToStep_MakeSurface
from OCP.gp import gp_Pnt2d
from OCP.Standard import Standard_NoSuchObject
from OCP.StepData import StepData_Factors
from OCP.TopAbs import (
    TopAbs_FORWARD,
    TopAbs_REVERSED,
)
from OCP.TopoDS import (
    TopoDS,
    TopoDS_Edge,
    TopoDS_Face,
    TopoDS_Iterator,
    TopoDS_Wire,
)

from ..common.asset_append import append_multiple_node_groups
from ..common.enums import EDGES_TYPES, GEOM_TO_SP_TYPE, MesherName, SP_obj_type
from ..common.utils import (
    add_to_att_dict,
    create_grid,
    curve_range_from_type,
    fill_float_attribute,
    fill_int_attribute,
    get_edges_from_wire,
    # get_shape_name_and_color,
    get_face_sp_type,
    get_geom_adapt_curve_type,
    get_shape_transform,
    get_wires_from_face,
    gp_pnt_to_blender_vec_list,
    gp_pnt_to_blender_vec_list_2d,
    harray1_of_int_to_list,
    harray1_of_real_to_list,
    is_natural_bounds,
    join_mesh_entities,
    or_bool_attribute,
    rebound_UV,
)

##############################
##    Converter classes     ##
##############################


class SP_Segment_import:
    def __init__(self, adaptor_curve, scale=None):
        self.verts = None
        self.degree = 0
        self.degree_att = []
        self.type = 0
        self.type_att = []
        self.endpoints_att = []
        self.weight = []

        self.knot0 = []
        self.knot1 = []
        self.knot2 = []

        self.mult0 = []
        self.mult1 = []
        self.mult2 = []

        self.type = get_geom_adapt_curve_type(adaptor_curve)
        self.isclosed = adaptor_curve.IsClosed()

        match self.type:
            case GeomAbs.GeomAbs_Line:
                self.line(adaptor_curve)
            case GeomAbs.GeomAbs_Circle:
                self.circle(adaptor_curve)
            case GeomAbs.GeomAbs_Ellipse:
                self.ellipse(adaptor_curve)
            # case GeomAbs.GeomAbs_Hyperbola:
            #     self.hyperbola(adaptor_curve)
            case GeomAbs.GeomAbs_BezierCurve:
                self.bezier(adaptor_curve)
            case GeomAbs.GeomAbs_BSplineCurve:
                self.bspline(adaptor_curve)
            case _:
                self.unsupported_curve(adaptor_curve)

        if scale != None:
            self.scale(scale)

    def scale(self, scale_factor):
        self.verts = [v * scale_factor for v in self.verts]

    def line(self, edge_adaptor):
        # if abs(edge_adaptor.FirstParameter()) >= math.inf or abs(edge_adaptor.LastParameter()) >= math.inf :FAILS
        #     start_point = edge_adaptor.Value(0.0) FAILS
        #     end_point = edge_adaptor.Value(1.0)FAILS
        # else :
        start_point = edge_adaptor.Value(edge_adaptor.FirstParameter())
        end_point = edge_adaptor.Value(edge_adaptor.LastParameter())
        gp_pnt_poles = [start_point, end_point]
        self.type = EDGES_TYPES["line"]
        self.type_att = [EDGES_TYPES["line"]] * 2
        if isinstance(gp_pnt_poles[0], gp_Pnt2d):
            self.verts = gp_pnt_to_blender_vec_list_2d(gp_pnt_poles)
        else:
            self.verts = gp_pnt_to_blender_vec_list(gp_pnt_poles)

        self.degree_att = [0, 0]
        self.endpoints_att = [True] * 2
        self.weight = [0.0, 0.0]

        self.knot0 = [0.0, 0.0]
        self.knot1 = [0.0, 0.0]
        self.knot2 = [0.0, 0.0]

        self.mult0 = [0, 0]
        self.mult1 = [0, 0]
        self.mult2 = [0, 0]

    def bezier(self, edge_adaptor):
        # Get geom curve
        bezier = edge_adaptor.Bezier()

        # Trim for poles matching param range
        first = edge_adaptor.FirstParameter()
        last = edge_adaptor.LastParameter()
        bezier.Segment(first, last)

        # Get poles
        p_count = bezier.NbPoles()
        if p_count <= 2:
            self.line(edge_adaptor)
            return
        gp_pnt_poles = [bezier.Pole(i + 1) for i in range(p_count)]

        # Set attributes
        self.type = EDGES_TYPES["bezier"]
        self.type_att = [EDGES_TYPES["bezier"]] * p_count
        if isinstance(gp_pnt_poles[0], gp_Pnt2d):
            self.verts = gp_pnt_to_blender_vec_list_2d(gp_pnt_poles)
        else:
            self.verts = gp_pnt_to_blender_vec_list(gp_pnt_poles)

        self.degree_att = [0] * p_count
        self.endpoints_att = [True] + [False] * (p_count - 2) + [True]
        self.weight = [bezier.Weight(i + 1) for i in range(p_count)]

        self.knot0 = [0.0] * p_count
        self.knot1 = [0.0] * p_count
        self.knot2 = [0.0] * p_count

        self.mult0 = [0] * p_count
        self.mult1 = [0] * p_count
        self.mult2 = [0] * p_count

    def bspline(self, edge_adaptor):
        # Get geom curve
        bspline = edge_adaptor.BSpline()

        # Trim for poles matching param range
        first = edge_adaptor.FirstParameter()
        last = edge_adaptor.LastParameter()
        bspline.Segment(first, last)
        # TODO Handle cyclic

        # Get poles
        p_count = bspline.NbPoles()
        if p_count <= 2:
            self.line(edge_adaptor)
            return

        gp_pnt_poles = [bspline.Pole(i + 1) for i in range(p_count)]

        # Set attributes
        self.degree = bspline.Degree()
        if isinstance(gp_pnt_poles[0], gp_Pnt2d):
            self.verts = gp_pnt_to_blender_vec_list_2d(gp_pnt_poles)
        else:
            self.verts = gp_pnt_to_blender_vec_list(gp_pnt_poles)
        self.type = EDGES_TYPES["nurbs"]
        self.type_att = [EDGES_TYPES["nurbs"]] * p_count
        self.degree_att = [bspline.Degree()] + [0] * (p_count - 2) + [bspline.Degree()]
        if edge_adaptor.BSpline().Multiplicity(1) == 1:  # unclamped periodic
            self.endpoints_att = [False] * p_count
        else:
            self.endpoints_att = [True] + [False] * (p_count - 2) + [True]
        self.weight = [bspline.Weight(i + 1) for i in range(p_count)]

        step_curve = GeomToStep_MakeCurve(bspline, StepData_Factors()).Value()

        knot = np.array(harray1_of_real_to_list(step_curve.Knots()))
        mult = np.array(harray1_of_int_to_list(step_curve.KnotMultiplicities()))
        knot_len = len(knot)

        knot = np.pad(knot, (0, 3 * p_count - knot_len)).reshape(3, p_count)
        mult = np.pad(mult, (0, 3 * p_count - knot_len)).reshape(3, p_count)

        self.knot0, self.knot1, self.knot2 = knot.tolist()
        self.mult0, self.mult1, self.mult2 = mult.tolist()

    def circle(self, edge_adaptor):
        min_t = edge_adaptor.FirstParameter()
        max_t = edge_adaptor.LastParameter()

        start_point = edge_adaptor.Value(min_t)
        end_point = edge_adaptor.Value(max_t)
        range_t = max_t - min_t

        # full circle
        if start_point == end_point or isclose(range_t, math.pi * 2):
            end_point = edge_adaptor.Value(min_t + math.pi / 2)
            center = edge_adaptor.Circle().Location()
            gp_pnt_poles = [
                start_point,
                center,
                end_point,
            ]  # Invert because of parametrisation
            self.type = EDGES_TYPES["circle"]
            self.type_att = [EDGES_TYPES["circle"]] * 3

        # arc
        else:
            mid_t = (max_t + min_t) / 2
            mid_point = edge_adaptor.Value(mid_t)
            gp_pnt_poles = [start_point, mid_point, end_point]
            self.type = EDGES_TYPES["circle_arc"]
            self.type_att = [EDGES_TYPES["circle_arc"]] * 3

        self.degree_att = [0] * 3
        self.endpoints_att = [True, False, True]
        self.weight = [0.0] * 3

        self.knot0 = [0.0] * 3
        self.knot1 = [0.0] * 3
        self.knot2 = [0.0] * 3

        self.mult0 = [0] * 3
        self.mult1 = [0] * 3
        self.mult2 = [0] * 3

        if isinstance(gp_pnt_poles[0], gp_Pnt2d):
            self.verts = gp_pnt_to_blender_vec_list_2d(gp_pnt_poles)
        else:
            self.verts = gp_pnt_to_blender_vec_list(gp_pnt_poles)

    def ellipse(self, edge_adaptor):
        # arc from 3 pts
        min_t = edge_adaptor.FirstParameter()
        max_t = edge_adaptor.LastParameter()

        start_point = edge_adaptor.Value(min_t)
        end_point = edge_adaptor.Value(max_t)
        range_t = max_t - min_t

        axis_point_1 = edge_adaptor.Value(0)
        axis_point_2 = edge_adaptor.Value(math.pi / 2)
        center = edge_adaptor.Ellipse().Location()

        # full ellipse
        if start_point == end_point or isclose(range_t, math.pi * 2):
            gp_pnt_poles = [axis_point_1, center, axis_point_2]
            self.type = EDGES_TYPES["ellipse"]
            self.type_att = [EDGES_TYPES["ellipse"]] * 3
            self.degree_att = [0] * 3
            self.endpoints_att = [True, False, True]
            self.weight = [0.0, 0.0, 0.0]

            self.knot0 = [0.0] * 3
            self.knot1 = [0.0] * 3
            self.knot2 = [0.0] * 3

            self.mult0 = [0] * 3
            self.mult1 = [0] * 3
            self.mult2 = [0] * 3
        # arc
        else:
            gp_pnt_poles = [start_point, axis_point_1, center, axis_point_2, end_point]
            self.type = EDGES_TYPES["ellipse_arc"]
            self.type_att = [EDGES_TYPES["ellipse_arc"]] * 5
            self.degree_att = [0] * 5
            self.endpoints_att = [True] + [False] * 3 + [True]
            self.weight = [0.0] * 5

            self.knot0 = [0.0] * 5
            self.knot1 = [0.0] * 5
            self.knot2 = [0.0] * 5

            self.mult0 = [0] * 5
            self.mult1 = [0] * 5
            self.mult2 = [0] * 5

        if isinstance(gp_pnt_poles[0], gp_Pnt2d):
            self.verts = gp_pnt_to_blender_vec_list_2d(gp_pnt_poles)
        else:
            self.verts = gp_pnt_to_blender_vec_list(gp_pnt_poles)

    # def hyperbola(self, edge_adaptor):
    #     self.unsupported_curve(edge_adaptor)

    def unsupported_curve(self, adaptor_curve):
        print(f"Unsupported curve type: {self.type}. Expect inaccurate results")
        start_point = adaptor_curve.Value(adaptor_curve.FirstParameter())
        end_point = adaptor_curve.Value(adaptor_curve.LastParameter())
        gp_pnt_poles = [start_point, end_point]
        self.type_att = [EDGES_TYPES["line"]] * 2
        if isinstance(gp_pnt_poles[0], gp_Pnt2d):
            self.verts = gp_pnt_to_blender_vec_list_2d(gp_pnt_poles)
        else:
            self.verts = gp_pnt_to_blender_vec_list(gp_pnt_poles)
        self.degree_att = [0, 0]
        self.endpoints_att = [True] * 2
        self.weight = [0.0] * 2

        self.knot0 = [0.0] * 2
        self.knot1 = [0.0] * 2
        self.knot2 = [0.0] * 2

        self.mult0 = [0] * 2
        self.mult1 = [0] * 2
        self.mult2 = [0] * 2


class SP_Edge_import(SP_Segment_import):
    def __init__(self, topods_edge: TopoDS_Edge, topods_face=None, scale=None):
        # Edge adaptor
        ## 3D
        if topods_face is None:
            edge_adaptor = BRepAdaptor_Curve(topods_edge)
        ## 2D
        else:
            edge_adaptor = BRepAdaptor_Curve2d(topods_edge, topods_face)

        SP_Segment_import.__init__(self, edge_adaptor, scale)

        # Reverse
        if topods_edge.Orientation() == TopAbs_REVERSED and (
            self.type_att[0] != EDGES_TYPES["circle"]
            and self.type_att[0] != EDGES_TYPES["ellipse"]
        ):
            self.verts.reverse()
            self.weight.reverse()
            # type, endpoints, degree are symmetric
            # Knot and mult are already in the right order?


class SP_Wire_import:
    def __init__(self, topods_wire: TopoDS_Wire, scale=1, topods_face=None):
        self.CP = []  # Vectors, bmesh format
        self.topods_face = topods_face
        self.scale = scale
        if topods_wire != None:
            # vertex aligned attributes
            (
                self.bmesh_edges,  # int tuple
                self.endpoints_att,
                self.type_att,
                self.degree_att,
                self.weight_att,
                self.knot0_att,
                self.knot1_att,
                self.knot2_att,
                self.mult0_att,
                self.mult1_att,
                self.mult2_att,
            ) = ([], [], [], [], [], [], [], [], [], [], [])

        self.is_forward = topods_wire.Orientation() == TopAbs_FORWARD

        # Add edges
        topods_edges = get_edges_from_wire(topods_wire)
        sp_edge = None
        for e in topods_edges:
            sp_edge = SP_Edge_import(e, self.topods_face, self.scale)
            self._add_edge(sp_edge)

        # Open control mesh structure
        if (
            self.type_att[-1] == EDGES_TYPES["circle"]
            or self.type_att[-1] == EDGES_TYPES["ellipse"]
            or not topods_wire.Closed()
        ):
            self._add_last_vert(sp_edge)
            self.bmesh_edges = [(i, i + 1) for i in range(len(self.CP) - 1)]

        # Closed control mesh structure
        else:
            self.bmesh_edges = [
                (i, ((i + 1) % len(self.CP))) for i in range(len(self.CP))
            ]

    def _add_edge(self, sp_edge):
        e_vert = sp_edge.verts
        e_weig = sp_edge.weight

        if not self.is_forward:
            e_vert.reverse()
            e_weig.reverse()
            # other att are symmetric. < HMMM... doesn't has knot to be reversed too ? TODO clarify

        self.CP.extend(e_vert[:-1])
        self.weight_att.extend(e_weig[:-1])
        self.endpoints_att.extend(sp_edge.endpoints_att[:-1])
        self.degree_att.extend(sp_edge.degree_att[:-1])
        self.type_att.extend(sp_edge.type_att[:-1])

        self.knot0_att.extend(sp_edge.knot0[:-1])
        self.knot1_att.extend(sp_edge.knot1[:-1])
        self.knot2_att.extend(sp_edge.knot2[:-1])

        self.mult0_att.extend(sp_edge.mult0[:-1])
        self.mult1_att.extend(sp_edge.mult1[:-1])
        self.mult2_att.extend(sp_edge.mult2[:-1])

    def _add_last_vert(self, last_edge):
        self.CP.append(last_edge.verts[-1])
        self.endpoints_att.append(last_edge.endpoints_att[-1])
        self.degree_att.append(last_edge.degree_att[-1])
        self.type_att.append(last_edge.type_att[-1])
        self.weight_att.append(last_edge.weight[-1])

        self.knot0_att.append(last_edge.knot0[-1])
        self.knot1_att.append(last_edge.knot1[-1])
        self.knot2_att.append(last_edge.knot2[-1])

        self.mult0_att.append(last_edge.mult0[-1])
        self.mult1_att.append(last_edge.mult1[-1])
        self.mult2_att.append(last_edge.mult2[-1])


class SP_Contour_import:
    def __init__(self, topodsface, scale=None):
        self.wires = get_wires_from_face(topodsface)
        assert len(self.wires) > 0, "No wire on plane face"

        (
            self.verts,
            self.edges,
            self.endpoints,
            self.type_att,
            self.degrees,
            self.weight,
            self.knot0,
            self.knot1,
            self.knot2,
            self.mult0,
            self.mult1,
            self.mult2,
        ) = ([], [], [], [], [], [], [], [], [], [], [], [])

        for w in self.wires:
            if scale != None:
                sp_wire = SP_Wire_import(w, scale=scale)
            else:
                sp_wire = SP_Wire_import(w, topods_face=topodsface)

            _, self.edges, _ = join_mesh_entities(
                self.verts, self.edges, [], sp_wire.CP, sp_wire.bmesh_edges, []
            )
            self.verts.extend(sp_wire.CP)
            self.endpoints.extend(sp_wire.endpoints_att)
            self.degrees.extend(sp_wire.degree_att)
            self.type_att.extend(sp_wire.type_att)
            self.weight.extend(sp_wire.weight_att)

            self.knot0.extend(sp_wire.knot0_att)
            self.knot1.extend(sp_wire.knot1_att)
            self.knot2.extend(sp_wire.knot2_att)

            self.mult0.extend(sp_wire.mult0_att)
            self.mult1.extend(sp_wire.mult1_att)
            self.mult2.extend(sp_wire.mult2_att)

    # For square contour following the patch bounds
    def is_natural_bounds(self):
        return is_natural_bounds(self.verts, self.edges)

    def rebound_UV(self, curr_bounds, new_bounds):
        rebound_UV(self.verts, curr_bounds, new_bounds)


def generic_import_surface(
    face: TopoDS_Face,
    name: str,
    color,
    collection: bpy.types.Collection,
    trims_enabled: bool,
    CPvert: list[Vector],
    CPedges: list[tuple[int]],
    CPfaces: list[tuple[int]],
    modifier,
    attrs: dict,
    ob_name="STEP Surface",
    scale=0.001,
    curr_uv_bounds=None,
    new_uv_bounds=(0.0, 1.0, 0.0, 1.0),
):
    transform = get_shape_transform(face, scale)

    if trims_enabled:
        contour = SP_Contour_import(face)
        if curr_uv_bounds != None:
            contour.rebound_UV(curr_uv_bounds, new_uv_bounds)

        istrivial = contour.is_natural_bounds()

        if istrivial:
            del contour

    if trims_enabled and not istrivial:
        mesh_data = join_mesh_entities(
            CPvert, CPedges, CPfaces, contour.verts, contour.edges, []
        )

        p_count = len(CPvert)

        # Can all be present as part of the surf geom
        add_to_att_dict(attrs, p_count, 1.0, "Weight", contour.weight)
        add_to_att_dict(attrs, p_count, 0, "Degree", contour.degrees)
        add_to_att_dict(attrs, p_count, 0, "Type", contour.type_att)

        add_to_att_dict(attrs, p_count, 0.0, "Knot0", contour.knot0)
        add_to_att_dict(attrs, p_count, 0.0, "Knot1", contour.knot1)
        add_to_att_dict(attrs, p_count, 0.0, "Knot2", contour.knot2)

        add_to_att_dict(attrs, p_count, 0, "Multiplicity0", contour.mult0)
        add_to_att_dict(attrs, p_count, 0, "Multiplicity1", contour.mult1)
        add_to_att_dict(attrs, p_count, 0, "Multiplicity2", contour.mult2)

        # Trim exculsive
        attrs = attrs | {
            "Trim Contour": [False] * len(CPvert) + [True] * len(contour.verts),
            "Endpoints": [False] * len(CPvert) + contour.endpoints,
        }
    else:
        mesh_data = (CPvert, CPedges, CPfaces)

    # trim_empty_attrs(attrs)

    if name == None:
        name = ob_name

    # if len(color) == 3:
    #     color = list(color) + [1.0]

    object_data = {
        "mesh_data": mesh_data,
        "name": name,
        "collection": collection,
        "scale": scale,
        # "color": color,
        "attrs": attrs,
        "modifier": modifier,
        "transform": transform,
    }

    return object_data


def build_SP_cylinder(
    topods_face: TopoDS_Face,
    name,
    color,
    collection,
    trims_enabled,
    scale=0.001,
    resolution=16,
):
    face_adpator = BRepAdaptor_Surface(topods_face)
    gp_cylinder = face_adpator.Surface().Cylinder()

    gpaxis = gp_cylinder.Axis()
    xaxis = gpaxis.Direction()
    yaxis = gp_cylinder.YAxis().Direction()
    xaxis_vec = Vector([xaxis.X(), xaxis.Y(), xaxis.Z()])
    yaxis_vec = Vector([yaxis.X(), yaxis.Y(), yaxis.Z()])
    zaxis_vec = xaxis_vec.cross(yaxis_vec)

    location = gp_cylinder.Location()
    loc_vec = Vector((location.X() * scale, location.Y() * scale, location.Z() * scale))
    radius = gp_cylinder.Radius() * scale

    raduis_vert = Vector((zaxis_vec * radius) + loc_vec)

    CPvert = [loc_vec, xaxis_vec * scale + loc_vec, raduis_vert]
    CP_edges = [(0, 1)]

    modifier = (
        MesherName.CYLINDER,
        {
            "Trim Contour": trims_enabled,
            "Flip Normals": topods_face.Orientation() == TopAbs_REVERSED,
            "Scaling Method": 1,
            "Resolution U": resolution * 2,
            "Resolution V": resolution,
        },
        True,
    )

    object_data = generic_import_surface(
        topods_face,
        name,
        color,
        collection,
        trims_enabled,
        CPvert,
        CP_edges,
        [],
        modifier,
        {},
        ob_name="STEP Cylinder",
        scale=scale,
    )

    return object_data


def build_SP_torus(
    topods_face: TopoDS_Face,
    name,
    color,
    collection,
    trims_enabled,
    scale=0.001,
    resolution=16,
):
    face_adpator = BRepAdaptor_Surface(topods_face)
    gp_torus = face_adpator.Surface().Torus()

    gpaxis = gp_torus.Axis()
    xaxis = gpaxis.Direction()
    yaxis = gp_torus.YAxis().Direction()
    xaxis_vec = Vector([xaxis.X(), xaxis.Y(), xaxis.Z()])
    yaxis_vec = Vector([yaxis.X(), yaxis.Y(), yaxis.Z()])
    zaxis_vec = xaxis_vec.cross(yaxis_vec)

    location = gp_torus.Location()
    origin_vec = Vector(
        (location.X() * scale, location.Y() * scale, location.Z() * scale)
    )
    major_radius = gp_torus.MajorRadius() * scale

    minor_radius = gp_torus.MinorRadius() * scale
    raduis_vert = Vector((zaxis_vec * major_radius) + origin_vec)

    CPvert = [origin_vec, raduis_vert, -xaxis_vec * minor_radius + raduis_vert]
    CP_edges = [(0, 1), (1, 2)]

    modifier = (
        MesherName.TORUS,
        {
            "Trim Contour": trims_enabled,
            "Flip Normals": topods_face.Orientation() == TopAbs_REVERSED,
            "Scaling Method": 1,
            "Resolution U": resolution * 2,
            "Resolution V": resolution,
        },
        True,
    )

    object_data = generic_import_surface(
        topods_face,
        name,
        color,
        collection,
        trims_enabled,
        CPvert,
        CP_edges,
        [],
        modifier,
        {},
        ob_name="STEP Torus",
        scale=scale,
    )

    return object_data


def build_SP_sphere(
    topods_face: TopoDS_Face,
    name,
    color,
    collection,
    trims_enabled,
    scale=0.001,
    resolution=16,
):
    face_adpator = BRepAdaptor_Surface(topods_face)
    gp_sphere = face_adpator.Surface().Sphere()

    gpaxis = gp_sphere.XAxis()
    xaxis = gpaxis.Direction()
    yaxis = gp_sphere.YAxis().Direction()
    xaxis_vec = Vector([xaxis.X(), xaxis.Y(), xaxis.Z()])
    yaxis_vec = Vector([yaxis.X(), yaxis.Y(), yaxis.Z()])
    zaxis_vec = xaxis_vec.cross(yaxis_vec)

    location = gp_sphere.Location()
    loc_vec = Vector((location.X() * scale, location.Y() * scale, location.Z() * scale))
    radius = gp_sphere.Radius() * scale

    CPvert = [
        loc_vec + zaxis_vec * radius,
        loc_vec - zaxis_vec * radius,
        xaxis_vec * radius + loc_vec,
    ]
    CP_edges = [(0, 1)]

    modifier = (
        MesherName.SPHERE,
        {
            "Trim Contour": trims_enabled,
            "Flip Normals": topods_face.Orientation() == TopAbs_REVERSED,
            "Scaling Method": 1,
            "Resolution U": resolution * 2,
            "Resolution V": resolution,
        },
        True,
    )

    object_data = generic_import_surface(
        topods_face,
        name,
        color,
        collection,
        trims_enabled,
        CPvert,
        CP_edges,
        [],
        modifier,
        {},
        ob_name="STEP Sphere",
        scale=scale,
    )

    return object_data


def build_SP_cone(
    topods_face: TopoDS_Face,
    name,
    color,
    collection,
    trims_enabled,
    scale=0.001,
    resolution=16,
):
    face_adpator = BRepAdaptor_Surface(topods_face)
    gp_cone = face_adpator.Surface().Cone()

    gpaxis = gp_cone.Axis()
    axis = gpaxis.Direction()
    xaxis = gp_cone.XAxis().Direction()
    axis_vec = Vector([axis.X(), axis.Y(), axis.Z()])
    xaxis_vec = Vector([xaxis.X(), xaxis.Y(), xaxis.Z()])

    location = gp_cone.Location()
    loc_vec = Vector((location.X() * scale, location.Y() * scale, location.Z() * scale))
    radius = gp_cone.RefRadius()

    CPvert = [
        loc_vec,
        loc_vec + xaxis_vec * radius * scale,
        loc_vec
        + (
            axis_vec * math.cos(gp_cone.SemiAngle())
            + xaxis_vec * (math.sin(gp_cone.SemiAngle()) + radius)
        )
        * scale,
        loc_vec + axis_vec * math.cos(gp_cone.SemiAngle()) * scale,
    ]
    CP_edges = [(0, 1), (1, 2), (2, 3)]

    modifier = (
        MesherName.CONE,
        {
            "Trim Contour": trims_enabled,
            "Flip Normals": topods_face.Orientation() == TopAbs_REVERSED,
            "Scaling Method": 1,
            "Resolution U": resolution * 2,
            "Resolution V": resolution,
        },
        True,
    )
    object_data = generic_import_surface(
        topods_face,
        name,
        color,
        collection,
        trims_enabled,
        CPvert,
        CP_edges,
        [],
        modifier,
        {},
        ob_name="STEP Cone",
        scale=scale,
    )
    return object_data


def build_SP_bezier_patch(
    topods_face, name, color, collection, trims_enabled, scale=0.001, resolution=16
):
    try:
        bezier_surface = BRepAdaptor_Surface(topods_face).Surface().Bezier()
        uv_bounds = bezier_surface.Bounds()
    except Standard_NoSuchObject:
        bspline = BRepAdaptor_Surface(topods_face).Surface().BSpline()
        bezier_surface = GeomConvert_BSplineSurfaceToBezierSurface(bspline).Patch(1, 1)
        uv_bounds = bspline.Bounds()

    u_count, v_count = bezier_surface.NbUPoles(), bezier_surface.NbVPoles()
    vector_pts = np.zeros((v_count, u_count), dtype=Vector)
    weight = np.ones((v_count, u_count), dtype=float)
    for u in range(u_count):
        for v in range(v_count):
            pole = bezier_surface.Pole(u + 1, v + 1)
            vector_pts[v, u] = Vector((pole.X(), pole.Y(), pole.Z())) * scale
            weight[v, u] = bezier_surface.Weight(u + 1, v + 1)

    # control grid
    CPvert, _, CPfaces = create_grid(vector_pts)

    modifier = (
        MesherName.BEZIER_SURFACE,
        {
            "Trim Contour": trims_enabled,
            "Resolution U": resolution,
            "Resolution V": resolution,
            "Flip Normals": topods_face.Orientation() == TopAbs_REVERSED,
            "Scaling Method": 1,
        },
        True,
    )

    attrs = {
        "Weight": weight.flatten().tolist(),
    }

    object_data = generic_import_surface(
        topods_face,
        name,
        color,
        collection,
        trims_enabled,
        CPvert.tolist(),
        [],
        CPfaces,
        modifier,
        attrs,
        curr_uv_bounds=uv_bounds,
        scale=scale,
    )
    return object_data


def build_SP_NURBS_patch(
    topods_face, name, color, collection, trims_enabled, scale=0.001, resolution=16
):
    # Patch attributes
    bspline_surface = BRepAdaptor_Surface(topods_face).Surface().BSpline()
    u_count = bspline_surface.NbUPoles()
    v_count = bspline_surface.NbVPoles()
    udeg = bspline_surface.UDegree()
    vdeg = bspline_surface.VDegree()
    u_periodic = bspline_surface.IsUPeriodic()
    v_periodic = bspline_surface.IsVPeriodic()
    # uv_bounds = bspline_surface.Bounds()

    step_surface = GeomToStep_MakeSurface(bspline_surface, StepData_Factors()).Value()

    u_knots = harray1_of_real_to_list(step_surface.UKnots())
    v_knots = harray1_of_real_to_list(step_surface.VKnots())
    u_mult = harray1_of_int_to_list(step_surface.UMultiplicities())
    v_mult = harray1_of_int_to_list(step_surface.VMultiplicities())

    # UKnotDistribution can detect bezier and uniform
    # VKnotDistribution
    # # Detect Bezier
    if (
        len(u_knots) == 2
        and len(v_knots) == 2
        and u_mult == [udeg + 1, udeg + 1]
        and v_mult == [vdeg + 1, vdeg + 1]
    ):
        return build_SP_bezier_patch(
            topods_face, name, color, collection, trims_enabled, scale, resolution
        )

    # Vertex aligned attributes
    # CP Grid
    vector_pts = np.zeros(
        (v_count, u_count), dtype=Vector
    )  # vector_pts = np.zeros((v_count + v_closed, u_count + u_closed), dtype=Vector)

    # if bspline_surface.IsRational(): # contour weights are on the same attr so it must be added right ? :/
    weight = np.ones(
        (v_count, u_count), dtype=float
    )  # weight = np.ones((v_count + v_closed, u_count + u_closed), dtype=float)

    for u in range(u_count):
        for v in range(v_count):
            pole = bspline_surface.Pole(u + 1, v + 1)
            vector_pts[v, u] = Vector((pole.X(), pole.Y(), pole.Z())) * scale

            # if bspline_surface.IsRational():
            w = bspline_surface.Weight(u + 1, v + 1)
            weight[v, u] = w

    # if u_closed:
    #     vector_pts[:, u_count] = vector_pts[:, 0]
    #     weight[:, u_count] = weight[:, 0]
    # if v_closed:
    #     vector_pts[v_count, :] = vector_pts[0, :]
    #     weight[v_count, :] = weight[0, :]

    # control grid
    CPvert, _, CPfaces = create_grid(vector_pts)

    attrs = {
        "Knot U": u_knots,
        "Knot V": v_knots,
        "Multiplicity U": u_mult,
        "Multiplicity V": v_mult,
        "Weight": weight.flatten().tolist(),
    }

    # If any mult is not 1 -> clamp
    u_clamped = any(m != 1 for m in u_mult)
    v_clamped = any(m != 1 for m in v_mult)

    # Meshing
    modifier = (
        MesherName.BSPLINE_SURFACE,
        {
            "Resolution U": resolution,
            "Resolution V": resolution,
            "Degree U": udeg,
            "Degree V": vdeg,
            "Flip Normals": topods_face.Orientation() == TopAbs_REVERSED,
            "Trim Contour": trims_enabled,
            "Scaling Method": 1,
            "Endpoint U": u_clamped,
            "Endpoint V": v_clamped,
            "Cyclic U": u_periodic,
            "Cyclic V": v_periodic,
        },
        True,
    )

    object_data = generic_import_surface(
        topods_face,
        name,
        color,
        collection,
        trims_enabled,
        CPvert.tolist(),
        [],
        CPfaces,
        modifier,
        attrs,
        scale=scale,
    )
    return object_data


def build_SP_curve(shape, name, color, collection, scale=0.001, resolution=16):
    if shape.ShapeType() == TopAbs.TopAbs_WIRE:
        sp_wire = SP_Wire_import(shape, scale=scale)
        verts = sp_wire.CP
        edges = sp_wire.bmesh_edges
        endpoints = sp_wire.endpoints_att
        degree_att = sp_wire.degree_att
        type_att = sp_wire.type_att
        weight_att = sp_wire.weight_att

        knot0_att = sp_wire.knot0_att
        knot1_att = sp_wire.knot1_att
        knot2_att = sp_wire.knot2_att

        mult0_att = sp_wire.mult0_att
        mult1_att = sp_wire.mult1_att
        mult2_att = sp_wire.mult2_att
    else:
        sp_edge = SP_Edge_import(shape, scale=scale)
        verts = sp_edge.verts
        edge_degree = sp_edge.degree
        weight_att = sp_edge.weight
        type_att = sp_edge.type_att

        knot0_att = sp_edge.knot0
        knot1_att = sp_edge.knot1
        knot2_att = sp_edge.knot2

        mult0_att = sp_edge.mult0
        mult1_att = sp_edge.mult1
        mult2_att = sp_edge.mult2

        endpoints = [True] + [False] * (len(verts) - 2) + [True]
        if edge_degree != None:
            degree_att = [edge_degree] + [0] * (len(verts) - 1)
        else:
            degree_att = [0] * (len(verts))

        edges = [(i, i + 1) for i in range(len(verts) - 1)]

    # create object
    if name == None:
        name = "STEP Curve"

    # if len(color) == 3:
    #     color = list(color) + [1.0]

    modifier = (MesherName.CURVE, {"Resolution": resolution}, True)

    attrs = {
        "Weight": weight_att,
        "Knot0": knot0_att,
        "Knot1": knot1_att,
        "Knot2": knot2_att,
        "Multiplicity0": mult0_att,
        "Multiplicity1": mult1_att,
        "Multiplicity2": mult2_att,
        "Endpoints": endpoints,
        "Degree": degree_att,
        "Type": type_att,
    }

    object_data = {
        "mesh_data": (verts, edges, []),
        "name": name,
        "collection": collection,
        "scale": scale,
        # "color": color,
        "attrs": attrs,
        "modifier": modifier,
        "transform": Matrix(),
    }

    return object_data


def build_SP_flat(topods_face, name, color, collection, scale=0.001, resolution=16):
    # Get contour
    contour = SP_Contour_import(topods_face, scale)
    verts = contour.verts
    edges = contour.edges
    endpoints = contour.endpoints
    degree_att = contour.degrees
    type_att = contour.type_att
    weight_att = contour.weight

    knot0_att = contour.knot0
    knot1_att = contour.knot1
    knot2_att = contour.knot2

    mult0_att = contour.mult0
    mult1_att = contour.mult1
    mult2_att = contour.mult2

    if name == None:
        name = "STEP FlatPatch"

    # if len(color) == 3:
    #     color = list(color) + [1.0]

    modifier = (
        MesherName.PLANE,
        {
            "Orient": True,
            # "Flip Normal": topods_face.Orientation() == TopAbs_REVERSED, # to investigate further
            "Resolution": resolution * 2,
        },
        True,
    )

    attrs = {
        "Weight": weight_att,
        "Knot0": knot0_att,
        "Knot1": knot1_att,
        "Knot2": knot2_att,
        "Multiplicity0": mult0_att,
        "Multiplicity1": mult1_att,
        "Multiplicity2": mult2_att,
        "Endpoints": endpoints,
        "Degree": degree_att,
        "Type": type_att,
    }

    object_data = {
        "mesh_data": (verts, edges, []),
        "name": name,
        "collection": collection,
        "scale": scale,
        # "color": color,
        "attrs": attrs,
        "modifier": modifier,
        "transform": Matrix(),
    }

    return object_data


def build_SP_extrusion(
    topods_face, name, color, collection, trims_enabled, scale, resolution
):
    adapt_surf = BRepAdaptor_Surface(topods_face).Surface()
    adapt_curve = adapt_surf.BasisCurve()
    geom_surf = adapt_surf.Surface()

    curve_no_edge = SP_Segment_import(adapt_curve, scale)

    gpdir = geom_surf.Direction()
    CPvert = curve_no_edge.verts
    CPvert.insert(0, CPvert[0] + (Vector((gpdir.X(), gpdir.Y(), gpdir.Z())) * scale))
    CPedges = [(i, i + 1) for i in range(len(CPvert) - 1)]

    modifier = (
        MesherName.SURFACE_OF_EXTRUSION,
        {
            "Trim Contour": trims_enabled,
            "Flip Normals": topods_face.Orientation() == TopAbs_REVERSED,
            "Scaling Method": 1,
            "Resolution U": resolution,
            "Resolution V": resolution,
        },
        True,
    )

    curve_type = get_geom_adapt_curve_type(adapt_curve)
    min_u, max_u = curve_range_from_type(curve_type)

    # Attributes
    attrs = {
        "Degree": [0] + curve_no_edge.degree_att,
        "Type": [0] + curve_no_edge.type_att,
        "Knot0": [0.0] + curve_no_edge.knot0,
        "Knot1": [0.0] + curve_no_edge.knot1,
        "Knot2": [0.0] + curve_no_edge.knot2,
        "Multiplicity0": [0] + curve_no_edge.mult0,
        "Multiplicity1": [0] + curve_no_edge.mult1,
        "Multiplicity2": [0] + curve_no_edge.mult2,
        "Weight": [0.0] + curve_no_edge.weight,
        # TODO
        # "Cyclic": curve_no_edge.isclosed,
        # "Clamped": curve_no_edge.isclamped,
    }

    object_data = generic_import_surface(
        topods_face,
        name,
        color,
        collection,
        trims_enabled,
        CPvert,
        CPedges,
        [],
        modifier,
        attrs,
        ob_name="STEP Extrusion",
        curr_uv_bounds=(
            adapt_curve.FirstParameter(),
            adapt_curve.LastParameter(),
            None,
            None,
        ),
        new_uv_bounds=(min_u, max_u, None, None),
        scale=scale,
    )
    return object_data


def build_SP_revolution(
    topods_face, name, color, collection, trims_enabled, scale, resolution
):
    adapt_surf = BRepAdaptor_Surface(topods_face).Surface()
    adapt_curve = adapt_surf.BasisCurve()
    geom_surf = adapt_surf.Surface()

    curve_no_edge = SP_Segment_import(adapt_curve, scale)

    gpdir = geom_surf.Direction()
    gploc = geom_surf.Location()
    CPvert = curve_no_edge.verts
    p1 = Vector((gploc.X(), gploc.Y(), gploc.Z())) * scale
    p2 = (
        p1 + Vector((gpdir.X(), gpdir.Y(), gpdir.Z())) * scale
    )  # ideally max of CPvert projected instead
    CPvert = [p2, p1] + CPvert
    CPedges = [(0, 1)] + [(i, i + 1) for i in range(2, len(CPvert) - 1)]

    modifier = (
        MesherName.SURFACE_OF_REVOLUTION,
        {
            "Trim Contour": trims_enabled,
            "Flip Normals": topods_face.Orientation() == TopAbs_REVERSED,
            "Scaling Method": 1,
            "Resolution U": resolution,
            "Resolution V": resolution,
        },
        True,
    )

    curve_type = get_geom_adapt_curve_type(adapt_curve)
    # min_v, max_v = curve_range_from_type(curve_type)

    attrs = {
        "Degree": [0] * 2 + curve_no_edge.degree_att,
        "Type": [0] * 2 + curve_no_edge.type_att,
        "Weight": [0.0] * 2 + curve_no_edge.weight,
        "Knot0": [0.0] * 2 + curve_no_edge.knot0,
        "Knot1": [0.0] * 2 + curve_no_edge.knot1,
        "Knot2": [0.0] * 2 + curve_no_edge.knot2,
        "Multiplicity0": [0] * 2 + curve_no_edge.mult0,
        "Multiplicity1": [0] * 2 + curve_no_edge.mult1,
        "Multiplicity2": [0] * 2 + curve_no_edge.mult2,
        # TODO
        # "Cyclic": curve_no_edge.isclosed,
        # "Clamped": curve_no_edge.isclamped,
    }

    v_min = 0.0
    v_max = 1.0
    if curve_type == GeomAbs.GeomAbs_Line:
        v_min = adapt_curve.FirstParameter()
        v_max = adapt_curve.LastParameter()

    object_data = generic_import_surface(
        topods_face,
        name,
        color,
        collection,
        trims_enabled,
        CPvert,
        CPedges,
        [],
        modifier,
        attrs,
        ob_name="STEP Revolution",
        curr_uv_bounds=(
            None,
            None,
            v_min,
            v_max,
        ),
        new_uv_bounds=(None, None, 0.0, 1.0),
        scale=scale,
    )
    return object_data


class ShapeHierarchy:
    def __init__(self, root_shape, root_name):
        self.faces = []  # tuples (face, name, color, collection)
        self.edges = []  # tuples (edges, collection)
        self.hierarchy = {}
        root_collection = self.create_collection(root_name)
        self.hierarchy[root_collection] = []
        iterator = TopoDS_Iterator(root_shape)
        while iterator.More():
            self.hierarchy[root_collection].append(
                self.create_shape_hierarchy(iterator.Value(), root_collection)
            )
            iterator.Next()

    def create_collection(self, name, parent=None):
        new_collection = bpy.data.collections.new(name)

        # If no parent, link to scene collection
        if parent is None:
            bpy.context.scene.collection.children.link(new_collection)
        else:
            parent.children.link(new_collection)

        return new_collection

    def create_shape_hierarchy(self, shape, parent_col):
        """Recursive"""

        hierarchy = {}

        def _process_container(type_name: str):
            hierarchy[parent_col] = []
            new_collection = self.create_collection(type_name, parent_col)
            iterator = TopoDS_Iterator(shape)
            while iterator.More():
                hierarchy[parent_col].append(
                    self.create_shape_hierarchy(iterator.Value(), new_collection)
                )
                iterator.Next()

        match shape.ShapeType():
            case TopAbs.TopAbs_COMPOUND:
                _process_container("Compound")

            case TopAbs.TopAbs_COMPSOLID:
                _process_container("CompSolid")

            case TopAbs.TopAbs_SOLID:
                _process_container("Solid")

            case TopAbs.TopAbs_SHELL:
                _process_container("Shell")

            # The following order is important (Face > Wire > Edge)
            case TopAbs.TopAbs_FACE:
                face = TopoDS.Face_s(shape)
                hierarchy["Face"] = face
                name, color = "Face", 0  # get_shape_name_and_color(face, self.doc)
                self.faces.append((face, name, color, parent_col))

            case TopAbs.TopAbs_WIRE:
                wire = TopoDS.Wire_s(shape)
                hierarchy["Wire"] = wire
                name, color = "Wire", 0  # get_shape_name_and_color(wire, self.doc)
                self.edges.append((wire, name, color, parent_col))

            case TopAbs.TopAbs_EDGE:
                edge = TopoDS.Edge_s(shape)
                hierarchy["Edge"] = edge
                name, color = "Edge", 0  # get_shape_name_and_color(edge, self.doc)
                self.edges.append((edge, name, color, parent_col))

        return hierarchy


def import_face_nodegroups(shape_hierarchy):
    to_import_ng_names = []
    face_encountered = set()

    for face, _, _, _ in shape_hierarchy.faces:
        adapt_surf = BRepAdaptor_Surface(face)
        ft = adapt_surf.GetType()
        if ft not in face_encountered:
            face_encountered.add(ft)
            try:  # just to skip offset surfaces
                to_import_ng_names.append(GEOM_TO_SP_TYPE[ft].mesher_name)
            except KeyError:
                pass

    # Bezier imported directly because it is not detected
    if MesherName.BSPLINE_SURFACE in to_import_ng_names:
        to_import_ng_names.append(MesherName.BEZIER_SURFACE)

    append_multiple_node_groups(to_import_ng_names)


def process_object_data_of_shape(
    topods_shape,
    name,
    color,
    collection,
    trims_enabled,
    scale,
    resolution: int,
    iscurve: bool,
):
    if iscurve:
        return build_SP_curve(topods_shape, name, color, collection, scale, resolution)

    ft = get_face_sp_type(topods_shape)
    match ft:
        case SP_obj_type.PLANE:
            object_data = build_SP_flat(
                topods_shape, name, color, collection, scale, resolution
            )
        case SP_obj_type.CYLINDER:
            object_data = build_SP_cylinder(
                topods_shape, name, color, collection, trims_enabled, scale, resolution
            )
        case SP_obj_type.CONE:
            object_data = build_SP_cone(
                topods_shape, name, color, collection, trims_enabled, scale, resolution
            )
        case SP_obj_type.SPHERE:
            object_data = build_SP_sphere(
                topods_shape, name, color, collection, trims_enabled, scale, resolution
            )
        case SP_obj_type.TORUS:
            object_data = build_SP_torus(
                topods_shape, name, color, collection, trims_enabled, scale, resolution
            )
        case SP_obj_type.BEZIER_SURFACE:
            object_data = build_SP_bezier_patch(
                topods_shape, name, color, collection, trims_enabled, scale, resolution
            )
        case SP_obj_type.BSPLINE_SURFACE:
            object_data = build_SP_NURBS_patch(
                topods_shape, name, color, collection, trims_enabled, scale, resolution
            )
        case SP_obj_type.SURFACE_OF_REVOLUTION:
            object_data = build_SP_revolution(
                topods_shape, name, color, collection, trims_enabled, scale, resolution
            )
        case SP_obj_type.SURFACE_OF_EXTRUSION:
            object_data = build_SP_extrusion(
                topods_shape, name, color, collection, trims_enabled, scale, resolution
            )
        case _:
            print(f"Unsupported Face Type : {ft}")
            return {}
    return object_data


def create_blender_object(object_data):
    if object_data == {}:
        return False

    from ..common.modifier_utils import add_modifier_asset

    mesh = bpy.data.meshes.new(object_data["name"])
    mesh.from_pydata(*object_data["mesh_data"], False)
    ob = bpy.data.objects.new(object_data["name"], mesh)
    ob.matrix_world = object_data["transform"]
    # ob.color = object_data["color"]

    for att_name, att_val in object_data["attrs"].items():
        match att_val[0]:
            case _ if isinstance(att_val[0], bool):
                or_bool_attribute(ob.data, att_name, np.array(att_val, dtype=bool))
            case _ if isinstance(att_val[0], int):
                fill_int_attribute(ob.data, att_name, att_val)
            case _ if isinstance(att_val[0], float):
                fill_float_attribute(ob.data, att_name, att_val)
            case _:
                raise TypeError("Attribute type issue")

    att_name, settings, pin = object_data["modifier"]
    add_modifier_asset(ob, att_name, settings, pin)

    object_data["collection"].objects.link(ob)
    return True
