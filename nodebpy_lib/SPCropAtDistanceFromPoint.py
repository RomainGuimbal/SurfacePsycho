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