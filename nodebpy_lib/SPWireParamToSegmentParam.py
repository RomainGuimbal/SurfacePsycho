from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPWireParamToSegmentParam(CustomGeometryGroup):
    _name = "SP - Wire Param to Segment Param"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_wire_param_to_segment_param", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire_parameter = tree.inputs.float("Wire Parameter", 0.5, min_value=-10_000.0, max_value=10_000.0)
        segment_count = tree.inputs.integer("Segment Count", 0)
        segment = tree.outputs.integer("Segment")
        segment_parameter = tree.outputs.float("Segment Parameter")

        reroute = g.Reroute(input=segment_count).props(width=19.0)
        math_1 = wire_parameter * reroute
        reroute_1 = g.Reroute(input=math_1.floor().clamp(max=reroute.o.output - 1).props(width=100.0, hide=True)).props(label="segment of end 2", width=19.0)
        (
            g.Reroute(input=math_1 - reroute_1).props(label="remainder end 2", width=19.0)
            >> segment_parameter
        )

        reroute_1 >> segment

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Clamp.003": ("ShaderNodeClamp", (-32.26, -22.85), None, (("Max", "Integer Math.006", "Value"), ("Value", "Math.008", "Value"), )),
            "Group Input": ("NodeGroupInput", (-679.31, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (549.31, 0.0), None, (("Segment", "Reroute.013", "Output"), ("Segment Parameter", "Reroute.018", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (-227.18, -86.03), None, (("Value", "Reroute.021", "Output"), )),
            "Math.007": ("ShaderNodeMath", (276.41, 153.97), None, (("Value", "Math.018", "Value"), ("Value#1", "Reroute.013", "Output"), )),
            "Math.008": ("ShaderNodeMath", (-229.27, 62.64), None, (("Value", "Math.018", "Value"), )),
            "Math.018": ("ShaderNodeMath", (-429.94, 81.12), None, (("Value", "Group Input", "Wire Parameter"), ("Value#1", "Reroute.021", "Output"), )),
            "Reroute.013": ("NodeReroute", (149.27, -29.84), None, (("Input", "Clamp.003", "Result"), )),
            "Reroute.018": ("NodeReroute", (479.31, 117.82), None, (("Input", "Math.007", "Value"), )),
            "Reroute.021": ("NodeReroute", (-479.31, -153.97), None, (("Input", "Group Input", "Segment Count"), )),
        }