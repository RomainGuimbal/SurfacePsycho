from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurveCurvature(CustomGeometryGroup):
    _name = "SP - Curve Curvature"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0))
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0))
        k = tree.outputs.float("k")

        (
            (velocity.cross(acceleration).props(hide=True).length().props(hide=True) / velocity.length().props(hide=True) ** 3.0).props(hide=True)
            >> k
        )