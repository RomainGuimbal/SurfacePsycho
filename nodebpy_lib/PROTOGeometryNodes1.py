from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOGeometryNodes1(CustomGeometryGroup):
    _name = "PROTO Geometry Nodes 1"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.proto_geometry_nodes_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        integer_math = g.IntegerMath.multiply(g.NamedAttribute.boolean("Endpoints").o.attribute, g.RandomValue.integer(3, 33, seed=36))
        store_named_attribute = g.StoreNamedAttribute.point.integer(geometry, name="segment_resolution", value=integer_math).props(width=140.0)
        viewer = g.Viewer()
        viewer.items.geometry(store_named_attribute, "Geometry")

        store_named_attribute >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (625.53, -22.92), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (183.1, 98.53), None, (("Value", "Named Attribute", "Attribute"), ("Value#1", "Random Value", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-93.84, 161.19), None, ()),
            "Random Value": ("FunctionNodeRandomValue", (-80.3, -98.1), None, ()),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (396.54, 43.41), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Integer Math", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (557.71, 148.71), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
        }