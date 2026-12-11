from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPUnclampedKnotFromParameter(CustomGeometryGroup):
    _name = "SP - Unclamped Knot from Parameter"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_unclamped_knot_from_parameter", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.float("Input", 0.0)
        virtual_point_count = tree.inputs.integer("Virtual Point Count", 1)
        output = tree.outputs.float("Output")

        with g.Frame():
            math_1 = (input.point.at() - input.point.at(1)).props(hide=True)
        evaluate_at_index = input.point.at(g.Index().o.index - 1)
        reroute = g.Reroute(input=virtual_point_count).props(width=19.0)
        with g.Frame():
            integer_math = reroute.o.output - 1
            evaluate_at_index_1 = input.point.at(integer_math)
            integer_math_1 = g.Index().o.index - (reroute.o.output + 1)
        accumulate_field = (input - evaluate_at_index).props(hide=True).point.at(integer_math - g.Index()).point.leading()
        switch = g.Compare.integer.equal(g.Index(), 0).o.result.switch.float(evaluate_at_index, math_1).props(hide=True)
        (
            (g.Index() > reroute).props(hide=True).switch.float(switch, accumulate_field.point.at(integer_math_1) + evaluate_at_index_1)
            >> output
        )