from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives


class SPNearestPointsOnSegmentNewton(CustomGeometryGroup):
    _name = "SP - Nearest Points on Segment [Newton]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_nearest_points_on_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -5, min_value=-10, max_value=10, structure_type="SINGLE", force_non_field=True)
        initial_guess = tree.inputs.float("Initial Guess", 0.0)
        with tree.inputs.panel("Target"):
            segment_cp = tree.inputs.geometry("Segment CP")
            segment_info = tree.inputs.bundle("Segment Info")
        points_1 = tree.outputs.geometry("Points")
        parameter = tree.outputs.float("Parameter")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance", description="Per  Vertex")

        with g.Frame():
            sample_index = g.SampleIndex.point.vector(points, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
        reroute = g.Reroute(input=tolerence_exponent).props(width=19.0)
        reroute_1 = g.Reroute(input=segment_info).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=points)
        value = capture.items.vector(sample_index, "Value")
        initial_guess_1 = capture.items.float(initial_guess, "Initial Guess")
        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 1
        points_2 = repeat_zone.items.geometry(capture.o.geometry, "Points")
        parameter_guess = repeat_zone.items.float(initial_guess_1.output, "Parameter Guess")
        marching_step = repeat_zone.items.float(name="Marching step")
        reroute_2 = g.Reroute(input=g.Reroute(input=parameter_guess.current).props(width=19.0).o.output).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.float(points_2.current, parameter_guess.current, g.Index().props(hide=True)).props(hide=True)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": segment_cp, "Parameter Support": capture.o.geometry}, Parameter=sample_index_1, **{"[0,1] Range": False, "Segment Info": reroute_1}).props(width=352.96)
        reroute_3 = g.Reroute(input=sp_segment_derivatives.o.acceleration).props(width=19.0)
        reroute_4 = g.Reroute(input=sp_segment_derivatives.o.velocity).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_segment_derivatives.o.position).props(width=19.0)
        separate_bundle = g.SeparateBundle(reroute_1)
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
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        reroute_6 = g.Reroute(input=max_parameter.output).props(width=19.0)
        reroute_7 = g.Reroute(input=min_parameter.output).props(width=19.0)
        with g.Frame("NEWTON STEP : C'.(C-P) / (C''.(C-P) + C'.C')"):
            vector_math = (reroute_5.o.output - value.output).props(width=100.0, hide=True)
            math_1 = (reroute_3.o.output.dot(vector_math).props(width=100.0, hide=True) + reroute_4.o.output.dot(reroute_4).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            math_2 = (reroute_4.o.output.dot(vector_math).props(width=100.0, hide=True) / math_1).props(hide=True)
        math_3 = (reroute_2.o.output - math_2).props(width=152.55)
        with g.Frame():
            clamp = math_3.clamp(reroute_7, reroute_6).props(width=100.0)
            math_4 = (clamp - reroute_2).props(width=100.0, hide=True)
        capture_1 = g.CaptureAttribute.point(geometry=points_2.current)
        value_1 = capture_1.items.float(clamp, "Value")
        output = capture_1.items.float(math_4, "Output")
        capture_1.o.geometry >> points_2.next
        value_1.output >> parameter_guess.next
        output.output >> marching_step.next
        with g.Frame("Tolerence check"):
            compare = (abs(marching_step.result).props(hide=True) < (10.0 ** reroute).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(points_2.result, attribute=(~compare).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            join_strings = g.JoinStrings((g.ValueToString.integer(attribute_statistic.o.sum), g.String("Points Did not Achieved Tolerance")), delimiter=" ")
            _warning = g.Warning.warning(attribute_statistic.o.sum > 0.0, join_strings)
        reroute_8 = g.Reroute(input=points_2.result).props(width=19.0)
        sample_index_2 = g.SampleIndex.point.float(reroute_8, parameter_guess.result, g.Index()).props(hide=True)

        reroute_8 >> points_1
        sample_index_2 >> parameter
        compare >> achieved_tolerance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (646.05, -119.48), "Frame", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Repeat Output", "Points"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (477.0, -240.11), "Frame", (("Boolean", "Compare", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-2334.68, -2.78), None, (("Geometry", "Group Input", "Points"), ("Initial Guess", "Group Input", "Initial Guess"), ("Value", "Sample Index.005", "Value"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (3.73, -35.83), None, (("Geometry", "Repeat Input", "Points"), ("Output", "Math.004", "Value"), ("Value", "Clamp", "Result"), )),
            "Clamp": ("ShaderNodeClamp", (30.24, -30.3), "Frame.005", (("Max", "Reroute.007", "Output"), ("Min", "Reroute.009", "Output"), ("Value", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (207.65, -139.91), "Frame", (("A", "Math.005", "Value"), ("B", "Math.007", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (853.89, -40.37), "Frame", (("A", "Attribute Statistic", "Sum"), )),
            "Frame": ("NodeFrame", (366.88, -330.32), None, ()),
            "Frame.001": ("NodeFrame", (-1144.06, 176.65), None, ()),
            "Frame.002": ("NodeFrame", (-2748.71, -240.3), None, ()),
            "Frame.005": ("NodeFrame", (-342.0, -1.59), None, ()),
            "Group": ("GeometryNodeGroup", (-1597.65, 351.44), None, (("Control Geom", "Group Input", "Segment CP"), ("Parameter", "Sample Index", "Value"), ("Parameter Support", "Capture Attribute", "Geometry"), ("Segment Info", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2804.74, 197.3), None, ()),
            "Group Output": ("NodeGroupOutput", (1387.0, -67.16), None, (("Achieved Tolerance", "Compare", "Result"), ("Parameter", "Sample Index.004", "Value"), ("Points", "Reroute.017", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (-1811.03, -7.77), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (30.12, -94.98), "Frame.002", ()),
            "Index.004": ("GeometryNodeInputIndex", (818.11, -153.24), None, ()),
            "Join Strings": ("GeometryNodeStringJoin", (1056.04, -158.91), "Frame", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (157.29, -129.2), "Frame.001", (("Value", "Vector Math.001", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-562.5, 75.34), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (350.02, -96.61), "Frame.001", (("Value", "Vector Math", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (160.24, -178.73), "Frame.005", (("Value", "Clamp", "Result"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.005": ("ShaderNodeMath", (36.06, -101.17), "Frame", (("Value", "Repeat Output", "Marching step"), )),
            "Math.007": ("ShaderNodeMath", (30.41, -147.21), "Frame", (("Value#1", "Reroute.002", "Output"), )),
            "Position.002": ("GeometryNodeInputPosition", (31.05, -57.98), "Frame.002", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-2132.6, -81.2), None, (("Iterations", "Group Input", "Iterations"), ("Parameter Guess", "Capture Attribute", "Initial Guess"), ("Points", "Capture Attribute", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (203.32, -55.31), None, (("Marching step", "Capture Attribute.001", "Output"), ("Parameter Guess", "Capture Attribute.001", "Value"), ("Points", "Capture Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (-1624.93, -216.26), None, (("Input", "Repeat Input", "Parameter Guess"), )),
            "Reroute.001": ("NodeReroute", (-669.68, -197.92), None, (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (-1888.75, -428.89), None, (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.003": ("NodeReroute", (-1187.06, 193.23), None, (("Input", "Group", "Acceleration"), )),
            "Reroute.004": ("NodeReroute", (-1984.75, 72.59), None, (("Input", "Group Input", "Segment Info"), )),
            "Reroute.005": ("NodeReroute", (-1179.42, 225.33), None, (("Input", "Group", "Velocity"), )),
            "Reroute.006": ("NodeReroute", (-1171.77, 257.44), None, (("Input", "Group", "Position"), )),
            "Reroute.007": ("NodeReroute", (-1624.93, -192.25), None, (("Input", "Separate Bundle", "Max Parameter"), )),
            "Reroute.009": ("NodeReroute", (-1624.93, -168.23), None, (("Input", "Separate Bundle", "Min Parameter"), )),
            "Reroute.017": ("NodeReroute", (813.26, -86.78), None, (("Input", "Repeat Output", "Points"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1806.97, 37.63), None, (("Geometry", "Repeat Input", "Points"), ("Index", "Index.002", "Index"), ("Value", "Repeat Input", "Parameter Guess"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (822.81, -109.04), None, (("Geometry", "Reroute.017", "Output"), ("Index", "Index.004", "Index"), ("Value", "Repeat Output", "Parameter Guess"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (220.65, -38.98), "Frame.002", (("Geometry", "Group Input", "Points"), ("Index", "Index.003", "Index"), ("Value", "Position.002", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1840.55, -66.65), None, (("Bundle", "Reroute.004", "Output"), )),
            "String": ("FunctionNodeInputString", (847.0, -361.63), "Frame", ()),
            "Value to String": ("FunctionNodeValueToString", (853.97, -198.7), "Frame", (("Value", "Attribute Statistic", "Sum"), )),
            "Vector Math": ("ShaderNodeVectorMath", (165.16, -40.12), "Frame.001", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (42.25, -95.9), "Frame.001", (("Vector", "Reroute.003", "Output"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (29.96, -47.9), "Frame.001", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Capture Attribute", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (39.17, -136.79), "Frame.001", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Warning": ("GeometryNodeWarning", (1208.64, -36.03), "Frame", (("Message", "Join Strings", "String"), ("Show", "Compare.001", "Result"), )),
        }