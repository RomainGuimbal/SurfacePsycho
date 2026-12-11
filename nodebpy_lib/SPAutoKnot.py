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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (394.62, -121.44), "Frame", (("Index", "Group.004", "Knot"), ("Value", "Group.002", "Unique Knot"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (339.75, -92.8), "Frame.003", (("Index", "Group.007", "Knot"), ("Value", "Group.008", "Unique Knot"), )),
            "Frame": ("NodeFrame", (289.68, -36.04), "Frame.016", ()),
            "Frame.001": ("NodeFrame", (368.56, -432.25), "Frame.016", ()),
            "Frame.002": ("NodeFrame", (335.86, -410.01), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (303.56, -36.04), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (321.14, -689.75), None, ()),
            "Frame.008": ("NodeFrame", (-672.35, 61.45), None, ()),
            "Frame.011": ("NodeFrame", (-827.47, -715.2), None, ()),
            "Frame.016": ("NodeFrame", (307.5, 317.72), None, ()),
            "Group Input": ("NodeGroupInput", (-1442.32, -353.47), None, ()),
            "Group Output": ("NodeGroupOutput", (2175.03, -255.76), None, (("Condensed Knot", "Index Switch.002", "Output"), ("Expanded Knot", "Index Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (30.19, -35.9), "Frame", (("Degree", "Reroute.005", "Output"), ("P Count", "Reroute.004", "Output"), ("t_k", "Reroute.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (209.66, -291.24), "Frame.016", (("Degree", "Reroute.005", "Output"), ("P Count", "Reroute.004", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (196.01, -260.46), "Frame.004", (("Degree", "Reroute.057", "Output"), ("P Count", "Reroute.068", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (30.15, -36.17), "Frame.003", (("Degree", "Reroute.057", "Output"), ("P Count", "Reroute.068", "Output"), ("t_k", "Reroute.017", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1940.31, -263.9), None, (("0", "Reroute.003", "Output"), ("1", "Reroute.012", "Output"), ("2", "Reroute.009", "Output"), ("3", "Reroute.013", "Output"), ("Index", "Reroute.023", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (1943.17, -478.78), None, (("0", "Reroute.006", "Output"), ("1", "Reroute.008", "Output"), ("2", "Reroute.010", "Output"), ("3", "Reroute.014", "Output"), ("Index", "Reroute.023", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (141.95, -96.58), "Frame.002", ()),
            "Index.007": ("GeometryNodeInputIndex", (151.18, -209.65), "Frame.011", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.11, -102.78), "Frame.001", ()),
            "Index.009": ("GeometryNodeInputIndex", (30.2, -209.55), "Frame.008", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-855.43, -450.17), None, (("Value", "Group Input", "Expanded Knot Length"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (36.87, -62.83), "Frame.001", (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (30.07, -49.4), "Frame.002", (("Value", "Reroute.068", "Output"), ("Value#1", "Reroute.057", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (149.8, -53.93), "Frame.002", (("Value", "Integer Math.007", "Value"), )),
            "Math": ("ShaderNodeMath", (200.66, -88.2), "Frame.001", (("Value", "Index.008", "Index"), ("Value#1", "Integer Math.005", "Value"), )),
            "Math.001": ("ShaderNodeMath", (197.58, -40.25), "Frame.001", (("Value", "Group.004", "Knot"), ("Value#1", "Integer Math.005", "Value"), )),
            "Math.002": ("ShaderNodeMath", (190.06, -236.05), "Frame.008", (("Value", "Index.009", "Index"), ("Value#1", "Integer Math.002", "Value"), )),
            "Math.003": ("ShaderNodeMath", (335.03, -237.79), "Frame.011", (("Value", "Index.007", "Index"), ("Value#1", "Integer Math.002", "Value"), )),
            "Math.004": ("ShaderNodeMath", (289.09, -83.26), "Frame.002", (("Value", "Index.002", "Index"), ("Value#1", "Integer Math.008", "Value"), )),
            "Math.005": ("ShaderNodeMath", (295.29, -40.25), "Frame.002", (("Value", "Group.007", "Knot"), ("Value#1", "Integer Math.008", "Value"), )),
            "Points": ("GeometryNodePoints", (2041.19, -865.8), None, (("Count", "Group Input", "Expanded Knot Length"), )),
            "Reroute": ("NodeReroute", (-925.26, -540.22), None, (("Input", "Group Input", "Parameter"), )),
            "Reroute.001": ("NodeReroute", (35.21, -370.97), "Frame.016", (("Input", "Reroute.017", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.21, -418.13), "Frame.016", (("Input", "Reroute.020", "Output"), )),
            "Reroute.003": ("NodeReroute", (477.78, -350.53), None, (("Input", "Switch.008", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -394.87), "Frame.016", (("Input", "Reroute.024", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -443.3), "Frame.016", (("Input", "Reroute.021", "Output"), )),
            "Reroute.006": ("NodeReroute", (488.03, -558.68), None, (("Input", "Switch.009", "Output"), )),
            "Reroute.007": ("NodeReroute", (1085.01, -198.55), "Frame.004", (("Input", "Switch.011", "Output"), )),
            "Reroute.008": ("NodeReroute", (1705.69, -606.18), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.009": ("NodeReroute", (473.66, -398.28), None, (("Input", "Switch.003", "Output"), )),
            "Reroute.010": ("NodeReroute", (484.67, -614.05), None, (("Input", "Switch.004", "Output"), )),
            "Reroute.011": ("NodeReroute", (1084.35, -166.94), "Frame.004", (("Input", "Switch.002", "Output"), )),
            "Reroute.012": ("NodeReroute", (1698.06, -390.1), None, (("Input", "Switch", "Output"), )),
            "Reroute.013": ("NodeReroute", (1699.38, -437.17), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.014": ("NodeReroute", (1708.96, -648.0), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.016": ("NodeReroute", (853.35, -241.47), "Frame.004", (("Input", "Reroute.027", "Output"), )),
            "Reroute.017": ("NodeReroute", (-68.15, -541.21), None, (("Input", "Reroute", "Output"), )),
            "Reroute.018": ("NodeReroute", (-1103.66, -427.51), None, (("Input", "Group Input", "Virtual count 2"), )),
            "Reroute.019": ("NodeReroute", (-1101.53, -398.9), None, (("Input", "Group Input", "Virtual count 1"), )),
            "Reroute.020": ("NodeReroute", (71.22, -438.13), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.021": ("NodeReroute", (69.35, -487.29), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.022": ("NodeReroute", (-1102.86, -476.54), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.023": ("NodeReroute", (1786.9, -343.89), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.024": ("NodeReroute", (71.22, -411.36), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.025": ("NodeReroute", (-347.22, -519.72), None, (("Input", "Group Input", "Uniform"), )),
            "Reroute.026": ("NodeReroute", (877.28, -298.96), "Frame.016", (("Input", "Reroute.027", "Output"), )),
            "Reroute.027": ("NodeReroute", (1165.43, -501.58), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.028": ("NodeReroute", (-503.5, 332.34), None, (("Input", "Group Input", "Curve Mode"), )),
            "Reroute.029": ("NodeReroute", (1474.48, 304.97), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.055": ("NodeReroute", (524.75, -162.03), "Frame.011", (("Input", "Reroute.025", "Output"), )),
            "Reroute.056": ("NodeReroute", (357.08, -183.05), "Frame.008", (("Input", "Reroute.025", "Output"), )),
            "Reroute.057": ("NodeReroute", (35.21, -339.87), "Frame.004", (("Input", "Reroute.021", "Output"), )),
            "Reroute.060": ("GeometryNodeGroup", (57.45, -36.2), "Frame.008", (("Input", "Reroute", "Output"), ("Virtual Point Count", "Reroute.019", "Output"), )),
            "Reroute.068": ("NodeReroute", (41.04, -311.07), "Frame.004", (("Input", "Reroute.024", "Output"), )),
            "Reroute.069": ("GeometryNodeGroup", (30.24, -48.95), "Frame.011", (("Degree", "Reroute.022", "Output"), ("Parameter", "Reroute", "Output"), ("Virtual Point Count", "Reroute.018", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (936.99, -165.66), "Frame.016", (("False", "Evaluate at Index", "Value"), ("Switch", "Reroute.026", "Output"), ("True", "Math.001", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (936.38, -323.77), "Frame.016", (("False", "Group.002", "Unique Knot"), ("Switch", "Reroute.026", "Output"), ("True", "Math", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (909.55, -51.83), "Frame.004", (("False", "Evaluate at Index.001", "Value"), ("Switch", "Reroute.016", "Output"), ("True", "Math.005", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (576.57, -35.99), "Frame.011", (("False", "Reroute.069", "Knot"), ("Switch", "Reroute.055", "Output"), ("True", "Math.003", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (575.01, -185.26), "Frame.011", (("False", "Reroute.069", "Knot"), ("Switch", "Reroute.055", "Output"), ("True", "Math.003", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (401.35, -41.61), "Frame.008", (("False", "Reroute.060", "Output"), ("Switch", "Reroute.056", "Output"), ("True", "Math.002", "Value"), )),
            "Switch.009": ("GeometryNodeSwitch", (399.78, -190.87), "Frame.008", (("False", "Reroute.060", "Output"), ("Switch", "Reroute.056", "Output"), ("True", "Math.002", "Value"), )),
            "Switch.011": ("GeometryNodeSwitch", (903.62, -219.08), "Frame.004", (("False", "Group.008", "Unique Knot"), ("Switch", "Reroute.016", "Output"), ("True", "Math.004", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (2202.38, -790.94), None, (("Output", "Index Switch.001", "Output"), ("Points", "Points", "Points"), )),
        }