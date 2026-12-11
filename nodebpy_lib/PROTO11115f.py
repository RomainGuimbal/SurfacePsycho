from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSphereToNURBS import SPSphereToNURBS


class PROTO11115f(CustomGeometryGroup):
    _name = "PROTO 11115f"
    _tree_properties = {"default_group_node_width": 120, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        SPSphereToNURBS(Geometry=geometry).props(width=220.0) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (2048.6, -1392.19), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (1767.82, -1394.84), None, ()),
            "Group Output": ("NodeGroupOutput", (2384.72, -1398.11), None, (("Geometry", "Group", "Geometry"), )),
        }