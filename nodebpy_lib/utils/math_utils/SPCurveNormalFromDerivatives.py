from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurveNormalFromDerivatives(CustomGeometryGroup):
    _name = "SP - Curve Normal from Derivatives"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 230, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (1.0, 1.0, 1.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        normal = tree.outputs.vector("Normal")

        reroute = g.Reroute(input=velocity).props(width=19.0)
        acceleration.cross(reroute).cross(reroute).normalize() >> normal