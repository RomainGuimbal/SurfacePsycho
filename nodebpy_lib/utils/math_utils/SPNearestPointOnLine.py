from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPNearestPointOnLine(CustomGeometryGroup):
    _name = "SP - Nearest Point on Line"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_project_point_on_line", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position_to_project = tree.inputs.vector("Position to Project", (0.0, 0.0, 0.0))
        with tree.inputs.panel("Line"):
            point = tree.inputs.vector("Point", (0.0, 0.0, 0.0), hide_value=True)
            direction = tree.inputs.vector("Direction", (0.0, 0.0, 0.0), hide_value=True)
        projected_position = tree.outputs.vector("Projected Position")
        distance = tree.outputs.float("Distance")

        vector_math = direction.dot((position_to_project - point).props(width=100.0, hide=True)).props(hide=True)
        vector_math_1 = (direction * (vector_math / direction.dot(direction).props(hide=True)).props(label="Normalize")).props(hide=True)
        vector_math_2 = (vector_math_1 + point).props(hide=True)
        position_to_project.distance(vector_math_2) >> distance

        vector_math_2 >> projected_position