from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPParameterOfNearestPointOnLine(CustomGeometryGroup):
    _name = "SP - Parameter of Nearest Point on Line"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 250}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0))
        with tree.inputs.panel("Line"):
            origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), hide_value=True)
            direction = tree.inputs.vector("Direction", (0.0, 0.0, 0.0), hide_value=True)
        value = tree.outputs.float("Value")

        (
            (position - origin).props(width=100.0).dot(direction) / direction.dot(direction)
            >> value
        )