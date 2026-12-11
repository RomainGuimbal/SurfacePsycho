from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPTransferNURBSAttributes(CustomGeometryGroup):
    _name = "SP - Transfer NURBS Attributes"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_transfer_nurbs_attributes", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        from_ = tree.inputs.geometry("From")
        to = tree.inputs.geometry("To")
        knot = tree.inputs.string("Knot", "")
        multiplicity = tree.inputs.string("Multiplicity", "")
        geometry = tree.outputs.geometry("Geometry")
        string = tree.outputs.string("String")
        string_1 = tree.outputs.string("String")

        index = g.Index()
        reroute = g.Reroute(input=multiplicity).props(width=19.0)
        named_attribute = g.NamedAttribute.integer(reroute)
        reroute_1 = g.Reroute(input=knot).props(width=19.0)
        named_attribute_1 = g.NamedAttribute.float(reroute_1)
        reroute_2 = g.Reroute(input=to).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=from_).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        store_named_attribute = g.StoreNamedAttribute.point.float(reroute_2, name=reroute_5, value=g.SampleIndex.point.float(reroute_3, named_attribute_1.o.attribute, index)).props(width=140.0)
        switch = g.SampleIndex.point.boolean(reroute_3, named_attribute_1.o.exists).o.value.switch.geometry(reroute_2, store_named_attribute)
        store_named_attribute_1 = g.StoreNamedAttribute.point.integer(switch, name=reroute_4, value=g.SampleIndex.point.integer(reroute_3, named_attribute.o.attribute, index)).props(width=140.0)
        (
            g.SampleIndex.point.boolean(reroute_3, named_attribute.o.exists).o.value.switch.geometry(switch, store_named_attribute_1)
            >> geometry
        )

        reroute_5 >> string
        reroute_4 >> string_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-431.83, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1294.9, 94.68), None, (("Geometry", "Switch.001", "Output"), ("String", "Reroute.020", "Output"), ("String#1", "Reroute.019", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (22.26, 111.71), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (19.71, 244.13), None, (("Name", "Reroute.001", "Output"), )),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (25.75, 36.94), None, (("Name", "Reroute", "Output"), )),
            "Reroute": ("NodeReroute", (-35.96, -46.31), None, (("Input", "Group Input", "Multiplicity"), )),
            "Reroute.001": ("NodeReroute", (-16.83, 79.2), None, (("Input", "Group Input", "Knot"), )),
            "Reroute.002": ("NodeReroute", (559.38, -336.36), None, (("Input", "Group Input", "To"), )),
            "Reroute.005": ("NodeReroute", (183.89, 270.29), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.016": ("NodeReroute", (-153.22, 261.13), None, (("Input", "Group Input", "From"), )),
            "Reroute.019": ("NodeReroute", (739.01, 11.62), None, (("Input", "Reroute", "Output"), )),
            "Reroute.020": ("NodeReroute", (726.38, 40.82), None, (("Input", "Reroute.001", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (231.2, 372.74), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.002", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (231.83, 166.84), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.002", "Index"), ("Value", "Named Attribute.003", "Attribute"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (234.69, -130.05), None, (("Geometry", "Reroute.005", "Output"), ("Value", "Named Attribute.002", "Exists"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (235.31, -335.95), None, (("Geometry", "Reroute.005", "Output"), ("Value", "Named Attribute.003", "Exists"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (622.95, -118.02), None, (("Geometry", "Reroute.002", "Output"), ("Name", "Reroute.020", "Output"), ("Value", "Sample Index.002", "Value"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1032.57, -76.2), None, (("Geometry", "Switch", "Output"), ("Name", "Reroute.019", "Output"), ("Value", "Sample Index.003", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (828.07, -234.66), None, (("False", "Reroute.002", "Output"), ("Switch", "Sample Index.004", "Value"), ("True", "Store Named Attribute.002", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1216.0, -259.91), None, (("False", "Switch", "Output"), ("Switch", "Sample Index.005", "Value"), ("True", "Store Named Attribute.003", "Geometry"), )),
        }