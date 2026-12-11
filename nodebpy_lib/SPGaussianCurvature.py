from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPGaussianCurvature(CustomGeometryGroup):
    _name = "SP - Gaussian Curvature"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_gaussian_curvature", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        e = tree.inputs.float("E", 0.0)
        f = tree.inputs.float("F", 0.0)
        g_ = tree.inputs.float("G", 0.0)
        l = tree.inputs.float("L", 0.0)
        m = tree.inputs.float("M", 0.0)
        n = tree.inputs.float("N", 0.0)
        k = tree.outputs.float("K")

        (l * n - m * m) / (e * g_ - f * f) >> k