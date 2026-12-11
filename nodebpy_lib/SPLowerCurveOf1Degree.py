from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPLowerCurveOf1Degree(CustomGeometryGroup):
    _name = "SP - Lower Curve of 1 degree"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_lower_curve_of_1_degree", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        input = tree.inputs.vector("Input", (0.0, 0.0, 0.0))
        point_count = tree.inputs.integer("Point count", 0)
        i_1 = tree.inputs.integer("i+1", 0)
        geometry_1 = tree.outputs.geometry("Geometry")
        result = tree.outputs.vector("Result")

        index = g.Index()
        integer_math = point_count - i_1
        integer_math_1 = (integer_math - index).props(hide=True)
        reroute = g.Reroute(input=index.o.index).props(width=19.0)
        integer_math_2 = reroute.o.output - 1
        reroute_1 = g.Reroute(input=integer_math).props(width=19.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            compare = g.Compare.integer.equal(reroute_2, 3)
            switch = compare.o.result.switch.float((reroute_2.o.output - 2.0).props(label="-2", hide=True), (reroute_2.o.output - 1.0).props(label="-1", hide=True))
            map_range = g.MapRange.float(g.Index(), compare.o.result.switch.float(1.0), switch)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        math_1 = (reroute_3.o.output / (reroute_3.o.output - reroute).props(hide=True)).props(hide=True)
        reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=input).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=geometry)
        value = capture.items.vector(reroute_5, "Value")
        value_001 = capture.items.vector(reroute_5.o.output.point.at(integer_math_1).props(hide=True), "Value.001")
        repeat_zone = g.RepeatZone(integer_math)
        geometry_2 = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
        pos = repeat_zone.items.vector(value.output, "pos")
        pos_flipped_index = repeat_zone.items.vector(value_001.output, "pos flipped index")
        compare_1 = g.Compare.integer.equal((repeat_zone.iteration + 1).props(hide=True), reroute).props(hide=True)
        reroute_6 = g.Reroute(input=pos_flipped_index.current).props(width=19.0)
        evaluate_at_index = reroute_6.o.output.point.at(integer_math_2).props(hide=True)
        reroute_7 = g.Reroute(input=pos.current).props(width=19.0)
        evaluate_at_index_1 = reroute_7.o.output.point.at(integer_math_2).props(hide=True)
        vector_math = (reroute_7.o.output.point.at(reroute_4).props(hide=True) - evaluate_at_index_1).props(hide=True)
        vector_math_1 = (reroute_6.o.output.point.at(reroute_4).props(hide=True) - evaluate_at_index).props(hide=True)
        switch_1 = compare_1.o.result.switch.vector(pos.current, ((vector_math * math_1).props(hide=True) + evaluate_at_index_1).props(hide=True)).props(hide=True)
        capture_1 = g.CaptureAttribute.point(geometry=geometry_2.current)
        value_1 = capture_1.items.vector(switch_1, "Value")
        switch_2 = compare_1.o.result.switch.vector(pos_flipped_index.current, ((vector_math_1 * math_1).props(hide=True) + evaluate_at_index).props(hide=True)).props(hide=True)
        capture_2 = g.CaptureAttribute.point(geometry=capture_1.o.geometry)
        value_2 = capture_2.items.vector(switch_2, "Value")
        capture_2.o.geometry >> geometry_2.next
        value_1.output >> pos.next
        value_2.output >> pos_flipped_index.next
        evaluate_at_index_2 = pos_flipped_index.result.point.at((integer_math_1 - 1).props(hide=True)).props(hide=True)
        map_range.o.result.mix.vector(pos.result, evaluate_at_index_2) >> result

        geometry_2.result >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (672.41, -48.62), None, (("Geometry", "Repeat Input.001", "Geometry"), ("Value", "Switch.001", "Output"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (830.32, -137.08), None, (("Geometry", "Capture Attribute", "Geometry"), ("Value", "Switch.002", "Output"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (-765.08, -153.84), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Reroute.007", "Output"), ("Value.001", "Evaluate at Index.002", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (261.24, -129.5), None, (("A", "Integer Math.005", "Value"), ("B", "Reroute.002", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (57.18, -141.34), "Frame.002", (("A", "Reroute.001", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-305.36, -74.04), None, (("Index", "Integer Math.003", "Value"), ("Value", "Reroute.008", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (-300.91, -27.11), None, (("Index", "Reroute.004", "Output"), ("Value", "Reroute.008", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (-1044.8, -377.44), None, (("Index", "Integer Math.001", "Value"), ("Value", "Reroute.007", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (-286.44, -267.76), None, (("Index", "Reroute.004", "Output"), ("Value", "Reroute.005", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (-287.65, -307.4), None, (("Index", "Integer Math.003", "Value"), ("Value", "Reroute.005", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (1241.8, -307.04), None, (("Index", "Integer Math.002", "Value"), ("Value", "Repeat Output.001", "pos flipped index"), )),
            "Frame.002": ("NodeFrame", (335.14, 417.18), None, ()),
            "Group Input": ("NodeGroupInput", (-1617.24, -138.17), None, ()),
            "Group Output": ("NodeGroupOutput", (1761.27, -66.75), None, (("Geometry", "Repeat Output.001", "Geometry"), ("Result", "Mix", "Result#1"), )),
            "Index": ("GeometryNodeInputIndex", (-1324.01, -371.31), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (237.19, -176.8), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1330.43, -214.4), None, (("Value", "Group Input", "Point count"), ("Value#1", "Group Input", "i+1"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-1046.87, -417.45), None, (("Value", "Integer Math", "Value"), ("Value#1", "Index", "Index"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1243.58, -350.18), None, (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-566.59, -1.28), None, (("Value", "Reroute.002", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-570.98, 53.69), None, (("Value", "Reroute", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (80.67, -120.21), None, (("Value", "Repeat Input.001", "Iteration"), )),
            "Map Range.001": ("ShaderNodeMapRange", (435.76, -78.19), "Frame.002", (("From Max", "Switch.004", "Output"), ("From Min", "Switch.005", "Output"), ("Value", "Index.002", "Index"), )),
            "Math.003": ("ShaderNodeMath", (-374.22, 77.03), None, (("Value", "Reroute", "Output"), ("Value#1", "Integer Math.004", "Value"), )),
            "Math.010": ("ShaderNodeMath", (53.77, -335.96), "Frame.002", (("Value", "Reroute.001", "Output"), )),
            "Math.011": ("ShaderNodeMath", (51.94, -298.45), "Frame.002", (("Value", "Reroute.001", "Output"), )),
            "Mix": ("ShaderNodeMix", (1470.69, -131.87), None, (("A#1", "Repeat Output.001", "pos"), ("B#1", "Evaluate at Index.005", "Value"), ("Factor", "Map Range.001", "Result"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (-560.71, -135.65), None, (("Geometry", "Capture Attribute.002", "Geometry"), ("Iterations", "Integer Math", "Value"), ("pos", "Capture Attribute.002", "Value"), ("pos flipped index", "Capture Attribute.002", "Value.001"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1008.52, -48.33), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("pos", "Capture Attribute", "Value"), ("pos flipped index", "Capture Attribute.001", "Value"), )),
            "Reroute": ("NodeReroute", (-617.12, 73.8), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.001": ("NodeReroute", (35.21, -274.69), "Frame.002", (("Input", "Reroute.003", "Output"), )),
            "Reroute.002": ("NodeReroute", (-670.87, -92.22), None, (("Input", "Index", "Index"), )),
            "Reroute.003": ("NodeReroute", (-690.03, 122.44), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.004": ("NodeReroute", (-391.66, 20.1), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.005": ("NodeReroute", (-325.18, -294.59), None, (("Input", "Repeat Input.001", "pos flipped index"), )),
            "Reroute.007": ("NodeReroute", (-1076.43, -339.33), None, (("Input", "Group Input", "Input"), )),
            "Reroute.008": ("NodeReroute", (-349.78, -103.57), None, (("Input", "Repeat Input.001", "pos"), )),
            "Switch.001": ("GeometryNodeSwitch", (477.25, -167.14), None, (("False", "Repeat Input.001", "pos"), ("Switch", "Compare.001", "Result"), ("True", "Vector Math.001", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (485.3, -204.22), None, (("False", "Repeat Input.001", "pos flipped index"), ("Switch", "Compare.001", "Result"), ("True", "Vector Math.005", "Vector"), )),
            "Switch.004": ("GeometryNodeSwitch", (238.36, -231.03), "Frame.002", (("False", "Math.011", "Value"), ("Switch", "Compare.003", "Result"), ("True", "Math.010", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (236.31, -30.03), "Frame.002", (("Switch", "Compare.003", "Result"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-127.47, -37.1), None, (("Vector", "Evaluate at Index.001", "Value"), ("Vector#1", "Evaluate at Index", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (240.06, -45.82), None, (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Evaluate at Index", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-113.0, -277.76), None, (("Vector", "Evaluate at Index.003", "Value"), ("Vector#1", "Evaluate at Index.004", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (66.32, -38.23), None, (("Scale", "Math.003", "Value"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (78.36, -284.57), None, (("Scale", "Math.003", "Value"), ("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (252.9, -299.45), None, (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Evaluate at Index.004", "Value"), )),
        }