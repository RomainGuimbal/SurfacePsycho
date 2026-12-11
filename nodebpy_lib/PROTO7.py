from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierClippingIntern import SPBezierClippingIntern


class PROTO7(CustomGeometryGroup):
    _name = "PROTO 7"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.proto_007", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        self_curve = tree.inputs.geometry("Self Curve")
        target_curve = tree.inputs.geometry("Target Curve")
        input = tree.inputs.integer("Input", 0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0)
        input_1 = tree.inputs.integer("Input", 0)
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        self_curve_1 = tree.outputs.vector("Self Curve")
        target_curve_1 = tree.outputs.vector("Target Curve")
        no_intersection = tree.outputs.boolean("No intersection")
        converged = tree.outputs.boolean("Converged")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance")

        math_1 = 10.0 ** tolerance_exponent
        position = g.Position()
        repeat_zone = g.RepeatZone(iterations)
        self_curve_2 = repeat_zone.items.geometry(self_curve, "Self Curve")
        target_curve_2 = repeat_zone.items.geometry(target_curve, "Target Curve")
        no_intersection_1 = repeat_zone.items.boolean(name="No intersection")
        converged_1 = repeat_zone.items.boolean(name="Converged")
        parameter_length = repeat_zone.items.float(1.0, "parameter length")
        a = repeat_zone.items.float(name="a")
        b = repeat_zone.items.float(1.0, "b")
        reroute = g.Reroute(input=(no_intersection_1.current | converged_1.current).props(hide=True)).props(width=18.0)
        reroute_1 = g.Reroute(input=converged_1.current).props(width=18.0)
        reroute_2 = g.Reroute(input=self_curve_2.current).props(width=18.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=18.0)
        reroute_4 = g.Reroute(input=target_curve_2.current).props(width=18.0)
        sp_bezier_clipping_intern = SPBezierClippingIntern(**{"To Clip": reroute_4, "Which Clips": reroute_2}).props(width=192.7)
        boolean_math = (sp_bezier_clipping_intern.o.no_intersection | no_intersection_1.current).props(hide=True)
        sp_bezier_clipping_intern_1 = SPBezierClippingIntern(**{"To Clip": reroute_3, "Which Clips": sp_bezier_clipping_intern}).props(width=193.47)
        math_2 = ((sp_bezier_clipping_intern_1.o.max - sp_bezier_clipping_intern_1.o.min).props(hide=True) * parameter_length.current).props(hide=True)
        math_3 = ((sp_bezier_clipping_intern_1.o.min * parameter_length.current).props(hide=True) + a.current).props(hide=True)
        math_4 = ((sp_bezier_clipping_intern_1.o.max - 1.0).props(hide=True) * parameter_length.current).props(hide=True)
        reroute_5 = g.Reroute(input=(sp_bezier_clipping_intern_1.o.no_intersection | boolean_math).props(hide=True)).props(width=18.0)
        reroute_6 = g.Reroute(input=input).props(width=18.0)
        _reroute_7 = g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(width=18.0).o.output).props(width=18.0)
        reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=18.0)
        reroute_9 = g.Reroute(input=reroute_3.o.output).props(width=18.0)
        reroute_10 = g.Reroute(input=input_1).props(width=18.0)
        _reroute_11 = g.Reroute(input=g.Reroute(input=reroute_10.o.output).props(width=18.0).o.output).props(width=18.0)
        reroute_12 = g.Reroute(input=reroute_10.o.output).props(width=18.0)
        switch = reroute.o.output.switch.geometry(g.Reroute(input=sp_bezier_clipping_intern.o.clipped).props(width=18.0), g.Reroute(input=reroute_4.o.output).props(width=18.0))
        switch_1 = g.Reroute(input=sp_bezier_clipping_intern.o.no_intersection).props(width=18.0).o.output.switch.geometry(sp_bezier_clipping_intern_1, reroute_9)
        switch_2 = reroute.o.output.switch.geometry(g.Reroute(input=switch_1).props(width=18.0), reroute_9)
        with g.Frame("Tolerence"):
            position_1 = g.Position()
            reroute_13 = g.Reroute(input=math_1).props(width=18.0)
            reroute_14 = g.Reroute(input=switch).props(width=18.0)
            sample_index = g.SampleIndex.point.vector(reroute_14, position_1).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute_14, position_1, g.Reroute(input=reroute_12.o.output).props(width=18.0)).props(hide=True)
            reroute_15 = g.Reroute(input=switch_2).props(width=18.0)
            sample_index_2 = g.SampleIndex.point.vector(reroute_15, position_1).props(hide=True)
            sample_index_3 = g.SampleIndex.point.vector(reroute_15, position_1, g.Reroute(input=reroute_8.o.output).props(width=18.0)).props(hide=True)
            boolean_math_1 = ((sample_index_2.o.value.distance(sample_index_3).props(hide=True) <= reroute_13) & (sample_index.o.value.distance(sample_index_1).props(hide=True) <= reroute_13)).props(width=100.0, hide=True)
            _boolean_math_2 = (boolean_math_1 & False).props(width=100.0, hide=True)
            boolean_math_3 = ((sample_index_2.o.value.distance(sample_index).props(hide=True) <= reroute_13) & (sample_index_3.o.value.distance(sample_index_1).props(hide=True) <= reroute_13)).props(width=100.0, hide=True)
            boolean_math_4 = (reroute_1.o.output | boolean_math_3).props(width=100.0, hide=True)
        g.Reroute(input=switch_2).props(width=18.0) >> self_curve_2.next
        switch >> target_curve_2.next
        g.Reroute(input=reroute_5.o.output).props(width=18.0) >> no_intersection_1.next
        boolean_math_4 >> converged_1.next
        math_2 >> parameter_length.next
        math_3 >> a.next
        (b.current + math_4).props(hide=True) >> b.next
        attribute_statistic = (self_curve_2.result >> g.AttributeStatistic.point.vector(attribute=position)).props(hide_inputs=["Selection"], hide_outputs=["Median", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        attribute_statistic_1 = g.AttributeStatistic.point.vector(target_curve_2.result, attribute=position).props(hide_inputs=["Selection"], hide_outputs=["Median", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        (
            (attribute_statistic.o.mean.distance(attribute_statistic_1.o.mean) < reroute_13).props(hide=True)
            >> achieved_tolerance
        )

        attribute_statistic >> self_curve_1
        attribute_statistic_1 >> target_curve_1
        no_intersection_1.result >> no_intersection
        converged_1.result >> converged

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.004": ("GeometryNodeAttributeStatistic", (1458.2, 584.2), None, (("Attribute", "Position.003", "Position"), ("Geometry", "Repeat Output", "Self Curve"), )),
            "Attribute Statistic.005": ("GeometryNodeAttributeStatistic", (1459.62, 412.26), None, (("Attribute", "Position.003", "Position"), ("Geometry", "Repeat Output", "Target Curve"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (-494.0, 13.7), None, (("Boolean", "Group.002", "No Intersection"), ("Boolean#1", "Repeat Input", "No intersection"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-193.61, 19.44), None, (("Boolean", "Group.003", "No Intersection"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-702.97, 135.85), None, (("Boolean", "Repeat Input", "No intersection"), ("Boolean#1", "Repeat Input", "Converged"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (688.23, -209.14), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (680.67, -44.83), "Frame.001", (("Boolean", "Reroute.010", "Output"), ("Boolean#1", "Boolean Math.005", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (686.18, -536.39), "Frame.001", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (876.98, -436.69), "Frame.001", (("Boolean", "Boolean Math.003", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (1773.81, 83.63), None, (("A", "Vector Math.004", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (508.64, -80.16), "Frame.001", (("A", "Vector Math", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (511.91, -245.76), "Frame.001", (("A", "Vector Math.001", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (506.6, -407.41), "Frame.001", (("A", "Vector Math.002", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (509.86, -573.01), "Frame.001", (("A", "Vector Math.003", "Value"), ("B", "Reroute.001", "Output"), )),
            "Frame.001": ("NodeFrame", (373.01, 30.02), None, ()),
            "Group Input": ("NodeGroupInput", (-1449.99, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2006.81, 216.59), None, (("Achieved Tolerance", "Compare", "Result"), ("Converged", "Repeat Output", "Converged"), ("No intersection", "Repeat Output", "No intersection"), ("Self Curve", "Attribute Statistic.004", "Mean"), ("Target Curve", "Attribute Statistic.005", "Mean"), )),
            "Group.002": ("GeometryNodeGroup", (-822.57, 557.97), None, (("To Clip", "Reroute.014", "Output"), ("Which Clips", "Reroute.013", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-530.36, 432.45), None, (("To Clip", "Reroute.012", "Output"), ("Which Clips", "Group.002", "Clipped"), )),
            "Math": ("ShaderNodeMath", (-164.55, 238.5), None, (("Value", "Math.003", "Value"), ("Value#1", "Repeat Input", "parameter length"), )),
            "Math.001": ("ShaderNodeMath", (-64.97, 69.61), None, (("Value", "Math.004", "Value"), ("Value#1", "Repeat Input", "a"), )),
            "Math.002": ("ShaderNodeMath", (-1256.71, -214.71), None, (("Value#1", "Group Input", "Tolerance Exponent"), )),
            "Math.003": ("ShaderNodeMath", (-166.96, 282.64), None, (("Value", "Group.003", "Max"), ("Value#1", "Group.003", "Min"), )),
            "Math.004": ("ShaderNodeMath", (-72.7, 110.94), None, (("Value", "Group.003", "Min"), ("Value#1", "Repeat Input", "parameter length"), )),
            "Math.005": ("ShaderNodeMath", (164.22, -89.06), None, (("Value", "Repeat Input", "b"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (-275.16, -134.57), None, (("Value", "Math.007", "Value"), ("Value#1", "Repeat Input", "parameter length"), )),
            "Math.007": ("ShaderNodeMath", (-278.33, -90.75), None, (("Value", "Group.003", "Max"), )),
            "Position": ("GeometryNodeInputPosition", (136.11, -195.17), "Frame.001", ()),
            "Position.003": ("GeometryNodeInputPosition", (1241.77, 415.26), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1117.12, 244.85), None, (("Iterations", "Group Input", "Iterations"), ("Self Curve", "Group Input", "Self Curve"), ("Target Curve", "Group Input", "Target Curve"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1223.4, 192.14), None, (("Converged", "Boolean Math.004", "Boolean"), ("No intersection", "Reroute", "Output"), ("Self Curve", "Reroute.015", "Output"), ("Target Curve", "Switch.002", "Output"), ("a", "Math.001", "Value"), ("b", "Math.005", "Value"), ("parameter length", "Math", "Value"), )),
            "Reroute": ("NodeReroute", (470.76, 105.59), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (357.33, -266.54), "Frame.001", (("Input", "Math.002", "Value"), )),
            "Reroute.002": ("NodeReroute", (313.79, 8.82), None, (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.003": ("NodeReroute", (-571.75, 618.01), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.004": ("NodeReroute", (85.61, -90.8), "Frame.001", (("Input", "Switch", "Output"), )),
            "Reroute.005": ("NodeReroute", (-956.34, 596.53), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.006": ("NodeReroute", (-589.56, 596.3), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1033.37, 619.86), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.008": ("NodeReroute", (142.2, 136.28), None, (("Input", "Boolean Math.002", "Boolean"), )),
            "Reroute.009": ("NodeReroute", (106.78, -311.96), "Frame.001", (("Input", "Switch.002", "Output"), )),
            "Reroute.010": ("NodeReroute", (-500.06, -39.68), None, (("Input", "Repeat Input", "Converged"), )),
            "Reroute.011": ("NodeReroute", (94.35, 163.8), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.012": ("NodeReroute", (-512.02, 186.11), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.013": ("NodeReroute", (-894.88, 185.56), None, (("Input", "Repeat Input", "Self Curve"), )),
            "Reroute.014": ("NodeReroute", (-937.28, 155.21), None, (("Input", "Repeat Input", "Target Curve"), )),
            "Reroute.015": ("NodeReroute", (470.7, 167.24), None, (("Input", "Switch", "Output"), )),
            "Reroute.016": ("NodeReroute", (-57.03, 511.19), None, (("Input", "Group.002", "Clipped"), )),
            "Reroute.017": ("NodeReroute", (41.03, 467.06), None, (("Input", "Switch.003", "Output"), )),
            "Reroute.019": ("NodeReroute", (-1022.38, -352.07), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.020": ("NodeReroute", (-1002.78, -319.82), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.022": ("NodeReroute", (35.16, -376.39), "Frame.001", (("Input", "Reroute.019", "Output"), )),
            "Reroute.023": ("NodeReroute", (38.0, -349.43), "Frame.001", (("Input", "Reroute.020", "Output"), )),
            "Reroute.024": ("NodeReroute", (-1235.39, 216.51), None, (("Input", "Group Input", "Input"), )),
            "Reroute.025": ("NodeReroute", (-280.68, 186.47), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.026": ("NodeReroute", (-292.06, 492.05), None, (("Input", "Group.002", "No Intersection"), )),
            "Reroute.029": ("NodeReroute", (-1249.99, 18.95), None, (("Input", "Group Input", "Input#1"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (146.83, -85.46), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (146.83, -135.16), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Index", "Reroute.023", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (146.83, -304.46), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (146.83, -351.38), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Index", "Reroute.022", "Output"), ("Value", "Position", "Position"), )),
            "Switch": ("GeometryNodeSwitch", (160.31, 316.56), None, (("False", "Reroute.017", "Output"), ("Switch", "Reroute.008", "Output"), ("True", "Reroute.025", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (161.94, 170.52), None, (("False", "Reroute.016", "Output"), ("Switch", "Reroute.008", "Output"), ("True", "Reroute.011", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (-212.22, 501.67), None, (("False", "Group.003", "Clipped"), ("Switch", "Reroute.026", "Output"), ("True", "Reroute.025", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (344.49, -104.76), "Frame.001", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (343.61, -322.63), "Frame.001", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (342.44, -432.0), "Frame.001", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.002", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (341.57, -649.88), "Frame.001", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1645.62, 525.69), None, (("Vector", "Attribute Statistic.004", "Mean"), ("Vector#1", "Attribute Statistic.005", "Mean"), )),
        }