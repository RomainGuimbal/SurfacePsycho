from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPInputFromNURBSAttributes(CustomGeometryGroup):
    _name = "SP - Input from NURBS Attributes"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_input_from_nurbs_attributes", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        bundle = tree.outputs.bundle("Bundle")

        named_attribute = g.NamedAttribute.integer("Degrees")
        named_attribute_1 = g.NamedAttribute.boolean("IsClamped")
        named_attribute_2 = g.NamedAttribute.boolean("IsPeriodic")
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid")
        degree_u = separate_bundle.items.integer("Degree U")
        degree_v = separate_bundle.items.integer("Degree V")
        u_count = separate_bundle.items.integer("U Count")
        v_count = separate_bundle.items.integer("V Count")
        clamped_u = separate_bundle.items.boolean("Clamped U")
        clamped_v = separate_bundle.items.boolean("Clamped V")
        cyclic_u = separate_bundle.items.boolean("Cyclic U")
        cyclic_v = separate_bundle.items.boolean("Cyclic V")
        reroute = g.Reroute(input=grid.output).props(width=19.0)
        reroute_1 = g.Reroute(input=grid.output).props(width=19.0)
        reroute_2 = g.Reroute(input=grid.output).props(width=19.0)
        sample_index = g.SampleIndex.point.boolean(reroute_1, named_attribute_1.o.exists)
        sample_index_1 = g.SampleIndex.point.integer(reroute, named_attribute.o.attribute)
        sample_index_2 = g.SampleIndex.point.integer(reroute, named_attribute.o.attribute, 1)
        boolean_math = (sample_index_1 > 0) & (sample_index_2 > 0) & g.SampleIndex.point.boolean(reroute, named_attribute.o.exists)
        sample_index_3 = g.SampleIndex.point.boolean(reroute_2, named_attribute_2.o.exists)
        switch = boolean_math.switch.integer(g.Reroute(input=degree_u.output).props(width=19.0), sample_index_1)
        switch_1 = boolean_math.switch.integer(g.Reroute(input=degree_v.output).props(width=19.0), sample_index_2)
        switch_2 = sample_index.o.value.switch.boolean(g.Reroute(input=clamped_u.output).props(width=19.0), g.SampleIndex.point.boolean(reroute_1, named_attribute_1.o.attribute))
        switch_3 = sample_index.o.value.switch.boolean(g.Reroute(input=clamped_v.output).props(width=19.0), g.SampleIndex.point.boolean(reroute_1, named_attribute_1.o.attribute, 1))
        switch_4 = sample_index_3.o.value.switch.boolean(g.Reroute(input=cyclic_u.output).props(width=19.0), g.SampleIndex.point.boolean(reroute_2, named_attribute_2.o.attribute))
        switch_5 = sample_index_3.o.value.switch.boolean(g.Reroute(input=cyclic_v.output).props(width=19.0), g.SampleIndex.point.boolean(reroute_2, named_attribute_2.o.attribute, 1))
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(grid.output, "Grid", structure_type="SINGLE")
        combine_bundle.items.integer(switch, "Degree U", structure_type="SINGLE")
        combine_bundle.items.integer(switch_1, "Degree V", structure_type="SINGLE")
        combine_bundle.items.integer(u_count.output, "U Count", structure_type="SINGLE")
        combine_bundle.items.integer(v_count.output, "V Count", structure_type="SINGLE")
        combine_bundle.items.boolean(switch_2, "Clamped U", structure_type="SINGLE")
        combine_bundle.items.boolean(switch_3, "Clamped V", structure_type="SINGLE")
        combine_bundle.items.boolean(switch_4, "Cyclic U", structure_type="SINGLE")
        combine_bundle.items.boolean(switch_5, "Cyclic V", structure_type="SINGLE")

        combine_bundle.o.bundle >> bundle

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.006": ("FunctionNodeBooleanMath", (340.67, 215.05), None, (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Sample Index", "Value"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (168.15, 318.45), None, (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (1019.47, -198.28), None, (("Clamped U", "Switch.005", "Output"), ("Clamped V", "Switch.006", "Output"), ("Cyclic U", "Switch.007", "Output"), ("Cyclic V", "Switch.008", "Output"), ("Degree U", "Switch.003", "Output"), ("Degree V", "Switch.004", "Output"), ("Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "Compare.006": ("FunctionNodeCompare", (-9.24, 445.98), None, (("A", "Sample Index.002", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (-13.14, 284.94), None, (("A", "Sample Index.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-855.76, -386.14), None, ()),
            "Group Output": ("NodeGroupOutput", (1206.49, -194.71), None, (("Bundle", "Combine Bundle.001", "Bundle"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-522.61, 171.33), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (-296.69, -690.21), None, ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (-317.98, -1260.66), None, ()),
            "Reroute": ("NodeReroute", (342.98, -349.99), None, (("Input", "Separate Bundle", "Clamped U"), )),
            "Reroute.001": ("NodeReroute", (342.76, -373.01), None, (("Input", "Separate Bundle", "Clamped V"), )),
            "Reroute.002": ("NodeReroute", (342.31, -419.04), None, (("Input", "Separate Bundle", "Cyclic V"), )),
            "Reroute.003": ("NodeReroute", (342.53, -396.02), None, (("Input", "Separate Bundle", "Cyclic U"), )),
            "Reroute.063": ("NodeReroute", (347.12, -260.07), None, (("Input", "Separate Bundle", "Degree U"), )),
            "Reroute.064": ("NodeReroute", (346.89, -283.09), None, (("Input", "Separate Bundle", "Degree V"), )),
            "Reroute.087": ("NodeReroute", (-322.82, 9.56), None, (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.088": ("NodeReroute", (-53.8, -782.83), None, (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.089": ("NodeReroute", (-54.92, -1398.11), None, (("Input", "Separate Bundle", "Grid"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (167.94, 141.68), None, (("Geometry", "Reroute.087", "Output"), ("Value", "Named Attribute.001", "Exists"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (12.07, -424.54), None, (("Geometry", "Reroute.088", "Output"), ("Value", "Named Attribute.002", "Exists"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-239.82, 328.11), None, (("Geometry", "Reroute.087", "Output"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-239.82, 118.93), None, (("Geometry", "Reroute.087", "Output"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (20.85, -629.73), None, (("Geometry", "Reroute.088", "Output"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (18.39, -833.16), None, (("Geometry", "Reroute.088", "Output"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (10.71, -1241.73), None, (("Geometry", "Reroute.089", "Output"), ("Value", "Named Attribute.003", "Attribute"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (8.25, -1445.17), None, (("Geometry", "Reroute.089", "Output"), ("Value", "Named Attribute.003", "Attribute"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (10.95, -1039.82), None, (("Geometry", "Reroute.089", "Output"), ("Value", "Named Attribute.003", "Exists"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-651.7, -184.84), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Switch.003": ("GeometryNodeSwitch", (626.67, 185.69), None, (("False", "Reroute.063", "Output"), ("Switch", "Boolean Math.006", "Boolean"), ("True", "Sample Index.002", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (635.02, -4.8), None, (("False", "Reroute.064", "Output"), ("Switch", "Boolean Math.006", "Boolean"), ("True", "Sample Index.003", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (573.95, -371.71), None, (("False", "Reroute", "Output"), ("Switch", "Sample Index.001", "Value"), ("True", "Sample Index.004", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (573.28, -524.06), None, (("False", "Reroute.001", "Output"), ("Switch", "Sample Index.001", "Value"), ("True", "Sample Index.005", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (572.83, -987.0), None, (("False", "Reroute.003", "Output"), ("Switch", "Sample Index.008", "Value"), ("True", "Sample Index.006", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (572.16, -1139.34), None, (("False", "Reroute.002", "Output"), ("Switch", "Sample Index.008", "Value"), ("True", "Sample Index.007", "Value"), )),
        }