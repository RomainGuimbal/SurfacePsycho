from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.knot_and_param.SPClampedUniformKnot import SPClampedUniformKnot
from nodebpy_lib.utils.knot_and_param.SPCyclicClampedUniformKnot import SPCyclicClampedUniformKnot
from nodebpy_lib.utils.knot_and_param.SPCyclicUnclampedKnotFromParameter import SPCyclicUnclampedKnotFromParameter
from nodebpy_lib.utils.knot_and_param.SPKnotFromRollingAverage import SPKnotFromRollingAverage
from nodebpy_lib.utils.knot_and_param.SPUnclampedKnotFromParameter import SPUnclampedKnotFromParameter


class SPAutoKnot(CustomGeometryGroup):
    _name = "SP - Auto Knot"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve_mode = tree.inputs.integer("Curve Mode", 0, structure_type="SINGLE", force_non_field=True)
        virtual_count_1 = tree.inputs.integer("Virtual count 1", 0)
        virtual_count_2 = tree.inputs.integer("Virtual count 2", 0, structure_type="SINGLE", force_non_field=True)
        expanded_knot_length = tree.inputs.integer("Expanded Knot Length", 0, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        uniform = tree.inputs.boolean("Uniform", False, description="Fastest method. Quite bad for clamped non cyclic")
        parameter = tree.inputs.float("Parameter", 0.0)
        expanded_knot = tree.outputs.float("Expanded Knot")
        condensed_knot = tree.outputs.float("Condensed Knot")

        integer_math = (expanded_knot_length - 1).props(hide=True)
        reroute = g.Reroute(input=parameter).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=virtual_count_2).props(width=19.0)
        reroute_3 = g.Reroute(input=virtual_count_1).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=degree).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=uniform).props(width=19.0)
        with g.Frame("Cyclic unclamped"):
            math_1 = (g.Index().o.index / integer_math).props(hide=True)
            reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            sp_cyclic_unclamped_knot_from_parameter = SPCyclicUnclampedKnotFromParameter(Parameter=reroute, **{"Virtual Point Count": reroute_2}, Degree=reroute_5).props(width=270.36)
            switch = reroute_9.o.output.switch.float(sp_cyclic_unclamped_knot_from_parameter, math_1)
            switch_1 = reroute_9.o.output.switch.float(sp_cyclic_unclamped_knot_from_parameter, math_1)
        with g.Frame("Non-Cyclic Unclamped"):
            math_2 = (g.Index().o.index / integer_math).props(hide=True)
            reroute_10 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            sp_unclamped_knot_from_parameter = SPUnclampedKnotFromParameter(Input=reroute, **{"Virtual Point Count": reroute_3}).props(width=231.15)
            switch_2 = reroute_10.o.output.switch.float(sp_unclamped_knot_from_parameter, math_2)
            switch_3 = reroute_10.o.output.switch.float(sp_unclamped_knot_from_parameter, math_2)
        reroute_11 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        with g.Frame("Cyclic-Clamped"):
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_14 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            sp_cyclic_clamped_uniform_knot = SPCyclicClampedUniformKnot(**{"P Count": reroute_14}, Degree=reroute_13).props(width=270.89)
            with g.Frame("Uniform"):
                integer_math_1 = ((reroute_14.o.output - reroute_13).props(width=100.0, hide=True) + 2).props(label="+2", width=100.0, hide=True)
                math_3 = (g.Index().props(width=100.0, hide=True).o.index / integer_math_1).props(hide=True)
                math_4 = (sp_cyclic_clamped_uniform_knot.o.knot / integer_math_1).props(hide=True)
            with g.Frame("Non-Uniform"):
                sp_knot_from_rolling_average = SPKnotFromRollingAverage(t_k=reroute_1, **{"P Count": reroute_14}, Degree=reroute_13).props(width=247.64)
                evaluate_at_index = sp_knot_from_rolling_average.o.unique_knot.point.at(sp_cyclic_clamped_uniform_knot).props(hide=True)
            reroute_15 = g.Reroute(input=reroute_12.o.output.switch.float(evaluate_at_index, math_4)).props(width=19.0)
            reroute_16 = g.Reroute(input=reroute_12.o.output.switch.float(sp_knot_from_rolling_average, math_3)).props(width=19.0)
        with g.Frame("Non-Cyclic Clamped"):
            reroute_17 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_18 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_20 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            sp_clamped_uniform_knot = SPClampedUniformKnot(**{"P Count": reroute_20}, Degree=reroute_19).props(width=257.61)
            with g.Frame("Uniform"):
                integer_math_2 = (reroute_18.o.output - reroute_19).props(width=100.0, hide=True)
                math_5 = (g.Index().props(width=100.0, hide=True).o.index / integer_math_2).props(hide=True)
                math_6 = (sp_clamped_uniform_knot.o.knot / integer_math_2).props(hide=True)
            with g.Frame("Non uniform"):
                sp_knot_from_rolling_average_1 = SPKnotFromRollingAverage(t_k=reroute_17, **{"P Count": reroute_20}, Degree=reroute_19).props(width=247.64)
                evaluate_at_index_1 = sp_knot_from_rolling_average_1.o.unique_knot.point.at(sp_clamped_uniform_knot).props(hide=True)
            reroute_21 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            switch_4 = reroute_21.o.output.switch.float(evaluate_at_index_1, math_6)
            switch_5 = reroute_21.o.output.switch.float(sp_knot_from_rolling_average_1, math_5)
        reroute_22 = g.Reroute(input=g.Reroute(input=curve_mode).props(width=19.0).o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        index_switch = g.IndexSwitch.float(reroute_23, (g.Reroute(input=switch_2).props(width=19.0), g.Reroute(input=switch_4).props(width=19.0), g.Reroute(input=switch).props(width=19.0), g.Reroute(input=reroute_15.o.output).props(width=19.0)))
        (
            g.IndexSwitch.float(reroute_23, (g.Reroute(input=switch_3).props(width=19.0), g.Reroute(input=switch_5).props(width=19.0), g.Reroute(input=switch_1).props(width=19.0), g.Reroute(input=reroute_16.o.output).props(width=19.0)))
            >> condensed_knot
        )
        viewer = g.Viewer()
        viewer.items.geometry(g.Points(expanded_knot_length), "Points")
        viewer.items.float(index_switch, "Output")

        index_switch >> expanded_knot