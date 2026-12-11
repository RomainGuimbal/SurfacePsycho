from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPGlobalToLocal(CustomGeometryGroup):
    _name = "SP - Global to Local"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_global_to_local", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        object_transform = tree.inputs.matrix("Object Transform")
        vector_1 = tree.outputs.vector("Vector")

        vector.transform(object_transform.invert()) >> vector_1