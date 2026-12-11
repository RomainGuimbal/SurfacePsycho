import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPDenseMeshFromContour import SPDenseMeshFromContour
from nodebpy_lib.SPMeshContour import SPMeshContour
from nodebpy_lib.SPResolutionOfContour import SPResolutionOfContour
from nodebpy_lib.SPStoreSegmentIndexOfGrid import SPStoreSegmentIndexOfGrid
from nodebpy_lib.SPStoreSegmentIndexOfTrimmedPatch import SPStoreSegmentIndexOfTrimmedPatch
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class SPUVSpaceMesh(CustomGeometryGroup):
    _name = "SP - UV space mesh"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_uv_space_mesh", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        grid_or_trim = tree.inputs.boolean("Grid or Trim", False, structure_type="SINGLE", force_non_field=True)
        res_u = tree.inputs.integer("Res U", 0)
        res_v = tree.inputs.integer("Res V", 0)
        trim_contour = tree.inputs.geometry("Trim Contour")
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, structure_type="SINGLE", force_non_field=True)
        combs_parameters = tree.inputs.bundle("Combs Parameters")
        min_u = tree.inputs.float("Min U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_u = tree.inputs.float("Max U", 1.0, min_value=-10_000.0, max_value=10_000.0)
        min_v = tree.inputs.float("Min V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 1.0, min_value=-10_000.0, max_value=10_000.0)
        clamp_range = tree.inputs.boolean("Clamp Range", False)
        uv_mesh = tree.outputs.geometry("UV Mesh")
        uv_cp = tree.outputs.geometry("UV CP")
        uv_meshed_contour = tree.outputs.geometry("UV Meshed Contour")
        uv_contour_combs = tree.outputs.geometry("UV Contour Combs")
        attributes = tree.outputs.bundle("Attributes")
        visual_segment_midpoints = tree.outputs.geometry("Visual Segment Midpoints", description="Result of joining generated geometries from each iteration")

        with g.Frame("Numbers for no trim"):
            store_named_attribute = (
                g.MeshCircle(vertices=4, radius=0.5)
                >> g.TransformGeometry(translation=(0.5, 0.5, 0.0), rotation=(0.0, 0.0, -math.pi / 2))
                >> g.StoreNamedAttribute.point.integer(name="Segment Id", value=g.Index())
            )
        _named_attribute = g.NamedAttribute.integer("segment_id")
        reroute = g.Reroute(input=g.Reroute(input=grid_or_trim).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=res_u).props(width=19.0)
        integer_math = (reroute_1.o.output + 1).props(hide=True)
        reroute_2 = g.Reroute(input=res_v).props(width=19.0)
        integer_math_1 = (reroute_2.o.output + 1).props(hide=True)
        sp_grid_mesh = SPGridMesh(**{"U Count": integer_math, "V Count": integer_math_1, "Min U": min_u, "Max U": max_u, "Min V": min_v, "Max V": max_v}).props(width=213.8)
        transform_geometry = g.TransformGeometry(geometry=trim_contour, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True)
        sp_mesh_contour = SPMeshContour(**{"Contour Control Points": transform_geometry}, Resolution=SPResolutionOfContour(**{"Res U": reroute_1, "Res V": reroute_2}).props(width=170.54), **{"Auto Close": True, "Auto Knot Method": auto_knot_method, "Combs Parameters": combs_parameters}).props(width=302.86)
        sp_dense_mesh_from_contour = SPDenseMeshFromContour(**{"Trim Contour": sp_mesh_contour.o.meshed_2d_contour, "Vertices U": integer_math, "Vertices V": integer_math_1, "Min U": min_u, "Max U": max_u, "Min V": min_v, "Max V": max_v, "Clamp Range": clamp_range}).props(width=241.66)
        with g.Frame():
            sp_store_segment_index_of_grid = SPStoreSegmentIndexOfGrid(Grid=sp_grid_mesh, **{"Vertices U": integer_math, "Vertices V": integer_math_1}).props(width=290.58)
            sp_store_segment_index_of_trimmed_patch = SPStoreSegmentIndexOfTrimmedPatch(**{"UV Mesh": sp_dense_mesh_from_contour}, Contour=sp_mesh_contour.o.meshed_2d_contour).props(width=289.21)
        points_to_vertices = g.PointsToVertices(sp_mesh_contour.o.visual_segment_midpoints).props(width=100.0, hide=True)
        sample_index = g.SampleIndex.point.integer(sp_store_segment_index_of_trimmed_patch, g.MeshIsland().o.island_count).props(hide=True)
        (
            reroute.o.output.switch.geometry(store_named_attribute, points_to_vertices).props(hide=True)
            >> visual_segment_midpoints
        )
        (
            reroute.o.output.switch.geometry(sp_store_segment_index_of_grid, sp_store_segment_index_of_trimmed_patch).props(hide=True)
            >> uv_mesh
        )
        (
            reroute.o.output.switch.geometry(true=g.CurveToMesh(g.MeshToCurve(transform_geometry).props(hide=True)).props(hide=True)).props(hide=True)
            >> uv_cp
        )
        (
            reroute.o.output.switch.geometry(true=sp_mesh_contour.o.meshed_2d_contour).props(hide=True)
            >> uv_meshed_contour
        )
        (
            reroute.o.output.switch.geometry(true=sp_mesh_contour.o.combs).props(hide=True)
            >> uv_contour_combs
        )
        (
            reroute.o.output.switch.bundle(true=sp_mesh_contour.o.attributes).props(hide=True)
            >> attributes
        )
        _warning = g.Warning.warning((sample_index > 1).props(hide=True), "Several islands, split to different objects before exporting").props(width=379.81)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.005": ("FunctionNodeCompare", (1528.27, 105.17), None, (("A", "Sample Index.001", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (284.7, -359.21), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Frame": ("NodeFrame", (811.59, 370.59), None, ()),
            "Frame.001": ("NodeFrame", (729.53, -490.73), None, ()),
            "Group": ("GeometryNodeGroup", (-172.13, 262.95), None, (("Auto Knot Method", "Group Input", "Auto Knot Method"), ("Combs Parameters", "Group Input", "Combs Parameters"), ("Contour Control Points", "Transform Geometry.002", "Geometry"), ("Resolution", "Group.005", "Res Contour"), )),
            "Group Input": ("NodeGroupInput", (-942.7, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1689.74, -187.17), None, (("Attributes", "Switch.010", "Output"), ("UV CP", "Switch.006", "Output"), ("UV Contour Combs", "Switch.008", "Output"), ("UV Mesh", "Switch.005", "Output"), ("UV Meshed Contour", "Switch.007", "Output"), ("Visual Segment Midpoints", "Switch.004", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (309.42, -52.0), None, (("Clamp Range", "Group Input", "Clamp Range"), ("Max U", "Group Input", "Max U"), ("Max V", "Group Input", "Max V"), ("Min U", "Group Input", "Min U"), ("Min V", "Group Input", "Min V"), ("Trim Contour", "Group", "Meshed 2D Contour"), ("Vertices U", "Integer Math", "Value"), ("Vertices V", "Integer Math.001", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (30.81, -29.98), "Frame", (("Grid", "Group.007", "Mesh"), ("Vertices U", "Integer Math", "Value"), ("Vertices V", "Integer Math.001", "Value"), )),
            "Group.005": ("GeometryNodeGroup", (-556.42, 228.44), None, (("Res U", "Reroute.017", "Output"), ("Res V", "Reroute.023", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (29.94, -196.13), "Frame", (("Contour", "Group", "Meshed 2D Contour"), ("UV Mesh", "Group.001", "UV Mesh"), )),
            "Group.007": ("GeometryNodeGroup", (-171.37, 513.79), None, (("Max U", "Group Input", "Max U"), ("Max V", "Group Input", "Max V"), ("Min U", "Group Input", "Min U"), ("Min V", "Group Input", "Min V"), ("U Count", "Integer Math", "Value"), ("V Count", "Integer Math.001", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (213.95, -383.87), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-543.01, 71.33), None, (("Value", "Reroute.017", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-541.67, 36.54), None, (("Value", "Reroute.023", "Output"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (30.36, -47.23), "Frame.001", ()),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (1363.04, 127.36), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (284.7, -312.88), None, (("Mesh", "Transform Geometry.002", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1282.75, 493.99), None, ()),
            "Points to Vertices.001": ("GeometryNodePointsToVertices", (1121.53, -423.43), None, (("Points", "Group", "Visual Segment Midpoints"), )),
            "Reroute.001": ("NodeReroute", (1388.93, -196.72), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.002": ("NodeReroute", (1175.75, -46.55), None, (("Input", "Group Input", "Grid or Trim"), )),
            "Reroute.017": ("NodeReroute", (-624.53, 59.34), None, (("Input", "Group Input", "Res U"), )),
            "Reroute.023": ("NodeReroute", (-627.5, 38.21), None, (("Input", "Group Input", "Res V"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1520.75, 143.45), None, (("Geometry", "Group.006", "UV Mesh"), ("Value", "Mesh Island", "Island Count"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (385.77, -36.12), "Frame.001", (("Geometry", "Transform Geometry", "Geometry"), ("Value", "Index", "Index"), )),
            "Switch.004": ("GeometryNodeSwitch", (1444.35, -377.0), None, (("False", "Store Named Attribute", "Geometry"), ("Switch", "Reroute.001", "Output"), ("True", "Points to Vertices.001", "Mesh"), )),
            "Switch.005": ("GeometryNodeSwitch", (1443.88, -119.34), None, (("False", "Group.003", "Grid"), ("Switch", "Reroute.001", "Output"), ("True", "Group.006", "UV Mesh"), )),
            "Switch.006": ("GeometryNodeSwitch", (1443.88, -170.93), None, (("Switch", "Reroute.001", "Output"), ("True", "Curve to Mesh", "Mesh"), )),
            "Switch.007": ("GeometryNodeSwitch", (1443.88, -222.51), None, (("Switch", "Reroute.001", "Output"), ("True", "Group", "Meshed 2D Contour"), )),
            "Switch.008": ("GeometryNodeSwitch", (1443.88, -274.1), None, (("Switch", "Reroute.001", "Output"), ("True", "Group", "Combs"), )),
            "Switch.010": ("GeometryNodeSwitch", (1443.88, -325.68), None, (("Switch", "Reroute.001", "Output"), ("True", "Group", "Attributes"), )),
            "Transform Geometry": ("GeometryNodeTransform", (202.11, -46.1), "Frame.001", (("Geometry", "Mesh Circle", "Mesh"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (-431.86, -135.32), None, (("Geometry", "Group Input", "Trim Contour"), )),
            "Warning": ("GeometryNodeWarning", (1687.12, 172.1), None, (("Show", "Compare.005", "Result"), )),
        }