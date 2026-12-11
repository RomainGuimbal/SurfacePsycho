from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPInvert2x2Matrix(CustomGeometryGroup):
    _name = "SP - Invert 2x2 Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_invert_2x2_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        a = tree.inputs.float("a", 0.0)
        b = tree.inputs.float("b", 0.0)
        c_ = tree.inputs.float("c", 0.0)
        d = tree.inputs.float("d", 0.0)
        a_1 = tree.outputs.float("a")
        b_1 = tree.outputs.float("b")
        c__1 = tree.outputs.float("c")
        d_1 = tree.outputs.float("d")

        with g.Frame("Determinant"):
            math_1 = ((a * d).props(hide=True) - (b * c_).props(hide=True)).props(hide=True)
        ((0.0 - g.Reroute(input=b).props(width=19.0)) / math_1).props(hide=True) >> b_1
        (g.Reroute(input=a).props(width=19.0).o.output / math_1).props(hide=True) >> d_1
        ((0.0 - g.Reroute(input=c_).props(width=19.0)) / math_1).props(hide=True) >> c__1
        (g.Reroute(input=d).props(width=19.0).o.output / math_1).props(hide=True) >> a_1