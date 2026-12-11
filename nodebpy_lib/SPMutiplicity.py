from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMutiplicity(CustomGeometryGroup):
    _name = "SP - Mutiplicity"
    _color_tag = "CONVERTER"
    _tree_properties = {"node_tool_idname": "geometry.sp_mutiplicity", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        p_count = tree.inputs.integer("P Count", 0)
        degree = tree.inputs.integer("Degree", 0)
        custom_knot_exists = tree.inputs.boolean("Custom Knot Exists", False)
        cp = tree.inputs.geometry("CP")
        mult_name = tree.inputs.string("Mult Name", "Multiplicity U")
        clamped = tree.inputs.boolean("Clamped", False)
        multiplicity = tree.outputs.integer("Multiplicity")

        with g.Frame("Auto mult"):
            index = g.Index()
            index_1 = g.Index()
            reroute = g.Reroute(input=p_count).props(width=18.0)
            reroute_1 = g.Reroute(input=degree).props(width=18.0)
            integer_math = (reroute.o.output - reroute_1).props(hide=True)
            boolean_math = (g.Compare.integer.equal(index, 0).props(label="=0", hide=True).o.result | g.Compare.integer.equal(index, integer_math).props(label="=lest knot id", hide=True)).props(width=100.0, hide=True)
            switch = boolean_math.switch.integer(1, (reroute_1.o.output + 1).props(label="degree +1", hide=True))
            switch_1 = (index_1 <= integer_math).props(hide=True).switch.integer(true=switch).props(label="clear tail")
            switch_2 = g.Reroute(input=g.Reroute(input=clamped).props(width=18.0).o.output).props(width=18.0).o.output.switch.integer((index_1 <= reroute.o.output + reroute_1 - 1).props(hide=True).switch.integer(true=1), switch_1).props(label="unclamped")
        with g.Frame("Get existing"):
            with g.Frame("Custom Mult"):
                named_attribute = g.NamedAttribute.integer(mult_name).props(width=108.65)
                sample_index = g.SampleIndex.point.boolean(cp, named_attribute.o.exists).props(hide=True)
            boolean_math_1 = (custom_knot_exists & sample_index).props(width=100.0, hide=True)
        (
            boolean_math_1.switch.integer(switch_2, named_attribute.o.attribute).props(label="Auto mult if no mult", width=137.0)
            >> multiplicity
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (532.02, -76.6), "Frame", (("Boolean", "Group Input", "Custom Knot Exists"), ("Boolean#1", "Sample Index.020", "Value"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (406.03, -328.36), "Frame.006", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Compare.004": ("FunctionNodeCompare", (246.54, -307.14), "Frame.006", (("A", "Index.003", "Index"), )),
            "Compare.008": ("FunctionNodeCompare", (246.74, -349.62), "Frame.006", (("A", "Index.003", "Index"), ("B", "Integer Math.008", "Value"), )),
            "Compare.009": ("FunctionNodeCompare", (528.31, -427.85), "Frame.006", (("A", "Index.004", "Index"), ("B", "Integer Math.008", "Value"), )),
            "Compare.010": ("FunctionNodeCompare", (534.5, -145.41), "Frame.006", (("A", "Index.004", "Index"), ("B", "Integer Math.016", "Value"), )),
            "Frame": ("NodeFrame", (-223.26, 305.92), None, ()),
            "Frame.006": ("NodeFrame", (-565.88, 6.05), None, ()),
            "Frame.010": ("NodeFrame", (30.14, -36.03), "Frame", ()),
            "Group Input": ("NodeGroupInput", (-749.14, 282.33), None, ()),
            "Group Output": ("NodeGroupOutput", (913.76, 128.14), None, (("Multiplicity", "Switch.013", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (75.26, -302.69), "Frame.006", ()),
            "Index.004": ("GeometryNodeInputIndex", (339.35, -221.48), "Frame.006", ()),
            "Integer Math.008": ("FunctionNodeIntegerMath", (58.31, -226.68), "Frame.006", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.037", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (239.64, -410.09), "Frame.006", (("Value", "Reroute.037", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (101.8, -68.96), "Frame.006", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.037", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (261.48, -71.16), "Frame.006", (("Value", "Integer Math.014", "Value"), )),
            "Named Attribute.008": ("GeometryNodeInputNamedAttribute", (30.16, -36.26), "Frame.010", (("Name", "Group Input", "Mult Name"), )),
            "Reroute.003": ("NodeReroute", (43.34, -166.98), "Frame.006", (("Input", "Group Input", "P Count"), )),
            "Reroute.037": ("NodeReroute", (35.16, -413.47), "Frame.006", (("Input", "Group Input", "Degree"), )),
            "Reroute.038": ("NodeReroute", (840.58, -41.31), "Frame.006", (("Input", "Reroute.039", "Output"), )),
            "Reroute.039": ("NodeReroute", (98.51, -41.05), "Frame.006", (("Input", "Group Input", "Clamped"), )),
            "Sample Index.020": ("GeometryNodeSampleIndex", (196.27, -49.76), "Frame.010", (("Geometry", "Group Input", "CP"), ("Value", "Named Attribute.008", "Exists"), )),
            "Switch.006": ("GeometryNodeSwitch", (534.27, -260.51), "Frame.006", (("Switch", "Boolean Math.003", "Boolean"), ("True", "Integer Math.009", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (704.75, -263.96), "Frame.006", (("Switch", "Compare.009", "Result"), ("True", "Switch.006", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (907.79, -72.89), "Frame.006", (("False", "Switch.012", "Output"), ("Switch", "Reroute.038", "Output"), ("True", "Switch.008", "Output"), )),
            "Switch.012": ("GeometryNodeSwitch", (707.94, -86.06), "Frame.006", (("Switch", "Compare.010", "Result"), )),
            "Switch.013": ("GeometryNodeSwitch", (619.89, 110.92), None, (("False", "Switch.011", "Output"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Named Attribute.008", "Attribute"), )),
        }