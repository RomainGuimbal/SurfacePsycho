from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPKnotFromRollingAverage(CustomGeometryGroup):
    _name = "SP - Knot from Rolling Average"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_knot_from_rolling_average", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        t_k = tree.inputs.float("t_k", 0.0, hide_value=True)
        p_count = tree.inputs.integer("P Count", 0)
        degree = tree.inputs.integer("Degree", 0)
        unique_knot = tree.outputs.float("Unique Knot")

        reroute = g.Reroute(input=degree).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=p_count).props(width=19.0)
        with g.Frame("Internal knots (rolling average)"):
            index = g.Index()
            reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            integer_math = ((index.o.index // reroute_4).props(hide=True) + 1).props(hide=True)
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            integer_math_1 = ((integer_math * (reroute_6.o.output - 1).props(hide=True)).props(hide=True) - reroute_6).props(hide=True)
            evaluate_at_index = t_k.point.at((index.o.index - integer_math_1).props(hide=True))
            reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            integer_math_2 = (g.Reroute(input=reroute_7.o.output).props(width=19.0).o.output * ((reroute_2.o.output - reroute_7).props(hide=True) - 1).props(hide=True)).props(hide=True)
            points = g.Points(count=integer_math_2, radius=0.0).props(hide=True)
            sample_index = g.SampleIndex.point.float(points, evaluate_at_index.point.total(integer_math), (reroute_5.o.output * g.Index()).props(hide=True))
            math_1 = sample_index.o.value / reroute_5
        reroute_8 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        with g.Frame():
            index_1 = g.Index()
            (
                (index_1 >= reroute_8.o.output - reroute_1).switch.float(math_1.point.at(index_1.o.index - 1), 1.0)
                >> unique_knot
            )
        viewer = g.Viewer()
        viewer.items.geometry(points, "Points")
        viewer.items.float(evaluate_at_index, "Value")