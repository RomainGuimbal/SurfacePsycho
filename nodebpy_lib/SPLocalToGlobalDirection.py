from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPLocalToGlobalDirection(CustomGeometryGroup):
    _name = "SP - Local to Global Direction"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_local_to_global_direction", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        vector_1 = tree.outputs.vector("Vector")

        transform = g.ObjectInfo(g.SelfObject()).o.transform
        (
            vector.transform(g.CombineTransform(rotation=transform.rotation, scale=transform.scale))
            >> vector_1
        )