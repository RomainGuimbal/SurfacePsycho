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