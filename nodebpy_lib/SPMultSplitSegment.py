from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPMultSplitSegment(CustomGeometryGroup):
    _name = "SP - Mult Split Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_mult_split_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        split_count = tree.inputs.integer("Split Count", 0)
        geometry = tree.outputs.geometry("Geometry")

        integer_math = (split_count + 1).props(width=121.26)
        repeat_zone = g.RepeatZone(integer_math - 1)
        repeat_zone.output.node.inspection_index = 1
        to_split = repeat_zone.items.geometry(cp, "To Split")
        done = repeat_zone.items.geometry(name="Done")
        math_1 = 1.0 / (integer_math - repeat_zone.iteration)
        reroute = g.Reroute(input=to_split.current).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute, "Fallback Resolution": 0}).props(width=208.95)
        sp_crop_segment = SPCropSegment(Input=reroute, **{"End 1": 0.0, "End 2": math_1, "Segment Info": sp_segment_info}).props(width=350.78)
        sp_crop_segment_1 = SPCropSegment(Input=to_split.current, **{"End 2": math_1, "Segment Info": sp_segment_info}).props(width=350.78)
        sp_crop_segment >> to_split.next
        g.JoinGeometry((sp_crop_segment_1, done.current)) >> done.next
        join_geometry = g.JoinGeometry((to_split.result, done.result))

        join_geometry >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-1028.76, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1143.11, -34.37), None, (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (183.09, 389.63), None, (("End 2", "Math", "Value"), ("Input", "Reroute.024", "Output"), ("Segment Info", "Group.014", "Segment Info"), )),
            "Group.011": ("GeometryNodeGroup", (180.74, 141.98), None, (("End 2", "Math", "Value"), ("Input", "Repeat Input.001", "To Split"), ("Segment Info", "Group.014", "Segment Info"), )),
            "Group.014": ("GeometryNodeGroup", (-68.75, 290.73), None, (("Segment CP", "Reroute.024", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-262.65, -159.93), None, (("Value", "Integer Math.007", "Value"), ("Value#1", "Repeat Input.001", "Iteration"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-655.2, -9.6), None, (("Value", "Integer Math.007", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (-828.76, -110.43), None, (("Value", "Group Input", "Split Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (546.01, -65.45), None, (("Geometry", "Group.011", "Output"), ("Geometry", "Repeat Input.001", "Done"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (925.71, -35.3), None, (("Geometry", "Repeat Output.001", "Done"), ("Geometry", "Repeat Output.001", "To Split"), )),
            "Math": ("ShaderNodeMath", (-89.22, -146.41), None, (("Value#1", "Integer Math.001", "Value"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (-486.09, -24.71), None, (("Iterations", "Integer Math.004", "Value"), ("To Split", "Group Input", "CP"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (726.45, -25.25), None, (("Done", "Join Geometry", "Geometry"), ("To Split", "Group.010", "Output"), )),
            "Reroute.024": ("NodeReroute", (-108.53, 307.17), None, (("Input", "Repeat Input.001", "To Split"), )),
        }