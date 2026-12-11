from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPFractalIndex(CustomGeometryGroup):
    _name = "SP - Fractal Index"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_fractal_index", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        level_1_length = tree.inputs.integer("Level 1 Length", 0, min_value=0)
        level_2_length = tree.inputs.integer("Level 2 Length", 0, min_value=0)
        level_3_length = tree.inputs.integer("Level 3 Length", 0, min_value=0)
        level_4_length = tree.inputs.integer("Level 4 Length", 0, min_value=0)
        index = tree.inputs.integer("Index", 0, default_input="INDEX")
        level_1_index = tree.outputs.integer("Level 1 Index")
        level_2_index = tree.outputs.integer("Level 2 Index")
        level_3_index = tree.outputs.integer("Level 3 Index")
        level_4_index = tree.outputs.integer("Level 4 Index")

        reroute = g.Reroute(input=index).props(width=19.0)
        reroute_1 = g.Reroute(input=level_3_length).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        compare = g.Compare.integer.equal(reroute_2, 0)
        reroute_3 = g.Reroute(input=level_1_length).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        compare_1 = g.Compare.integer.equal(reroute_4, 0)
        reroute_5 = g.Reroute(input=level_4_length).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        compare_2 = g.Compare.integer.equal(reroute_6, 0)
        reroute_7 = g.Reroute(input=level_2_length).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        compare_3 = g.Compare.integer.equal(reroute_8, 0)
        reroute_9 = g.Reroute(input=reroute.o.output).props(width=19.0)
        switch = compare_2.o.result.switch.integer(reroute_6, 1)
        integer_math = reroute.o.output // switch
        integer_math_1 = (compare.o.result.switch.integer(reroute_2, 1) * switch).props(width=100.0, hide=True)
        integer_math_2 = reroute.o.output // integer_math_1
        integer_math_3 = (compare_3.o.result.switch.integer(reroute_8, 1) * integer_math_1).props(width=100.0, hide=True)
        integer_math_4 = reroute.o.output // integer_math_3
        _switch_1 = compare_1.o.result.switch.integer(reroute_4, 1)
        (
            compare_1.o.result.switch.integer(integer_math_4 % g.Reroute(input=reroute_3.o.output).props(width=19.0), integer_math_4)
            >> level_1_index
        )
        (
            compare_3.o.result.switch.integer(integer_math_2 % g.Reroute(input=reroute_7.o.output).props(width=19.0), integer_math_2)
            >> level_2_index
        )
        (
            compare.o.result.switch.integer(integer_math % g.Reroute(input=reroute_1.o.output).props(width=19.0), integer_math)
            >> level_3_index
        )
        (
            compare_2.o.result.switch.integer(reroute_9.o.output % g.Reroute(input=reroute_5.o.output).props(width=19.0), reroute_9)
            >> level_4_index
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-489.34, -92.68), None, (("A", "Reroute.004", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (-487.68, 63.97), None, (("A", "Reroute.005", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (-490.4, 226.31), None, (("A", "Reroute.008", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (-488.73, 382.95), None, (("A", "Reroute.006", "Output"), )),
            "Group Input": ("NodeGroupInput", (-901.16, -132.12), None, ()),
            "Group Output": ("NodeGroupOutput", (1140.92, -24.85), None, (("Level 1 Index", "Switch.004", "Output"), ("Level 2 Index", "Switch.005", "Output"), ("Level 3 Index", "Switch.006", "Output"), ("Level 4 Index", "Switch.007", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (282.35, -77.68), None, (("Value", "Reroute.007", "Output"), ("Value#1", "Switch", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (287.04, 123.0), None, (("Value", "Reroute.007", "Output"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (287.98, 279.49), None, (("Value", "Reroute.007", "Output"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (607.84, 357.16), None, (("Value", "Integer Math.002", "Value"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-128.74, 41.86), None, (("Value", "Switch.001", "Output"), ("Value#1", "Switch", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-8.45, 84.59), None, (("Value", "Switch.002", "Output"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (601.26, -182.06), None, (("Value", "Reroute.014", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (601.78, -20.26), None, (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (604.43, 159.08), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Reroute.003", "Output"), )),
            "Reroute": ("NodeReroute", (480.58, 500.54), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.001": ("NodeReroute", (470.77, 446.2), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.002": ("NodeReroute", (462.56, 422.07), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.003": ("NodeReroute", (475.67, 472.2), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.004": ("NodeReroute", (-537.03, 20.45), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.005": ("NodeReroute", (-537.03, 80.79), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.006": ("NodeReroute", (-537.03, 201.45), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.007": ("NodeReroute", (159.78, -265.52), None, (("Input", "Group Input", "Index"), )),
            "Reroute.008": ("NodeReroute", (-537.03, 141.12), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.009": ("NodeReroute", (-643.58, 453.01), None, (("Input", "Group Input", "Level 3 Length"), )),
            "Reroute.010": ("NodeReroute", (-649.54, 499.11), None, (("Input", "Group Input", "Level 1 Length"), )),
            "Reroute.011": ("NodeReroute", (-641.18, 426.69), None, (("Input", "Group Input", "Level 4 Length"), )),
            "Reroute.012": ("NodeReroute", (-646.13, 476.9), None, (("Input", "Group Input", "Level 2 Length"), )),
            "Reroute.014": ("NodeReroute", (502.81, -308.78), None, (("Input", "Reroute.007", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (-330.13, -104.82), None, (("False", "Reroute.004", "Output"), ("Switch", "Compare", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (-328.47, 51.82), None, (("False", "Reroute.005", "Output"), ("Switch", "Compare.001", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (-331.19, 214.16), None, (("False", "Reroute.008", "Output"), ("Switch", "Compare.002", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (-329.52, 370.81), None, (("False", "Reroute.006", "Output"), ("Switch", "Compare.003", "Result"), )),
            "Switch.004": ("GeometryNodeSwitch", (866.63, 359.3), None, (("False", "Integer Math.003", "Value"), ("Switch", "Compare.003", "Result"), ("True", "Integer Math.002", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (866.63, 165.15), None, (("False", "Integer Math.008", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Integer Math.001", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (866.63, -15.72), None, (("False", "Integer Math.007", "Value"), ("Switch", "Compare.001", "Result"), ("True", "Integer Math", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (866.63, -209.87), None, (("False", "Integer Math.006", "Value"), ("Switch", "Compare", "Result"), ("True", "Reroute.014", "Output"), )),
        }