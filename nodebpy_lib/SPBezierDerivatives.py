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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-454.2, 521.02), None, (("Geometry", "Group Input", "Bezier CP"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-479.14, 189.99), None, (("Index", "Integer Math.002", "Value"), ("Value", "Position", "Position"), )),
            "Group Input": ("NodeGroupInput", (-719.42, 47.98), None, ()),
            "Group Output": ("NodeGroupOutput", (1027.07, -46.28), None, (("Acceleration", "Sample Index.002", "Value"), ("Jerk", "Sample Index.003", "Value"), ("Position", "Sample Index", "Value"), ("Snap", "Sample Index.004", "Value"), ("Tangent", "Sample Index.001", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (3.73, 243.45), None, (("CP count", "Domain Size", "Point Count"), ("Position", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-3.66, 8.1), None, (("CP count", "Group.001", "CP count -1"), ("Position", "Group.001", "Vector"), )),
            "Group.006": ("GeometryNodeGroup", (-11.73, -224.5), None, (("CP count", "Group.002", "CP count -1"), ("Position", "Group.002", "Vector"), )),
            "Group.007": ("GeometryNodeGroup", (-13.47, -465.72), None, (("CP count", "Group.006", "CP count -1"), ("Position", "Group.006", "Vector"), )),
            "Group.011": ("GeometryNodeGroup", (272.93, 510.35), None, (("CP Count", "Domain Size", "Point Count"), ("Control Geometry", "Reroute", "Output"), ("Custom Evaluation Points", "Reroute.002", "Output"), ("Position", "Switch", "Output"), ("Resolution", "Integer Math", "Value"), )),
            "Group.012": ("GeometryNodeGroup", (272.93, 266.95), None, (("CP Count", "Group.001", "CP count -1"), ("Control Geometry", "Reroute", "Output"), ("Custom Evaluation Points", "Reroute.002", "Output"), ("Position", "Group.001", "Vector"), ("Resolution", "Integer Math", "Value"), )),
            "Group.013": ("GeometryNodeGroup", (272.93, 23.55), None, (("CP Count", "Group.002", "CP count -1"), ("Control Geometry", "Reroute", "Output"), ("Custom Evaluation Points", "Reroute.002", "Output"), ("Position", "Group.002", "Vector"), ("Resolution", "Integer Math", "Value"), )),
            "Group.014": ("GeometryNodeGroup", (272.93, -216.74), None, (("CP Count", "Group.006", "CP count -1"), ("Control Geometry", "Reroute", "Output"), ("Custom Evaluation Points", "Reroute.002", "Output"), ("Position", "Group.006", "Vector"), ("Resolution", "Integer Math", "Value"), )),
            "Group.015": ("GeometryNodeGroup", (272.93, -454.54), None, (("CP Count", "Group.007", "CP count -1"), ("Control Geometry", "Reroute", "Output"), ("Custom Evaluation Points", "Reroute.002", "Output"), ("Position", "Group.007", "Vector"), ("Resolution", "Integer Math", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (-452.12, 483.17), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (601.56, 308.9), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-34.71, 515.05), None, (("Value", "Group Input", "Sample Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-480.61, 276.66), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-478.52, 232.34), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Index", "Index"), )),
            "Position": ("GeometryNodeInputPosition", (-449.17, 424.83), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (598.82, 364.54), None, ()),
            "Reroute": ("NodeReroute", (192.99, -249.24), None, (("Input", "Group Input", "Bezier CP"), )),
            "Reroute.002": ("NodeReroute", (195.01, -271.96), None, (("Input", "Group Input", "Parameter"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (819.6, 551.26), None, (("Geometry", "Group.011", "Meshed Bezier Segment"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (815.65, 280.07), None, (("Geometry", "Group.012", "Meshed Bezier Segment"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (806.78, -2.95), None, (("Geometry", "Group.013", "Meshed Bezier Segment"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (802.84, -274.14), None, (("Geometry", "Group.014", "Meshed Bezier Segment"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (797.91, -584.77), None, (("Geometry", "Group.015", "Meshed Bezier Segment"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Switch": ("GeometryNodeSwitch", (-254.25, 228.49), None, (("False", "Position", "Position"), ("Switch", "Group Input", "Switch End"), ("True", "Evaluate at Index", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (1021.07, 395.38), None, (("Value", "Sample Index.001", "Value"), )),
            "Warning": ("GeometryNodeWarning", (-487.58, -171.86), None, (("Show", "Group Input", "Rational"), )),
        }