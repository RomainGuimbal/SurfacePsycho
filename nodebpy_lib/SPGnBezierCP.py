from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPProductOfKI import SPProductOfKI


class SPGnBezierCP(CustomGeometryGroup):
    _name = "SP - Gn Bezier CP"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_gn_bezier_cp", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True)
        target_position = tree.inputs.vector("Target position", (0.0, 0.0, 0.0), hide_value=True)
        index = tree.inputs.integer("Index", 0, hide_value=True, default_input="INDEX")
        k = tree.inputs.integer("k", 0)
        n = tree.inputs.integer("n", 0)
        continuity_level = tree.inputs.integer("Continuity Level", 0)
        position_1 = tree.outputs.vector("Position")

        sp_product_of_k_i = SPProductOfKI(k=k).props(width=268.05)
        sp_product_of_k_i_1 = SPProductOfKI(k=n).props(width=268.05)
        reroute = g.Reroute(input=index).props(width=19.0)
        reroute_1 = g.Reroute(input=target_position).props(width=19.0)
        evaluate_at_index = reroute_1.o.output.point.at(1).props(label="P11")
        evaluate_at_index_1 = reroute_1.o.output.point.at().props(label="P0")
        with g.Frame("P1"):
            reroute_2 = g.Reroute(input=n).props(label="n", width=19.0)
            reroute_3 = g.Reroute(input=k).props(label="k", width=19.0)
            vector_math = g.Reroute(input=evaluate_at_index).props(label="P11", width=19.0).o.output * (reroute_2.o.output / reroute_3).props(label="n/k")
            vector_math_1 = g.Reroute(input=evaluate_at_index_1).props(label="P0", width=19.0).o.output * ((reroute_3.o.output - reroute_2).props(label="k-n") / reroute_3).props(label="k_n/k")
            vector_math_2 = vector_math + vector_math_1
        reroute_4 = g.Reroute(input=evaluate_at_index_1).props(width=19.0)
        reroute_5 = g.Reroute(input=evaluate_at_index).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_1.o.output.point.at(2).props(label="P12")).props(width=19.0)
        with g.Frame("P2"):
            reroute_7 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            vector_math_3 = (g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output + g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output * -2.0).props(hide=True)
            vector_math_4 = ((vector_math_3 + reroute_7).props(hide=True) * (sp_product_of_k_i_1.o.k_1 / sp_product_of_k_i.o.k_1)).props(hide=True)
            vector_math_5 = ((vector_math_4 + vector_math_2 * 2.0).props(hide=True) - reroute_7).props(hide=True)
            _switch = (g.Compare.integer.equal(index, 2).o.result & (continuity_level > 1)).props(hide=True).switch.vector(position, vector_math_5)
        reroute_8 = g.Reroute(input=g.Reroute(input=reroute_1.o.output.point.at(3).props(label="P13")).props(width=19.0).o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=g.Reroute(input=reroute_1.o.output.point.at(4).props(label="P14")).props(width=19.0).o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        with g.Frame("P3"):
            reroute_13 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            vector_math_6 = g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output - g.Reroute(input=reroute_10.o.output).props(width=19.0).o.output * 3.0
            vector_math_7 = g.Reroute(input=reroute_12.o.output).props(width=19.0).o.output * 3.0 - reroute_13 + vector_math_6
            vector_math_8 = vector_math_7 * (sp_product_of_k_i_1.o.k_1_k_2 / sp_product_of_k_i.o.k_1_k_2) - vector_math_2 * 3.0
            vector_math_9 = vector_math_8 + vector_math_5 * 3.0 + reroute_13
        with g.Frame("P4"):
            reroute_14 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            vector_math_10 = g.Reroute(input=reroute_11.o.output).props(width=19.0).o.output - g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output * 4.0
            vector_math_11 = reroute_14.o.output - g.Reroute(input=reroute_12.o.output).props(width=19.0).o.output * 4.0
            vector_math_12 = vector_math_11 + vector_math_10 + g.Reroute(input=reroute_10.o.output).props(width=19.0).o.output * 6.0
            vector_math_13 = vector_math_12 * (sp_product_of_k_i_1.o.k_1_k_2_k_3 / sp_product_of_k_i.o.k_1_k_2_k_3) + vector_math_2 * 4.0
            vector_math_14 = vector_math_13 - vector_math_5 * 6.0 + vector_math_9 * 4.0 - reroute_14
        index_switch = g.IndexSwitch.vector(reroute, (position, vector_math_2, vector_math_5, vector_math_9, vector_math_14))
        (reroute > continuity_level).switch.vector(index_switch, position) >> position_1