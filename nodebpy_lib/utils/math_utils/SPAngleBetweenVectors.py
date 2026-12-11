from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPAngleBetweenVectors(CustomGeometryGroup):
    _name = "SP - Angle between vectors"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_angle_between_vectors", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        vector_1 = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        angle = tree.outputs.float("Angle", subtype="ANGLE")

        (vector.dot(vector_1) / (vector.length() * vector_1.length())).acos() >> angle