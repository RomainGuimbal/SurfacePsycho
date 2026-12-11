from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReverseSegment import SPReverseSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPCommonPointOf2Segments import SPCommonPointOf2Segments


class SPOrder4SegmentsHeadToTail(CustomGeometryGroup):
    _name = "SP - Order 4 Segments Head-to-tail"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        side_0 = tree.inputs.geometry("Side 0")
        side_1 = tree.inputs.geometry("Side 1")
        side_2 = tree.inputs.geometry("Side 2")
        side_3 = tree.inputs.geometry("Side 3")
        side_0_1 = tree.outputs.geometry("Side 0")
        side_1_1 = tree.outputs.geometry("Side 1")
        side_2_1 = tree.outputs.geometry("Side 2")
        side_3_1 = tree.outputs.geometry("Side 3")

        closure_zone = g.ClosureZone()
        switch = closure_zone.inputs.boolean("Switch", structure_type="SINGLE")
        input = closure_zone.inputs.geometry("Input")
        output = closure_zone.outputs.geometry("Output")
        with g.Frame("who is the first and last"):
            sp_common_point_of_2_segments = SPCommonPointOf2Segments(**{"Segment 1": side_0, "Segment 2": side_1, "Max Distance": 0.0001}).props(width=262.71, warning_propagation="ERRORS")
            sp_common_point_of_2_segments_1 = SPCommonPointOf2Segments(**{"Segment 1": side_0, "Segment 2": side_2, "Max Distance": 0.0001}).props(width=262.71, warning_propagation="ERRORS")
            sp_common_point_of_2_segments_2 = SPCommonPointOf2Segments(**{"Segment 1": side_0, "Segment 2": side_3, "Max Distance": 0.0001}).props(width=262.71, warning_propagation="ERRORS")
        compare = g.Compare.integer.equal(sp_common_point_of_2_segments.o.index_on_segment_1, 0)
        boolean_math = sp_common_point_of_2_segments.o.are_connected & compare
        boolean_math_1 = g.BooleanMath.subtract(sp_common_point_of_2_segments.o.are_connected, compare)
        compare_1 = g.Compare.integer.equal(sp_common_point_of_2_segments.o.index_on_segment_2, 0)
        compare_2 = g.Compare.integer.equal(sp_common_point_of_2_segments_1.o.index_on_segment_1, 0)
        boolean_math_2 = sp_common_point_of_2_segments_1.o.are_connected & compare_2
        boolean_math_3 = g.BooleanMath.subtract(sp_common_point_of_2_segments_1.o.are_connected, compare_2)
        compare_3 = g.Compare.integer.equal(sp_common_point_of_2_segments_1.o.index_on_segment_2, 0)
        compare_4 = g.Compare.integer.equal(sp_common_point_of_2_segments_2.o.index_on_segment_1, 0)
        boolean_math_4 = sp_common_point_of_2_segments_2.o.are_connected & compare_4
        boolean_math_5 = g.BooleanMath.subtract(sp_common_point_of_2_segments_2.o.are_connected, compare_4)
        compare_5 = g.Compare.integer.equal(sp_common_point_of_2_segments_2.o.index_on_segment_2, 0)
        reroute = g.Reroute(input=side_3).props(width=19.0)
        reroute_1 = g.Reroute(input=side_2).props(width=19.0)
        reroute_2 = g.Reroute(input=side_1).props(width=19.0)
        sp_reverse_segment = SPReverseSegment(Segment=input.output, **{"Segment Info": SPSegmentInfo(**{"Segment CP": input.output}).props(width=180.0, hide=True)}).props(width=262.71)
        switch.output.switch.geometry(input.output, sp_reverse_segment) >> output.input
        evaluate_closure = g.EvaluateClosure(closure_zone.closure)
        evaluate_closure.inputs.boolean(name="Switch")
        evaluate_closure.inputs.geometry(g.Reroute(input=side_0).props(width=19.0), "Input")
        output_1 = evaluate_closure.outputs.geometry("Output")
        with g.Frame("Last"):
            switch_1 = boolean_math_4.switch.integer(boolean_math_2.switch.integer(boolean_math.switch.integer(-1), 1), 2)
        evaluate_closure_1 = g.EvaluateClosure(closure_zone.closure)
        evaluate_closure_1.inputs.boolean(g.IndexSwitch.boolean(switch_1, (compare_1, compare_3, compare_5)), "Switch")
        evaluate_closure_1.inputs.geometry(g.IndexSwitch.geometry(switch_1, (reroute_2, reroute_1, reroute)), "Input")
        output_2 = evaluate_closure_1.outputs.geometry("Output")
        with g.Frame("2nd"):
            switch_2 = boolean_math_5.o.boolean.switch.integer(boolean_math_3.o.boolean.switch.integer(boolean_math_1.o.boolean.switch.integer(-1), 1), 2)
        boolean_math_6 = (g.Compare.integer.equal(switch_2, -1).o.result | g.Compare.integer.equal(switch_1, -1)).props(hide=True)
        index_switch = g.IndexSwitch.geometry(switch_2, (reroute_2, reroute_1, reroute))
        evaluate_closure_2 = g.EvaluateClosure(closure_zone.closure)
        evaluate_closure_2.inputs.boolean(~g.IndexSwitch.boolean(switch_2, (compare_1, compare_3, compare_5)).o.output, "Switch")
        evaluate_closure_2.inputs.geometry(index_switch, "Input")
        output_3 = evaluate_closure_2.outputs.geometry("Output")
        with g.Frame("3rd"):
            integer_math = 3 - (switch_2 + switch_1).props(hide=True)
        index_switch_1 = g.IndexSwitch.geometry(integer_math, (reroute_2, reroute_1, reroute))
        sp_common_point_of_2_segments_3 = SPCommonPointOf2Segments(**{"Segment 1": index_switch, "Segment 2": index_switch_1, "Max Distance": 0.0001}).props(width=262.71)
        evaluate_closure_3 = g.EvaluateClosure(closure_zone.closure)
        evaluate_closure_3.inputs.boolean(g.Compare.integer.not_equal(0, sp_common_point_of_2_segments_3.o.index_on_segment_2), "Switch")
        evaluate_closure_3.inputs.geometry(index_switch_1, "Input")
        output_4 = evaluate_closure_3.outputs.geometry("Output")
        _warning = g.Warning(show=boolean_math_6, message="Reorder error").props(width=245.62)

        output_1.output >> side_0_1
        output_3.output >> side_1_1
        output_4.output >> side_2_1
        output_2.output >> side_3_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-540.96, -734.48), None, (("Boolean", "Group.006", "Are Connected"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (122.11, -609.02), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (-540.96, -998.42), None, (("Boolean", "Group.011", "Are Connected"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.012": ("FunctionNodeBooleanMath", (-540.96, -1262.35), None, (("Boolean", "Group.013", "Are Connected"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.013": ("FunctionNodeBooleanMath", (-540.96, -602.52), None, (("Boolean", "Group.006", "Are Connected"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.014": ("FunctionNodeBooleanMath", (-540.96, -1130.38), None, (("Boolean", "Group.013", "Are Connected"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.015": ("FunctionNodeBooleanMath", (-540.96, -866.45), None, (("Boolean", "Group.011", "Are Connected"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.018": ("FunctionNodeBooleanMath", (313.96, -1458.85), None, (("Boolean", "Index Switch.004", "Output"), )),
            "Closure Input": ("NodeClosureInput", (510.6, -1973.72), None, ()),
            "Closure Output": ("NodeClosureOutput", (1351.24, -1960.29), None, (("Output", "Switch.005", "Output"), )),
            "Compare": ("FunctionNodeCompare", (-40.19, -485.33), None, (("A", "Switch.010", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (-758.25, -724.41), None, (("A", "Group.006", "Index on Segment 1"), )),
            "Compare.002": ("FunctionNodeCompare", (-758.25, -985.35), None, (("A", "Group.011", "Index on Segment 1"), )),
            "Compare.003": ("FunctionNodeCompare", (-758.25, -1246.28), None, (("A", "Group.013", "Index on Segment 1"), )),
            "Compare.004": ("FunctionNodeCompare", (-580.66, -1902.34), None, (("A", "Group.013", "Index on Segment 2"), )),
            "Compare.005": ("FunctionNodeCompare", (-580.66, -1742.48), None, (("A", "Group.011", "Index on Segment 2"), )),
            "Compare.006": ("FunctionNodeCompare", (-580.66, -1582.62), None, (("A", "Group.006", "Index on Segment 2"), )),
            "Compare.007": ("FunctionNodeCompare", (1270.68, -439.61), None, (("B", "Group.007", "Index on Segment 2"), )),
            "Compare.008": ("FunctionNodeCompare", (-44.05, -650.76), None, (("A", "Switch.007", "Output"), )),
            "Evaluate Closure": ("NodeEvaluateClosure", (1655.78, -1587.57), None, (("Closure", "Closure Output", "Closure"), ("Input", "Index Switch.001", "Output"), ("Switch", "Index Switch.003", "Output"), )),
            "Evaluate Closure.001": ("NodeEvaluateClosure", (1655.78, -1396.42), None, (("Closure", "Closure Output", "Closure"), ("Input", "Index Switch.002", "Output"), ("Switch", "Compare.007", "Result"), )),
            "Evaluate Closure.002": ("NodeEvaluateClosure", (1655.78, -1205.27), None, (("Closure", "Closure Output", "Closure"), ("Input", "Index Switch", "Output"), ("Switch", "Boolean Math.018", "Boolean"), )),
            "Evaluate Closure.003": ("NodeEvaluateClosure", (1655.78, -1014.11), None, (("Closure", "Closure Output", "Closure"), ("Input", "Reroute.025", "Output"), )),
            "Frame": ("NodeFrame", (120.71, -937.24), None, ()),
            "Frame.005": ("NodeFrame", (-1212.88, -696.67), None, ()),
            "Frame.006": ("NodeFrame", (-317.65, -1011.14), None, ()),
            "Frame.007": ("NodeFrame", (-323.47, -465.32), None, ()),
            "Group Input": ("NodeGroupInput", (-1703.49, -302.91), None, ()),
            "Group Output": ("NodeGroupOutput", (1962.03, -1319.08), None, (("Side 0", "Evaluate Closure.003", "Output"), ("Side 1", "Evaluate Closure.002", "Output"), ("Side 2", "Evaluate Closure.001", "Output"), ("Side 3", "Evaluate Closure", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (39.47, -36.27), "Frame.005", (("Segment 1", "Group Input", "Side 0"), ("Segment 2", "Group Input", "Side 1"), )),
            "Group.007": ("GeometryNodeGroup", (973.0, -458.54), None, (("Segment 1", "Index Switch", "Output"), ("Segment 2", "Index Switch.002", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (887.7, -2038.32), None, (("Segment", "Closure Input", "Input"), ("Segment Info", "SP - Segment Info.003", "Segment Info"), )),
            "Group.011": ("GeometryNodeGroup", (32.86, -238.27), "Frame.005", (("Segment 1", "Group Input", "Side 0"), ("Segment 2", "Group Input", "Side 2"), )),
            "Group.013": ("GeometryNodeGroup", (29.93, -437.51), "Frame.005", (("Segment 1", "Group Input", "Side 0"), ("Segment 2", "Group Input", "Side 3"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (570.54, -734.41), None, (("0", "Reroute.024", "Output"), ("1", "Reroute.023", "Output"), ("2", "Reroute.022", "Output"), ("Index", "Switch.010", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (570.54, -1136.17), None, (("0", "Reroute.024", "Output"), ("1", "Reroute.023", "Output"), ("2", "Reroute.022", "Output"), ("Index", "Switch.007", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (570.54, -935.29), None, (("0", "Reroute.024", "Output"), ("1", "Reroute.023", "Output"), ("2", "Reroute.022", "Output"), ("Index", "Integer Math", "Value"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (131.38, -1698.07), None, (("0", "Compare.006", "Result"), ("1", "Compare.005", "Result"), ("2", "Compare.004", "Result"), ("Index", "Switch.007", "Output"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (135.4, -1488.82), None, (("0", "Compare.006", "Result"), ("1", "Compare.005", "Result"), ("2", "Compare.004", "Result"), ("Index", "Switch.010", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (33.63, -83.53), "Frame", (("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (29.96, -40.12), "Frame", (("Value", "Switch.010", "Output"), ("Value#1", "Switch.007", "Output"), )),
            "Reroute.022": ("NodeReroute", (263.84, -404.12), None, (("Input", "Group Input", "Side 3"), )),
            "Reroute.023": ("NodeReroute", (284.39, -386.33), None, (("Input", "Group Input", "Side 2"), )),
            "Reroute.024": ("NodeReroute", (304.93, -368.55), None, (("Input", "Group Input", "Side 1"), )),
            "Reroute.025": ("NodeReroute", (325.48, -350.76), None, (("Input", "Group Input", "Side 0"), )),
            "SP - Segment Info.003": ("GeometryNodeGroup", (685.78, -2119.62), None, (("Segment CP", "Closure Input", "Input"), )),
            "Switch": ("GeometryNodeSwitch", (29.99, -191.07), "Frame.006", (("False", "Switch.006", "Output"), ("Switch", "Boolean Math.011", "Boolean"), )),
            "Switch.005": ("GeometryNodeSwitch", (1172.11, -1919.26), None, (("False", "Closure Input", "Input"), ("Switch", "Closure Input", "Switch"), ("True", "Group.009", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (29.99, -36.0), "Frame.006", (("Switch", "Boolean Math", "Boolean"), )),
            "Switch.007": ("GeometryNodeSwitch", (29.99, -346.14), "Frame.006", (("False", "Switch", "Output"), ("Switch", "Boolean Math.012", "Boolean"), )),
            "Switch.008": ("GeometryNodeSwitch", (30.44, -36.13), "Frame.007", (("Switch", "Boolean Math.013", "Boolean"), )),
            "Switch.009": ("GeometryNodeSwitch", (30.44, -193.0), "Frame.007", (("False", "Switch.008", "Output"), ("Switch", "Boolean Math.015", "Boolean"), )),
            "Switch.010": ("GeometryNodeSwitch", (30.44, -349.87), "Frame.007", (("False", "Switch.009", "Output"), ("Switch", "Boolean Math.014", "Boolean"), )),
            "Warning.001": ("GeometryNodeWarning", (533.62, -335.11), None, (("Show", "Boolean Math.001", "Boolean"), )),
        }