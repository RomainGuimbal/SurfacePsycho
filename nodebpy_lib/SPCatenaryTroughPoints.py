from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.Arcsinh import Arcsinh
from nodebpy_lib.utils.math_utils.Cosh import Cosh
from nodebpy_lib.utils.math_utils.SPFindCatenary import SPFindCatenary
from nodebpy_lib.utils.math_utils.Sinh import Sinh


class SPCatenaryTroughPoints(CustomGeometryGroup):
    _name = "SP - Catenary Trough Points"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        parameter = tree.inputs.float("Parameter", 0.5, min_value=-10_000.0, max_value=10_000.0)
        first_point = tree.inputs.vector("First Point", (0.0, 0.0, 0.0), hide_value=True)
        last_point = tree.inputs.vector("Last Point", (0.0, 0.0, 0.0), hide_value=True)
        sagging = tree.inputs.float("Sagging", 0.0)
        iterations = tree.inputs.integer("Iterations", 5, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        vector = tree.outputs.vector("Vector")

        with g.Frame("z"):
            with g.Frame("Initial guess"):
                reroute = g.Reroute(input=sagging).props(width=19.0)
                math_1 = (2.0 * reroute).log()
                switch = (reroute <= 2.0).switch.float((math_1 + math_1.log()).props(hide=True), (6.0 * (reroute.o.output - 1.0)).sqrt())
            sp_find_catenary = SPFindCatenary(Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent}, K=reroute, **{"Initial Guess": switch}).props(width=283.83, warning_propagation="ERRORS")
        reroute_1 = g.Reroute(input=first_point).props(width=19.0)
        reroute_2 = g.Reroute(input=last_point).props(width=19.0)
        vector_1 = (reroute_2.o.output - reroute_1).props(hide=True)
        with g.Frame("x(t)"):
            math_2 = (reroute_1.o.output.x + (parameter * vector_1.x).props(hide=True)).props(hide=True)
        with g.Frame("y"):
            reroute_3 = g.Reroute(input=reroute_1.o.output.y).props(width=19.0)
            reroute_4 = g.Reroute(input=reroute_1.o.output.x).props(width=19.0)
            with g.Frame("a"):
                reroute_5 = g.Reroute(input=sp_find_catenary.o.parameter).props(width=19.0)
                math_3 = (vector_1.x / (reroute_5.o.output + reroute_5).props(width=100.0, hide=True)).props(label="a", width=141.42)
                reroute_6 = g.Reroute(input=math_3).props(label="a", width=19.0)
            reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=vector_1.y).props(width=19.0)
            with g.Frame("x0"):
                mix = g.Mix.float(0.5, g.Reroute(input=reroute_4.o.output).props(width=19.0), g.Reroute(input=reroute_2.o.output.x).props(width=19.0)).props(hide=True)
                reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                math_4 = (reroute_10.o.output * Sinh(Input=sp_find_catenary.o.parameter).props(width=130.05)).props(hide=True)
                arcsinh = Arcsinh(Value=(reroute_9.o.output / (math_4 + math_4).props(hide=True)).props(hide=True)).props(width=130.05)
                math_5 = (mix.o.result_float - (reroute_10.o.output * arcsinh).props(hide=True)).props(hide=True)
            with g.Frame("y0"):
                cosh = Cosh(Input=((reroute_4.o.output - math_5).props(hide=True) / reroute_7).props(hide=True))
                math_6 = (g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output - (reroute_8.o.output * cosh).props(hide=True)).props(hide=True)
            math_7 = Cosh(Input=((math_2 - math_5).props(hide=True) / reroute_8).props(hide=True)).o.result.mul_add(g.Reroute(input=reroute_8.o.output).props(width=19.0), math_6)
        combine_xyz = g.CombineXYZ(x=math_2, y=math_7)

        combine_xyz >> vector