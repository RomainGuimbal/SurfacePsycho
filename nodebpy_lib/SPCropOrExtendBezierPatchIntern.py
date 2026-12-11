from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.SPTrimRangeBezierPatch import SPTrimRangeBezierPatch
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPCropOrExtendBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Crop or Extend Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_crop_or_extend_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        grid = tree.inputs.geometry("Grid")
        u_start = tree.inputs.float("U Start", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        u_end = tree.inputs.float("U End", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        v_start = tree.inputs.float("V Start", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        v_end = tree.inputs.float("V End", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        grid_1 = tree.outputs.geometry("Grid")

        reroute = g.Reroute(input=grid).props(width=19.0)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute}).props(width=226.92)
        sp_rotate_grid_index = SPRotateGridIndex(**{"Side offset": 1, "U Count": sp_retrieve_grid_size.o.v_count, "V Count": sp_retrieve_grid_size.o.u_count}).props(width=150.19)
        sp_rotate_grid_index_1 = SPRotateGridIndex(**{"Side offset": 3, "U Count": sp_rotate_grid_index.o.u_count, "V Count": sp_rotate_grid_index.o.v_count}).props(width=150.19)
        sample_index = g.SampleIndex.point.vector(reroute, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
        sp_trim_range_bezier_patch = SPTrimRangeBezierPatch(CP=sample_index, **{"Start Parameter": (1.0 - u_start).props(hide=True), "End Parameter": u_end, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=251.42)
        sp_trim_range_bezier_patch_1 = SPTrimRangeBezierPatch(CP=sp_trim_range_bezier_patch.o.cp.point.at(sp_rotate_grid_index.o.index), **{"Start Parameter": (1.0 - v_start).props(hide=True), "End Parameter": v_end, "U Count": sp_rotate_grid_index.o.v_count, "V Count": sp_rotate_grid_index.o.u_count}).props(width=247.68)
        set_position = g.SetPosition(geometry=reroute, position=sp_trim_range_bezier_patch_1.o.cp.point.at(sp_rotate_grid_index_1.o.index))

        set_position >> grid_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1059.78, 108.18), None, (("Index", "Group.001", "Index"), ("Value", "Group.004", "CP"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1562.45, 103.02), None, (("Index", "Group.005", "Index"), ("Value", "Group.006", "CP"), )),
            "Group Input": ("NodeGroupInput", (-431.62, 120.31), None, ()),
            "Group Output": ("NodeGroupOutput", (2212.98, 117.03), None, (("Grid", "Set Position", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (825.91, -167.28), None, (("U Count", "Group.003", "V Count"), ("V Count", "Group.003", "U Count"), )),
            "Group.003": ("GeometryNodeGroup", (150.11, -209.66), None, (("Mesh Grid", "Reroute.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (665.7, 69.15), None, (("CP", "Sample Index.001", "Value"), ("End Parameter", "Group Input", "U End"), ("Start Parameter", "Math.001", "Value"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Group.005": ("GeometryNodeGroup", (1377.81, -165.48), None, (("U Count", "Group.001", "U Count"), ("V Count", "Group.001", "V Count"), )),
            "Group.006": ("GeometryNodeGroup", (1237.27, 52.24), None, (("CP", "Evaluate at Index", "Value"), ("End Parameter", "Group Input", "V End"), ("Start Parameter", "Math.002", "Value"), ("U Count", "Group.001", "V Count"), ("V Count", "Group.001", "U Count"), )),
            "Index": ("GeometryNodeInputIndex", (76.16, 81.9), None, ()),
            "Math.001": ("ShaderNodeMath", (303.59, 37.92), None, (("Value#1", "Group Input", "U Start"), )),
            "Math.002": ("ShaderNodeMath", (1072.75, -34.75), None, (("Value#1", "Group Input", "V Start"), )),
            "Position.001": ("GeometryNodeInputPosition", (79.12, 119.89), None, ()),
            "Reroute.001": ("NodeReroute", (-48.68, 170.15), None, (("Input", "Group Input", "Grid"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (305.54, 112.87), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Index", "Index"), ("Value", "Position.001", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (1788.41, 198.1), None, (("Geometry", "Reroute.001", "Output"), ("Position", "Evaluate at Index.001", "Value"), )),
        }