from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPBasisDerivative(CustomGeometryGroup):
    _name = "SP - Basis Derivative"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_basis_derivative", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        n_i_p_1 = tree.inputs.float("N_(i,p-1)", 0.0)
        cp_index = tree.inputs.integer("CP Index", 0)
        degree = tree.inputs.integer("Degree", 0)
        knot = tree.inputs.float("Knot", 0.0)
        n_i_p = tree.outputs.float("N'_(i,p)")

        reroute = g.Reroute(input=knot).props(width=19.0)
        reroute_1 = g.Reroute(input=degree).props(label="Degree", width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=cp_index).props(label="i", width=19.0)
        reroute_4 = g.Reroute(input=n_i_p_1).props(width=19.0)
        with g.Frame():
            integer_math = (cp_index + 1).props(label="i+1", width=100.0, hide=True)
            evaluate_at_index = reroute_4.o.output.point.at((g.Index().props(width=100.0, hide=True).o.index + 1).props(width=100.0, hide=True)).props(label="N_(i+1,p-1)", hide=True)
            reroute_5 = g.Reroute(input=reroute.o.output).props(width=19.0)
            evaluate_at_index_1 = reroute_5.o.output.point.at((reroute_2.o.output + integer_math).props(label="i+p+1", width=100.0, hide=True)).props(label="u_(i+p+1)", hide=True)
            math_1 = (evaluate_at_index_1 - reroute_5.o.output.point.at(integer_math).props(label="u_(i+1)", hide=True)).props(hide=True)
            math_2 = evaluate_at_index / math_1
        with g.Frame():
            reroute_6 = g.Reroute(input=reroute.o.output).props(width=19.0)
            evaluate_at_index_2 = reroute_6.o.output.point.at((reroute_2.o.output + reroute_3).props(label="p+i", width=100.0, hide=True)).props(label="u_(i+p)", hide=True)
            math_3 = (evaluate_at_index_2 - reroute_6.o.output.point.at(reroute_3).props(label="u_i", hide=True)).props(hide=True)
            math_4 = reroute_4.o.output / math_3
        (
            (reroute_1.o.output * (math_4 - math_2).props(hide=True)).props(label="*p", hide=True)
            >> n_i_p
        )