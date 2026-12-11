from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SP2DTrimSegmentWithSegment import SP2DTrimSegmentWithSegment


class SP2DTrimSegmentWithSegmentTool(CustomGeometryGroup):
    _name = "SP - 2D Trim Segment with Segment [Tool]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_trim_curve_with_curve", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        cutter = tree.inputs.object("Cutter")
        cutter_segment = tree.inputs.integer("Cutter Segment", 0, structure_type="SINGLE", force_non_field=True)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -6, min_value=-15, max_value=20)
        switch_side = tree.inputs.boolean("Switch Side", False)
        max_iteration = tree.inputs.integer("Max Iteration", 10, min_value=0)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            SP2DTrimSegmentWithSegment(Geometry=geometry, Segment=segment, Cutter=cutter, **{"Cutter Segment": cutter_segment, "Tolerance Exponent": tolerance_exponent, "Switch Side": switch_side, "Max Iteration": max_iteration}).props(width=320.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (3596.59, -325.47), None, ()),
            "Group Output": ("NodeGroupOutput", (4184.48, -325.73), None, (("Geometry", "Group.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (3819.76, -303.0), None, (("Cutter", "Group Input", "Cutter"), ("Cutter Segment", "Group Input", "Cutter Segment"), ("Geometry", "Group Input", "Geometry"), ("Max Iteration", "Group Input", "Max Iteration"), ("Segment", "Group Input", "Segment"), ("Switch Side", "Group Input", "Switch Side"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
        }