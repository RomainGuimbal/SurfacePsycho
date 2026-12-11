from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierSegmentList import SPEvaluateBezierSegmentList
from nodebpy_lib.SPEvaluateCircle import SPEvaluateCircle
from nodebpy_lib.SPEvaluateCircleArc import SPEvaluateCircleArc
from nodebpy_lib.SPEvaluateEllipse import SPEvaluateEllipse
from nodebpy_lib.SPEvaluateEllipseArc import SPEvaluateEllipseArc
from nodebpy_lib.SPEvaluateNURBSSegment import SPEvaluateNURBSSegment


class SPEvaluateSegment(CustomGeometryGroup):
    _name = "SP - Evaluate Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_evaluate_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        lines_as_2_points = tree.inputs.boolean("Lines as 2 points", False)
        use_custom_evaluation_points = tree.inputs.boolean("Use Custom Evaluation Points", False)
        custom_evaluation_points = tree.inputs.float("Custom Evaluation Points", 0.0)
        segment_info = tree.inputs.bundle("Segment Info")
        meshed = tree.outputs.geometry("Meshed")
        arcs_info = tree.outputs.bundle("Arcs Info")

        reroute = g.Reroute(input=use_custom_evaluation_points).props(width=19.0)
        reroute_1 = g.Reroute(input=custom_evaluation_points).props(width=19.0)
        reroute_2 = g.Reroute(input=segment_cp).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info, define_signature=True)
        separate_bundle.items.string("Type")
        segment_type = separate_bundle.items.integer("Segment Type")
        separate_bundle.items.integer("Point Count")
        degree = separate_bundle.items.integer("Degree")
        resolution = separate_bundle.items.integer("Resolution")
        separate_bundle.items.geometry("Knot Support")
        knot = separate_bundle.items.float("Knot")
        separate_bundle.items.float("Unique Knot")
        separate_bundle.items.integer("Multiplicity")
        separate_bundle.items.integer("Compact Knot Length")
        separate_bundle.items.matrix("Scaled Basis")
        min_parameter = separate_bundle.items.float("Min Parameter")
        max_parameter = separate_bundle.items.float("Max Parameter")
        separate_bundle.items.boolean("Rational")
        clamped = separate_bundle.items.boolean("Clamped")
        cyclic = separate_bundle.items.boolean("Cyclic")
        reroute_3 = g.Reroute(input=resolution.output).props(width=19.0)
        sp_evaluate_circle_arc = SPEvaluateCircleArc(**{"Segment CP": reroute_2}, Resolution=reroute_3, **{"Use Custom t": reroute, "Custom t Angle": reroute_1}).props(width=268.49)
        sp_evaluate_circle = SPEvaluateCircle(**{"Segment CP": reroute_2}, Resolution=reroute_3, **{"Use Custom t": reroute, "Custom t Angle": reroute_1}).props(width=272.83)
        sp_evaluate_ellipse = SPEvaluateEllipse(**{"Segment CP": reroute_2}, Resolution=reroute_3, **{"Use Custom t": reroute, "Custom t": reroute_1}).props(width=276.74)
        sp_evaluate_bezier_segment_list = SPEvaluateBezierSegmentList(**{"Control Geometry": reroute_2}, Resolution=reroute_3, **{"Use Custom Evaluation Points": reroute, "Custom Evaluation Points": reroute_1}).props(width=264.33)
        with g.Frame("straight lines"):
            reroute_4 = g.Reroute(input=segment_cp).props(width=19.0)
            domain_size = g.DomainSize(reroute_4).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            boolean_math = (g.Compare.integer.equal(domain_size.o.point_count, 2).o.result & lines_as_2_points).props(hide=True)
            remove_named_attribute = g.RemoveNamedAttribute(geometry=reroute_4, pattern_mode="Wildcard", name="*").props(width=170.0, warning_propagation="NONE")
            switch = boolean_math.switch.geometry(sp_evaluate_bezier_segment_list, remove_named_attribute)
        sp_evaluate_ellipse_arc = SPEvaluateEllipseArc(**{"Segment CP": reroute_2}, Resolution=reroute_3, **{"Use Custom t": reroute, "Custom t": reroute_1}).props(width=276.74)
        sp_evaluate_nurbs_segment = SPEvaluateNURBSSegment(**{"Control Geom": reroute_2}, Resolution=reroute_3, Degree=degree.output, Knot=knot.output, Clamped=clamped.output, Cyclic=cyclic.output, **{"Use Custom t": reroute, "Custom t": reroute_1, "Min Parameter": min_parameter.output, "Max Parameter": max_parameter.output}).props(width=266.42)
        reroute_5 = g.Reroute(input=g.Reroute(input=segment_type.output).props(width=19.0).o.output).props(width=19.0)
        index_switch = g.IndexSwitch.vector(reroute_5, ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), sp_evaluate_circle_arc.o.center, sp_evaluate_circle.o.center, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))).props(hide_inputs=["0", "1", "4", "5", ""])
        index_switch_1 = g.IndexSwitch.float(reroute_5, (0.0, 0.0, sp_evaluate_circle_arc.o.radius, sp_evaluate_circle.o.raduis, 0.0, 0.0)).props(hide_inputs=["0", "1", "4", "5", ""])
        index_switch_2 = g.IndexSwitch.float(reroute_5, (0.0, 0.0, 0.0, 0.0, sp_evaluate_ellipse_arc.o.a_radius, sp_evaluate_ellipse.o.a_radius)).props(hide_inputs=["0", "1", "2", "3", ""])
        index_switch_3 = g.IndexSwitch.float(reroute_5, (0.0, 0.0, 0.0, 0.0, sp_evaluate_ellipse_arc.o.b_radius, sp_evaluate_ellipse.o.b_radius)).props(hide_inputs=["0", "1", "2", "3", ""])
        index_switch_4 = g.IndexSwitch.matrix(reroute_5, (None, None, None, None, sp_evaluate_ellipse_arc.o.basis, sp_evaluate_ellipse.o.basis)).props(hide_inputs=["0", "1", "2", "3", ""])
        index_switch_5 = g.IndexSwitch.matrix(reroute_5, (None, None, sp_evaluate_circle_arc.o.scaled_basis, sp_evaluate_circle.o.scaled_basis, sp_evaluate_ellipse_arc.o.scaled_basis, sp_evaluate_ellipse.o.scaled_basis)).props(hide_inputs=["0", "1", ""])
        combine_bundle = g.CombineBundle()
        combine_bundle.items.vector(index_switch, "Center")
        combine_bundle.items.float(index_switch_1, "Radius")
        combine_bundle.items.matrix(index_switch_4, "Basis")
        combine_bundle.items.matrix(index_switch_5, "Scaled Basis")
        combine_bundle.items.float(index_switch_2, "a radius")
        combine_bundle.items.float(index_switch_3, "b radius")
        (
            g.IndexSwitch.geometry(reroute_5, (switch, sp_evaluate_nurbs_segment, sp_evaluate_circle_arc, sp_evaluate_circle, sp_evaluate_ellipse_arc, sp_evaluate_ellipse))
            >> meshed
        )

        combine_bundle.o.bundle >> arcs_info