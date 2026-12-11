from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPComputeMinimalSurface import SPComputeMinimalSurface
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPInterpolateNURBSPatchUniform import SPInterpolateNURBSPatchUniform
from nodebpy_lib.SPInterpolatePatch import SPInterpolatePatch
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPatchInfo import SPPatchInfo
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPMinimalSurface(CustomGeometryGroup):
    _name = "SP - Minimal Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        additional_u = tree.inputs.integer("Additional U", 0)
        additional_v = tree.inputs.integer("Additional V", 0)
        iterations = tree.inputs.integer("Iterations", 256, min_value=0)
        menu = tree.inputs.menu("Menu", "All", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_patch_info = SPPatchInfo(**{"Control Geom": geometry, "Use Trim Contour": False}).props(width=172.72)
        integer_math = (sp_patch_info.o.u_count + additional_u).props(hide=True)
        integer_math_1 = (sp_patch_info.o.v_count + additional_v).props(hide=True)
        reroute = g.Reroute(input=integer_math).props(width=19.0)
        with g.Frame("NURBS"):
            reroute_1 = g.Reroute().props(width=19.0)
            sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": reroute_1}).props(width=244.41)
            sp_interpolate_nurbs_patch_uniform = SPInterpolateNURBSPatchUniform(**{"Geom Info": reroute_1, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=280.0)
            _sp_interpolate_patch = SPInterpolatePatch().props(width=234.81)
            _sp_evaluate_nurbs = SPEvaluateNURBS().props(width=234.81)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute}).props(width=160.0)
        boolean_math = g.Compare.integer.equal(sp_grid_coordinates.o.index_u, reroute.o.output - 1).o.result | g.Compare.integer.equal(sp_grid_coordinates.o.index_u, 0)
        boolean_math_1 = g.Compare.integer.equal(sp_grid_coordinates.o.index_v, integer_math_1 - 1).o.result | g.Compare.integer.equal(sp_grid_coordinates.o.index_v, 0)
        sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": sp_patch_info.o.control_grid, "U Count": sp_patch_info.o.u_count, "V Count": sp_patch_info.o.v_count, "UV Mesh": SPGridMesh(**{"U Count": integer_math, "V Count": integer_math_1}).props(width=234.81)}).props(width=234.81)
        menu_switch = g.MenuSwitch.boolean(menu, {"All": g.VertexNeighbors().o.face_count < 4, "U Sides": boolean_math, "V Sides": boolean_math_1})
        sp_compute_minimal_surface = SPComputeMinimalSurface(Geometry=sp_evaluate_bezier_patch, Iterations=iterations, Pin=menu_switch.o.output, Mass=0.5).props(width=234.81)
        sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=sp_compute_minimal_surface, **{"U Count": integer_math, "V Count": integer_math_1}).props(width=240.0)
        menu_switch_1 = g.MenuSwitch.geometry(items={"Bezier": sp_interpolate_bezier_patch_uniform, "NURBS": sp_interpolate_nurbs_patch_uniform})
        SPPassTrough(Geom=menu_switch_1, All=geometry).props(width=240.0) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1029.44, 859.4), None, (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (988.56, 519.93), None, (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Compare": ("FunctionNodeCompare", (928.02, 1366.61), None, (("A", "Vertex Neighbors", "Face Count"), )),
            "Compare.001": ("FunctionNodeCompare", (830.97, 787.03), None, (("A", "SP - Grid Coordinates", "Index U"), )),
            "Compare.002": ("FunctionNodeCompare", (790.09, 447.56), None, (("A", "SP - Grid Coordinates", "Index V"), )),
            "Compare.003": ("FunctionNodeCompare", (807.29, 958.04), None, (("A", "SP - Grid Coordinates", "Index U"), ("B", "Integer Math.002", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (790.93, 620.62), None, (("A", "SP - Grid Coordinates", "Index V"), ("B", "Integer Math.003", "Value"), )),
            "Frame.002": ("NodeFrame", (1288.59, -146.08), None, ()),
            "Group Input": ("NodeGroupInput", (-876.85, 59.89), None, ()),
            "Group Output": ("NodeGroupOutput", (2951.96, 123.65), None, (("Geometry", "Group.028", "Geom"), )),
            "Group.002": ("GeometryNodeGroup", (699.81, -72.61), "Frame.002", (("Geom Info", "Reroute.018", "Output"), ("Knot U", "Group.005", "Knot U"), ("Knot V", "Group.005", "Knot V"), ("Max U", "Group.005", "Max U"), ("Max V", "Group.005", "Max V"), )),
            "Group.003": ("GeometryNodeGroup", (-489.87, 224.86), None, (("Control Geom", "Group Input", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (420.66, -149.68), "Frame.002", (("Geom Info", "Reroute.018", "Output"), )),
            "Group.027": ("GeometryNodeGroup", (2061.38, 126.22), None, (("Geometry", "SP - Store Knot", "Geometry"), ("U Count", "Integer Math", "Value"), ("V Count", "Integer Math.001", "Value"), )),
            "Group.028": ("GeometryNodeGroup", (2698.11, 164.43), None, (("All", "Group Input", "Geometry"), ("Geom", "Menu Switch", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-201.89, -2.83), None, (("Value", "Group.003", "U Count"), ("Value#1", "Group Input", "Additional U"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-205.35, -38.83), None, (("Value", "Group.003", "V Count"), ("Value#1", "Group Input", "Additional V"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (418.85, 791.29), None, (("Value", "Reroute", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (415.41, 478.36), None, (("Value", "Integer Math.001", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (2429.24, 262.75), None, (("Bezier", "Group.027", "Geometry"), ("NURBS", "Group.002", "Geometry"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (1305.48, 660.56), None, (("All", "Compare", "Result"), ("Menu", "Group Input", "Menu"), ("U Sides", "Boolean Math", "Boolean"), ("V Sides", "Boolean Math.001", "Boolean"), )),
            "Reroute": ("NodeReroute", (296.93, 628.26), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.018": ("NodeReroute", (381.14, -114.71), "Frame.002", ()),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (412.06, 640.7), None, (("U Count", "Reroute", "Output"), )),
            "SP - Store Knot": ("GeometryNodeGroup", (1668.12, 465.22), None, (("Geometry", "SP - Store Knot.003", "3D Mesh"), ("Iterations", "Group Input", "Iterations"), ("Pin", "Menu Switch.001", "Output"), )),
            "SP - Store Knot.001": ("GeometryNodeGroup", (54.95, -35.87), "Frame.002", ()),
            "SP - Store Knot.002": ("GeometryNodeGroup", (30.23, -190.29), "Frame.002", ()),
            "SP - Store Knot.003": ("GeometryNodeGroup", (332.3, 196.2), None, (("Control Grid", "Group.003", "Control Grid"), ("U Count", "Group.003", "U Count"), ("UV Mesh", "SP - Store Knot.004", "Mesh"), ("V Count", "Group.003", "V Count"), )),
            "SP - Store Knot.004": ("GeometryNodeGroup", (-2.37, 61.46), None, (("U Count", "Integer Math", "Value"), ("V Count", "Integer Math.001", "Value"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (740.08, 1303.16), None, ()),
        }