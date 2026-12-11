from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPRetrieveSegmentKnot(CustomGeometryGroup):
    _name = "SP - Retrieve Segment Knot"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_retrieve_segment_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment = tree.inputs.geometry("Segment")
        knot_name = tree.inputs.string("Knot Name", "Knot", optional_label=True)
        multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity", optional_label=True)
        custom_knot_unique = tree.outputs.float("Custom Knot Unique")
        custom_knot_exists = tree.outputs.boolean("Custom knot exists")
        custom_multiplicity = tree.outputs.integer("Custom Multiplicity")
        uses_existing_mult = tree.outputs.boolean("Uses Existing Mult")

        with g.Frame():
            index = g.Index()
            index_1 = g.Index().props(hide=True)
            integer_math = g.DomainSize(segment).o.point_count - 1
            compare = index >= integer_math
            integer_math_1 = (index_1.o.index - integer_math).props(hide=True)
            integer_math_2 = (index_1.o.index - integer_math_1).props(hide=True)
            compare_1 = index >= (integer_math + integer_math).props(hide=True)
        reroute = g.Reroute(input=compare).props(width=19.0)
        reroute_1 = g.Reroute(input=compare_1).props(width=19.0)
        reroute_2 = g.Reroute(input=segment).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        string = g.String("1")
        sample_index = g.SampleIndex.point.float(reroute_3, g.NamedAttribute.float(g.JoinStrings((knot_name, string)).props(hide=True)).o.attribute, integer_math_1).props(hide=True)
        string_1 = g.String("0")
        named_attribute = g.NamedAttribute.float(g.JoinStrings((knot_name, string_1)).props(hide=True))
        compare_2 = g.Compare.float.equal(named_attribute.o.attribute, 340_282_350_000_000_000_000_000_000_000_000_000_000.0, 0.0).props(width=100.0, hide=True)
        boolean_math = ((~compare_2.o.result).props(width=100.0, hide=True) & named_attribute.o.exists).props(width=100.0, hide=True)
        sample_index_1 = g.SampleIndex.point.boolean(reroute_3, boolean_math).props(hide=True)
        sample_index_2 = g.SampleIndex.point.float(reroute_3, named_attribute.o.attribute, g.Index().props(hide=True)).props(hide=True)
        string_2 = g.String("2")
        with g.Frame("Get existing mult"):
            reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            named_attribute_1 = g.NamedAttribute.integer(g.JoinStrings((multiplicity_name, string)).props(hide=True)).props(width=108.65)
            sample_index_3 = g.SampleIndex.point.integer(reroute_4, named_attribute_1.o.attribute, integer_math_1).props(hide=True)
            named_attribute_2 = g.NamedAttribute.integer(g.JoinStrings((multiplicity_name, string_1)).props(hide=True)).props(width=108.65)
            sample_index_4 = g.SampleIndex.point.integer(reroute_4, named_attribute_2.o.attribute, g.Index().props(hide=True)).props(hide=True)
            (
                (sample_index_1.o.value & g.SampleIndex.point.boolean(reroute_4, named_attribute_2.o.exists).props(hide=True)).props(width=100.0, hide=True)
                >> uses_existing_mult
            )
            named_attribute_3 = g.NamedAttribute.integer(g.JoinStrings((multiplicity_name, string_2)).props(hide=True)).props(width=108.65)
            sample_index_5 = g.SampleIndex.point.integer(reroute_4, named_attribute_3.o.attribute, integer_math_2).props(hide=True)
            (
                reroute_1.o.output.switch.integer(reroute.o.output.switch.integer(sample_index_4, sample_index_3), sample_index_5)
                >> custom_multiplicity
            )
        sample_index_6 = g.SampleIndex.point.float(reroute_3, g.NamedAttribute.float(g.JoinStrings((knot_name, string_2)).props(hide=True)).o.attribute, integer_math_2).props(hide=True)
        switch = reroute_1.o.output.switch.float(reroute.o.output.switch.float(sample_index_2, sample_index), sample_index_6)
        with g.Frame("Inf"):
            reroute_5 = g.Reroute(input=switch).props(width=19.0)
            compare_3 = g.Compare.float.equal(reroute_5, 340_282_350_000_000_000_000_000_000_000_000_000_000.0, 0.0).props(width=100.0, hide=True)
            (
                compare_3.o.result.switch.float(reroute_5, 1.0).props(hide=True)
                >> custom_knot_unique
            )

        sample_index_1 >> custom_knot_exists

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (985.22, -40.16), "Frame.007", (("Boolean", "Sample Index.017", "Value"), ("Boolean#1", "Sample Index.020", "Value"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-4.76, 69.71), None, (("Boolean", "Compare.001", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (-4.18, 33.56), None, (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Named Attribute.005", "Exists"), )),
            "Compare": ("FunctionNodeCompare", (62.54, -44.84), "Frame.001", (("A", "Reroute.071", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (-15.23, 108.89), None, (("A", "Named Attribute.005", "Attribute"), )),
            "Compare.002": ("FunctionNodeCompare", (636.08, -30.17), "Frame", (("A", "Index", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (643.39, -184.01), "Frame", (("A", "Index", "Index"), ("B", "Integer Math.003", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.1, -199.29), "Frame", (("Geometry", "Group Input", "Segment"), )),
            "Frame": ("NodeFrame", (-778.76, 1044.53), None, ()),
            "Frame.001": ("NodeFrame", (758.06, 548.56), None, ()),
            "Frame.007": ("NodeFrame", (-581.82, -93.35), None, ()),
            "Group Input": ("NodeGroupInput", (-1010.95, 1.66), None, ()),
            "Group Output": ("NodeGroupOutput", (1127.11, -53.24), None, (("Custom Knot Unique", "Switch.010", "Output"), ("Custom Multiplicity", "Switch.019", "Output"), ("Custom knot exists", "Sample Index.017", "Value"), ("Uses Existing Mult", "Boolean Math.001", "Boolean"), )),
            "Index": ("GeometryNodeInputIndex", (424.88, -88.0), "Frame", ()),
            "Index.005": ("GeometryNodeInputIndex", (-141.5, 514.13), None, ()),
            "Index.006": ("GeometryNodeInputIndex", (490.87, -170.7), "Frame.007", ()),
            "Index.007": ("GeometryNodeInputIndex", (212.55, -359.51), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (183.61, -215.19), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (422.23, -292.89), "Frame", (("Value", "Index.007", "Index"), ("Value#1", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (414.03, -349.56), "Frame", (("Value", "Index.007", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (424.42, -243.13), "Frame", (("Value", "Integer Math", "Value"), ("Value#1", "Integer Math", "Value"), )),
            "Join Strings": ("GeometryNodeStringJoin", (-660.75, 317.11), None, (("Strings", "Group Input", "Knot Name"), ("Strings", "String", "String"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (34.87, -172.19), "Frame.007", (("Strings", "Group Input", "Multiplicity Name"), ("Strings", "String", "String"), )),
            "Join Strings.002": ("GeometryNodeStringJoin", (-660.75, 355.74), None, (("Strings", "Group Input", "Knot Name"), ("Strings", "String.001", "String"), )),
            "Join Strings.003": ("GeometryNodeStringJoin", (34.87, -130.26), "Frame.007", (("Strings", "Group Input", "Multiplicity Name"), ("Strings", "String.001", "String"), )),
            "Join Strings.004": ("GeometryNodeStringJoin", (-657.52, 275.19), None, (("Strings", "Group Input", "Knot Name"), ("Strings", "String.002", "String"), )),
            "Join Strings.005": ("GeometryNodeStringJoin", (30.04, -222.98), "Frame.007", (("Strings", "Group Input", "Multiplicity Name"), ("Strings", "String.002", "String"), )),
            "Named Attribute.005": ("GeometryNodeInputNamedAttribute", (-484.17, 567.7), None, (("Name", "Join Strings.002", "String"), )),
            "Named Attribute.006": ("GeometryNodeInputNamedAttribute", (-483.37, 439.79), None, (("Name", "Join Strings", "String"), )),
            "Named Attribute.007": ("GeometryNodeInputNamedAttribute", (-484.98, 305.15), None, (("Name", "Join Strings.004", "String"), )),
            "Named Attribute.008": ("GeometryNodeInputNamedAttribute", (249.87, -46.38), "Frame.007", (("Name", "Join Strings.003", "String"), )),
            "Named Attribute.009": ("GeometryNodeInputNamedAttribute", (248.21, -179.48), "Frame.007", (("Name", "Join Strings.001", "String"), )),
            "Named Attribute.010": ("GeometryNodeInputNamedAttribute", (249.01, -306.86), "Frame.007", (("Name", "Join Strings.005", "String"), )),
            "Reroute": ("NodeReroute", (242.2, 924.66), None, (("Input", "Compare.002", "Result"), )),
            "Reroute.001": ("NodeReroute", (466.91, 770.24), None, (("Input", "Compare.003", "Result"), )),
            "Reroute.003": ("NodeReroute", (697.23, -93.48), "Frame.007", (("Input", "Reroute.048", "Output"), )),
            "Reroute.032": ("NodeReroute", (-40.99, 413.34), None, (("Input", "Reroute.048", "Output"), )),
            "Reroute.048": ("NodeReroute", (-331.1, -40.71), None, (("Input", "Group Input", "Segment"), )),
            "Reroute.071": ("NodeReroute", (35.21, -48.95), "Frame.001", (("Input", "Switch.018", "Output"), )),
            "Sample Index.017": ("GeometryNodeSampleIndex", (166.46, 43.05), None, (("Geometry", "Reroute.032", "Output"), ("Value", "Boolean Math.004", "Boolean"), )),
            "Sample Index.018": ("GeometryNodeSampleIndex", (51.17, 526.13), None, (("Geometry", "Reroute.032", "Output"), ("Index", "Index.005", "Index"), ("Value", "Named Attribute.005", "Attribute"), )),
            "Sample Index.019": ("GeometryNodeSampleIndex", (730.42, -133.32), "Frame.007", (("Geometry", "Reroute.003", "Output"), ("Index", "Index.006", "Index"), ("Value", "Named Attribute.008", "Attribute"), )),
            "Sample Index.020": ("GeometryNodeSampleIndex", (742.94, -61.47), "Frame.007", (("Geometry", "Reroute.003", "Output"), ("Value", "Named Attribute.008", "Exists"), )),
            "Sample Index.021": ("GeometryNodeSampleIndex", (47.57, 475.6), None, (("Geometry", "Reroute.032", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Named Attribute.006", "Attribute"), )),
            "Sample Index.022": ("GeometryNodeSampleIndex", (730.42, -204.84), "Frame.007", (("Geometry", "Reroute.003", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Named Attribute.009", "Attribute"), )),
            "Sample Index.023": ("GeometryNodeSampleIndex", (43.94, 421.5), None, (("Geometry", "Reroute.032", "Output"), ("Index", "Integer Math.002", "Value"), ("Value", "Named Attribute.007", "Attribute"), )),
            "Sample Index.024": ("GeometryNodeSampleIndex", (730.42, -276.36), "Frame.007", (("Geometry", "Reroute.003", "Output"), ("Index", "Integer Math.002", "Value"), ("Value", "Named Attribute.010", "Attribute"), )),
            "String": ("FunctionNodeInputString", (-1007.72, -318.17), None, ()),
            "String.001": ("FunctionNodeInputString", (-1007.72, -256.64), None, ()),
            "String.002": ("FunctionNodeInputString", (-1006.11, -381.06), None, ()),
            "Switch.010": ("GeometryNodeSwitch", (59.05, -98.81), "Frame.001", (("False", "Reroute.071", "Output"), ("Switch", "Compare", "Result"), )),
            "Switch.016": ("GeometryNodeSwitch", (325.45, 539.73), None, (("False", "Sample Index.018", "Value"), ("Switch", "Reroute", "Output"), ("True", "Sample Index.021", "Value"), )),
            "Switch.017": ("GeometryNodeSwitch", (972.4, -129.17), "Frame.007", (("False", "Sample Index.019", "Value"), ("Switch", "Reroute", "Output"), ("True", "Sample Index.022", "Value"), )),
            "Switch.018": ("GeometryNodeSwitch", (539.65, 427.08), None, (("False", "Switch.016", "Output"), ("Switch", "Reroute.001", "Output"), ("True", "Sample Index.023", "Value"), )),
            "Switch.019": ("GeometryNodeSwitch", (1196.41, -223.89), "Frame.007", (("False", "Switch.017", "Output"), ("Switch", "Reroute.001", "Output"), ("True", "Sample Index.024", "Value"), )),
        }