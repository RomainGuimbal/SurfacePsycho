from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIntersectSubivisionStep import SPIntersectSubivisionStep
from nodebpy_lib.SPRationalBeziersClippingSingleIntersection import SPRationalBeziersClippingSingleIntersection
from nodebpy_lib.utils.SPIntersectsInRange import SPIntersectsInRange


class SPBezierBezierSegmentIntersection(CustomGeometryGroup):
    _name = "SP - Bezier-Bezier Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_bezier_bezier_segment_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        segment_info_1 = tree.inputs.bundle("Segment Info 1")
        segment_info_2 = tree.inputs.bundle("Segment Info 2")
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        best_guess_curve_1 = tree.outputs.float("Best Guess Curve 1")
        best_guess_curve_2 = tree.outputs.float("Best Guess Curve 2")
        intersects_in_range = tree.outputs.boolean("Intersects In Range")

        reroute = g.Reroute(input=iterations).props(width=19.0)
        reroute_1 = g.Reroute(input=tolerance_exponent).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info_2)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        reroute_2 = g.Reroute(input=rational.output).props(width=19.0)
        separate_bundle_1 = g.SeparateBundle(segment_info_1)
        separate_bundle_1.items.string("Type", structure_type="SINGLE")
        separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle_1.items.float("Knot", structure_type="FIELD")
        separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
        rational_1 = separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
        reroute_3 = g.Reroute(input=rational_1.output).props(width=19.0)
        with g.Frame("Split curve with largest range then intersect each with other"):
            closure_zone = g.ClosureZone()
            pair = closure_zone.inputs.bundle("Pair")
            solution_found_1 = closure_zone.outputs.boolean("Solution Found 1")
            solution_found_2 = closure_zone.outputs.boolean("Solution Found 2")
            pair_1 = closure_zone.outputs.bundle("Pair 1")
            pair_2 = closure_zone.outputs.bundle("Pair 2")
            solution_1 = closure_zone.outputs.bundle("Solution 1")
            solution_2 = closure_zone.outputs.bundle("Solution 2")
            sp_intersect_subivision_step = SPIntersectSubivisionStep(**{"Rational 1": reroute_3, "Rational 2": reroute_2}, Iterations=reroute, **{"Tolerence Exponent": reroute_1, "Solution Geometry": pair.output}).props(width=266.51)
            separate_bundle_2 = g.SeparateBundle(sp_intersect_subivision_step.o[0])
            reduced = separate_bundle_2.items.boolean("Reduced", structure_type="SINGLE")
            separate_bundle_2.items.boolean("Clipped", structure_type="SINGLE")
            achieved_tolerance = separate_bundle_2.items.boolean("Achieved tolerance", structure_type="SINGLE")
            separate_bundle_2.items.float("Best Guess Curve 1", structure_type="SINGLE")
            separate_bundle_2.items.float("Best Guess Curve 2", structure_type="SINGLE")
            separate_bundle_2.items.float("Curve 1 Range", structure_type="SINGLE")
            separate_bundle_2.items.float("Curve 2 Range", structure_type="SINGLE")
            separate_bundle_3 = g.SeparateBundle(sp_intersect_subivision_step.o[2])
            reduced_1 = separate_bundle_3.items.boolean("Reduced", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Clipped", structure_type="SINGLE")
            achieved_tolerance_1 = separate_bundle_3.items.boolean("Achieved tolerance", structure_type="SINGLE")
            separate_bundle_3.items.float("Best Guess Curve 1", structure_type="SINGLE")
            separate_bundle_3.items.float("Best Guess Curve 2", structure_type="SINGLE")
            separate_bundle_3.items.float("Curve 1 Range", structure_type="SINGLE")
            separate_bundle_3.items.float("Curve 2 Range", structure_type="SINGLE")
            (
                (reduced.output & achieved_tolerance.output).props(hide=True)
                >> solution_found_1.input
            )
            (
                (reduced_1.output & achieved_tolerance_1.output).props(hide=True)
                >> solution_found_2.input
            )
            sp_intersect_subivision_step.o[1] >> pair_1.input
            sp_intersect_subivision_step.o[3] >> pair_2.input
            sp_intersect_subivision_step >> solution_1.input
            sp_intersect_subivision_step.o[2] >> solution_2.input
        sp_rational_beziers_clipping_single_intersection = SPRationalBeziersClippingSingleIntersection(**{"Curve 1": segment_1, "Curve 2": segment_2, "Rational 1": reroute_3, "Rational 2": reroute_2}, Iterations=reroute, **{"Tolerance Exponent": reroute_1}).props(width=360.0)
        reroute_4 = g.Reroute(input=sp_rational_beziers_clipping_single_intersection.o.solution_geometry).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_rational_beziers_clipping_single_intersection.o.solution).props(width=19.0)
        evaluate_closure = g.EvaluateClosure(closure_zone.closure)
        evaluate_closure.inputs.bundle(sp_rational_beziers_clipping_single_intersection.o.solution_geometry, "Pair", structure_type="SINGLE")
        solution_found_1_1 = evaluate_closure.outputs.boolean("Solution Found 1", structure_type="SINGLE")
        solution_found_2_1 = evaluate_closure.outputs.boolean("Solution Found 2", structure_type="SINGLE")
        pair_1_1 = evaluate_closure.outputs.bundle("Pair 1", structure_type="SINGLE")
        pair_2_1 = evaluate_closure.outputs.bundle("Pair 2", structure_type="SINGLE")
        solution_1_1 = evaluate_closure.outputs.bundle("Solution 1", structure_type="SINGLE")
        solution_2_1 = evaluate_closure.outputs.bundle("Solution 2", structure_type="SINGLE")
        evaluate_closure_1 = g.EvaluateClosure(closure_zone.closure)
        evaluate_closure_1.inputs.bundle(pair_1_1.output, "Pair", structure_type="SINGLE")
        solution_found_1_2 = evaluate_closure_1.outputs.boolean("Solution Found 1", structure_type="SINGLE")
        solution_found_2_2 = evaluate_closure_1.outputs.boolean("Solution Found 2", structure_type="SINGLE")
        evaluate_closure_1.outputs.bundle("Pair 1", structure_type="SINGLE")
        evaluate_closure_1.outputs.bundle("Pair 2", structure_type="SINGLE")
        solution_1_2 = evaluate_closure_1.outputs.bundle("Solution 1", structure_type="SINGLE")
        solution_2_2 = evaluate_closure_1.outputs.bundle("Solution 2", structure_type="SINGLE")
        evaluate_closure_2 = g.EvaluateClosure(closure_zone.closure)
        evaluate_closure_2.inputs.bundle(pair_2_1.output, "Pair", structure_type="SINGLE")
        solution_found_1_3 = evaluate_closure_2.outputs.boolean("Solution Found 1", structure_type="SINGLE")
        evaluate_closure_2.outputs.boolean("Solution Found 2", structure_type="SINGLE")
        evaluate_closure_2.outputs.bundle("Pair 1", structure_type="SINGLE")
        evaluate_closure_2.outputs.bundle("Pair 2", structure_type="SINGLE")
        solution_1_3 = evaluate_closure_2.outputs.bundle("Solution 1", structure_type="SINGLE")
        solution_2_3 = evaluate_closure_2.outputs.bundle("Solution 2", structure_type="SINGLE")
        with g.Frame():
            separate_bundle_4 = g.SeparateBundle(reroute_5)
            reduced_2 = separate_bundle_4.items.boolean("Reduced", structure_type="SINGLE")
            separate_bundle_4.items.boolean("Clipped", structure_type="SINGLE")
            achieved_tolerance_2 = separate_bundle_4.items.boolean("Achieved tolerance", structure_type="SINGLE")
            separate_bundle_4.items.float("Best Guess Curve 1", structure_type="SINGLE")
            separate_bundle_4.items.float("Best Guess Curve 2", structure_type="SINGLE")
            separate_bundle_4.items.float("Curve 1 Range", structure_type="SINGLE")
            separate_bundle_4.items.float("Curve 2 Range", structure_type="SINGLE")
            boolean_math = reduced_2.output & achieved_tolerance_2.output
        separate_bundle_5 = g.SeparateBundle(solution_1_1.output)
        separate_bundle_5.items.boolean("Reduced", structure_type="SINGLE")
        separate_bundle_5.items.boolean("Clipped", structure_type="SINGLE")
        separate_bundle_5.items.boolean("Achieved tolerance", structure_type="SINGLE")
        separate_bundle_5.items.float("Best Guess Curve 1", structure_type="SINGLE")
        separate_bundle_5.items.float("Best Guess Curve 2", structure_type="SINGLE")
        separate_bundle_5.items.float("Curve 1 Range", structure_type="SINGLE")
        separate_bundle_5.items.float("Curve 2 Range", structure_type="SINGLE")
        separate_bundle_6 = g.SeparateBundle(solution_2_1.output)
        separate_bundle_6.items.boolean("Reduced", structure_type="SINGLE")
        separate_bundle_6.items.boolean("Clipped", structure_type="SINGLE")
        separate_bundle_6.items.boolean("Achieved tolerance", structure_type="SINGLE")
        separate_bundle_6.items.float("Best Guess Curve 1", structure_type="SINGLE")
        separate_bundle_6.items.float("Best Guess Curve 2", structure_type="SINGLE")
        separate_bundle_6.items.float("Curve 1 Range", structure_type="SINGLE")
        separate_bundle_6.items.float("Curve 2 Range", structure_type="SINGLE")
        separate_bundle_7 = g.SeparateBundle(pair_2_1.output)
        curve_1 = separate_bundle_7.items.geometry("Curve 1", structure_type="SINGLE")
        curve_2 = separate_bundle_7.items.geometry("Curve 2", structure_type="SINGLE")
        separate_bundle_7.items.float("Min Curve 1", structure_type="SINGLE")
        separate_bundle_7.items.float("Max Curve 1", structure_type="SINGLE")
        separate_bundle_7.items.float("Min Curve 2", structure_type="SINGLE")
        separate_bundle_7.items.float("Max Curve 2", structure_type="SINGLE")
        _mesh_to_points = g.MeshToPoints(mesh=g.JoinGeometry((curve_1.output, curve_2.output)).props(hide=True), radius=0.02)
        separate_bundle_8 = g.SeparateBundle(sp_rational_beziers_clipping_single_intersection.o.solution_geometry)
        curve_1_1 = separate_bundle_8.items.geometry("Curve 1", structure_type="SINGLE")
        curve_2_1 = separate_bundle_8.items.geometry("Curve 2", structure_type="SINGLE")
        separate_bundle_8.items.float("Min Curve 1", structure_type="SINGLE")
        separate_bundle_8.items.float("Max Curve 1", structure_type="SINGLE")
        separate_bundle_8.items.float("Min Curve 2", structure_type="SINGLE")
        separate_bundle_8.items.float("Max Curve 2", structure_type="SINGLE")
        _mesh_to_points_1 = curve_1_1.output >> g.MeshToPoints()
        _mesh_to_points_2 = g.MeshToPoints(curve_2_1.output)
        switch = solution_found_2_2.output.switch.bundle(solution_found_1_3.output.switch.bundle(solution_2_3.output, solution_1_3.output), solution_2_2.output)
        switch_1 = solution_found_2_1.output.switch.bundle(solution_found_1_2.output.switch.bundle(switch, solution_1_2.output), solution_2_1.output)
        switch_2 = boolean_math.switch.bundle(solution_found_1_1.output.switch.bundle(switch_1, solution_1_1.output), reroute_5)
        with g.Frame("Only one solution slot for the moment"):
            separate_bundle_9 = g.SeparateBundle(switch_2)
            reduced_3 = separate_bundle_9.items.boolean("Reduced", structure_type="SINGLE")
            clipped = separate_bundle_9.items.boolean("Clipped", structure_type="SINGLE")
            achieved_tolerance_3 = separate_bundle_9.items.boolean("Achieved tolerance", structure_type="SINGLE")
            best_guess_curve_1_1 = separate_bundle_9.items.float("Best Guess Curve 1", structure_type="SINGLE")
            best_guess_curve_2_1 = separate_bundle_9.items.float("Best Guess Curve 2", structure_type="SINGLE")
            separate_bundle_9.items.float("Curve 1 Range", structure_type="SINGLE")
            separate_bundle_9.items.float("Curve 2 Range", structure_type="SINGLE")
        with g.Frame():
            boolean_math_1 = (clipped.output & (~achieved_tolerance_3.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            _warning = g.Warning.warning(boolean_math_1, "Tolerance Not Achieved").props(width=166.46)
        with g.Frame("Not achieved Viewer"):
            separate_bundle_10 = g.SeparateBundle(reroute_4)
            curve_1_2 = separate_bundle_10.items.geometry("Curve 1", structure_type="SINGLE")
            curve_2_2 = separate_bundle_10.items.geometry("Curve 2", structure_type="SINGLE")
            separate_bundle_10.items.float("Min Curve 1", structure_type="SINGLE")
            separate_bundle_10.items.float("Max Curve 1", structure_type="SINGLE")
            separate_bundle_10.items.float("Min Curve 2", structure_type="SINGLE")
            separate_bundle_10.items.float("Max Curve 2", structure_type="SINGLE")
            switch_3 = boolean_math_1.switch.float(true=0.03).props(label="Radius", hide=True)
            _join_geometry = g.JoinGeometry(((curve_1_2.output >> g.MeshToPoints(radius=switch_3)).props(hide=True), g.MeshToPoints(mesh=curve_2_2.output, radius=switch_3).props(hide=True)))
        sp_intersects_in_range = SPIntersectsInRange(t1=best_guess_curve_1_1.output, t2=best_guess_curve_2_1.output).props(width=220.0)
        (reduced_3.output & sp_intersects_in_range).props(hide=True) >> intersects_in_range

        best_guess_curve_1_1.output >> best_guess_curve_1
        best_guess_curve_2_1.output >> best_guess_curve_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (30.34, -162.03), "Frame", (("Boolean", "Separate Bundle.002", "Achieved tolerance"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (31.39, -125.23), "Frame", (("Boolean", "Separate Bundle.002", "Clipped"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (227.2, -70.85), "Frame.003", (("Boolean", "Separate Bundle.003", "Reduced"), ("Boolean#1", "Separate Bundle.003", "Achieved tolerance"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (1439.14, -475.12), None, (("Boolean", "Separate Bundle.002", "Reduced"), ("Boolean#1", "Group.002", "Boolean"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (813.6, -137.51), "Frame.004", (("Boolean", "Separate Bundle", "Reduced"), ("Boolean#1", "Separate Bundle", "Achieved tolerance"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (814.33, -172.84), "Frame.004", (("Boolean", "Separate Bundle.001", "Reduced"), ("Boolean#1", "Separate Bundle.001", "Achieved tolerance"), )),
            "Closure Input": ("NodeClosureInput", (30.33, -279.96), "Frame.004", ()),
            "Closure Output": ("NodeClosureOutput", (1005.58, -141.36), "Frame.004", (("Pair 1", "Group.009", "Solution Geometry"), ("Pair 2", "Group.009", "Solution Geometry#1"), ("Solution 1", "Group.009", "Solution"), ("Solution 2", "Group.009", "Solution#1"), ("Solution Found 1", "Boolean Math.009", "Boolean"), ("Solution Found 2", "Boolean Math.010", "Boolean"), )),
            "Evaluate Closure": ("NodeEvaluateClosure", (-1454.75, -790.75), None, (("Closure", "Closure Output", "Closure"), ("Pair", "Group.001", "Solution Geometry"), )),
            "Evaluate Closure.001": ("NodeEvaluateClosure", (-1112.99, -1226.53), None, (("Closure", "Closure Output", "Closure"), ("Pair", "Evaluate Closure", "Pair 1"), )),
            "Evaluate Closure.002": ("NodeEvaluateClosure", (-1112.99, -1500.75), None, (("Closure", "Closure Output", "Closure"), ("Pair", "Evaluate Closure", "Pair 2"), )),
            "Frame": ("NodeFrame", (1032.35, -785.12), None, ()),
            "Frame.002": ("NodeFrame", (1394.47, -661.2), None, ()),
            "Frame.003": ("NodeFrame", (-463.76, -297.53), None, ()),
            "Frame.004": ("NodeFrame", (-2907.0, -842.79), None, ()),
            "Frame.006": ("NodeFrame", (694.06, -286.91), None, ()),
            "Group Input": ("NodeGroupInput", (-3420.79, -628.93), None, ()),
            "Group Output": ("NodeGroupOutput", (1639.96, -390.03), None, (("Best Guess Curve 1", "Separate Bundle.002", "Best Guess Curve 1"), ("Best Guess Curve 2", "Separate Bundle.002", "Best Guess Curve 2"), ("Intersects In Range", "Boolean Math.005", "Boolean"), )),
            "Group.001": ("GeometryNodeGroup", (-2777.11, -560.86), None, (("Curve 1", "Group Input", "Segment 1"), ("Curve 2", "Group Input", "Segment 2"), ("Iterations", "Reroute.025", "Output"), ("Rational 1", "Reroute.024", "Output"), ("Rational 2", "Reroute.023", "Output"), ("Tolerance Exponent", "Reroute.026", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1155.98, -473.54), None, (("t1", "Separate Bundle.002", "Best Guess Curve 1"), ("t2", "Separate Bundle.002", "Best Guess Curve 2"), )),
            "Group.009": ("GeometryNodeGroup", (240.88, -157.58), "Frame.004", (("Iterations", "Reroute.025", "Output"), ("Rational 1", "Reroute.024", "Output"), ("Rational 2", "Reroute.023", "Output"), ("Solution Geometry", "Closure Input", "Pair"), ("Tolerence Exponent", "Reroute.026", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (469.65, -236.37), "Frame.002", (("Geometry", "Mesh to Points", "Points"), ("Geometry", "Mesh to Points.001", "Points"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (-844.28, -692.12), None, (("Geometry", "Separate Bundle.009", "Curve 1"), ("Geometry", "Separate Bundle.009", "Curve 2"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (257.97, -218.15), "Frame.002", (("Mesh", "Separate Bundle.006", "Curve 1"), ("Radius", "Switch.008", "Output"), )),
            "Mesh to Points.001": ("GeometryNodeMeshToPoints", (256.36, -273.97), "Frame.002", (("Mesh", "Separate Bundle.006", "Curve 2"), ("Radius", "Switch.008", "Output"), )),
            "Mesh to Points.002": ("GeometryNodeMeshToPoints", (-641.45, -682.61), None, (("Mesh", "Join Geometry.001", "Geometry"), )),
            "Mesh to Points.003": ("GeometryNodeMeshToPoints", (-1841.24, -239.68), None, (("Mesh", "Separate Bundle.010", "Curve 1"), )),
            "Mesh to Points.004": ("GeometryNodeMeshToPoints", (-1841.24, -413.84), None, (("Mesh", "Separate Bundle.010", "Curve 2"), )),
            "Reroute.001": ("NodeReroute", (1101.06, -618.48), None, (("Input", "Group.001", "Solution Geometry"), )),
            "Reroute.002": ("NodeReroute", (-527.97, -592.3), None, (("Input", "Group.001", "Solution"), )),
            "Reroute.023": ("NodeReroute", (-3061.05, -728.22), None, (("Input", "Separate Bundle.004", "Rational"), )),
            "Reroute.024": ("NodeReroute", (-3061.05, -705.59), None, (("Input", "Separate Bundle.005", "Rational"), )),
            "Reroute.025": ("NodeReroute", (-3061.05, -751.21), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.026": ("NodeReroute", (-3061.05, -773.13), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Separate Bundle": ("NodeSeparateBundle", (592.57, -35.97), "Frame.004", (("Bundle", "Group.009", "Solution"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (592.57, -273.04), "Frame.004", (("Bundle", "Group.009", "Solution#1"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (30.25, -35.96), "Frame.006", (("Bundle", "Switch.007", "Output"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (30.09, -30.17), "Frame.003", (("Bundle", "Reroute.002", "Output"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (-3240.99, -720.39), None, (("Bundle", "Group Input", "Segment Info 2"), )),
            "Separate Bundle.005": ("NodeSeparateBundle", (-3240.85, -691.91), None, (("Bundle", "Group Input", "Segment Info 1"), )),
            "Separate Bundle.006": ("NodeSeparateBundle", (42.01, -36.24), "Frame.002", (("Bundle", "Reroute.001", "Output"), )),
            "Separate Bundle.007": ("NodeSeparateBundle", (-1226.65, -626.38), None, (("Bundle", "Evaluate Closure", "Solution 1"), )),
            "Separate Bundle.008": ("NodeSeparateBundle", (-1477.82, -1451.72), None, (("Bundle", "Evaluate Closure", "Solution 2"), )),
            "Separate Bundle.009": ("NodeSeparateBundle", (-1018.27, -656.11), None, (("Bundle", "Evaluate Closure", "Pair 2"), )),
            "Separate Bundle.010": ("NodeSeparateBundle", (-2029.49, -316.21), None, (("Bundle", "Group.001", "Solution Geometry"), )),
            "Switch.007": ("GeometryNodeSwitch", (429.94, -626.32), None, (("False", "Switch.010", "Output"), ("Switch", "Boolean Math.004", "Boolean"), ("True", "Reroute.002", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (30.03, -269.85), "Frame.002", (("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.010": ("GeometryNodeSwitch", (263.66, -806.1), None, (("False", "Switch.011", "Output"), ("Switch", "Evaluate Closure", "Solution Found 1"), ("True", "Evaluate Closure", "Solution 1"), )),
            "Switch.011": ("GeometryNodeSwitch", (97.37, -985.87), None, (("False", "Switch.012", "Output"), ("Switch", "Evaluate Closure", "Solution Found 2"), ("True", "Evaluate Closure", "Solution 2"), )),
            "Switch.012": ("GeometryNodeSwitch", (-68.91, -1165.64), None, (("False", "Switch.013", "Output"), ("Switch", "Evaluate Closure.001", "Solution Found 1"), ("True", "Evaluate Closure.001", "Solution 1"), )),
            "Switch.013": ("GeometryNodeSwitch", (-235.19, -1345.42), None, (("False", "Switch.014", "Output"), ("Switch", "Evaluate Closure.001", "Solution Found 2"), ("True", "Evaluate Closure.001", "Solution 2"), )),
            "Switch.014": ("GeometryNodeSwitch", (-401.48, -1525.19), None, (("False", "Evaluate Closure.002", "Solution 2"), ("Switch", "Evaluate Closure.002", "Solution Found 1"), ("True", "Evaluate Closure.002", "Solution 1"), )),
            "Warning": ("GeometryNodeWarning", (149.45, -30.0), "Frame", (("Show", "Boolean Math.001", "Boolean"), )),
        }