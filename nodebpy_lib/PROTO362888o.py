from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTO362888o(CustomGeometryGroup):
    _name = "PROTO 362888o"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.geometry_nodes_002", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        (geometry >> g.SubdivisionSurface(level=3)).props(width=150.0) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-341.92, -103.08), None, ()),
            "Group Output": ("NodeGroupOutput", (384.5, -48.15), None, (("Geometry", "Subdivision Surface", "Mesh"), )),
            "Subdivision Surface": ("GeometryNodeSubdivisionSurface", (68.11, -13.65), None, (("Mesh", "Group Input", "Geometry"), )),
        }