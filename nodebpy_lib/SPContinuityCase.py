from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPContinuityCase(CustomGeometryGroup):
    _name = "SP - Continuity Case"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        object_type = tree.inputs.integer("Object Type", 0)
        consider_trim = tree.inputs.boolean("Consider Trim", False)
        input = tree.inputs.integer("Input", 0)
        input_1 = tree.inputs.float("Input", 0.0, subtype="FACTOR")
        a = tree.inputs.integer("A", 0)
        target_type = tree.outputs.integer("Target Type")
        continuity_type = tree.outputs.integer("Continuity Type")

        with g.Frame("Continuity type"):
            compare = input > 0
            compare_1 = g.Compare.float.not_equal(input_1, 0.0, 0.0)
            integer_math = g.IntegerMath(value=compare, value_001=(compare & compare_1).props(hide=True)).props(hide=True)
            _reroute = g.Reroute().props(label=" 0: G0", width=19.0)
            _reroute_1 = g.Reroute().props(label="1: Gn", width=19.0)
            _reroute_2 = g.Reroute().props(label="2: Gn biased", width=19.0)
            (
                g.Reroute(input=integer_math.o.value).props(label="Continuity type", width=19.0)
                >> continuity_type
            )
            string = g.String("Bias may break continuity").props(width=184.03)
            join_strings = g.JoinStrings((g.String("Add additional samples to compensate").props(width=236.98), string), delimiter=". ")
            _warning = g.Warning.warning(compare_1, (a > 0).props(hide=True).switch.string(join_strings, string)).props(width=374.9)
        with g.Frame("Target Type"):
            reroute_3 = g.Reroute(input=object_type).props(width=19.0)
            compare_2 = g.Compare.integer.equal(reroute_3, SPObjectTypeID(**{"Object Type": "Bezier Surface"}).props(width=160.0)).props(hide=True)
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            compare_3 = g.Compare.integer.equal(reroute_4, SPObjectTypeID(**{"Object Type": "Curve"}).props(width=160.0)).props(hide=True)
            boolean_math = (compare_3.o.result | g.Compare.integer.equal(reroute_4, SPObjectTypeID().props(width=160.0)).props(hide=True)).props(hide=True)
            _reroute_5 = g.Reroute().props(label=" 0: Direct target", width=19.0)
            _reroute_6 = g.Reroute().props(label="1: UV Aligned target", width=19.0)
            _reroute_7 = g.Reroute().props(label="2: Interpolated target", width=19.0)
            (
                g.Reroute(input=boolean_math.switch.integer(g.IntegerMath(value=compare_2, value_001=consider_trim))).props(label="Target type", width=19.0)
                >> target_type
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (397.92, -119.54), "Frame.003", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (606.97, -250.53), "Frame.004", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Compare": ("FunctionNodeCompare", (283.11, -68.67), "Frame.004", (("A", "Group Input", "Input"), )),
            "Compare.001": ("FunctionNodeCompare", (236.01, -99.2), "Frame.003", (("A", "Reroute.002", "Output"), ("B", "Group.005", "ID"), )),
            "Compare.002": ("FunctionNodeCompare", (234.44, -136.02), "Frame.003", (("A", "Reroute.002", "Output"), ("B", "Group.006", "ID"), )),
            "Compare.004": ("FunctionNodeCompare", (87.19, -412.07), "Frame.004", (("A", "Group Input", "A"), )),
            "Compare.005": ("FunctionNodeCompare", (272.83, -288.74), "Frame.003", (("A", "Reroute.004", "Output"), ("B", "Group.008", "ID"), )),
            "Compare.007": ("FunctionNodeCompare", (287.16, -241.86), "Frame.004", (("A", "Group Input", "Input#1"), )),
            "Frame.003": ("NodeFrame", (-389.12, 485.51), None, ()),
            "Frame.004": ("NodeFrame", (-507.71, 11.03), None, ()),
            "Group Input": ("NodeGroupInput", (-712.19, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (592.7, 0.0), None, (("Continuity Type", "Reroute.027", "Output"), ("Target Type", "Reroute.038", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (44.54, -35.8), "Frame.003", ()),
            "Group.006": ("GeometryNodeGroup", (41.41, -151.74), "Frame.003", ()),
            "Group.008": ("GeometryNodeGroup", (30.34, -276.81), "Frame.003", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (434.14, -245.31), "Frame.003", (("Value", "Compare.005", "Result"), ("Value#1", "Group Input", "Consider Trim"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (780.95, -213.18), "Frame.004", (("Value", "Compare", "Result"), ("Value#1", "Boolean Math.005", "Boolean"), )),
            "Join Strings": ("GeometryNodeStringJoin", (291.78, -467.35), "Frame.004", (("Strings", "String", "String"), ("Strings", "String.001", "String"), )),
            "Reroute.002": ("NodeReroute", (213.09, -137.1), "Frame.003", (("Input", "Reroute.004", "Output"), )),
            "Reroute.004": ("NodeReroute", (210.46, -289.1), "Frame.003", (("Input", "Group Input", "Object Type"), )),
            "Reroute.005": ("NodeReroute", (688.02, -52.39), "Frame.003", ()),
            "Reroute.007": ("NodeReroute", (688.02, -81.36), "Frame.003", ()),
            "Reroute.008": ("NodeReroute", (688.02, -111.01), "Frame.003", ()),
            "Reroute.009": ("NodeReroute", (916.48, -41.06), "Frame.004", ()),
            "Reroute.010": ("NodeReroute", (916.48, -78.01), "Frame.004", ()),
            "Reroute.011": ("NodeReroute", (916.48, -115.81), "Frame.004", ()),
            "Reroute.027": ("NodeReroute", (972.99, -224.53), "Frame.004", (("Input", "Integer Math.003", "Value"), )),
            "Reroute.038": ("NodeReroute", (797.16, -185.98), "Frame.003", (("Input", "Switch.003", "Output"), )),
            "String": ("FunctionNodeInputString", (83.51, -452.35), "Frame.004", ()),
            "String.001": ("FunctionNodeInputString", (30.29, -508.14), "Frame.004", ()),
            "Switch.001": ("GeometryNodeSwitch", (446.97, -387.22), "Frame.004", (("False", "Join Strings", "String"), ("Switch", "Compare.004", "Result"), ("True", "String", "String"), )),
            "Switch.003": ("GeometryNodeSwitch", (614.23, -148.4), "Frame.003", (("False", "Integer Math", "Value"), ("Switch", "Boolean Math", "Boolean"), )),
            "Warning.003": ("GeometryNodeWarning", (630.9, -351.66), "Frame.004", (("Message", "Switch.001", "Output"), ("Show", "Compare.007", "Result"), )),
        }