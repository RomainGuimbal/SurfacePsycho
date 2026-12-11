from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class EvaluateBezierFromVector(CustomGeometryGroup):
    _name = "Evaluate Bezier from vector"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.evaluate_bezier_from_vector", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.vector("CP", (0.0, 0.0, 0.0), hide_value=True)
        cp_count = tree.inputs.integer("CP Count", 0)
        resolution = tree.inputs.integer("Resolution", 0)
        mesh = tree.inputs.geometry("Mesh")
        custom_index_old = tree.inputs.boolean("Custom Index OLD", False)
        index = tree.inputs.integer("Index", 0)
        curve_points = tree.outputs.vector("Curve Points")

        reroute = g.Reroute(input=cp_count).props(width=18.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=18.0)
        switch = custom_index_old.switch.integer(g.Index(), index)
        with g.Frame("Spline parameter"):
            math_1 = (switch / reroute).floor() / (resolution - 1)
        repeat_zone = g.RepeatZone(reroute_1.o.output - 1)
        geometry = repeat_zone.items.geometry(g.Points((resolution + 1) * reroute_1), "Geometry")
        result = repeat_zone.items.vector(g.SampleIndex.point.vector(mesh, cp, (switch % reroute).props(hide=True)), "Result")
        mix = g.Mix.vector(math_1, result.current, result.current.point.at(switch + 1), clamp_factor=False)
        capture = g.CaptureAttribute.point(geometry=geometry.current)
        value = capture.items.vector(mix.o.result_vector, "Value")
        capture.o.geometry >> geometry.next
        value.output >> result.next
        (
            geometry.result
            >> g.SampleIndex.point.vector(value=result.result, index=reroute.o.output * switch)
            >> curve_points
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (646.84, 333.11), None, (("Geometry", "Repeat Input", "Geometry"), ("Value", "Mix.003", "Result#1"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (189.01, 153.02), None, (("Index", "Integer Math.004", "Value"), ("Value", "Repeat Input", "Result"), )),
            "Frame.001": ("NodeFrame", (-352.19, -332.21), None, ()),
            "Group Input": ("NodeGroupInput", (-1137.86, -27.61), None, ()),
            "Group Output": ("NodeGroupOutput", (1394.44, 353.35), None, (("Curve Points", "Sample Index.001", "Value"), )),
            "Index.006": ("GeometryNodeInputIndex", (-1145.36, -316.14), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (636.36, -155.81), None, (("Value", "Reroute.007", "Output"), ("Value#1", "Switch", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-818.33, 190.75), None, (("Value", "Group Input", "Resolution"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-554.45, 211.91), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-381.31, 384.61), None, (("Value", "Reroute.006", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-55.57, 96.94), None, (("Value", "Switch", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-558.27, -139.18), None, (("Value", "Switch", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (191.06, -209.93), "Frame.001", (("Value", "Group Input", "Resolution"), )),
            "Math": ("ShaderNodeMath", (29.97, -40.26), "Frame.001", (("Value", "Switch", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.009": ("ShaderNodeMath", (194.47, -68.34), "Frame.001", (("Value", "Math", "Value"), )),
            "Math.017": ("ShaderNodeMath", (382.63, -52.71), "Frame.001", (("Value", "Math.009", "Value"), ("Value#1", "Integer Math.006", "Value"), )),
            "Mix.003": ("ShaderNodeMix", (387.95, 251.94), None, (("A#1", "Repeat Input", "Result"), ("B#1", "Evaluate at Index", "Value"), ("Factor", "Math.017", "Value"), )),
            "Points": ("GeometryNodePoints", (-371.95, 229.43), None, (("Count", "Integer Math.002", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-176.94, 351.74), None, (("Geometry", "Points", "Points"), ("Iterations", "Integer Math.003", "Value"), ("Result", "Sample Index.004", "Value"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (853.38, 359.6), None, (("Geometry", "Capture Attribute", "Geometry"), ("Result", "Capture Attribute", "Value"), )),
            "Reroute.006": ("NodeReroute", (-615.97, 120.49), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.007": ("NodeReroute", (-773.43, -187.51), None, (("Input", "Group Input", "CP Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1213.03, 366.34), None, (("Geometry", "Repeat Output", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Repeat Output", "Result"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-382.77, 23.67), None, (("Geometry", "Group Input", "Mesh"), ("Index", "Integer Math.005", "Value"), ("Value", "Group Input", "CP"), )),
            "Switch": ("GeometryNodeSwitch", (-939.39, -261.47), None, (("False", "Index.006", "Index"), ("Switch", "Group Input", "Custom Index OLD"), ("True", "Group Input", "Index"), )),
        }