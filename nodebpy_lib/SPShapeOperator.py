from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPShapeOperator(CustomGeometryGroup):
    _name = "SP - Shape Operator"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_shape_operator", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        with tree.inputs.panel("First Form"):
            e = tree.inputs.float("E", 0.0)
            f = tree.inputs.float("F", 0.0)
            g_ = tree.inputs.float("G", 0.0)
        with tree.inputs.panel("Second Form"):
            l = tree.inputs.float("L", 0.0)
            m = tree.inputs.float("M", 0.0)
            n = tree.inputs.float("N", 0.0)
        s11 = tree.outputs.float("S11")
        s12 = tree.outputs.float("S12")
        s21 = tree.outputs.float("S21")
        s22 = tree.outputs.float("S22")

        with g.Frame("Deteminant (EG-F**2)"):
            math_1 = e * g_ - f * f
        with g.Frame("Inverse(First form)@(Second Form)"):
            math_2 = f * m
            (g_ * l - math_2) / math_1 >> s11
            (g_ * m - f * n) / math_1 >> s12
            (e * m - f * l) / math_1 >> s21
            (e * n - math_2) / math_1 >> s22