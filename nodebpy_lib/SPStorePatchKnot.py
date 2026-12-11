from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPStorePatchKnot(CustomGeometryGroup):
    _name = "SP - Store Patch Knot"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_store_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        unique_knot_u = tree.inputs.float("Unique Knot U", 0.0, structure_type="LIST")
        multiplicity_u = tree.inputs.integer("Multiplicity U", 0, structure_type="LIST")
        unique_knot_v = tree.inputs.float("Unique Knot V", 0.0, structure_type="LIST")
        multiplicity_v = tree.inputs.integer("Multiplicity V", 0, structure_type="LIST")
        geometry_1 = tree.outputs.geometry("Geometry")

        index = g.Index()
        (
            ((((geometry >> g.StoreNamedAttribute.point.float(name="Knot U", value=unique_knot_u[index])).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="Knot V", value=unique_knot_v[index])).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Multiplicity U", value=multiplicity_u[index])).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Multiplicity V", value=multiplicity_v[index])).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Get List Item": ("GeometryNodeListGetItem", (-215.3, -64.2), None, (("Index", "Index", "Index"), ("List", "Group Input", "Unique Knot U"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (-223.37, -223.45), None, (("Index", "Index", "Index"), ("List", "Group Input", "Unique Knot V"), )),
            "Get List Item.002": ("GeometryNodeListGetItem", (232.34, -209.6), None, (("Index", "Index", "Index"), ("List", "Group Input", "Multiplicity U"), )),
            "Get List Item.003": ("GeometryNodeListGetItem", (224.26, -368.85), None, (("Index", "Index", "Index"), ("List", "Group Input", "Multiplicity V"), )),
            "Group Input": ("NodeGroupInput", (-518.51, -31.13), None, ()),
            "Group Output": ("NodeGroupOutput", (766.14, -182.92), None, (("Geometry", "Store Named Attribute.006", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-508.45, -452.05), None, ()),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (16.5, 87.91), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Get List Item", "Value"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (179.77, 92.18), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Value", "Get List Item.001", "Value"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (560.15, -34.33), None, (("Geometry", "Store Named Attribute.007", "Geometry"), ("Value", "Get List Item.003", "Value"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (399.02, -31.72), None, (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Get List Item.002", "Value"), )),
        }