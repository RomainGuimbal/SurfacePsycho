from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOJustOffset(CustomGeometryGroup):
    _name = "PROTO just offset"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.geometry_nodes_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        translation = tree.inputs.vector("Translation", (0.0, -1.2, 0.0), subtype="TRANSLATION")
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            (geometry >> g.TransformGeometry(translation=translation)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (200.0, 0.0), None, (("Geometry", "Transform Geometry", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (-32.85, -7.5), None, (("Geometry", "Group Input", "Geometry"), ("Translation", "Group Input", "Translation"), )),
        }