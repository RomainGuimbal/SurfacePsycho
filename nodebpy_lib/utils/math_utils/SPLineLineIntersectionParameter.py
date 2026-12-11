from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPLineLineIntersectionParameter(CustomGeometryGroup):
    _name = "SP - Line-Line Intersection Parameter"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 240, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        with tree.inputs.panel("Line 1"):
            origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
            direction = tree.inputs.vector("Direction", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        with tree.inputs.panel("Line 2"):
            origin_1 = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
            direction_1 = tree.inputs.vector("Direction", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        t1 = tree.outputs.float("t1")
        t2 = tree.outputs.float("t2")

        math_1 = (direction.y * direction_1.x).props(hide=True)
        math_2 = (direction.x * direction_1.y).props(hide=True)
        math_3 = (math_1 - math_2).props(hide=True)
        math_4 = (((origin_1.y - origin.y).props(hide=True) * direction.x).props(hide=True) / math_3).props(hide=True)
        math_5 = (math_2 - math_1).props(hide=True)
        math_6 = (((origin_1.x - origin.x).props(hide=True) * direction.y).props(hide=True) / math_5).props(hide=True)
        (math_4 + math_6).props(hide=True) >> t2
        math_7 = (((origin.y - origin_1.y).props(hide=True) * direction_1.x).props(hide=True) / math_5).props(hide=True)
        math_8 = (((origin.x - origin_1.x).props(hide=True) * direction_1.y).props(hide=True) / math_3).props(hide=True)
        (math_7 + math_8).props(hide=True) >> t1