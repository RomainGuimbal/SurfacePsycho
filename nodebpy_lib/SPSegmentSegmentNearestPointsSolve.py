from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.utils.math_utils.SPInvert2x2Matrix import SPInvert2x2Matrix
from nodebpy_lib.utils.math_utils.SPMultiplyMatrix2x21x2 import SPMultiplyMatrix2x21x2


class SPSegmentSegmentNearestPointsSolve(CustomGeometryGroup):
    _name = "SP -  Segment-Segment Nearest Points [Solve]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 280}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry_1 = tree.inputs.geometry("Geometry 1")
        initial_guess_1 = tree.inputs.float("Initial Guess 1", 0.5)
        segment_info_1 = tree.inputs.bundle("Segment Info 1")
        geometry_2 = tree.inputs.geometry("Geometry 2")
        initial_guess_2 = tree.inputs.float("Initial Guess 2", 0.5)
        segment_info_2 = tree.inputs.bundle("Segment Info 2")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        sample_support = tree.inputs.geometry("Sample Support", description="Geometry to evaluate the given fields and store the resulting attributes on. All geometry types except volumes are supported")
        factor_guess_1 = tree.outputs.float("Factor Guess 1")
        factor_guess_2 = tree.outputs.float("Factor Guess 2")
        _achieved_tolerance_1 = tree.outputs.boolean("Achieved Tolerance 1")
        _achieved_tolerance_2 = tree.outputs.boolean("Achieved Tolerance 2")

        capture = g.CaptureAttribute.point(geometry=sample_support)
        initial_guess = capture.items.vector(g.CombineXYZ(x=initial_guess_1, y=initial_guess_2).props(hide=True, hide_inputs=["Z"]), "Initial Guess")
        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 1
        points = repeat_zone.items.geometry(capture.o.geometry, "Points")
        guess_parameters = repeat_zone.items.vector(initial_guess.output, " Guess Parameters")
        vector = repeat_zone.items.vector(name="Vector")
        reroute = g.Reroute(input=g.Reroute(input=tolerance_exponent).props(width=19.0).o.output).props(width=19.0)
        _reroute_1 = g.Reroute().props(width=19.0)
        sample_index = g.SampleIndex.point.vector(points.current, guess_parameters.current, g.Index().props(hide=True)).props(hide=True)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": geometry_2, "Parameter Support": points.current}, Parameter=sample_index.o.value.y, **{"[0,1] Range": False, "Segment Info": segment_info_2}).props(width=352.96)
        sp_segment_derivatives_1 = SPSegmentDerivatives(**{"Control Geom": geometry_1, "Parameter Support": points.current}, Parameter=sample_index.o.value.x, **{"[0,1] Range": False, "Segment Info": segment_info_1}).props(width=352.96)
        reroute_2 = g.Reroute(input=sp_segment_derivatives_1.o.acceleration).props(width=19.0)
        reroute_3 = g.Reroute(input=sp_segment_derivatives_1.o.velocity).props(width=19.0)
        reroute_4 = g.Reroute(input=sp_segment_derivatives.o.acceleration).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_segment_derivatives.o.velocity).props(width=19.0)
        vector_math = (sp_segment_derivatives_1.o.position - sp_segment_derivatives.o.position).props(label="w", hide=True)
        with g.Frame("Jacobian"):
            reroute_6 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_7 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=vector_math).props(width=19.0)
            math_1 = (reroute_6.o.output.dot(reroute_6).props(hide=True) + reroute_8.o.output.dot(reroute_2).props(hide=True)).props(hide=True)
            math_2 = (reroute_8.o.output.dot(reroute_4).props(hide=True) - reroute_7.o.output.dot(reroute_7).props(hide=True)).props(hide=True)
            vector_math_1 = sp_segment_derivatives_1.o.velocity.dot(reroute_5).props(hide=True)
            math_3 = (vector_math_1 - 0.5).props(width=100.0, hide=True)
            with g.Frame():
                reroute_9 = g.Reroute(input=math_1).props(label="fu", width=19.0)
                reroute_10 = g.Reroute(input=math_2).props(label="gv", width=19.0)
                reroute_11 = g.Reroute(input=math_3).props(label="fv", width=19.0)
                reroute_12 = g.Reroute(input=vector_math_1).props(label="gu", width=19.0)
        with g.Frame("Constraint"):
            reroute_13 = g.Reroute(input=vector_math).props(width=19.0)
            math_4 = (0.0 - reroute_13.o.output.dot(reroute_3).props(hide=True)).props(width=100.0, hide=True)
            math_5 = (0.0 - reroute_13.o.output.dot(reroute_5).props(hide=True)).props(width=100.0, hide=True)
        with g.Frame("Compute delta"):
            sp_invert_2x2_matrix = SPInvert2x2Matrix(a=reroute_9, b=reroute_11, c=reroute_12, d=reroute_10).props(width=209.18)
            sp_multiply_matrix_2x2_1x2 = SPMultiplyMatrix2x21x2(a=sp_invert_2x2_matrix.o.a, b=sp_invert_2x2_matrix.o.b, c=sp_invert_2x2_matrix.o.c, d=sp_invert_2x2_matrix.o.d, x=math_4, y=math_5).props(width=268.17)
        combine_xyz = g.CombineXYZ(x=sp_multiply_matrix_2x2_1x2.o.a, y=sp_multiply_matrix_2x2_1x2.o.b).props(hide_inputs=["Z"])
        capture_1 = g.CaptureAttribute.point(geometry=points.current)
        guess = capture_1.items.vector((combine_xyz.o.vector + guess_parameters.current).props(hide=True), "Guess")
        capture_1.o.geometry >> points.next
        guess.output >> guess_parameters.next
        combine_xyz >> vector.next
        with g.Frame("Tolerence check (parametric space)"):
            math_6 = (10.0 ** reroute).props(hide=True)
            boolean_math = ((vector.result.x < math_6).props(hide=True) | (vector.result.y < math_6).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(points.result, attribute=(~boolean_math).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            join_strings = g.JoinStrings((g.ValueToString.integer(attribute_statistic.o.sum), g.String("Points Did not Achieved Tolerance")), delimiter=" ")
            _warning = g.Warning.warning(attribute_statistic.o.sum > 0.0, join_strings)
        sample_index_1 = g.SampleIndex.point.vector(points.result, guess_parameters.result, g.Index()).props(hide=True)

        sample_index_1.o.value.x >> factor_guess_1
        sample_index_1.o.value.y >> factor_guess_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (719.49, -119.44), "Frame.001", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Repeat Output.001", "Points"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (550.44, -240.08), "Frame.001", (("Boolean", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (380.0, -237.2), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Capture Attribute.003": ("GeometryNodeCaptureAttribute", (-2204.85, -685.6), None, (("Geometry", "Group Input", "Sample Support"), ("Initial Guess", "Combine XYZ", "Vector"), )),
            "Capture Attribute.004": ("GeometryNodeCaptureAttribute", (969.29, -729.02), None, (("Geometry", "Repeat Input.001", "Points"), ("Guess", "Vector Math.010", "Vector"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-2380.41, -774.1), None, (("X", "Group Input", "Initial Guess 1"), ("Y", "Group Input", "Initial Guess 2"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (581.51, -698.01), None, (("X", "Group.005", "a"), ("Y", "Group.005", "b"), )),
            "Compare": ("FunctionNodeCompare", (213.29, -224.96), "Frame.001", (("A", "Separate XYZ.002", "X"), ("B", "Math.008", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (211.12, -267.83), "Frame.001", (("A", "Separate XYZ.002", "Y"), ("B", "Math.008", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (927.33, -40.33), "Frame.001", (("A", "Attribute Statistic", "Sum"), )),
            "Frame.001": ("NodeFrame", (967.24, -1036.02), None, ()),
            "Frame.004": ("NodeFrame", (-800.86, -429.8), None, ()),
            "Frame.006": ("NodeFrame", (469.41, -69.06), "Frame.004", ()),
            "Frame.007": ("NodeFrame", (-37.59, -636.96), None, ()),
            "Frame.008": ("NodeFrame", (-728.79, -277.06), None, ()),
            "Group": ("GeometryNodeGroup", (-1456.96, -395.86), None, (("Control Geom", "Group Input", "Geometry 2"), ("Parameter", "Separate XYZ", "Y"), ("Parameter Support", "Repeat Input.001", "Points"), ("Segment Info", "Group Input", "Segment Info 2"), )),
            "Group Input": ("NodeGroupInput", (-2849.12, -496.48), None, ()),
            "Group Output": ("NodeGroupOutput", (1907.36, -694.82), None, (("Factor Guess 1", "Separate XYZ.001", "X"), ("Factor Guess 2", "Separate XYZ.001", "Y"), )),
            "Group.003": ("GeometryNodeGroup", (-1458.48, -79.11), None, (("Control Geom", "Group Input", "Geometry 1"), ("Parameter", "Separate XYZ", "X"), ("Parameter Support", "Repeat Input.001", "Points"), ("Segment Info", "Group Input", "Segment Info 1"), )),
            "Group.005": ("GeometryNodeGroup", (280.15, -71.92), "Frame.007", (("a", "Group.006", "a"), ("b", "Group.006", "b"), ("c", "Group.006", "c"), ("d", "Group.006", "d"), ("x", "Math.006", "Value"), ("y", "Math.009", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (30.09, -56.09), "Frame.007", (("a", "Reroute.026", "Output"), ("b", "Reroute.028", "Output"), ("c", "Reroute.029", "Output"), ("d", "Reroute.027", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (-2009.9, -928.48), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (1469.73, -780.15), None, ()),
            "Join Strings": ("GeometryNodeStringJoin", (1129.48, -158.87), "Frame.001", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (245.0, -68.97), "Frame.004", (("Value", "Vector Math.007", "Value"), ("Value#1", "Vector Math", "Value"), )),
            "Math.001": ("ShaderNodeMath", (242.18, -140.86), "Frame.004", (("Value", "Vector Math.001", "Value"), ("Value#1", "Vector Math.009", "Value"), )),
            "Math.006": ("ShaderNodeMath", (251.41, -40.15), "Frame.008", (("Value#1", "Vector Math.005", "Value"), )),
            "Math.008": ("ShaderNodeMath", (30.43, -252.01), "Frame.001", (("Value#1", "Reroute", "Output"), )),
            "Math.009": ("ShaderNodeMath", (249.69, -82.92), "Frame.008", (("Value#1", "Vector Math.006", "Value"), )),
            "Math.010": ("ShaderNodeMath", (236.18, -178.93), "Frame.004", (("Value", "Vector Math.011", "Value"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (-2003.12, -670.98), None, ((" Guess Parameters", "Capture Attribute.003", "Initial Guess"), ("Iterations", "Group Input", "Iterations"), ("Points", "Capture Attribute.003", "Geometry"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1197.11, -705.68), None, ((" Guess Parameters", "Capture Attribute.004", "Guess"), ("Points", "Capture Attribute.004", "Geometry"), ("Vector", "Combine XYZ.001", "Vector"), )),
            "Reroute": ("NodeReroute", (62.66, -1455.35), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.001": ("NodeReroute", (-971.7, -208.87), None, (("Input", "Group.003", "Acceleration"), )),
            "Reroute.002": ("NodeReroute", (-971.7, -177.25), None, (("Input", "Group.003", "Velocity"), )),
            "Reroute.005": ("NodeReroute", (-971.7, -506.51), None, (("Input", "Group", "Acceleration"), )),
            "Reroute.006": ("NodeReroute", (-971.7, -480.38), None, (("Input", "Group", "Velocity"), )),
            "Reroute.007": ("NodeReroute", (35.21, -96.65), "Frame.004", (("Input", "Vector Math.004", "Vector"), )),
            "Reroute.010": ("NodeReroute", (35.21, -61.66), "Frame.008", (("Input", "Vector Math.004", "Vector"), )),
            "Reroute.011": ("NodeReroute", (-2150.07, -1358.47), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.026": ("NodeReroute", (35.21, -35.21), "Frame.006", (("Input", "Math", "Value"), )),
            "Reroute.027": ("NodeReroute", (35.21, -136.88), "Frame.006", (("Input", "Math.001", "Value"), )),
            "Reroute.028": ("NodeReroute", (35.21, -69.1), "Frame.006", (("Input", "Math.010", "Value"), )),
            "Reroute.029": ("NodeReroute", (35.21, -102.99), "Frame.006", (("Input", "Vector Math.011", "Value"), )),
            "Reroute.030": ("NodeReroute", (-2913.63, -2831.42), None, ()),
            "Reroute.038": ("NodeReroute", (53.61, -41.06), "Frame.004", (("Input", "Reroute.002", "Output"), )),
            "Reroute.039": ("NodeReroute", (39.41, -131.09), "Frame.004", (("Input", "Reroute.006", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-1818.53, -828.48), None, (("Geometry", "Repeat Input.001", "Points"), ("Index", "Index.002", "Index"), ("Value", "Repeat Input.001", " Guess Parameters"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1474.43, -735.95), None, (("Geometry", "Repeat Output.001", "Points"), ("Index", "Index.004", "Index"), ("Value", "Repeat Output.001", " Guess Parameters"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-1637.3, -512.42), None, (("Vector", "Sample Index.002", "Value"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (1681.33, -718.77), None, (("Vector", "Sample Index.004", "Value"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (225.95, -102.19), "Frame.001", (("Vector", "Repeat Output.001", "Vector"), )),
            "String": ("FunctionNodeInputString", (920.44, -361.59), "Frame.001", ()),
            "Value to String": ("FunctionNodeValueToString", (927.41, -198.66), "Frame.001", (("Value", "Attribute Statistic", "Sum"), )),
            "Vector Math": ("ShaderNodeVectorMath", (69.9, -85.97), "Frame.004", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (67.08, -157.87), "Frame.004", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-1044.04, -325.88), None, (("Vector", "Group.003", "Position"), ("Vector#1", "Group", "Position"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (74.24, -43.94), "Frame.008", (("Vector", "Reroute.010", "Output"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (70.83, -80.02), "Frame.008", (("Vector", "Reroute.010", "Output"), ("Vector#1", "Reroute.006", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (72.02, -53.26), "Frame.004", (("Vector", "Reroute.038", "Output"), ("Vector#1", "Reroute.038", "Output"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (69.2, -125.16), "Frame.004", (("Vector", "Reroute.039", "Output"), ("Vector#1", "Reroute.039", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (770.18, -863.55), None, (("Vector", "Combine XYZ.001", "Vector"), ("Vector#1", "Repeat Input.001", " Guess Parameters"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (48.36, -217.49), "Frame.004", (("Vector", "Group.003", "Velocity"), ("Vector#1", "Reroute.006", "Output"), )),
            "Warning": ("GeometryNodeWarning", (1282.08, -35.99), "Frame.001", (("Message", "Join Strings", "String"), ("Show", "Compare.003", "Result"), )),
        }