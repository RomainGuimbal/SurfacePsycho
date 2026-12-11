from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMeanCurvature(CustomGeometryGroup):
    _name = "SP - Mean Curvature"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_mean_curvature", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        e = tree.inputs.float("E", 0.0)
        f = tree.inputs.float("F", 0.0)
        g_ = tree.inputs.float("G", 0.0)
        l = tree.inputs.float("L", 0.0)
        m = tree.inputs.float("M", 0.0)
        n = tree.inputs.float("N", 0.0)
        h = tree.outputs.float("H")

        math_1 = (((g_ * l).props(hide=True) - 2.0 * (f * m).props(hide=True)).props(hide=True) + (e * n).props(hide=True)).props(hide=True)
        (
            (math_1 / (2.0 * ((e * g_).props(hide=True) - (f * f).props(hide=True)).props(hide=True))).props(hide=True)
            >> h
        )