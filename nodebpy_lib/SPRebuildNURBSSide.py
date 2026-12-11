from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPRebuildNURBSSide(CustomGeometryGroup):
    _name = "SP - Rebuild NURBS Side"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_rebuild_nurbs_side", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        geom_info = tree.inputs.bundle("Geom Info")
        segment = tree.inputs.integer("Segment", 0)
        geometry = tree.outputs.geometry("Geometry")

        integer_math = (segment % 2).props(hide=True)
        reroute = g.Reroute(input=segment_cp).props(width=19.0)
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid")
        degree_u = separate_bundle.items.integer("Degree U")
        degree_v = separate_bundle.items.integer("Degree V")
        separate_bundle.items.integer("U Count")
        separate_bundle.items.integer("V Count")
        separate_bundle.items.boolean("Clamped U")
        separate_bundle.items.boolean("Clamped V")
        separate_bundle.items.boolean("Cyclic U")
        separate_bundle.items.boolean("Cyclic V")
        reroute_1 = g.Reroute(input=grid.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        named_attribute = g.NamedAttribute.float(g.Switch.string(integer_math, "Knot U", "Knot V"))
        store_named_attribute = g.StoreNamedAttribute.point.float(reroute, name="Knot", value=g.SampleIndex.point.float(reroute_2, named_attribute.o.attribute, g.Index())).props(width=140.0)
        named_attribute_1 = g.NamedAttribute.integer(g.Switch.string(integer_math, "Multiplicity U", "Multiplicity V").props(width=175.21))
        switch = g.SampleIndex.point.boolean(reroute_2, named_attribute.o.exists).o.value.switch.geometry(reroute, store_named_attribute)
        store_named_attribute_1 = g.StoreNamedAttribute.point.integer(switch, name="Multiplicity", value=g.SampleIndex.point.integer(reroute_3, named_attribute_1.o.attribute, g.Index())).props(width=140.0)
        (
            (g.SampleIndex.point.boolean(reroute_3, named_attribute_1.o.exists).o.value.switch.geometry(switch, store_named_attribute_1) >> g.StoreNamedAttribute.point.integer(name="Degree", value=g.Switch.integer(integer_math, degree_u.output, degree_v.output))).props(width=140.0)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-1156.45, 12.81), None, ()),
            "Group Output": ("NodeGroupOutput", (914.67, -40.2), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Index.001": ("GeometryNodeInputIndex", (-107.58, 306.92), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (-104.09, -59.48), None, ()),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-649.37, -11.8), None, (("Value", "Group Input", "Segment"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-99.75, 244.39), None, (("Name", "Switch.005", "Output"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-104.87, -128.8), None, (("Name", "Switch.006", "Output"), )),
            "Reroute.001": ("NodeReroute", (309.27, 387.5), None, (("Input", "Group Input", "Segment CP"), )),
            "Reroute.003": ("NodeReroute", (76.45, 160.11), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.004": ("NodeReroute", (91.97, -245.22), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.005": ("NodeReroute", (21.17, 3.42), None, (("Input", "Separate Bundle.001", "Grid"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (135.51, 408.71), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.001", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (128.88, 198.36), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (125.57, -8.04), None, (("Geometry", "Reroute.004", "Output"), ("Index", "Index.002", "Index"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (118.94, -218.39), None, (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute.001", "Exists"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-807.83, -105.46), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (361.09, 359.28), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Sample Index", "Value"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (353.64, -55.42), None, (("Geometry", "Switch.007", "Output"), ("Value", "Sample Index.002", "Value"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (466.74, -402.05), None, (("Geometry", "Switch.008", "Output"), ("Value", "Switch.009", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (-286.32, 240.21), None, (("Switch", "Integer Math.005", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (-313.42, -77.52), None, (("Switch", "Integer Math.005", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (534.77, 306.17), None, (("False", "Reroute.001", "Output"), ("Switch", "Sample Index.001", "Value"), ("True", "Store Named Attribute", "Geometry"), )),
            "Switch.008": ("GeometryNodeSwitch", (527.03, -94.81), None, (("False", "Switch.007", "Output"), ("Switch", "Sample Index.003", "Value"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.009": ("GeometryNodeSwitch", (123.46, -438.68), None, (("False", "Separate Bundle.001", "Degree U"), ("Switch", "Integer Math.005", "Value"), ("True", "Separate Bundle.001", "Degree V"), )),
        }