from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTODf877777(CustomGeometryGroup):
    _name = "PROTO df877777"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.geometry_nodes", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            (geometry >> g.StoreNamedAttribute.point.float(name="k1", value=g.IndexSwitch.float(g.Index(), (-20.0, 17.40001, 20.0, 50.0, 100.0)))).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (227.97, -13.47), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-426.87, -176.05), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-245.21, -110.91), None, (("Index", "Index", "Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (-29.1, 34.15), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Index Switch", "Output"), )),
        }