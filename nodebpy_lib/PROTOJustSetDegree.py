from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOJustSetDegree(CustomGeometryGroup):
    _name = "PROTO just set degree"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.geometry_nodes_005", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        value = tree.inputs.integer("Value", 3, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            (geometry >> g.StoreNamedAttribute.point.integer(name="Degree", value=value)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (200.0, 0.0), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (-38.77, 13.87), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Group Input", "Value"), )),
        }