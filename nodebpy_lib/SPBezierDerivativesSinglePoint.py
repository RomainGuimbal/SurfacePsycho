from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierAtParameter import SPEvaluateBezierAtParameter
from nodebpy_lib.utils.SPBezierSegmentDerivative import SPBezierSegmentDerivative


class SPBezierDerivativesSinglePoint(CustomGeometryGroup):
    _name = "SP - Bezier Derivatives Single Point"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_bezier_derivatives_single_point", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        bezier_cp = tree.inputs.geometry("Bezier CP")
        switch_end = tree.inputs.boolean("Switch End", False)
        parameter = tree.inputs.float("Parameter", 0.0)
        position = tree.outputs.vector("Position")
        tangent = tree.outputs.vector("Tangent")
        curvature = tree.outputs.vector("Curvature")
        jerk = tree.outputs.vector("Jerk")
        snap = tree.outputs.vector("Snap")

        domain_size = g.DomainSize(bezier_cp).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        position_1 = g.Position()
        evaluate_at_index = position_1.o.position.point.at(((domain_size.o.point_count - 1).props(hide=True) - g.Index()).props(hide=True)).props(hide=True)
        reroute = g.Reroute(input=bezier_cp).props(width=19.0)
        reroute_1 = g.Reroute(input=parameter).props(width=19.0)
        switch = switch_end.switch.vector(position_1, evaluate_at_index)
        sp_bezier_segment_derivative = SPBezierSegmentDerivative(Position=switch, **{"CP count": domain_size.o.point_count})
        sp_bezier_segment_derivative_1 = SPBezierSegmentDerivative(Position=sp_bezier_segment_derivative.o.vector, **{"CP count": sp_bezier_segment_derivative.o.cp_count_1})
        (
            SPEvaluateBezierAtParameter(**{"Control Geometry": reroute}, Position=switch, Parameter=reroute_1, **{"Point Count": domain_size.o.point_count}).props(width=256.54)
            >> position
        )
        (
            SPEvaluateBezierAtParameter(**{"Control Geometry": reroute}, Position=sp_bezier_segment_derivative.o.vector, Parameter=reroute_1, **{"Point Count": sp_bezier_segment_derivative.o.cp_count_1}).props(width=256.54)
            >> tangent
        )
        sp_bezier_segment_derivative_2 = SPBezierSegmentDerivative(Position=sp_bezier_segment_derivative_1.o.vector, **{"CP count": sp_bezier_segment_derivative_1.o.cp_count_1})
        sp_bezier_segment_derivative_3 = SPBezierSegmentDerivative(Position=sp_bezier_segment_derivative_2.o.vector, **{"CP count": sp_bezier_segment_derivative_2.o.cp_count_1})
        (
            SPEvaluateBezierAtParameter(**{"Control Geometry": reroute}, Position=sp_bezier_segment_derivative_1.o.vector, Parameter=reroute_1, **{"Point Count": sp_bezier_segment_derivative_1.o.cp_count_1}).props(width=256.54)
            >> curvature
        )
        (
            SPEvaluateBezierAtParameter(**{"Control Geometry": reroute}, Position=sp_bezier_segment_derivative_2.o.vector, Parameter=reroute_1, **{"Point Count": sp_bezier_segment_derivative_2.o.cp_count_1}).props(width=256.54)
            >> jerk
        )
        (
            SPEvaluateBezierAtParameter(**{"Control Geometry": reroute}, Position=sp_bezier_segment_derivative_3.o.vector, Parameter=reroute_1, **{"Point Count": sp_bezier_segment_derivative_3.o.cp_count_1}).props(width=256.54)
            >> snap
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-454.2, 521.02), None, (("Geometry", "Group Input", "Bezier CP"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-479.14, 189.99), None, (("Index", "Integer Math.002", "Value"), ("Value", "Position", "Position"), )),
            "Group Input": ("NodeGroupInput", (-719.42, 47.98), None, ()),
            "Group Output": ("NodeGroupOutput", (729.33, -46.28), None, (("Curvature", "Group.008", "Position"), ("Jerk", "Group.009", "Position"), ("Position", "Group.004", "Position"), ("Snap", "Group.010", "Position"), ("Tangent", "Group.005", "Position"), )),
            "Group.001": ("GeometryNodeGroup", (-5.41, 291.02), None, (("CP count", "Domain Size", "Point Count"), ("Position", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-12.41, 67.9), None, (("CP count", "Group.001", "CP count -1"), ("Position", "Group.001", "Vector"), )),
            "Group.004": ("GeometryNodeGroup", (281.01, 303.51), None, (("Control Geometry", "Reroute", "Output"), ("Parameter", "Reroute.001", "Output"), ("Point Count", "Domain Size", "Point Count"), ("Position", "Switch", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (281.01, 120.02), None, (("Control Geometry", "Reroute", "Output"), ("Parameter", "Reroute.001", "Output"), ("Point Count", "Group.001", "CP count -1"), ("Position", "Group.001", "Vector"), )),
            "Group.006": ("GeometryNodeGroup", (-20.07, -152.62), None, (("CP count", "Group.002", "CP count -1"), ("Position", "Group.002", "Vector"), )),
            "Group.007": ("GeometryNodeGroup", (-21.72, -381.31), None, (("CP count", "Group.006", "CP count -1"), ("Position", "Group.006", "Vector"), )),
            "Group.008": ("GeometryNodeGroup", (281.01, -61.12), None, (("Control Geometry", "Reroute", "Output"), ("Parameter", "Reroute.001", "Output"), ("Point Count", "Group.002", "CP count -1"), ("Position", "Group.002", "Vector"), )),
            "Group.009": ("GeometryNodeGroup", (281.01, -240.48), None, (("Control Geometry", "Reroute", "Output"), ("Parameter", "Reroute.001", "Output"), ("Point Count", "Group.006", "CP count -1"), ("Position", "Group.006", "Vector"), )),
            "Group.010": ("GeometryNodeGroup", (281.01, -419.84), None, (("Control Geometry", "Reroute", "Output"), ("Parameter", "Reroute.001", "Output"), ("Point Count", "Group.007", "CP count -1"), ("Position", "Group.007", "Vector"), )),
            "Index": ("GeometryNodeInputIndex", (-452.12, 483.17), None, ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-480.61, 276.66), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-478.52, 232.34), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Index", "Index"), )),
            "Position": ("GeometryNodeInputPosition", (-449.17, 424.83), None, ()),
            "Reroute": ("NodeReroute", (179.5, -130.52), None, (("Input", "Group Input", "Bezier CP"), )),
            "Reroute.001": ("NodeReroute", (186.31, -164.74), None, (("Input", "Group Input", "Parameter"), )),
            "Switch": ("GeometryNodeSwitch", (-254.25, 228.49), None, (("False", "Position", "Position"), ("Switch", "Group Input", "Switch End"), ("True", "Evaluate at Index", "Value"), )),
        }