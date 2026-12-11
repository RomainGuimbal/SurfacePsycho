from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives


class SPFindInflexionPoints(CustomGeometryGroup):
    _name = "SP - Find Inflexion Points"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_find_inflexion_points", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        initial_guess = tree.inputs.float("Initial Guess", 0.0)
        with tree.inputs.panel("Target Info"):
            cp = tree.inputs.geometry("CP")
            segment_info = tree.inputs.bundle("Segment Info")
        points_1 = tree.outputs.geometry("Points")
        parameter = tree.outputs.float("Parameter")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance", description="Per  Vertex")

        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 1
        points_2 = repeat_zone.items.geometry(points, "Points")
        parameter_guess = repeat_zone.items.float(initial_guess, "Parameter Guess")
        marching_step = repeat_zone.items.float(name="Marching step")
        reroute = g.Reroute(input=g.Reroute(input=parameter_guess.current).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=tolerence_exponent).props(width=19.0)
        reroute_2 = g.Reroute(input=segment_info).props(width=19.0)
        sample_index = g.SampleIndex.point.float(points_2.current, parameter_guess.current, g.Index().props(hide=True)).props(hide=True)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": cp, "Parameter Support": points}, Parameter=sample_index, **{"[0,1] Range": False, "Segment Info": reroute_2}).props(width=310.16)
        separate_bundle = g.SeparateBundle(reroute_2)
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
        reroute_3 = g.Reroute(input=max_parameter.output).props(width=19.0)
        reroute_4 = g.Reroute(input=min_parameter.output).props(width=19.0)
        with g.Frame("NEWTON STEP"):
            vector_math = sp_segment_derivatives.o.velocity.cross(sp_segment_derivatives.o.acceleration).props(hide=True)
            vector_math_1 = vector_math.dot(sp_segment_derivatives.o.velocity.cross(sp_segment_derivatives.o.jerk).props(hide=True)).props(hide=True)
            math_1 = vector_math.dot(vector_math).props(hide=True) / (vector_math_1 * 2.0).props(hide=True)
        math_2 = (reroute.o.output - math_1).props(width=152.55)
        with g.Frame():
            clamp = math_2.clamp(reroute_4, reroute_3).props(width=100.0)
            math_3 = (clamp - reroute).props(width=100.0, hide=True)
        capture = g.CaptureAttribute.point(geometry=points_2.current)
        value = capture.items.float(clamp, "Value")
        output = capture.items.float(math_3, "Output")
        capture.o.geometry >> points_2.next
        value.output >> parameter_guess.next
        output.output >> marching_step.next
        with g.Frame("Tolerence check"):
            compare = (abs(marching_step.result).props(hide=True) < (10.0 ** reroute_1).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(points_2.result, attribute=(~compare).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            join_strings = g.JoinStrings((g.ValueToString.integer(attribute_statistic.o.sum), g.String("Points Did not Achieved Tolerance")), delimiter=" ")
            _warning = g.Warning.warning(attribute_statistic.o.sum > 0.0, join_strings)
        reroute_5 = g.Reroute(input=points_2.result).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.float(reroute_5, parameter_guess.result, g.Index()).props(hide=True)

        reroute_5 >> points_1
        sample_index_1 >> parameter
        compare >> achieved_tolerance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (607.78, -148.25), "Frame", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Repeat Output", "Points"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (371.04, -217.64), "Frame", (("Boolean", "Compare", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (146.52, -45.4), None, (("Geometry", "Repeat Input", "Points"), ("Output", "Math.004", "Value"), ("Value", "Clamp", "Result"), )),
            "Clamp": ("ShaderNodeClamp", (30.18, -30.06), "Frame.005", (("Max", "Reroute.007", "Output"), ("Min", "Reroute.009", "Output"), ("Value", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (207.28, -78.81), "Frame", (("A", "Math.005", "Value"), ("B", "Math.007", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (806.48, -69.14), "Frame", (("A", "Attribute Statistic", "Sum"), )),
            "Frame": ("NodeFrame", (524.65, -339.53), None, ()),
            "Frame.001": ("NodeFrame", (-1193.82, 209.68), None, ()),
            "Frame.005": ("NodeFrame", (-199.06, -6.88), None, ()),
            "Group": ("GeometryNodeGroup", (-1649.68, 358.62), None, (("Control Geom", "Group Input", "CP"), ("Parameter", "Sample Index", "Value"), ("Parameter Support", "Group Input", "Points"), ("Segment Info", "Reroute.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2806.52, 46.62), None, ()),
            "Group Output": ("NodeGroupOutput", (1647.1, -48.11), None, (("Achieved Tolerance", "Compare", "Result"), ("Parameter", "Sample Index.004", "Value"), ("Points", "Reroute.017", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (-1872.85, 22.17), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (1258.88, -135.08), None, ()),
            "Join Strings": ("GeometryNodeStringJoin", (1017.77, -187.68), "Frame", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (559.08, -35.96), "Frame.001", (("Value", "Vector Math.001", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-369.06, 52.93), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Math", "Value"), )),
            "Math.003": ("ShaderNodeMath", (370.75, -158.2), "Frame.001", (("Value", "Vector Math.005", "Value"), )),
            "Math.004": ("ShaderNodeMath", (158.04, -180.34), "Frame.005", (("Value", "Clamp", "Result"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.005": ("ShaderNodeMath", (35.68, -40.06), "Frame", (("Value", "Repeat Output", "Marching step"), )),
            "Math.007": ("ShaderNodeMath", (30.04, -86.11), "Frame", (("Value#1", "Reroute.002", "Output"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-2130.6, -49.32), None, (("Iterations", "Group Input", "Iterations"), ("Parameter Guess", "Group Input", "Initial Guess"), ("Points", "Group Input", "Points"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (345.82, -67.73), None, (("Marching step", "Capture Attribute.001", "Output"), ("Parameter Guess", "Capture Attribute.001", "Value"), ("Points", "Capture Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (-1592.7, -206.25), None, (("Input", "Repeat Input", "Parameter Guess"), )),
            "Reroute.001": ("NodeReroute", (-529.14, -197.84), None, (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (-1918.28, -427.67), None, (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.003": ("NodeReroute", (-1982.9, 77.4), None, (("Input", "Group Input", "Segment Info"), )),
            "Reroute.007": ("NodeReroute", (-1592.36, -182.23), None, (("Input", "Separate Bundle", "Max Parameter"), )),
            "Reroute.009": ("NodeReroute", (-1592.01, -158.22), None, (("Input", "Separate Bundle", "Min Parameter"), )),
            "Reroute.017": ("NodeReroute", (1410.31, -84.97), None, (("Input", "Repeat Output", "Points"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1868.14, 67.51), None, (("Geometry", "Repeat Input", "Points"), ("Index", "Index.002", "Index"), ("Value", "Repeat Input", "Parameter Guess"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1465.22, -99.48), None, (("Geometry", "Reroute.017", "Output"), ("Index", "Index.004", "Index"), ("Value", "Repeat Output", "Parameter Guess"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1873.55, -34.15), None, (("Bundle", "Reroute.003", "Output"), )),
            "String": ("FunctionNodeInputString", (814.2, -342.77), "Frame", ()),
            "Value to String": ("FunctionNodeValueToString", (815.7, -227.47), "Frame", (("Value", "Attribute Statistic", "Sum"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (362.69, -117.6), "Frame.001", (("Vector", "Vector Math.028", "Vector"), ("Vector#1", "Vector Math.028", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (188.46, -174.02), "Frame.001", (("Vector", "Vector Math.028", "Vector"), ("Vector#1", "Vector Math.029", "Vector"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (31.63, -131.06), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Group", "Acceleration"), )),
            "Vector Math.029": ("ShaderNodeVectorMath", (30.38, -194.74), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Group", "Jerk"), )),
            "Warning": ("GeometryNodeWarning", (1170.36, -64.8), "Frame", (("Message", "Join Strings", "String"), ("Show", "Compare.001", "Result"), )),
        }