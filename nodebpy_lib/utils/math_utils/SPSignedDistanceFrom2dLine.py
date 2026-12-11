from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSignedDistanceFrom2dLine(CustomGeometryGroup):
    _name = "SP - Signed distance from 2d line"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_signed_distance_from_2d_line", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        line_point_1 = tree.inputs.vector("Line Point 1", (0.0, 0.0, 0.0), hide_value=True)
        line_point_2 = tree.inputs.vector("Line point 2", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        point = tree.inputs.vector("Point", (0.0, 0.0, 0.0), hide_value=True)
        signed_distance = tree.outputs.float("Signed distance")

        vector = (line_point_2 - line_point_1).props(hide=True).normalize()
        (
            g.CombineXYZ(x=vector.y, y=(0.0 - vector.x).props(hide=True)).o.vector.dot((point - line_point_1).props(hide=True))
            >> signed_distance
        )