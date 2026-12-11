from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.Cosh import Cosh
from nodebpy_lib.utils.math_utils.Sinh import Sinh


class SPFindCatenary(CustomGeometryGroup):
    _name = "SP - Find Catenary"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_find_inflexion_points", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        k = tree.inputs.float("K", 2.0, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        initial_guess = tree.inputs.float("Initial Guess", 0.0, structure_type="SINGLE", force_non_field=True)
        parameter = tree.outputs.float("Parameter")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance", description="Per  Vertex")

        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 1
        parameter_guess = repeat_zone.items.float(initial_guess, "Parameter Guess")
        marching_step = repeat_zone.items.float(name="Marching step")
        reroute = g.Reroute(input=parameter_guess.current).props(width=19.0)
        reroute_1 = g.Reroute(input=tolerence_exponent).props(width=19.0)
        with g.Frame("NEWTON STEP"):
            reroute_2 = g.Reroute(input=parameter_guess.current).props(label="z", width=19.0)
            compare = reroute_2 < 0.01
            sinh = Sinh(Input=reroute_2)
            reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            with g.Frame("f'"):
                reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                math_1 = (((Cosh(Input=reroute_4).o.result * reroute_4).props(hide=True) - sinh).props(hide=True) / (reroute_4.o.output * reroute_4).props(label="z**2", hide=True)).props(hide=True)
                with g.Frame("Taylor expansion for small values"):
                    reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
                    math_2 = ((reroute_5.o.output / 3.0 + reroute_5.o.output ** 3.0 / 30.0).props(hide=True) + reroute_5.o.output ** 5.0 / 840.0).props(hide=True)
                switch = compare.switch.float(math_1, math_2)
            reroute_6 = g.Reroute(input=k).props(width=19.0)
            with g.Frame("f"):
                with g.Frame("Taylor expansion for small values"):
                    reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
                    math_3 = ((reroute_7.o.output + reroute_7.o.output ** 3.0 / 6.0).props(hide=True) + reroute_7.o.output ** 5.0 / 120.0).props(hide=True)
                math_4 = ((compare.switch.float(sinh, math_3) / reroute_3).props(hide=True) - reroute_6).props(hide=True)
            math_5 = (math_4 / switch).props(hide=True)
        math_6 = (reroute.o.output - math_5).props(width=152.55)
        with g.Frame():
            math_7 = (math_6 - reroute).props(width=100.0, hide=True)
        math_6 >> parameter_guess.next
        math_7 >> marching_step.next
        with g.Frame("Tolerence check"):
            compare_1 = (abs(marching_step.result).props(hide=True) < (10.0 ** reroute_1).props(hide=True)).props(hide=True)
            _warning = g.Warning.warning((~compare_1).props(hide=True), g.String("Did not Achieved Tolerance"))

        parameter_guess.result >> parameter
        compare_1 >> achieved_tolerance