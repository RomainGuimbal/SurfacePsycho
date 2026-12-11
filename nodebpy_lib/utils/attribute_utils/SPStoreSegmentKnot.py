from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPStoreSegmentKnot(CustomGeometryGroup):
    _name = "SP - Store Segment Knot"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_store_segment_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP", description="Geometry to store a new attribute with the given name on")
        knot_support = tree.inputs.geometry("Knot support", description="Geometry to sample a value on")
        unique_knot = tree.inputs.float("Unique Knot", 0.0)
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        knot_name = tree.inputs.string("Knot Name", "Knot", optional_label=True)
        multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity", optional_label=True)
        segment_cp_1 = tree.outputs.geometry("Segment CP")

        domain_size = g.DomainSize(segment_cp).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = domain_size.o.point_count - 1
        compare = g.Index() < integer_math
        integer_math_1 = (integer_math + g.Index()).props(hide=True)
        integer_math_2 = (integer_math_1 + integer_math).props(hide=True)
        reroute = g.Reroute(input=multiplicity_name).props(width=19.0)
        reroute_1 = g.Reroute(input=knot_name).props(width=19.0)
        string = g.String("1")
        join_strings = g.JoinStrings((reroute_1, string))
        join_strings_1 = g.JoinStrings((reroute, string))
        string_1 = g.String("2")
        join_strings_2 = g.JoinStrings((reroute, string_1))
        join_strings_3 = g.JoinStrings((reroute_1, string_1))
        string_2 = g.String("0")
        join_strings_4 = g.JoinStrings((reroute_1, string_2))
        join_strings_5 = g.JoinStrings((reroute, string_2))
        switch = compare.switch.float(true=g.SampleIndex.point.float(knot_support, unique_knot, integer_math_1).props(hide=True))
        switch_1 = compare.switch.float(true=unique_knot)
        switch_2 = compare.switch.integer(true=multiplicity)
        switch_3 = compare.switch.integer(true=g.SampleIndex.point.integer(knot_support, multiplicity, integer_math_1).props(hide=True))
        switch_4 = compare.switch.float(true=g.SampleIndex.point.float(knot_support, unique_knot, integer_math_2).props(hide=True))
        switch_5 = compare.switch.integer(true=g.SampleIndex.point.integer(knot_support, multiplicity, integer_math_2).props(hide=True))
        with g.Frame():
            (
                (((((g.StoreNamedAttribute.point.float(segment_cp, name=join_strings_4, value=switch_1).props(width=140.0, hide=True) >> g.StoreNamedAttribute.point.float(name=join_strings, value=switch)).props(width=140.0, hide=True) >> g.StoreNamedAttribute.point.float(name=join_strings_3, value=switch_4)).props(width=140.0, hide=True) >> g.StoreNamedAttribute.point.integer(name=join_strings_5, value=switch_2)).props(width=140.0, hide=True) >> g.StoreNamedAttribute.point.integer(name=join_strings_1, value=switch_3)).props(width=140.0, hide=True) >> g.StoreNamedAttribute.point.integer(name=join_strings_2, value=switch_5)).props(width=140.0, hide=True)
                >> segment_cp_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (319.37, 224.37), None, (("A", "Index.001", "Index"), ("B", "Integer Math.001", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-401.49, 169.47), None, (("Geometry", "Group Input", "Segment CP"), )),
            "Frame": ("NodeFrame", (1155.71, 156.49), None, ()),
            "Group Input": ("NodeGroupInput", (-597.84, -12.47), None, ()),
            "Group Output": ("NodeGroupOutput", (1566.55, 68.26), None, (("Segment CP", "Store Named Attribute.008", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-8.53, -266.24), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (131.43, 194.82), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1.72, -335.19), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Index", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-223.77, 178.38), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-5.04, -387.43), None, (("Value", "Integer Math", "Value"), ("Value#1", "Integer Math.001", "Value"), )),
            "Join Strings": ("GeometryNodeStringJoin", (304.84, -564.9), None, (("Strings", "Reroute.001", "Output"), ("Strings", "String", "String"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (304.84, -819.63), None, (("Strings", "Reroute", "Output"), ("Strings", "String", "String"), )),
            "Join Strings.002": ("GeometryNodeStringJoin", (304.84, -904.54), None, (("Strings", "Reroute", "Output"), ("Strings", "String.001", "String"), )),
            "Join Strings.003": ("GeometryNodeStringJoin", (304.84, -649.81), None, (("Strings", "Reroute.001", "Output"), ("Strings", "String.001", "String"), )),
            "Join Strings.004": ("GeometryNodeStringJoin", (304.84, -479.99), None, (("Strings", "Reroute.001", "Output"), ("Strings", "String.002", "String"), )),
            "Join Strings.005": ("GeometryNodeStringJoin", (304.84, -734.72), None, (("Strings", "Reroute", "Output"), ("Strings", "String.002", "String"), )),
            "Reroute": ("NodeReroute", (162.7, -601.71), None, (("Input", "Group Input", "Multiplicity Name"), )),
            "Reroute.001": ("NodeReroute", (171.63, -580.13), None, (("Input", "Group Input", "Knot Name"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (309.96, -15.85), None, (("Geometry", "Group Input", "Knot support"), ("Index", "Integer Math", "Value"), ("Value", "Group Input", "Unique Knot"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (309.96, -95.55), None, (("Geometry", "Group Input", "Knot support"), ("Index", "Integer Math", "Value"), ("Value", "Group Input", "Multiplicity"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (309.96, -175.25), None, (("Geometry", "Group Input", "Knot support"), ("Index", "Integer Math.003", "Value"), ("Value", "Group Input", "Unique Knot"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (309.96, -254.95), None, (("Geometry", "Group Input", "Knot support"), ("Index", "Integer Math.003", "Value"), ("Value", "Group Input", "Multiplicity"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (29.92, -44.37), "Frame", (("Geometry", "Group Input", "Segment CP"), ("Name", "Join Strings.004", "String"), ("Value", "Switch.002", "Output"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (29.92, -340.47), "Frame", (("Geometry", "Store Named Attribute.007", "Geometry"), ("Name", "Join Strings.005", "String"), ("Value", "Switch.003", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (29.92, -143.07), "Frame", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Name", "Join Strings", "String"), ("Value", "Switch.001", "Output"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (29.92, -439.17), "Frame", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Name", "Join Strings.001", "String"), ("Value", "Switch.004", "Output"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (29.92, -241.77), "Frame", (("Geometry", "Store Named Attribute.005", "Geometry"), ("Name", "Join Strings.003", "String"), ("Value", "Switch.005", "Output"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (29.92, -537.87), "Frame", (("Geometry", "Store Named Attribute.006", "Geometry"), ("Name", "Join Strings.002", "String"), ("Value", "Switch.006", "Output"), )),
            "String": ("FunctionNodeInputString", (-11.84, -777.49), None, ()),
            "String.001": ("FunctionNodeInputString", (-13.03, -838.88), None, ()),
            "String.002": ("FunctionNodeInputString", (-11.84, -718.47), None, ()),
            "Switch.001": ("GeometryNodeSwitch", (686.41, 293.88), None, (("Switch", "Compare", "Result"), ("True", "Sample Index", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (686.41, 444.21), None, (("Switch", "Compare", "Result"), ("True", "Group Input", "Unique Knot"), )),
            "Switch.003": ("GeometryNodeSwitch", (686.41, -6.78), None, (("Switch", "Compare", "Result"), ("True", "Group Input", "Multiplicity"), )),
            "Switch.004": ("GeometryNodeSwitch", (686.41, -154.93), None, (("Switch", "Compare", "Result"), ("True", "Sample Index.001", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (686.41, 143.55), None, (("Switch", "Compare", "Result"), ("True", "Sample Index.002", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (686.41, -303.07), None, (("Switch", "Compare", "Result"), ("True", "Sample Index.003", "Value"), )),
        }