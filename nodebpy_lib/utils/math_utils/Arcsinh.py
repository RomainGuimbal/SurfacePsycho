from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Arcsinh(CustomGeometryGroup):
    _name = "Arcsinh"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 100}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        value = tree.inputs.float("Value", 0.5, min_value=-10_000.0, max_value=10_000.0)
        value_1 = tree.outputs.float("Value")

        (((value * value).props(hide=True) + 1.0).sqrt() + value).log() >> value_1