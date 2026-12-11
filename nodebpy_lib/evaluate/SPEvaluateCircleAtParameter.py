from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEvaluateCircleAtParameter(CustomGeometryGroup):
    _name = "SP - Evaluate Circle at Parameter"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_evaluate_circle_at_parameter", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        scaled_basis = tree.inputs.matrix("Scaled Basis")
        parameter_pseudo_angle = tree.inputs.float("Parameter (pseudo angle)", 0.0, description="Pseudo angle")
        position = tree.outputs.vector("Position", subtype="XYZ")
        tangent = tree.outputs.vector("Tangent", subtype="XYZ")
        curvature = tree.outputs.vector("Curvature", subtype="XYZ")
        jerk = tree.outputs.vector("Jerk", subtype="XYZ")
        snap = tree.outputs.vector("Snap", subtype="XYZ")

        math_1 = parameter_pseudo_angle.sin()
        math_2 = 0.0 - math_1
        math_3 = parameter_pseudo_angle.cos()
        math_4 = 0.0 - math_3
        reroute = g.Reroute(input=g.CombineTransform(rotation=scaled_basis.rotation, scale=scaled_basis.scale).o.transform).props(width=19.0)
        g.CombineXYZ(x=math_2, y=math_3).o.vector.transform(reroute) >> tangent
        g.CombineXYZ(x=math_4, y=math_2).o.vector.transform(reroute) >> curvature
        g.CombineXYZ(x=math_1, y=math_4).o.vector.transform(reroute) >> jerk
        g.CombineXYZ(x=math_3, y=math_1).o.vector.transform(reroute) >> snap
        g.CombineXYZ(x=math_3, y=math_1).o.vector.transform(scaled_basis) >> position