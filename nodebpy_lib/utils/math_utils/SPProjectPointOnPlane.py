from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPProjectPointOnPlane(CustomGeometryGroup):
    _name = "SP - Project Point on Plane"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_project_point_on_plane", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        point_postion = tree.inputs.vector("Point postion", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        projected_position = tree.outputs.vector("Projected Position")

        point_postion - normal * (point_postion - origin).dot(normal) >> projected_position