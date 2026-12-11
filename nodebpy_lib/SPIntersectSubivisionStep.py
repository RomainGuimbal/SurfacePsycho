from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRationalBeziersClippingSingleIntersection import SPRationalBeziersClippingSingleIntersection
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern


class SPIntersectSubivisionStep(CustomGeometryGroup):
    _name = "SP - Intersect Subivision Step"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_intersect_subivision_step", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        rational_1 = tree.inputs.boolean("Rational 1", False)
        rational_2 = tree.inputs.boolean("Rational 2", False)
        iterations = tree.inputs.integer("Iterations", 0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", 0)
        solution_geometry = tree.inputs.bundle("Solution Geometry")
        solution = tree.outputs.bundle("Solution")
        solution_geometry_1 = tree.outputs.bundle("Solution Geometry")
        solution_1 = tree.outputs.bundle("Solution")
        solution_geometry_2 = tree.outputs.bundle("Solution Geometry")

        separate_bundle = g.SeparateBundle(solution_geometry)
        curve_1 = separate_bundle.items.geometry("Curve 1", structure_type="SINGLE")
        curve_2 = separate_bundle.items.geometry("Curve 2", structure_type="SINGLE")
        min_curve_1 = separate_bundle.items.float("Min Curve 1", structure_type="SINGLE")
        max_curve_1 = separate_bundle.items.float("Max Curve 1", structure_type="SINGLE")
        min_curve_2 = separate_bundle.items.float("Min Curve 2", structure_type="SINGLE")
        max_curve_2 = separate_bundle.items.float("Max Curve 2", structure_type="SINGLE")
        math_1 = (max_curve_1.output - min_curve_1.output).props(label="Range", hide=True)
        math_2 = (max_curve_2.output - min_curve_2.output).props(label="Range", hide=True)
        with g.Frame("Split curve with largest range, pass the other"):
            reroute = g.Reroute(input=rational_1).props(width=19.0)
            reroute_1 = g.Reroute(input=rational_2).props(width=19.0)
            reroute_2 = g.Reroute(input=tolerence_exponent).props(width=19.0)
            reroute_3 = g.Reroute(input=iterations).props(width=19.0)
            sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=curve_2.output, **{"End 2": 0.5}, Rational=rational_2).props(width=289.35)
            sp_trim_range_bezier_segment_intern_1 = SPTrimRangeBezierSegmentIntern(Geometry=curve_1.output, **{"End 2": 0.5}, Rational=rational_1).props(width=289.35)
            sp_trim_range_bezier_segment_intern_2 = SPTrimRangeBezierSegmentIntern(Geometry=curve_2.output, **{"End 1": 0.5}, Rational=rational_2).props(width=289.35)
            sp_trim_range_bezier_segment_intern_3 = SPTrimRangeBezierSegmentIntern(Geometry=curve_1.output, **{"End 1": 0.5}, Rational=rational_1).props(width=289.35)
            compare = (math_1 > math_2).props(hide=True)
            switch = compare.switch.geometry(curve_1.output, sp_trim_range_bezier_segment_intern_1)
            switch_1 = compare.switch.geometry(sp_trim_range_bezier_segment_intern, curve_1.output)
            switch_2 = compare.switch.geometry(curve_1.output, sp_trim_range_bezier_segment_intern_3)
            switch_3 = compare.switch.geometry(sp_trim_range_bezier_segment_intern_2, curve_2.output)
        reroute_4 = g.Reroute(input=compare).props(width=19.0)
        reroute_5 = g.Reroute(input=math_2).props(width=19.0)
        reroute_6 = g.Reroute(input=math_1).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=min_curve_1.output).props(width=19.0).o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=g.Reroute(input=min_curve_2.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Interect the two fragments with the full curve"):
            sp_rational_beziers_clipping_single_intersection = SPRationalBeziersClippingSingleIntersection(**{"Curve 1": switch, "Curve 2": switch_1, "Rational 1": reroute, "Rational 2": reroute_1}, Iterations=reroute_3, **{"Tolerance Exponent": reroute_2}).props(width=302.78)
            sp_rational_beziers_clipping_single_intersection_1 = SPRationalBeziersClippingSingleIntersection(**{"Curve 1": switch_2, "Curve 2": switch_3, "Rational 1": reroute, "Rational 2": reroute_1}, Iterations=reroute_3, **{"Tolerance Exponent": reroute_2}).props(width=302.78)
        with g.Frame("Make range global"):
            reroute_9 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=g.Reroute(input=reroute_7.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output).props(width=19.0)
            separate_bundle_1 = g.SeparateBundle(sp_rational_beziers_clipping_single_intersection.o.solution)
            reduced = separate_bundle_1.items.boolean("Reduced", structure_type="SINGLE")
            clipped = separate_bundle_1.items.boolean("Clipped", structure_type="SINGLE")
            achieved_tolerance = separate_bundle_1.items.boolean("Achieved tolerance", structure_type="SINGLE")
            best_guess_curve_1 = separate_bundle_1.items.float("Best Guess Curve 1", structure_type="SINGLE")
            best_guess_curve_2 = separate_bundle_1.items.float("Best Guess Curve 2", structure_type="SINGLE")
            curve_1_range = separate_bundle_1.items.float("Curve 1 Range", structure_type="SINGLE")
            curve_2_range = separate_bundle_1.items.float("Curve 2 Range", structure_type="SINGLE")
            switch_4 = reroute_9.o.output.switch.float(best_guess_curve_1.output, best_guess_curve_1.output / 2.0)
            switch_5 = reroute_9.o.output.switch.float(best_guess_curve_2.output / 2.0, best_guess_curve_2.output)
            combine_bundle = g.CombineBundle(define_signature=True)
            combine_bundle.items.boolean(reduced.output, "Reduced")
            combine_bundle.items.boolean(clipped.output, "Clipped")
            combine_bundle.items.boolean(achieved_tolerance.output, "Achieved tolerance")
            combine_bundle.items.float(switch_4 * reroute_11 + reroute_12, "Best Guess Curve 1")
            combine_bundle.items.float(switch_5 * reroute_10 + reroute_13, "Best Guess Curve 2")
            combine_bundle.items.float(curve_1_range.output, "Curve 1 Range")
            combine_bundle.items.float(curve_2_range.output, "Curve 2 Range")
        with g.Frame("Make range global"):
            reroute_14 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            separate_bundle_2 = g.SeparateBundle(sp_rational_beziers_clipping_single_intersection_1.o.solution)
            reduced_1 = separate_bundle_2.items.boolean("Reduced", structure_type="SINGLE")
            clipped_1 = separate_bundle_2.items.boolean("Clipped", structure_type="SINGLE")
            achieved_tolerance_1 = separate_bundle_2.items.boolean("Achieved tolerance", structure_type="SINGLE")
            best_guess_curve_1_1 = separate_bundle_2.items.float("Best Guess Curve 1", structure_type="SINGLE")
            best_guess_curve_2_1 = separate_bundle_2.items.float("Best Guess Curve 2", structure_type="SINGLE")
            curve_1_range_1 = separate_bundle_2.items.float("Curve 1 Range", structure_type="SINGLE")
            curve_2_range_1 = separate_bundle_2.items.float("Curve 2 Range", structure_type="SINGLE")
            switch_6 = reroute_14.o.output.switch.float(best_guess_curve_1_1.output, best_guess_curve_1_1.output / 2.0 + 0.5)
            math_3 = switch_6 * g.Reroute(input=reroute_6.o.output).props(width=19.0) + g.Reroute(input=reroute_7.o.output).props(width=19.0)
            switch_7 = reroute_14.o.output.switch.float(best_guess_curve_2_1.output / 2.0 + 0.5, best_guess_curve_2_1.output)
            math_4 = switch_7 * g.Reroute(input=reroute_5.o.output).props(width=19.0) + g.Reroute(input=reroute_8.o.output).props(width=19.0)
            combine_bundle_1 = g.CombineBundle(define_signature=True)
            combine_bundle_1.items.boolean(reduced_1.output, "Reduced")
            combine_bundle_1.items.boolean(clipped_1.output, "Clipped")
            combine_bundle_1.items.boolean(achieved_tolerance_1.output, "Achieved tolerance")
            combine_bundle_1.items.float(math_3, "Best Guess Curve 1")
            combine_bundle_1.items.float(math_4, "Best Guess Curve 2")
            combine_bundle_1.items.float(curve_1_range_1.output, "Curve 1 Range")
            combine_bundle_1.items.float(curve_2_range_1.output, "Curve 2 Range")
        viewer = g.Viewer()
        viewer.items.boolean(rational_2, "Rational 2")

        combine_bundle.o.bundle >> solution
        (
            sp_rational_beziers_clipping_single_intersection.o.solution_geometry
            >> solution_geometry_1
        )
        combine_bundle_1.o.bundle >> solution_1
        (
            sp_rational_beziers_clipping_single_intersection_1.o.solution_geometry
            >> solution_geometry_2
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (1361.87, -164.46), "Frame.002", (("Achieved tolerance", "Separate Bundle.001", "Achieved tolerance"), ("Best Guess Curve 1", "Math.014", "Value"), ("Best Guess Curve 2", "Math.015", "Value"), ("Clipped", "Separate Bundle.001", "Clipped"), ("Curve 1 Range", "Separate Bundle.001", "Curve 1 Range"), ("Curve 2 Range", "Separate Bundle.001", "Curve 2 Range"), ("Reduced", "Separate Bundle.001", "Reduced"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (1497.74, -210.69), "Frame.003", (("Achieved tolerance", "Separate Bundle.002", "Achieved tolerance"), ("Best Guess Curve 1", "Math.006", "Value"), ("Best Guess Curve 2", "Math.013", "Value"), ("Clipped", "Separate Bundle.002", "Clipped"), ("Curve 1 Range", "Separate Bundle.002", "Curve 1 Range"), ("Curve 2 Range", "Separate Bundle.002", "Curve 2 Range"), ("Reduced", "Separate Bundle.002", "Reduced"), )),
            "Compare.002": ("FunctionNodeCompare", (201.62, -546.21), "Frame", (("A", "Math.011", "Value"), ("B", "Math.012", "Value"), )),
            "Frame": ("NodeFrame", (-1297.06, 518.33), None, ()),
            "Frame.001": ("NodeFrame", (-679.76, 265.8), None, ()),
            "Frame.002": ("NodeFrame", (75.18, 687.21), None, ()),
            "Frame.003": ("NodeFrame", (29.65, -186.85), None, ()),
            "Group Input": ("NodeGroupInput", (-2108.92, -35.9), None, ()),
            "Group Output": ("NodeGroupOutput", (1711.16, 22.58), None, (("Solution", "Combine Bundle", "Bundle"), ("Solution Geometry", "Group.002", "Solution Geometry"), ("Solution Geometry#1", "Group.003", "Solution Geometry"), ("Solution#1", "Combine Bundle.001", "Bundle"), )),
            "Group.002": ("GeometryNodeGroup", (35.92, -36.2), "Frame.001", (("Curve 1", "Switch", "Output"), ("Curve 2", "Switch.001", "Output"), ("Iterations", "Reroute.021", "Output"), ("Rational 1", "Reroute.002", "Output"), ("Rational 2", "Reroute.003", "Output"), ("Tolerance Exponent", "Reroute.008", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (30.14, -417.69), "Frame.001", (("Curve 1", "Switch.002", "Output"), ("Curve 2", "Switch.003", "Output"), ("Iterations", "Reroute.021", "Output"), ("Rational 1", "Reroute.002", "Output"), ("Rational 2", "Reroute.003", "Output"), ("Tolerance Exponent", "Reroute.008", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (42.91, -242.73), "Frame", (("Geometry", "Separate Bundle", "Curve 2"), ("Rational", "Group Input", "Rational 2"), )),
            "Group.008": ("GeometryNodeGroup", (37.52, -36.23), "Frame", (("Geometry", "Separate Bundle", "Curve 1"), ("Rational", "Group Input", "Rational 1"), )),
            "Group.010": ("GeometryNodeGroup", (34.93, -945.48), "Frame", (("Geometry", "Separate Bundle", "Curve 2"), ("Rational", "Group Input", "Rational 2"), )),
            "Group.011": ("GeometryNodeGroup", (30.32, -750.09), "Frame", (("Geometry", "Separate Bundle", "Curve 1"), ("Rational", "Group Input", "Rational 1"), )),
            "Math": ("ShaderNodeMath", (602.05, -36.39), "Frame.003", (("Value", "Math.003", "Value"), )),
            "Math.001": ("ShaderNodeMath", (300.61, -62.23), "Frame.002", (("Value", "Separate Bundle.001", "Best Guess Curve 1"), )),
            "Math.002": ("ShaderNodeMath", (295.73, -364.29), "Frame.002", (("Value", "Separate Bundle.001", "Best Guess Curve 2"), )),
            "Math.003": ("ShaderNodeMath", (439.68, -35.93), "Frame.003", (("Value", "Separate Bundle.002", "Best Guess Curve 1"), )),
            "Math.004": ("ShaderNodeMath", (441.5, -393.71), "Frame.003", (("Value", "Separate Bundle.002", "Best Guess Curve 2"), )),
            "Math.005": ("ShaderNodeMath", (599.53, -394.0), "Frame.003", (("Value", "Math.004", "Value"), )),
            "Math.006": ("ShaderNodeMath", (1275.65, -92.15), "Frame.003", (("Value", "Math.007", "Value"), ("Value#1", "Reroute.010", "Output"), )),
            "Math.007": ("ShaderNodeMath", (1056.17, -92.15), "Frame.003", (("Value", "Switch.007", "Output"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.008": ("ShaderNodeMath", (799.87, -36.15), "Frame.002", (("Value", "Switch.005", "Output"), ("Value#1", "Reroute.013", "Output"), )),
            "Math.009": ("ShaderNodeMath", (1056.17, -415.98), "Frame.003", (("Value", "Switch.008", "Output"), ("Value#1", "Reroute.014", "Output"), )),
            "Math.010": ("ShaderNodeMath", (787.84, -377.64), "Frame.002", (("Value", "Switch.006", "Output"), ("Value#1", "Reroute.012", "Output"), )),
            "Math.011": ("ShaderNodeMath", (-1635.84, -772.45), None, (("Value", "Separate Bundle", "Max Curve 1"), ("Value#1", "Separate Bundle", "Min Curve 1"), )),
            "Math.012": ("ShaderNodeMath", (-1634.66, -809.51), None, (("Value", "Separate Bundle", "Max Curve 2"), ("Value#1", "Separate Bundle", "Min Curve 2"), )),
            "Math.013": ("ShaderNodeMath", (1275.65, -415.98), "Frame.003", (("Value", "Math.009", "Value"), ("Value#1", "Reroute.011", "Output"), )),
            "Math.014": ("ShaderNodeMath", (1009.72, -36.15), "Frame.002", (("Value", "Math.008", "Value"), ("Value#1", "Reroute.023", "Output"), )),
            "Math.015": ("ShaderNodeMath", (1013.01, -377.64), "Frame.002", (("Value", "Math.010", "Value"), ("Value#1", "Reroute.024", "Output"), )),
            "Reroute": ("NodeReroute", (337.12, -298.84), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (-201.62, -35.33), None, (("Input", "Compare.002", "Result"), )),
            "Reroute.002": ("NodeReroute", (473.96, -581.44), "Frame", (("Input", "Group Input", "Rational 1"), )),
            "Reroute.003": ("NodeReroute", (473.96, -602.37), "Frame", (("Input", "Group Input", "Rational 2"), )),
            "Reroute.004": ("NodeReroute", (597.01, -315.59), "Frame.003", (("Input", "Reroute.001", "Output"), )),
            "Reroute.005": ("NodeReroute", (-341.82, -814.09), None, (("Input", "Math.012", "Value"), )),
            "Reroute.006": ("NodeReroute", (-338.3, -781.02), None, (("Input", "Math.011", "Value"), )),
            "Reroute.007": ("NodeReroute", (-1147.27, -857.53), None, (("Input", "Separate Bundle", "Min Curve 1"), )),
            "Reroute.008": ("NodeReroute", (473.96, -644.23), "Frame", (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.009": ("NodeReroute", (-1150.14, -887.77), None, (("Input", "Separate Bundle", "Min Curve 2"), )),
            "Reroute.010": ("NodeReroute", (1226.69, -665.93), "Frame.003", (("Input", "Reroute.016", "Output"), )),
            "Reroute.011": ("NodeReroute", (1228.19, -696.43), "Frame.003", (("Input", "Reroute.017", "Output"), )),
            "Reroute.012": ("NodeReroute", (698.74, -572.81), "Frame.002", (("Input", "Reroute.018", "Output"), )),
            "Reroute.013": ("NodeReroute", (688.21, -552.9), "Frame.002", (("Input", "Reroute.019", "Output"), )),
            "Reroute.014": ("NodeReroute", (958.44, -644.07), "Frame.003", (("Input", "Reroute.005", "Output"), )),
            "Reroute.015": ("NodeReroute", (961.29, -618.21), "Frame.003", (("Input", "Reroute.006", "Output"), )),
            "Reroute.016": ("NodeReroute", (-344.92, -855.74), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.017": ("NodeReroute", (-346.02, -886.08), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.018": ("NodeReroute", (69.42, -565.95), "Frame.002", (("Input", "Reroute.005", "Output"), )),
            "Reroute.019": ("NodeReroute", (59.21, -546.12), "Frame.002", (("Input", "Reroute.006", "Output"), )),
            "Reroute.020": ("NodeReroute", (86.07, -585.6), "Frame.002", (("Input", "Reroute.016", "Output"), )),
            "Reroute.021": ("NodeReroute", (473.96, -623.3), "Frame", (("Input", "Group Input", "Iterations"), )),
            "Reroute.022": ("NodeReroute", (105.07, -603.63), "Frame.002", (("Input", "Reroute.017", "Output"), )),
            "Reroute.023": ("NodeReroute", (941.28, -592.04), "Frame.002", (("Input", "Reroute.020", "Output"), )),
            "Reroute.024": ("NodeReroute", (976.23, -615.67), "Frame.002", (("Input", "Reroute.022", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1924.8, -191.78), None, (("Bundle", "Group Input", "Solution Geometry"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (30.25, -188.64), "Frame.002", (("Bundle", "Group.002", "Solution"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (30.15, -223.66), "Frame.003", (("Bundle", "Group.003", "Solution"), )),
            "Switch": ("GeometryNodeSwitch", (378.62, -38.27), "Frame", (("False", "Separate Bundle", "Curve 1"), ("Switch", "Compare.002", "Result"), ("True", "Group.008", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (378.62, -315.46), "Frame", (("False", "Group.007", "Geometry"), ("Switch", "Compare.002", "Result"), ("True", "Separate Bundle", "Curve 1"), )),
            "Switch.002": ("GeometryNodeSwitch", (378.62, -729.1), "Frame", (("False", "Separate Bundle", "Curve 1"), ("Switch", "Compare.002", "Result"), ("True", "Group.011", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (378.62, -899.37), "Frame", (("False", "Group.010", "Geometry"), ("Switch", "Compare.002", "Result"), ("True", "Separate Bundle", "Curve 2"), )),
            "Switch.005": ("GeometryNodeSwitch", (463.13, -61.03), "Frame.002", (("False", "Separate Bundle.001", "Best Guess Curve 1"), ("Switch", "Reroute", "Output"), ("True", "Math.001", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (463.13, -368.96), "Frame.002", (("False", "Math.002", "Value"), ("Switch", "Reroute", "Output"), ("True", "Separate Bundle.001", "Best Guess Curve 2"), )),
            "Switch.007": ("GeometryNodeSwitch", (812.19, -60.56), "Frame.003", (("False", "Separate Bundle.002", "Best Guess Curve 1"), ("Switch", "Reroute.004", "Output"), ("True", "Math", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (835.95, -361.15), "Frame.003", (("False", "Math.005", "Value"), ("Switch", "Reroute.004", "Output"), ("True", "Separate Bundle.002", "Best Guess Curve 2"), )),
            "Viewer": ("GeometryNodeViewer", (-1948.0, 69.29), None, (("Rational 2", "Group Input", "Rational 2"), )),
        }