from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives


class SPFindInflexionCurvatureMaxima(CustomGeometryGroup):
    _name = "SP - Find Inflexion Curvature Maxima"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_find_inflexion_curvature_maxima", "show_modifier_manage_panel": False}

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
        with g.Frame("Derivatives of curvature"):
            vector_math = sp_segment_derivatives.o.velocity.dot(sp_segment_derivatives.o.velocity).props(hide=True)
            reroute_5 = g.Reroute(input=vector_math).props(label="U", width=19.0)
            math_1 = (reroute_5.o.output * reroute_5).props(hide=True)
            reroute_6 = g.Reroute(input=(reroute_5.o.output * math_1).props(hide=True)).props(label="D", width=19.0)
            math_2 = (reroute_6.o.output * reroute_6).props(label="D²", hide=True)
            vector_math_1 = sp_segment_derivatives.o.velocity.dot(sp_segment_derivatives.o.acceleration).props(hide=True)
            reroute_7 = g.Reroute(input=vector_math_1).props(label="v.a", width=19.0)
            reroute_8 = g.Reroute(input=(math_1 * reroute_7).props(hide=True) * 6.0).props(label="D'", width=19.0)
            vector_math_2 = sp_segment_derivatives.o.acceleration.dot(sp_segment_derivatives.o.acceleration).props(hide=True)
            math_3 = (vector_math_2 + sp_segment_derivatives.o.velocity.dot(sp_segment_derivatives.o.jerk).props(hide=True)).props(hide=True)
            math_4 = ((reroute_7.o.output * reroute_7).props(hide=True) * reroute_5).props(hide=True) * 12.0 + (math_1 * math_3).props(hide=True) * 6.0
            reroute_9 = g.Reroute(input=math_4).props(label="D''", width=19.0)
            vector_math_3 = sp_segment_derivatives.o.velocity.cross(sp_segment_derivatives.o.acceleration).props(hide=True)
            vector_math_4 = vector_math_3.dot(sp_segment_derivatives.o.velocity.dot(sp_segment_derivatives.o.snap).props(hide=True)).props(hide=True)
            reroute_10 = g.Reroute(input=vector_math_3.dot(vector_math_3).props(hide=True)).props(label="N", width=19.0)
            vector_math_5 = sp_segment_derivatives.o.velocity.cross(sp_segment_derivatives.o.jerk).props(hide=True)
            reroute_11 = g.Reroute(input=(vector_math_3.dot(vector_math_5).props(hide=True) * 2.0).props(label="*2", hide=True)).props(label="N'", width=19.0)
            with g.Frame("F"):
                math_5 = ((reroute_11.o.output * reroute_6).props(hide=True) - (reroute_10.o.output * reroute_8).props(hide=True)).props(hide=True)
                math_6 = (math_5 / math_2).props(hide=True)
            vector_math_6 = sp_segment_derivatives.o.acceleration.cross(sp_segment_derivatives.o.jerk).props(hide=True)
            math_7 = vector_math_5.dot(vector_math_5).props(hide=True) + vector_math_3.dot(vector_math_6).props(hide=True)
            reroute_12 = g.Reroute(input=((math_7 + vector_math_4) * 2.0).props(label="*2", hide=True)).props(label="N''", width=19.0)
            with g.Frame("F'"):
                math_8 = (reroute_10.o.output * (reroute_6.o.output * reroute_9).props(hide=True)).props(hide=True)
                math_9 = (((reroute_8.o.output * reroute_8).props(hide=True) * reroute_10).props(hide=True) * 2.0).props(label="*2", hide=True)
                math_10 = (((reroute_6.o.output * reroute_8).props(hide=True) * reroute_11).props(hide=True) * 2.0).props(label="*2", hide=True)
                math_11 = (((reroute_12.o.output * math_2).props(hide=True) - math_8).props(hide=True) - math_10).props(hide=True)
                math_12 = ((math_11 + math_9).props(hide=True) / (math_2 * reroute_6).props(hide=True)).props(hide=True)
            math_13 = math_6 / math_12
        math_14 = (reroute.o.output - math_13).props(width=152.55)
        with g.Frame():
            clamp = math_14.clamp(reroute_4, reroute_3).props(width=100.0)
            math_15 = (clamp - reroute).props(width=100.0, hide=True)
        capture = g.CaptureAttribute.point(geometry=points_2.current)
        value = capture.items.float(clamp, "Value")
        output = capture.items.float(math_15, "Output")
        capture.o.geometry >> points_2.next
        value.output >> parameter_guess.next
        output.output >> marching_step.next
        with g.Frame("Tolerence check"):
            compare = (abs(marching_step.result).props(hide=True) < (10.0 ** reroute_1).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(points_2.result, attribute=(~compare).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            join_strings = g.JoinStrings((g.ValueToString.integer(attribute_statistic.o.sum), g.String("Points Did not Achieved Tolerance")), delimiter=" ")
            _warning = g.Warning.warning(attribute_statistic.o.sum > 0.0, join_strings)
        reroute_13 = g.Reroute(input=points_2.result).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.float(reroute_13, parameter_guess.result, g.Index())

        reroute_13 >> points_1
        sample_index_1 >> parameter
        compare >> achieved_tolerance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (607.86, -148.43), "Frame", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Repeat Output", "Points"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (371.12, -217.81), "Frame", (("Boolean", "Compare", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (2313.91, -55.08), None, (("Geometry", "Repeat Input", "Points"), ("Output", "Math.004", "Value"), ("Value", "Clamp", "Result"), )),
            "Clamp": ("ShaderNodeClamp", (30.07, -29.96), "Frame.005", (("Max", "Reroute.007", "Output"), ("Min", "Reroute.009", "Output"), ("Value", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (207.36, -78.98), "Frame", (("A", "Math.005", "Value"), ("B", "Math.007", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (806.56, -69.31), "Frame", (("A", "Attribute Statistic", "Sum"), )),
            "Frame": ("NodeFrame", (2690.47, -363.88), None, ()),
            "Frame.001": ("NodeFrame", (-1113.35, 1021.62), None, ()),
            "Frame.004": ("NodeFrame", (1479.18, -36.04), "Frame.001", ()),
            "Frame.005": ("NodeFrame", (1968.35, -21.18), None, ()),
            "Frame.006": ("NodeFrame", (1486.59, -265.27), "Frame.001", ()),
            "Group": ("GeometryNodeGroup", (-1561.78, 632.03), None, (("Control Geom", "Group Input", "CP"), ("Parameter", "Sample Index", "Value"), ("Parameter Support", "Group Input", "Points"), ("Segment Info", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2806.52, 46.62), None, ()),
            "Group Output": ("NodeGroupOutput", (3870.74, -67.74), None, (("Achieved Tolerance", "Compare", "Result"), ("Parameter", "Sample Index.004", "Value"), ("Points", "Reroute.017", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (-1759.88, 37.39), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (3424.79, -264.03), None, ()),
            "Join Strings": ("GeometryNodeStringJoin", (1017.85, -187.86), "Frame", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (662.74, -524.32), "Frame.001", (("Value", "Math.003", "Value"), )),
            "Math.001": ("ShaderNodeMath", (1796.18, 26.35), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (2661.33, -285.4), "Frame.001", (("Value", "Math.027", "Value"), ("Value#1", "Math.029", "Value"), )),
            "Math.003": ("ShaderNodeMath", (500.69, -653.19), "Frame.001", (("Value", "Math.044", "Value"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.004": ("ShaderNodeMath", (160.07, -178.39), "Frame.005", (("Value", "Clamp", "Result"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.005": ("ShaderNodeMath", (35.76, -40.24), "Frame", (("Value", "Repeat Output", "Marching step"), )),
            "Math.006": ("ShaderNodeMath", (29.96, -40.24), "Frame.004", (("Value", "Reroute.012", "Output"), ("Value#1", "Reroute.013", "Output"), )),
            "Math.007": ("ShaderNodeMath", (30.12, -86.28), "Frame", (("Value#1", "Reroute.002", "Output"), )),
            "Math.008": ("ShaderNodeMath", (214.27, -73.95), "Frame.004", (("Value", "Math.006", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.009": ("ShaderNodeMath", (37.35, -98.54), "Frame.004", (("Value", "Reroute.014", "Output"), ("Value#1", "Reroute.016", "Output"), )),
            "Math.010": ("ShaderNodeMath", (655.51, -713.05), "Frame.001", (("Value", "Math.011", "Value"), )),
            "Math.011": ("ShaderNodeMath", (422.12, -758.43), "Frame.001", (("Value", "Math.045", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.012": ("ShaderNodeMath", (908.8, -798.62), "Frame.001", (("Value", "Math.010", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.013": ("ShaderNodeMath", (677.86, -898.49), "Frame.001", (("Value", "Math.014", "Value"), )),
            "Math.014": ("ShaderNodeMath", (514.82, -924.14), "Frame.001", (("Value", "Math.044", "Value"), ("Value#1", "Math.015", "Value"), )),
            "Math.015": ("ShaderNodeMath", (196.8, -843.59), "Frame.001", (("Value", "Vector Math.023", "Value"), ("Value#1", "Vector Math.024", "Value"), )),
            "Math.016": ("ShaderNodeMath", (464.63, -178.22), "Frame.001", (("Value", "Vector Math.001", "Value"), ("Value#1", "Vector Math", "Value"), )),
            "Math.017": ("ShaderNodeMath", (671.63, -247.99), "Frame.001", (("Value", "Math.016", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.027": ("ShaderNodeMath", (412.25, -124.71), "Frame.004", (("Value", "Math.008", "Value"), ("Value#1", "Math.028", "Value"), )),
            "Math.028": ("ShaderNodeMath", (1369.5, -234.64), "Frame.001", (("Value", "Reroute.013", "Output"), ("Value#1", "Reroute.013", "Output"), )),
            "Math.029": ("ShaderNodeMath", (945.24, -156.43), "Frame.006", (("Value", "Math.036", "Value"), ("Value#1", "Math.031", "Value"), )),
            "Math.030": ("ShaderNodeMath", (192.61, -40.2), "Frame.006", (("Value", "Reroute.018", "Output"), ("Value#1", "Math.028", "Value"), )),
            "Math.031": ("ShaderNodeMath", (216.46, -340.71), "Frame.006", (("Value", "Math.028", "Value"), ("Value#1", "Reroute.013", "Output"), )),
            "Math.032": ("ShaderNodeMath", (380.5, -58.97), "Frame.006", (("Value", "Math.030", "Value"), ("Value#1", "Math.033", "Value"), )),
            "Math.033": ("ShaderNodeMath", (192.26, -87.4), "Frame.006", (("Value", "Reroute.014", "Output"), ("Value#1", "Math.034", "Value"), )),
            "Math.034": ("ShaderNodeMath", (30.02, -97.05), "Frame.006", (("Value", "Reroute.013", "Output"), ("Value#1", "Reroute.019", "Output"), )),
            "Math.035": ("ShaderNodeMath", (586.79, -75.1), "Frame.006", (("Value", "Math.032", "Value"), ("Value#1", "Math.037", "Value"), )),
            "Math.036": ("ShaderNodeMath", (784.67, -120.47), "Frame.006", (("Value", "Math.035", "Value"), ("Value#1", "Math.040", "Value"), )),
            "Math.037": ("ShaderNodeMath", (402.35, -150.25), "Frame.006", (("Value", "Math.038", "Value"), )),
            "Math.038": ("ShaderNodeMath", (239.95, -161.2), "Frame.006", (("Value", "Math.039", "Value"), ("Value#1", "Reroute.012", "Output"), )),
            "Math.039": ("ShaderNodeMath", (62.44, -159.88), "Frame.006", (("Value", "Reroute.013", "Output"), ("Value#1", "Reroute.016", "Output"), )),
            "Math.040": ("ShaderNodeMath", (596.29, -191.02), "Frame.006", (("Value", "Math.042", "Value"), )),
            "Math.041": ("ShaderNodeMath", (913.69, -202.78), "Frame.001", (("Value", "Vector Math.027", "Value"), )),
            "Math.042": ("ShaderNodeMath", (394.44, -241.42), "Frame.006", (("Value", "Math.043", "Value"), ("Value#1", "Reroute.014", "Output"), )),
            "Math.043": ("ShaderNodeMath", (205.1, -251.94), "Frame.006", (("Value", "Reroute.016", "Output"), ("Value#1", "Reroute.016", "Output"), )),
            "Math.044": ("ShaderNodeMath", (314.42, -601.2), "Frame.001", (("Value", "Reroute.015", "Output"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.045": ("ShaderNodeMath", (259.86, -703.79), "Frame.001", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.046": ("ShaderNodeMath", (492.58, -490.73), "Frame.001", (("Value", "Reroute.015", "Output"), ("Value#1", "Math.044", "Value"), )),
            "Math.047": ("ShaderNodeMath", (1000.47, -282.35), "Frame.001", (("Value", "Math.017", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-2132.6, -81.2), None, (("Iterations", "Group Input", "Iterations"), ("Parameter Guess", "Group Input", "Initial Guess"), ("Points", "Group Input", "Points"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (2513.5, -74.56), None, (("Marching step", "Capture Attribute.001", "Output"), ("Parameter Guess", "Capture Attribute.001", "Value"), ("Points", "Capture Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (-1624.93, -216.26), None, (("Input", "Repeat Input", "Parameter Guess"), )),
            "Reroute.001": ("NodeReroute", (1280.51, -206.2), None, (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (-1840.32, -513.26), None, (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.003": ("NodeReroute", (219.67, -633.1), "Frame.001", (("Input", "Vector Math.022", "Value"), )),
            "Reroute.004": ("NodeReroute", (-2210.99, 344.63), None, (("Input", "Group Input", "Segment Info"), )),
            "Reroute.007": ("NodeReroute", (-1624.93, -192.25), None, (("Input", "Separate Bundle", "Max Parameter"), )),
            "Reroute.009": ("NodeReroute", (-1624.93, -168.23), None, (("Input", "Separate Bundle", "Min Parameter"), )),
            "Reroute.012": ("NodeReroute", (1244.62, -198.17), "Frame.001", (("Input", "Math.041", "Value"), )),
            "Reroute.013": ("NodeReroute", (1244.79, -321.75), "Frame.001", (("Input", "Math.046", "Value"), )),
            "Reroute.014": ("NodeReroute", (1244.69, -162.21), "Frame.001", (("Input", "Vector Math.026", "Value"), )),
            "Reroute.015": ("NodeReroute", (239.5, -581.15), "Frame.001", (("Input", "Vector Math.021", "Value"), )),
            "Reroute.016": ("NodeReroute", (1248.31, -368.5), "Frame.001", (("Input", "Math", "Value"), )),
            "Reroute.017": ("NodeReroute", (3425.88, -106.72), None, (("Input", "Repeat Output", "Points"), )),
            "Reroute.018": ("NodeReroute", (1245.33, -232.3), "Frame.001", (("Input", "Math.047", "Value"), )),
            "Reroute.019": ("NodeReroute", (1246.18, -409.02), "Frame.001", (("Input", "Math.012", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1755.82, 82.79), None, (("Geometry", "Repeat Input", "Points"), ("Index", "Index.002", "Index"), ("Value", "Repeat Input", "Parameter Guess"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (3631.12, -124.01), None, (("Geometry", "Reroute.017", "Output"), ("Index", "Index.004", "Index"), ("Value", "Repeat Output", "Parameter Guess"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-2083.84, 151.89), None, (("Bundle", "Reroute.004", "Output"), )),
            "String": ("FunctionNodeInputString", (811.59, -379.66), "Frame", ()),
            "Value to String": ("FunctionNodeValueToString", (815.78, -227.65), "Frame", (("Value", "Attribute Statistic", "Sum"), )),
            "Vector Math": ("ShaderNodeVectorMath", (270.61, -298.99), "Frame.001", (("Vector", "Vector Math.025", "Vector"), ("Vector#1", "Vector Math.029", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (279.32, -252.42), "Frame.001", (("Vector", "Vector Math.028", "Vector"), ("Vector#1", "Vector Math.028", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (108.51, -400.18), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Group", "Snap"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (273.21, -393.2), "Frame.001", (("Vector", "Vector Math.025", "Vector"), ("Vector#1", "Vector Math.002", "Value"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (34.52, -569.15), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Group", "Velocity"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (30.25, -616.07), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Group", "Acceleration"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (37.49, -803.48), "Frame.001", (("Vector", "Group", "Acceleration"), ("Vector#1", "Group", "Acceleration"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (31.12, -842.89), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Group", "Jerk"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (95.75, -200.88), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Group", "Acceleration"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (269.5, -104.94), "Frame.001", (("Vector", "Vector Math.025", "Vector"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (264.63, -147.52), "Frame.001", (("Vector", "Vector Math.025", "Vector"), ("Vector#1", "Vector Math.028", "Vector"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (95.14, -247.11), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Group", "Jerk"), )),
            "Vector Math.029": ("ShaderNodeVectorMath", (101.92, -303.37), "Frame.001", (("Vector", "Group", "Acceleration"), ("Vector#1", "Group", "Jerk"), )),
            "Warning": ("GeometryNodeWarning", (1170.45, -64.97), "Frame", (("Message", "Join Strings", "String"), ("Show", "Compare.001", "Result"), )),
        }