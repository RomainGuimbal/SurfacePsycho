from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMengerCurvature(CustomGeometryGroup):
    _name = "SP - Menger curvature"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        p1 = tree.inputs.vector("P1", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        center = tree.inputs.vector("Center", (0.0, 0.0, 0.0), hide_value=True)
        p2 = tree.inputs.vector("P2", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        menger_curvature = tree.outputs.float("Menger curvature")

        reroute = g.Reroute(input=center).props(width=19.0)
        math_1 = ((p1.distance(center) * center.distance(p2)).props(hide=True) * p1.distance(p2)).props(hide=True)
        vector_math = (p1 - reroute).cross(p2 - reroute).length()
        (vector_math + vector_math).props(hide=True) / math_1 >> menger_curvature