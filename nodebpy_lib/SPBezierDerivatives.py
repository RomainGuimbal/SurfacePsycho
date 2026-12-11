from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.utils.SPBezierSegmentDerivative import SPBezierSegmentDerivative


class SPBezierDerivatives(CustomGeometryGroup):
    _name = "SP - Bezier Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_bezier_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        bezier_cp = tree.inputs.geometry("Bezier CP")
        switch_end = tree.inputs.boolean("Switch End", False)
        parameter = tree.inputs.float("Parameter", 0.0)
        sample_count = tree.inputs.integer("Sample Count", 0, subtype="")
        rational = tree.inputs.boolean("Rational", False)
        position = tree.outputs.vector("Position")
        tangent = tree.outputs.vector("Tangent")
        acceleration = tree.outputs.vector("Acceleration")
        jerk = tree.outputs.vector("Jerk")
        snap = tree.outputs.vector("Snap")

        domain_size = g.DomainSize(bezier_cp).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        index = g.Index()
        integer_math = sample_count - 1
        position_1 = g.Position()
        evaluate_at_index = position_1.o.position.point.at(((domain_size.o.point_count - 1).props(hide=True) - g.Index()).props(hide=True)).props(hide=True)
        position_2 = g.Position()
        reroute = g.Reroute(input=bezier_cp).props(width=19.0)
        reroute_1 = g.Reroute(input=parameter).props(width=19.0)
        switch = switch_end.switch.vector(position_1, evaluate_at_index)
        sp_bezier_segment_derivative = SPBezierSegmentDerivative(Position=switch, **{"CP count": domain_size.o.point_count})
        sp_bezier_segment_derivative_1 = SPBezierSegmentDerivative(Position=sp_bezier_segment_derivative.o.vector, **{"CP count": sp_bezier_segment_derivative.o.cp_count_1})
        sp_bezier_segment_derivative_2 = SPBezierSegmentDerivative(Position=sp_bezier_segment_derivative_1.o.vector, **{"CP count": sp_bezier_segment_derivative_1.o.cp_count_1})
        sp_bezier_segment_derivative_3 = SPBezierSegmentDerivative(Position=sp_bezier_segment_derivative_2.o.vector, **{"CP count": sp_bezier_segment_derivative_2.o.cp_count_1})
        (
            SPEvaluateBezierSegment(**{"Control Geometry": reroute, "CP Count": domain_size.o.point_count}, Resolution=integer_math, **{"Use Custom Evaluation Points": True, "Custom Evaluation Points": reroute_1}, Position=switch).props(width=256.54)
            >> g.SampleIndex.point.vector(value=position_2, index=index)
            >> position
        )
        sample_index = (
            SPEvaluateBezierSegment(**{"Control Geometry": reroute, "CP Count": sp_bezier_segment_derivative.o.cp_count_1}, Resolution=integer_math, **{"Use Custom Evaluation Points": True, "Custom Evaluation Points": reroute_1}, Position=sp_bezier_segment_derivative.o.vector).props(width=256.54)
            >> g.SampleIndex.point.vector(value=position_2, index=index)
        )
        (
            SPEvaluateBezierSegment(**{"Control Geometry": reroute, "CP Count": sp_bezier_segment_derivative_1.o.cp_count_1}, Resolution=integer_math, **{"Use Custom Evaluation Points": True, "Custom Evaluation Points": reroute_1}, Position=sp_bezier_segment_derivative_1.o.vector).props(width=256.54)
            >> g.SampleIndex.point.vector(value=position_2, index=index)
            >> acceleration
        )
        (
            SPEvaluateBezierSegment(**{"Control Geometry": reroute, "CP Count": sp_bezier_segment_derivative_2.o.cp_count_1}, Resolution=integer_math, **{"Use Custom Evaluation Points": True, "Custom Evaluation Points": reroute_1}, Position=sp_bezier_segment_derivative_2.o.vector).props(width=256.54)
            >> g.SampleIndex.point.vector(value=position_2, index=index)
            >> jerk
        )
        (
            SPEvaluateBezierSegment(**{"Control Geometry": reroute, "CP Count": sp_bezier_segment_derivative_3.o.cp_count_1}, Resolution=integer_math, **{"Use Custom Evaluation Points": True, "Custom Evaluation Points": reroute_1}, Position=sp_bezier_segment_derivative_3.o.vector).props(width=256.54)
            >> g.SampleIndex.point.vector(value=position_2, index=index)
            >> snap
        )
        viewer = g.Viewer()
        viewer.items.geometry(name="Geometry")
        viewer.items.vector(sample_index, "Value")
        _warning = g.Warning(show=rational, message="Rational Bezier Derivatives NOT supported currently").props(width=362.25)

        sample_index >> tangent