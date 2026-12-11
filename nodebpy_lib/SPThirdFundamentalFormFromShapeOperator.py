from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPThirdFundamentalFormFromShapeOperator(CustomGeometryGroup):
    _name = "SP - Third Fundamental Form [From Shape operator]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 300, "node_tool_idname": "geometry.sp_third_fundamental_form_from_shape_operator_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        n_1_1 = tree.inputs.float("1,1", 0.0)
        n_1_2 = tree.inputs.float("1,2", 0.0)
        n_2_1 = tree.inputs.float("2,1", 0.0)
        n_2_2 = tree.inputs.float("2,2", 0.0)
        e = tree.outputs.float("e")
        f = tree.outputs.float("f")
        g_ = tree.outputs.float("g")

        n_1_1 * n_1_1 + n_2_1 * n_2_1 >> e
        n_1_1 * n_1_2 + n_2_1 * n_2_2 >> f
        n_1_2 * n_1_2 + n_2_2 * n_2_2 >> g_