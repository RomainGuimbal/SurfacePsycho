from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.utils.math_utils.SPProjectPointOnPlane import SPProjectPointOnPlane


class SPIntersectSegmentWithPlane(CustomGeometryGroup):
    _name = "SP - Intersect Segment with Plane"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_intersect_sgement_with_plane", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        initial_guess = tree.inputs.float("Initial Guess", 0.0)
        origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        with tree.inputs.panel("Target Info"):
            cp = tree.inputs.geometry("CP")
            segment_info = tree.inputs.bundle("Segment Info")
        points_1 = tree.outputs.geometry("Points")
        parameter = tree.outputs.float("Parameter")
        guess_3d_space = tree.outputs.vector("Guess 3D Space")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance", description="Per  Vertex")

        capture = g.CaptureAttribute.point(geometry=points)
        origin_1 = capture.items.vector(origin, "Origin")
        normal_1 = capture.items.vector(normal, "Normal")
        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 1
        points_2 = repeat_zone.items.geometry(capture.o.geometry, "Points")
        parameter_guess = repeat_zone.items.float(initial_guess, "Parameter Guess")
        marching_step = repeat_zone.items.float(name="Marching step")
        guess_3d_space_1 = repeat_zone.items.vector(name="Guess 3D Space")
        reroute = g.Reroute(input=normal_1.output).props(width=19.0)
        reroute_1 = g.Reroute(input=parameter_guess.current).props(width=19.0)
        reroute_2 = g.Reroute(input=tolerence_exponent).props(width=19.0)
        reroute_3 = g.Reroute(input=origin_1.output).props(width=19.0)
        sample_index = g.SampleIndex.point.float(points_2.current, parameter_guess.current, g.Index().props(hide=True)).props(hide=True)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": cp, "Parameter Support": points}, Parameter=sample_index, **{"[0,1] Range": False, "Segment Info": segment_info}).props(width=310.16)
        with g.Frame("NEWTON STEP"):
            reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_5 = g.Reroute(input=sp_segment_derivatives.o.position).props(width=19.0)
            sp_project_point_on_plane = SPProjectPointOnPlane(**{"Point postion": reroute_5}, Normal=reroute_4, Origin=reroute_3).props(width=187.39, hide=True)
            vector_math = (reroute_5.o.output - sp_project_point_on_plane).props(hide=True)
            vector_math_1 = (reroute_4.o.output * sp_segment_derivatives.o.velocity.dot(reroute_4).props(hide=True)).props(hide=True)
            math_1 = (vector_math.dot(vector_math).props(hide=True) / (vector_math.dot(vector_math_1).props(hide=True) * 2.0).props(label="*2", hide=True)).props(width=147.93)
        math_2 = (reroute_1.o.output - math_1).props(width=152.55)
        with g.Frame():
            math_3 = (math_2 - reroute_1).props(width=100.0, hide=True)
        capture_1 = g.CaptureAttribute.point(geometry=points_2.current)
        parameter_guess_1 = capture_1.items.float(math_2, "Parameter Guess")
        marching_step_1 = capture_1.items.float(math_3, "Marching step")
        guess_3d_space_2 = capture_1.items.vector(sp_project_point_on_plane, "Guess 3D Space")
        capture_1.o.geometry >> points_2.next
        parameter_guess_1.output >> parameter_guess.next
        marching_step_1.output >> marching_step.next
        guess_3d_space_2.output >> guess_3d_space_1.next
        with g.Frame("Tolerence check"):
            compare = (abs(marching_step.result).props(hide=True) < (10.0 ** reroute_2).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(points_2.result, attribute=(~compare).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            join_strings = g.JoinStrings((g.ValueToString.integer(attribute_statistic.o.sum), g.String("Points Did not Achieved Tolerance")), delimiter=" ")
            _warning = g.Warning.warning(attribute_statistic.o.sum > 0.0, join_strings)
        reroute_6 = g.Reroute(input=points_2.result).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.float(reroute_6, parameter_guess.result, g.Index())
        sample_index_2 = g.SampleIndex.point.vector(reroute_6, guess_3d_space_1.result, g.Index())

        reroute_6 >> points_1
        sample_index_1 >> parameter
        sample_index_2 >> guess_3d_space
        compare >> achieved_tolerance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (602.53, -148.43), "Frame", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Repeat Output", "Points"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (365.8, -217.81), "Frame", (("Boolean", "Compare", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-2580.25, -192.56), None, (("Geometry", "Group Input", "Points"), ("Normal", "Group Input", "Normal"), ("Origin", "Group Input", "Origin"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (-12.08, -43.4), None, (("Geometry", "Repeat Input", "Points"), ("Guess 3D Space", "SP - Project Point on Plane", "Projected Position"), ("Marching step", "Math.004", "Value"), ("Parameter Guess", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (202.03, -78.98), "Frame", (("A", "Math.005", "Value"), ("B", "Math.007", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (801.23, -69.32), "Frame", (("A", "Attribute Statistic", "Sum"), )),
            "Frame": ("NodeFrame", (503.47, -564.0), None, ()),
            "Frame.001": ("NodeFrame", (-1492.02, 205.16), None, ()),
            "Frame.005": ("NodeFrame", (-202.24, -127.27), None, ()),
            "Group": ("GeometryNodeGroup", (-1919.69, 353.64), None, (("Control Geom", "Group Input", "CP"), ("Parameter", "Sample Index", "Value"), ("Parameter Support", "Group Input", "Points"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-2836.84, 91.68), None, ()),
            "Group Output": ("NodeGroupOutput", (1699.99, -60.64), None, (("Achieved Tolerance", "Compare", "Result"), ("Guess 3D Space", "Sample Index.005", "Value"), ("Parameter", "Sample Index.004", "Value"), ("Points", "Reroute.017", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (-2155.7, -65.28), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (1258.88, -239.51), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (1253.89, -441.54), None, ()),
            "Join Strings": ("GeometryNodeStringJoin", (1012.52, -187.86), "Frame", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (692.89, -199.29), "Frame.001", (("Value", "Vector Math.004", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-369.72, 50.87), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Math.009", "Value"), )),
            "Math.004": ("ShaderNodeMath", (30.33, -34.02), "Frame.005", (("Value", "Math.001", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.005": ("ShaderNodeMath", (30.44, -40.24), "Frame", (("Value", "Repeat Output", "Marching step"), )),
            "Math.007": ("ShaderNodeMath", (31.67, -86.28), "Frame", (("Value#1", "Reroute.002", "Output"), )),
            "Math.009": ("ShaderNodeMath", (899.65, -80.4), "Frame.001", (("Value", "Vector Math.001", "Value"), ("Value#1", "Math", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-2393.96, -72.12), None, (("Iterations", "Group Input", "Iterations"), ("Parameter Guess", "Group Input", "Initial Guess"), ("Points", "Capture Attribute", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (187.51, -62.88), None, (("Guess 3D Space", "Capture Attribute.001", "Guess 3D Space"), ("Marching step", "Capture Attribute.001", "Marching step"), ("Parameter Guess", "Capture Attribute.001", "Parameter Guess"), ("Points", "Capture Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (-1692.05, -293.79), None, (("Input", "Capture Attribute", "Normal"), )),
            "Reroute.001": ("NodeReroute", (-525.4, -192.64), None, (("Input", "Repeat Input", "Parameter Guess"), )),
            "Reroute.002": ("NodeReroute", (-2244.3, -442.71), None, (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.003": ("NodeReroute", (49.52, -41.06), "Frame.001", (("Input", "Group", "Position"), )),
            "Reroute.004": ("NodeReroute", (-1702.48, -279.47), None, (("Input", "Capture Attribute", "Origin"), )),
            "Reroute.005": ("NodeReroute", (35.21, -185.57), "Frame.001", (("Input", "Reroute", "Output"), )),
            "Reroute.017": ("NodeReroute", (1259.97, -82.19), None, (("Input", "Repeat Output", "Points"), )),
            "SP - Project Point on Plane": ("GeometryNodeGroup", (81.6, -99.45), "Frame.001", (("Normal", "Reroute.005", "Output"), ("Origin", "Reroute.004", "Output"), ("Point postion", "Reroute.003", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-2147.94, -25.42), None, (("Geometry", "Repeat Input", "Points"), ("Index", "Index.002", "Index"), ("Value", "Repeat Input", "Parameter Guess"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1465.22, -99.48), None, (("Geometry", "Reroute.017", "Output"), ("Index", "Index.004", "Index"), ("Value", "Repeat Output", "Parameter Guess"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1460.23, -301.51), None, (("Geometry", "Reroute.017", "Output"), ("Index", "Index.005", "Index"), ("Value", "Repeat Output", "Guess 3D Space"), )),
            "String": ("FunctionNodeInputString", (808.95, -342.95), "Frame", ()),
            "Value to String": ("FunctionNodeValueToString", (810.45, -227.65), "Frame", (("Value", "Attribute Statistic", "Sum"), )),
            "Vector Math": ("ShaderNodeVectorMath", (312.96, -41.55), "Frame.001", (("Vector", "Reroute.003", "Output"), ("Vector#1", "SP - Project Point on Plane", "Projected Position"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (544.3, -44.75), "Frame.001", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (94.89, -213.62), "Frame.001", (("Vector", "Group", "Velocity"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (277.29, -190.02), "Frame.001", (("Scale", "Vector Math.002", "Value"), ("Vector", "Reroute.005", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (498.84, -190.82), "Frame.001", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Warning": ("GeometryNodeWarning", (1165.12, -64.98), "Frame", (("Message", "Join Strings", "String"), ("Show", "Compare.001", "Result"), )),
        }