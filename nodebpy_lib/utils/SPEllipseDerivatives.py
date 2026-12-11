from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEllipseDerivatives(CustomGeometryGroup):
    _name = "SP - Ellipse Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_ellipse_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        parameter = tree.inputs.float("Parameter", 0.0, description="Pseudo angle")
        scaled_basis = tree.inputs.matrix("Scaled Basis")
        position = tree.outputs.vector("Position", subtype="XYZ")
        tangent = tree.outputs.vector("Tangent", subtype="XYZ")
        acceleration = tree.outputs.vector("Acceleration", subtype="XYZ")
        jerk = tree.outputs.vector("Jerk", subtype="XYZ")
        snap = tree.outputs.vector("Snap", subtype="XYZ")

        math_1 = parameter.sin()
        math_2 = (0.0 - math_1).props(hide=True)
        math_3 = parameter.cos()
        math_4 = (0.0 - math_3).props(hide=True)
        combine_transform = g.CombineTransform(rotation=scaled_basis.rotation, scale=scaled_basis.scale)
        g.CombineXYZ(x=math_2, y=math_3).o.vector.transform(combine_transform) >> tangent
        (
            g.CombineXYZ(x=math_4, y=math_2).o.vector.transform(combine_transform)
            >> acceleration
        )
        g.CombineXYZ(x=math_1, y=math_4).o.vector.transform(combine_transform) >> jerk
        g.CombineXYZ(x=math_3, y=math_1).o.vector.transform(combine_transform) >> snap
        g.CombineXYZ(x=math_3, y=math_1).o.vector.transform(scaled_basis) >> position