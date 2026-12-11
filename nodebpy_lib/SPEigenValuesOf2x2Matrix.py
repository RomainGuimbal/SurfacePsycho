from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEigenValuesOf2x2Matrix(CustomGeometryGroup):
    _name = "SP - Eigen Values of 2x2 Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_eigen_values_of_2x2_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        a = tree.inputs.float("a", 0.0)
        b = tree.inputs.float("b", 0.0)
        c_ = tree.inputs.float("c", 0.0)
        d = tree.inputs.float("d", 0.0)
        n_1 = tree.outputs.float("λ1")
        n_2 = tree.outputs.float("λ2")

        with g.Frame("Determinant"):
            math_1 = a * d - b * c_
        with g.Frame("Trace/2"):
            mix = g.Mix.float(0.5, a, d)
        math_2 = (mix.o.result_float * mix.o.result_float - math_1).sqrt()
        mix.o.result_float + math_2 >> n_1
        mix.o.result_float - math_2 >> n_2