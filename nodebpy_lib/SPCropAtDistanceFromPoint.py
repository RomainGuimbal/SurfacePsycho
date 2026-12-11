from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives


class SPCropAtDistanceFromPoint(CustomGeometryGroup):
    _name = "SP - Crop at distance from Point "
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_crop_at_distance_from_point_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        parameter_support = tree.inputs.geometry("Parameter Support")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        initial_guess = tree.inputs.float("Initial Guess", 0.01)
        origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        distance_from_origin = tree.inputs.float("Distance from Origin", 0.5, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        with tree.inputs.panel("Target Info"):
            cp = tree.inputs.geometry("CP")
            segment_info = tree.inputs.bundle("Segment Info")
        points = tree.outputs.geometry("Points")
        parameter = tree.outputs.float("Parameter")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance", description="Per  Vertex")

        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 1
        points_1 = repeat_zone.items.geometry(parameter_support, "Points")
        parameter_guess = repeat_zone.items.float(initial_guess, "Parameter Guess")
        marching_step = repeat_zone.items.float(name="Marching step")
        reroute = g.Reroute(input=parameter_guess.current).props(width=19.0)
        reroute_1 = g.Reroute(input=tolerence_exponent).props(width=19.0)
        sample_index = g.SampleIndex.point.float(points_1.current, parameter_guess.current, g.Index().props(hide=True)).props(hide=True)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": cp, "Parameter Support": parameter_support}, Parameter=sample_index, **{"[0,1] Range": False, "Segment Info": segment_info}).props(width=329.32)
        with g.Frame("NEWTON STEP"):
            reroute_2 = g.Reroute(input=origin).props(width=19.0)
            reroute_3 = g.Reroute(input=sp_segment_derivatives.o.position).props(width=19.0)
            vector_math = (reroute_3.o.output - reroute_2).props(hide=True)
            math_1 = (reroute_3.o.output.distance(reroute_2).props(hide=True) * distance_from_origin).props(hide=True)
            math_2 = ((vector_math.dot(vector_math).props(hide=True) - math_1).props(hide=True) / sp_segment_derivatives.o.velocity.dot(vector_math).props(hide=True)).props(width=100.0, hide=True)
        math_3 = (reroute.o.output - math_2).props(width=152.55)
        with g.Frame():
            clamp = math_3.clamp().props(width=100.0)
            math_4 = (clamp - reroute).props(width=100.0, hide=True)
        capture = g.CaptureAttribute.point(geometry=points_1.current)
        value = capture.items.float(clamp, "Value")
        output = capture.items.float(math_4, "Output")
        capture.o.geometry >> points_1.next
        value.output >> parameter_guess.next
        output.output >> marching_step.next
        with g.Frame("Tolerence check"):
            compare = (abs(marching_step.result).props(hide=True) < (10.0 ** reroute_1).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(points_1.result, attribute=(~compare).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            join_strings = g.JoinStrings((g.ValueToString.integer(attribute_statistic.o.sum), g.String("Points Did not Achieved Tolerance")), delimiter=" ")
            _warning = g.Warning.warning(attribute_statistic.o.sum > 0.0, join_strings)
        reroute_4 = g.Reroute(input=points_1.result).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.float(reroute_4, parameter_guess.result, g.Index())
        viewer = g.Viewer()
        viewer.items.geometry(cp, "Geometry")
        viewer.items.vector(name="Value")

        reroute_4 >> points
        sample_index_1 >> parameter
        compare >> achieved_tolerance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (607.78, -148.25), "Frame", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Repeat Output", "Points"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (371.04, -217.64), "Frame", (("Boolean", "Compare", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (148.01, -30.55), None, (("Geometry", "Repeat Input", "Points"), ("Output", "Math.004", "Value"), ("Value", "Clamp", "Result"), )),
            "Clamp": ("ShaderNodeClamp", (29.99, -30.32), "Frame.005", (("Value", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (207.28, -78.81), "Frame", (("A", "Math.005", "Value"), ("B", "Math.007", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (806.48, -69.14), "Frame", (("A", "Attribute Statistic", "Sum"), )),
            "Frame": ("NodeFrame", (524.65, -339.53), None, ()),
            "Frame.001": ("NodeFrame", (-1179.26, 113.65), None, ()),
            "Frame.005": ("NodeFrame", (-197.47, 3.71), None, ()),
            "Group": ("GeometryNodeGroup", (-1534.51, 448.04), None, (("Control Geom", "Group Input", "CP"), ("Parameter", "Sample Index", "Value"), ("Parameter Support", "Group Input", "Parameter Support"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-2879.86, 12.64), None, ()),
            "Group Output": ("NodeGroupOutput", (1699.99, -60.64), None, (("Achieved Tolerance", "Compare", "Result"), ("Parameter", "Sample Index.004", "Value"), ("Points", "Reroute.017", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (-1726.79, 57.24), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (1258.88, -239.51), None, ()),
            "Join Strings": ("GeometryNodeStringJoin", (1017.77, -187.68), "Frame", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math.001": ("ShaderNodeMath", (-369.72, 50.87), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Math.009", "Value"), )),
            "Math.004": ("ShaderNodeMath", (159.99, -178.75), "Frame.005", (("Value", "Clamp", "Result"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.005": ("ShaderNodeMath", (35.68, -40.06), "Frame", (("Value", "Repeat Output", "Marching step"), )),
            "Math.006": ("ShaderNodeMath", (465.96, -63.4), "Frame.001", (("Value", "Vector Math", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.007": ("ShaderNodeMath", (30.04, -86.11), "Frame", (("Value#1", "Reroute.002", "Output"), )),
            "Math.008": ("ShaderNodeMath", (300.51, -86.35), "Frame.001", (("Value", "Vector Math.008", "Value"), ("Value#1", "Group Input", "Distance from Origin"), )),
            "Math.009": ("ShaderNodeMath", (636.08, -109.7), "Frame.001", (("Value", "Math.006", "Value"), ("Value#1", "Vector Math.005", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-2132.6, -81.2), None, (("Iterations", "Group Input", "Iterations"), ("Parameter Guess", "Group Input", "Initial Guess"), ("Points", "Group Input", "Parameter Support"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (347.6, -50.03), None, (("Marching step", "Capture Attribute.001", "Output"), ("Parameter Guess", "Capture Attribute.001", "Value"), ("Points", "Capture Attribute.001", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (-525.4, -192.64), None, (("Input", "Repeat Input", "Parameter Guess"), )),
            "Reroute.002": ("NodeReroute", (-2117.03, -434.13), None, (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.003": ("NodeReroute", (35.21, -97.75), "Frame.001", (("Input", "Group Input", "Origin"), )),
            "Reroute.005": ("NodeReroute", (37.95, -45.53), "Frame.001", (("Input", "Group", "Position"), )),
            "Reroute.017": ("NodeReroute", (1259.97, -82.19), None, (("Input", "Repeat Output", "Points"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1722.73, 102.65), None, (("Geometry", "Repeat Input", "Points"), ("Index", "Index.002", "Index"), ("Value", "Repeat Input", "Parameter Guess"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1465.22, -99.48), None, (("Geometry", "Reroute.017", "Output"), ("Index", "Index.004", "Index"), ("Value", "Repeat Output", "Parameter Guess"), )),
            "String": ("FunctionNodeInputString", (814.2, -342.77), "Frame", ()),
            "Value to String": ("FunctionNodeValueToString", (815.7, -227.47), "Frame", (("Value", "Attribute Statistic", "Sum"), )),
            "Vector Math": ("ShaderNodeVectorMath", (300.24, -45.72), "Frame.001", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.004", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (79.35, -40.23), "Frame.001", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (299.66, -127.59), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Vector Math.004", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (78.3, -77.78), "Frame.001", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Reroute.003", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (-2644.0, 149.58), None, (("Geometry", "Group Input", "CP"), )),
            "Warning": ("GeometryNodeWarning", (1170.36, -64.8), "Frame", (("Message", "Join Strings", "String"), ("Show", "Compare.001", "Result"), )),
        }