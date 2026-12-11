from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class TransferNamedAttributeFloat(CustomGeometryGroup):
    _name = "Transfer Named Attribute Float"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.transfer_named_attribute_float", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        new = tree.inputs.geometry("New")
        old = tree.inputs.geometry("Old")
        name = tree.inputs.string("Name", "")
        index = tree.inputs.integer("Index", 0, hide_value=True, default_input="INDEX")
        new_1 = tree.outputs.geometry("New")

        named_attribute = g.NamedAttribute.float(name)
        store_named_attribute = g.StoreNamedAttribute.point.float(new, name=name, value=g.SampleIndex.point.float(old, named_attribute.o.attribute, index).props(hide=True)).props(width=140.0)
        (
            g.SampleIndex.point.boolean(old, named_attribute.o.exists).o.value.switch.geometry(new, store_named_attribute)
            >> new_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-426.52, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (607.25, -8.45), None, (("New", "Switch", "Output"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-202.47, -259.63), None, (("Name", "Group Input", "Name"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (2.38, -94.8), None, (("Geometry", "Group Input", "Old"), ("Index", "Group Input", "Index"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (30.88, -181.48), None, (("Geometry", "Group Input", "Old"), ("Value", "Named Attribute.001", "Exists"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (198.62, 76.49), None, (("Geometry", "Group Input", "New"), ("Name", "Group Input", "Name"), ("Value", "Sample Index.002", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (422.61, 71.44), None, (("False", "Group Input", "New"), ("Switch", "Sample Index.003", "Value"), ("True", "Store Named Attribute.001", "Geometry"), )),
        }