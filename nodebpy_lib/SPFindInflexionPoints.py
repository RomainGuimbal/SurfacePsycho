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