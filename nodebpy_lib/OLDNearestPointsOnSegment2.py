from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.math_utils.SPLineLineIntersectionParameter import SPLineLineIntersectionParameter


class OLDNearestPointsOnSegment2(CustomGeometryGroup):
    _name = "OLD Nearest Points on Segment 2"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_nearest_points_on_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", 0, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        initial_guess = tree.inputs.float("Initial Guess", 0.0)
        initial_guess_1 = tree.inputs.float("Initial Guess", 0.0)
        target_radius = tree.inputs.float("Target Radius", 0.5, min_value=-10_000.0, max_value=10_000.0)
        with tree.inputs.panel("Target Info"):
            segment_1_cp = tree.inputs.geometry("Segment 1 CP")
            segment_2_cp = tree.inputs.geometry("Segment 2 CP")
            segment_count = tree.inputs.integer("Segment Count", 1, structure_type="SINGLE", force_non_field=True)
            clamped = tree.inputs.boolean("Clamped", True)
            closed_wire = tree.inputs.boolean("Closed Wire", False)
        points_1 = tree.outputs.geometry("Points")
        parameter = tree.outputs.float("Parameter")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance", description="Per  Vertex")

        sp_segment_info = SPSegmentInfo(**{"Segment CP": segment_2_cp, "Fallback Resolution": 0, "Segment Count": segment_count}, Clamped=clamped, **{"On Closed Wire": closed_wire}).props(width=210.0)
        sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": segment_1_cp, "Fallback Resolution": 0, "Segment Count": segment_count}, Clamped=clamped, **{"On Closed Wire": closed_wire}).props(width=210.0)
        index = g.Index().props(hide=True)
        with g.Frame():
            sample_index = g.SampleIndex.point.vector(points, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
        reroute = g.Reroute(input=tolerence_exponent).props(width=19.0)
        reroute_1 = g.Reroute(input=target_radius).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=points)
        value = capture.items.vector(sample_index, "Value")
        capture.items.float(initial_guess, "Initial Guess")
        initial_guess_001 = capture.items.float(initial_guess_1, "Initial Guess.001")
        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 1
        points_2 = repeat_zone.items.geometry(capture.o.geometry, "Points")
        parameter_guess = repeat_zone.items.float(initial_guess, "Parameter Guess")
        parameter_guess_001 = repeat_zone.items.float(initial_guess_1, "Parameter Guess.001")
        marching_step = repeat_zone.items.float(initial_guess_001.output, "Marching step")
        reroute_2 = g.Reroute(input=parameter_guess.current).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.float(points_2.current, parameter_guess.current, index).props(hide=True)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": segment_1_cp, "Parameter Support": capture.o.geometry}, Parameter=sample_index_1, **{"[0,1] Range": False, "Segment Info": sp_segment_info_1}).props(width=352.96)
        reroute_3 = g.Reroute(input=sp_segment_derivatives.o.acceleration).props(width=19.0)
        reroute_4 = g.Reroute(input=sp_segment_derivatives.o.velocity).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_segment_derivatives.o.position).props(width=19.0)
        sample_index_2 = g.SampleIndex.point.float(points_2.current, parameter_guess_001.current, index).props(hide=True)
        sp_segment_derivatives_1 = SPSegmentDerivatives(**{"Control Geom": segment_2_cp, "Parameter Support": capture.o.geometry}, Parameter=sample_index_2, **{"[0,1] Range": False, "Segment Info": sp_segment_info}).props(width=352.96)
        sp_line_line_intersection_parameter = SPLineLineIntersectionParameter(_named_links=[("Origin", sp_segment_derivatives.o.position), ("Direction", sp_segment_derivatives.o.velocity), ("Origin", sp_segment_derivatives_1.o.position), ("Direction", sp_segment_derivatives_1.o.velocity)]).props(width=240.0)
        separate_bundle = g.SeparateBundle(sp_segment_info)
        separate_bundle.items.integer("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        with g.Frame("NEWTON STEP : C'.(C-P) / (C''.(C-P) + C'.C')"):
            vector_math = (reroute_5.o.output - value.output).props(width=100.0, hide=True)
            math_1 = (reroute_3.o.output.dot(vector_math).props(width=100.0, hide=True) + reroute_4.o.output.dot(reroute_4).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            math_2 = (reroute_4.o.output.dot(vector_math).props(width=100.0, hide=True) / math_1).props(hide=True)
        math_3 = (reroute_2.o.output - math_2).props(width=152.55)
        with g.Frame():
            clamp = math_3.clamp(min_parameter.output, max_parameter.output).props(width=100.0)
            math_4 = (clamp - reroute_2).props(width=100.0, hide=True)
        capture_1 = g.CaptureAttribute.point(geometry=points_2.current)
        value_1 = capture_1.items.float(clamp, "Value")
        output = capture_1.items.float(math_4, "Output")
        capture_1.items.float(g.Reroute(input=marching_step.current).props(width=19.0), "Marching step")
        capture_1.o.geometry >> points_2.next
        value_1.output >> parameter_guess.next
        output.output >> marching_step.next
        with g.Frame("Tolerence check"):
            compare = (abs(marching_step.result).props(hide=True) < (10.0 ** reroute).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(points_2.result, attribute=(~compare).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            join_strings = g.JoinStrings((g.ValueToString.integer(attribute_statistic.o.sum), g.String("Points Did not Achieved Tolerance")), delimiter=" ")
            _warning = g.Warning.warning(attribute_statistic.o.sum > 0.0, join_strings)
        reroute_6 = g.Reroute(input=points_2.result).props(width=19.0)
        sample_index_3 = g.SampleIndex.point.float(reroute_6, parameter_guess.result, g.Index())
        vector_math_1 = sp_segment_derivatives.o.velocity.normalize().props(width=100.0, hide=True).dot(sp_segment_derivatives_1.o.velocity.normalize().props(width=100.0, hide=True)).props(width=100.0, hide=True)
        reroute_7 = g.Reroute(input=vector_math_1.acos()).props(label="Theta", width=19.0)
        math_5 = reroute_1.o.output - sp_line_line_intersection_parameter.o.t1 * reroute_7.o.output.sin().props(hide=True)
        _math_6 = reroute_1.o.output - sp_line_line_intersection_parameter.o.t2 * reroute_7.o.output.sin().props(hide=True)
        _reroute_8 = g.Reroute(input=math_5).props(width=19.0)

        reroute_6 >> points_1
        sample_index_3 >> parameter
        compare >> achieved_tolerance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (607.87, -148.32), "Frame", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Repeat Output", "Points"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (371.13, -217.7), "Frame", (("Boolean", "Compare", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-2334.68, -2.78), None, (("Geometry", "Group Input", "Points"), ("Initial Guess", "Group Input", "Initial Guess"), ("Initial Guess.001", "Group Input", "Initial Guess#1"), ("Value", "Sample Index.005", "Value"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1455.31, -35.83), None, (("Geometry", "Repeat Input", "Points"), ("Marching step", "Reroute", "Output"), ("Output", "Math.004", "Value"), ("Value", "Clamp", "Result"), )),
            "Clamp": ("ShaderNodeClamp", (30.16, -30.01), "Frame.005", (("Max", "Separate Bundle", "Max Parameter"), ("Min", "Separate Bundle", "Min Parameter"), ("Value", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (207.37, -78.88), "Frame", (("A", "Math.005", "Value"), ("B", "Math.007", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (806.57, -69.21), "Frame", (("A", "Attribute Statistic", "Sum"), )),
            "Frame": ("NodeFrame", (1846.06, -330.53), None, ()),
            "Frame.001": ("NodeFrame", (307.06, 176.65), None, ()),
            "Frame.002": ("NodeFrame", (-2659.24, -305.95), None, ()),
            "Frame.005": ("NodeFrame", (1103.29, 58.24), None, ()),
            "Group": ("GeometryNodeGroup", (-1628.15, 723.31), None, (("Control Geom", "Group Input", "Segment 1 CP"), ("Parameter", "Sample Index", "Value"), ("Parameter Support", "Capture Attribute", "Geometry"), ("Segment Info", "Group.004", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-3039.65, 25.58), None, ()),
            "Group Output": ("NodeGroupOutput", (3007.3, -65.92), None, (("Achieved Tolerance", "Compare", "Result"), ("Parameter", "Sample Index.004", "Value"), ("Points", "Reroute.017", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-1625.7, 417.18), None, (("Control Geom", "Group Input", "Segment 2 CP"), ("Parameter", "Sample Index.001", "Value"), ("Parameter Support", "Capture Attribute", "Geometry"), ("Segment Info", "Group.003", "Segment Info"), )),
            "Group.002": ("GeometryNodeGroup", (-1061.39, 920.14), None, (("Direction", "Group", "Velocity"), ("Direction#1", "Group.001", "Velocity"), ("Origin", "Group", "Position"), ("Origin#1", "Group.001", "Position"), )),
            "Group.003": ("GeometryNodeGroup", (-2177.98, 644.75), None, (("Clamped", "Group Input", "Clamped"), ("On Closed Wire", "Group Input", "Closed Wire"), ("Segment CP", "Group Input", "Segment 2 CP"), ("Segment Count", "Group Input", "Segment Count"), )),
            "Group.004": ("GeometryNodeGroup", (-2177.98, 941.04), None, (("Clamped", "Group Input", "Clamped"), ("On Closed Wire", "Group Input", "Closed Wire"), ("Segment CP", "Group Input", "Segment 1 CP"), ("Segment Count", "Group Input", "Segment Count"), )),
            "Index.002": ("GeometryNodeInputIndex", (-1896.73, -49.86), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (30.24, -95.46), "Frame.002", ()),
            "Index.004": ("GeometryNodeInputIndex", (2566.19, -244.79), None, ()),
            "Join Strings": ("GeometryNodeStringJoin", (1017.86, -187.75), "Frame", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (157.76, -129.2), "Frame.001", (("Value", "Vector Math.001", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.001": ("ShaderNodeMath", (889.08, 75.34), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (350.49, -96.61), "Frame.001", (("Value", "Vector Math", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-619.44, 440.78), None, (("Value", "Reroute.007", "Output"), )),
            "Math.004": ("ShaderNodeMath", (160.15, -178.44), "Frame.005", (("Value", "Clamp", "Result"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.005": ("ShaderNodeMath", (35.77, -40.13), "Frame", (("Value", "Repeat Output", "Marching step"), )),
            "Math.006": ("ShaderNodeMath", (-408.49, 624.51), None, (("Value", "Group.002", "t1"), ("Value#1", "Math.003", "Value"), )),
            "Math.007": ("ShaderNodeMath", (30.13, -86.17), "Frame", (("Value#1", "Reroute.002", "Output"), )),
            "Math.008": ("ShaderNodeMath", (-238.78, 766.61), None, (("Value", "Reroute.008", "Output"), ("Value#1", "Math.006", "Value"), )),
            "Math.009": ("ShaderNodeMath", (-621.78, 401.55), None, (("Value", "Reroute.007", "Output"), )),
            "Math.010": ("ShaderNodeMath", (-416.11, 461.46), None, (("Value", "Group.002", "t2"), ("Value#1", "Math.009", "Value"), )),
            "Math.011": ("ShaderNodeMath", (-238.78, 610.74), None, (("Value", "Reroute.008", "Output"), ("Value#1", "Math.010", "Value"), )),
            "Math.012": ("ShaderNodeMath", (-854.08, 448.88), None, (("Value", "Vector Math.004", "Value"), )),
            "Position.002": ("GeometryNodeInputPosition", (31.17, -58.46), "Frame.002", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-2132.6, -81.2), None, (("Iterations", "Group Input", "Iterations"), ("Marching step", "Capture Attribute", "Initial Guess.001"), ("Parameter Guess", "Group Input", "Initial Guess"), ("Parameter Guess.001", "Group Input", "Initial Guess#1"), ("Points", "Capture Attribute", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1654.9, -55.31), None, (("Marching step", "Capture Attribute.001", "Output"), ("Parameter Guess", "Capture Attribute.001", "Value"), ("Points", "Capture Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (773.02, -233.82), None, (("Input", "Repeat Input", "Marching step"), )),
            "Reroute.001": ("NodeReroute", (781.9, -197.92), None, (("Input", "Repeat Input", "Parameter Guess"), )),
            "Reroute.002": ("NodeReroute", (-1888.75, -428.89), None, (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.003": ("NodeReroute", (264.52, 193.23), None, (("Input", "Group", "Acceleration"), )),
            "Reroute.004": ("NodeReroute", (92.38, 663.04), None, (("Input", "Math.008", "Value"), )),
            "Reroute.005": ("NodeReroute", (272.17, 225.33), None, (("Input", "Group", "Velocity"), )),
            "Reroute.006": ("NodeReroute", (279.81, 257.44), None, (("Input", "Group", "Position"), )),
            "Reroute.007": ("NodeReroute", (-648.15, 418.32), None, (("Input", "Math.012", "Value"), )),
            "Reroute.008": ("NodeReroute", (-355.67, 660.63), None, (("Input", "Group Input", "Target Radius"), )),
            "Reroute.017": ("NodeReroute", (2567.28, -87.47), None, (("Input", "Repeat Output", "Points"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1895.01, 37.63), None, (("Geometry", "Repeat Input", "Points"), ("Index", "Index.002", "Index"), ("Value", "Repeat Input", "Parameter Guess"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-1895.01, -9.13), None, (("Geometry", "Repeat Input", "Points"), ("Index", "Index.002", "Index"), ("Value", "Repeat Input", "Parameter Guess.001"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (2772.52, -104.76), None, (("Geometry", "Reroute.017", "Output"), ("Index", "Index.004", "Index"), ("Value", "Repeat Output", "Parameter Guess"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (220.77, -39.46), "Frame.002", (("Geometry", "Group Input", "Points"), ("Index", "Index.003", "Index"), ("Value", "Position.002", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1520.25, 19.45), None, (("Bundle", "Group.003", "Segment Info"), )),
            "String": ("FunctionNodeInputString", (814.29, -342.84), "Frame", ()),
            "Value to String": ("FunctionNodeValueToString", (815.79, -227.54), "Frame", (("Value", "Attribute Statistic", "Sum"), )),
            "Vector Math": ("ShaderNodeVectorMath", (165.62, -40.12), "Frame.001", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (42.71, -95.9), "Frame.001", (("Vector", "Reroute.003", "Output"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (30.42, -47.9), "Frame.001", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Capture Attribute", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (39.64, -136.79), "Frame.001", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-981.54, 375.67), None, (("Vector", "Vector Math.005", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (-1105.65, 394.42), None, (("Vector", "Group", "Velocity"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (-1106.32, 359.18), None, (("Vector", "Group.001", "Velocity"), )),
            "Warning": ("GeometryNodeWarning", (1170.46, -64.87), "Frame", (("Message", "Join Strings", "String"), ("Show", "Compare.001", "Result"), )),
        }