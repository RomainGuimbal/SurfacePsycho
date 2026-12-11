from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPSegmentSegmentIntersection import SPSegmentSegmentIntersection


class SPCropSegmentAtIntersectionUnilateral(CustomGeometryGroup):
    _name = "SP - Crop Segment at Intersection [Unilateral]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 290, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cutter = tree.inputs.geometry("Cutter")
        cutter_segment_info = tree.inputs.bundle("Cutter Segment Info")
        cutted = tree.inputs.geometry("Cutted")
        cutted_segment_info = tree.inputs.bundle("Cutted Segment Info")
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, min_value=-15, max_value=20)
        max_iteration = tree.inputs.integer("Max Iteration", 10, min_value=0)
        switch_side = tree.inputs.boolean("Switch Side", False)
        intersects_in_range = tree.outputs.boolean("Intersects In Range")
        cutted_1 = tree.outputs.geometry("Cutted")

        sp_segment_segment_intersection = SPSegmentSegmentIntersection(**{"Segment 1": cutter, "Segment 2": cutted, "Segment Info 1": cutter_segment_info, "Segment Info 2": cutted_segment_info}, Iterations=max_iteration, **{"Tolerance Exponent": tolerance_exponent}).props(width=278.89)
        reroute = g.Reroute(input=switch_side).props(width=19.0)
        switch = reroute.o.output.switch.float(1.0, (1.0 - sp_segment_segment_intersection.o.t2).props(width=117.29, hide=True))
        sp_crop_segment = SPCropSegment(Input=cutted, **{"End 1": switch, "End 2": reroute.o.output.switch.float(sp_segment_segment_intersection.o.t2, 1.0), "Segment Info": cutted_segment_info}).props(width=350.78)
        (
            sp_segment_segment_intersection.o.intersects_in_range.switch.geometry(cutted, sp_crop_segment)
            >> cutted_1
        )

        sp_segment_segment_intersection.o.intersects_in_range >> intersects_in_range

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-715.77, 22.51), None, ()),
            "Group Output": ("NodeGroupOutput", (872.11, 65.72), None, (("Cutted", "Switch", "Output"), ("Intersects In Range", "Group.004", "Intersects In Range"), )),
            "Group.004": ("GeometryNodeGroup", (-473.76, 230.21), None, (("Iterations", "Group Input", "Max Iteration"), ("Segment 1", "Group Input", "Cutter"), ("Segment 2", "Group Input", "Cutted"), ("Segment Info 1", "Group Input", "Cutter Segment Info"), ("Segment Info 2", "Group Input", "Cutted Segment Info"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.008": ("GeometryNodeGroup", (206.3, -65.93), None, (("End 1", "Switch.002", "Output"), ("End 2", "Switch.001", "Output"), ("Input", "Group Input", "Cutted"), ("Segment Info", "Group Input", "Cutted Segment Info"), )),
            "Math": ("ShaderNodeMath", (-159.56, 22.21), None, (("Value#1", "Group.004", "t2"), )),
            "Reroute": ("NodeReroute", (-100.18, -147.77), None, (("Input", "Group Input", "Switch Side"), )),
            "Switch": ("GeometryNodeSwitch", (669.01, 85.72), None, (("False", "Group Input", "Cutted"), ("Switch", "Group.004", "Intersects In Range"), ("True", "Group.008", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (-28.05, -9.08), None, (("False", "Group.004", "t2"), ("Switch", "Reroute", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (-29.24, 141.79), None, (("Switch", "Reroute", "Output"), ("True", "Math", "Value"), )),
        }