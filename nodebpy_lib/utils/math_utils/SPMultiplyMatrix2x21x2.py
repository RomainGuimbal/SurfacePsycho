from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMultiplyMatrix2x21x2(CustomGeometryGroup):
    _name = "SP - Multiply Matrix 2x2 @ 1x2"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_multiply_matrix_2x2_1x2", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        a = tree.inputs.float("a", 0.0)
        b = tree.inputs.float("b", 0.0)
        c_ = tree.inputs.float("c", 0.0)
        d = tree.inputs.float("d", 0.0)
        x = tree.inputs.float("x", 0.5, min_value=-10_000.0, max_value=10_000.0)
        y = tree.inputs.float("y", 0.5, min_value=-10_000.0, max_value=10_000.0)
        a_1 = tree.outputs.float("a")
        b_1 = tree.outputs.float("b")

        a * x + b * y >> a_1
        c_ * x + d * y >> b_1