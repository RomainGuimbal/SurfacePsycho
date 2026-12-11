from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPAreColinear(CustomGeometryGroup):
    _name = "SP - Are Colinear"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 150}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), hide_value=True)
        vector_1 = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), hide_value=True)
        tolerence = tree.inputs.float("Tolerence", 0.00001, min_value=-10_000.0, max_value=10_000.0)
        result = tree.outputs.boolean("Result")

        vector_math = vector.cross(vector_1).props(hide=True)
        math_1 = (vector.dot(vector).props(hide=True) * vector_1.dot(vector_1).props(hide=True)).props(hide=True)
        (
            (vector_math.dot(vector_math).props(hide=True) <= (tolerence * math_1).props(hide=True))
            >> result
        )