from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPReIndexClampedCyclicSegment(CustomGeometryGroup):
    _name = "SP - Re-Index Clamped-Cyclic Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_re_index_clamped_cyclic_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        enable = tree.inputs.boolean("Enable", False, structure_type="SINGLE", force_non_field=True)
        mesh = tree.inputs.geometry("Mesh")
        index_of_first_point = tree.inputs.integer("Index of First Point", 0, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(mesh).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        named_attribute = g.NamedAttribute.float("Weight")
        named_attribute_1 = g.NamedAttribute.integer("Degree")
        reroute = g.Reroute(input=mesh).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        integer_math = (g.Index().o.index + g.SampleIndex.point.integer(reroute, index_of_first_point)) % domain_size.o.point_count
        set_position = g.SetPosition(geometry=reroute_3, position=g.Position().o.position.point.at(integer_math))
        store_named_attribute = g.StoreNamedAttribute.point.boolean(set_position, name="Endpoints", value=g.NamedAttribute.boolean("Endpoints").o.attribute.point.at(integer_math)).props(width=140.0)
        store_named_attribute_1 = g.StoreNamedAttribute.point.float(store_named_attribute, name="Weight", value=named_attribute.o.attribute.point.at(integer_math)).props(width=140.0)
        switch = g.SampleIndex.point.boolean(reroute_3, named_attribute.o.exists).o.value.switch.geometry(store_named_attribute, store_named_attribute_1)
        store_named_attribute_2 = g.StoreNamedAttribute.point.integer(switch, name="Degree", value=named_attribute_1.o.attribute.point.at(integer_math)).props(width=140.0)
        switch_1 = g.SampleIndex.point.boolean(reroute_3, named_attribute_1.o.exists).o.value.switch.geometry(switch, store_named_attribute_2)
        (
            ((domain_size.o.point_count > 2) & enable).switch.geometry(reroute_1, switch_1)
            >> geometry
        )
        _transfer_attributes = g.TransferAttributes(source=reroute_2, attribute_names=g.GetAttributeNames(reroute_2), pattern_mode="Exact")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (259.28, -754.03), None, (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Group Input", "Enable"), )),
            "Compare.001": ("FunctionNodeCompare", (51.7, -526.14), None, (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-208.73, -429.54), None, (("Geometry", "Group Input", "Mesh"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (798.79, 111.57), None, (("Index", "Integer Math.004", "Value"), ("Value", "Position.001", "Position"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (848.29, -98.24), None, (("Index", "Integer Math.004", "Value"), ("Value", "Named Attribute", "Attribute"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (843.16, -234.06), None, (("Index", "Integer Math.004", "Value"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (846.59, -366.82), None, (("Index", "Integer Math.004", "Value"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Get Attribute Names": ("GeometryNodeGetAttributeNames", (1547.13, -628.69), None, (("Geometry", "Reroute.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-913.02, 30.42), None, ()),
            "Group Output": ("NodeGroupOutput", (2450.03, 50.99), None, (("Geometry", "Switch", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (-160.61, -118.08), None, ()),
            "Integer Math.004": ("FunctionNodeIntegerMath", (339.75, -110.54), None, (("Value", "Integer Math.005", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (3.43, -89.88), None, (("Value", "Index.002", "Index"), ("Value#1", "Sample Index", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (635.26, -91.52), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (630.14, -227.34), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (633.57, -360.11), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (590.05, 79.53), None, ()),
            "Reroute": ("NodeReroute", (412.21, -17.46), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (-295.75, -27.57), None, (("Input", "Group Input", "Mesh"), )),
            "Reroute.002": ("NodeReroute", (506.99, -573.73), None, (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (1427.4, -591.39), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.004": ("NodeReroute", (893.71, 320.79), None, (("Input", "Reroute", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-162.1, -189.31), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Group Input", "Index of First Point"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1107.97, 440.16), None, (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute.001", "Exists"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1101.65, 652.6), None, (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute.002", "Exists"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1097.5, 212.2), None, (("Geometry", "Reroute.004", "Output"), ("Position", "Evaluate at Index.002", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1287.95, 212.54), None, (("Geometry", "Set Position.001", "Geometry"), ("Value", "Evaluate at Index.003", "Value"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1456.38, 123.82), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Evaluate at Index.004", "Value"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1799.52, 34.97), None, (("Geometry", "Switch.001", "Output"), ("Value", "Evaluate at Index.005", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (2172.74, 39.66), None, (("False", "Reroute", "Output"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Switch.002", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1646.8, 206.85), None, (("False", "Store Named Attribute", "Geometry"), ("Switch", "Sample Index.001", "Value"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (1992.33, 197.37), None, (("False", "Switch.001", "Output"), ("Switch", "Sample Index.002", "Value"), ("True", "Store Named Attribute.002", "Geometry"), )),
            "Transfer Attributes": ("GeometryNodeTransferAttributes", (1798.52, -456.87), None, (("Attribute Names", "Get Attribute Names", "Names"), ("Source", "Reroute.003", "Output"), )),
        }