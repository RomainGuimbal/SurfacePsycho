from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Sinh(CustomGeometryGroup):
    _name = "Sinh"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 90}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.float("Input", 0.0)
        result = tree.outputs.float("Result")

        mix = g.Mix.float(0.5, g.Math.exponent(input), (0.0 - g.Math.exponent((0.0 - input).props(hide=True))).props(hide=True)).props(hide=True)

        mix >> result