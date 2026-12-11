from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEvaluateBezierAtParameter(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier at Parameter"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_evaluate_bezier_at_parameter", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry")
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), default_input="POSITION")
        parameter = tree.inputs.float("Parameter", 0.0, structure_type="SINGLE", force_non_field=True)
        point_count = tree.inputs.integer("Point Count", 0)
        position_1 = tree.outputs.vector("Position")

        integer_math = g.Index().o.index + 1
        reroute = g.Reroute(input=point_count).props(width=19.0)
        integer_math_1 = (g.Index().o.index % reroute).props(hide=True)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=position).props(width=19.0)
        with g.Frame():
            named_attribute = g.NamedAttribute.float("Weight")
            sample_index = g.SampleIndex.point.boolean(control_geometry, named_attribute.o.exists).props(hide=True)
            switch = g.Compare.float.equal(named_attribute.o.attribute, 0.0, 0.0).props(hide=True).o.result.switch.float(named_attribute.o.attribute, 1.0).props(width=100.0)
            switch_1 = sample_index.o.value.switch.vector(reroute_2, (reroute_2.o.output * switch).props(hide=True)).props(width=100.0, hide=True)
        reroute_3 = g.Reroute(input=control_geometry).props(width=19.0)
        reroute_4 = g.Reroute(input=parameter).props(width=19.0)
        repeat_zone = g.RepeatZone((reroute_1.o.output - 1).props(hide=True))
        geometry = repeat_zone.items.geometry(g.Points(reroute_1), "Geometry")
        result = repeat_zone.items.vector(g.SampleIndex.point.vector(reroute_3, switch_1, integer_math_1), "Result")
        weight = repeat_zone.items.float(g.SampleIndex.point.float(reroute_3, switch, integer_math_1), "Weight")
        mix = g.Mix.vector(reroute_4, result.current, result.current.point.at(integer_math), clamp_factor=False)
        mix_1 = g.Mix.float(reroute_4, weight.current, weight.current.point.at(integer_math), clamp_factor=False)
        capture = g.CaptureAttribute.point(geometry=geometry.current)
        value = capture.items.vector(mix.o.result_vector, "Value")
        result_1 = capture.items.float(mix_1.o.result_float, "Result")
        capture.o.geometry >> geometry.next
        value.output >> result.next
        result_1.output >> weight.next
        with g.Frame():
            switch_2 = sample_index.o.value.switch.vector(result.result, (result.result * (1.0 / weight.result)).props(hide=True))
        geometry.result >> g.SampleIndex.point.vector(value=switch_2) >> position_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (696.08, 271.51), None, (("Geometry", "Repeat Input", "Geometry"), ("Result", "Mix.001", "Result"), ("Value", "Mix", "Result#1"), )),
            "Compare": ("FunctionNodeCompare", (197.38, -80.07), "Frame.002", (("A", "Named Attribute", "Attribute"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (319.52, 93.47), None, (("Index", "Integer Math.002", "Value"), ("Value", "Repeat Input", "Result"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (319.38, -85.68), None, (("Index", "Integer Math.002", "Value"), ("Value", "Repeat Input", "Weight"), )),
            "Frame.001": ("NodeFrame", (1046.65, -84.92), None, ()),
            "Frame.002": ("NodeFrame", (-1190.12, -541.59), None, ()),
            "Group Input": ("NodeGroupInput", (-1189.73, -200.29), None, ()),
            "Group Output": ("NodeGroupOutput", (1807.1, -77.07), None, (("Position", "Sample Index.001", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (-48.8, -52.96), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (-488.04, -201.07), None, ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (118.34, -12.53), None, (("Value", "Index.001", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-295.8, 272.35), None, (("Value", "Reroute", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (-483.47, -265.96), None, (("Value", "Index.003", "Index"), ("Value#1", "Reroute.001", "Output"), )),
            "Math": ("ShaderNodeMath", (30.36, -68.23), "Frame.001", (("Value#1", "Repeat Output", "Weight"), )),
            "Mix": ("ShaderNodeMix", (501.18, 195.64), None, (("A#1", "Repeat Input", "Result"), ("B#1", "Evaluate at Index", "Value"), ("Factor", "Reroute.007", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (503.82, -19.14), None, (("A", "Repeat Input", "Weight"), ("B", "Evaluate at Index.002", "Value"), ("Factor", "Reroute.007", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.08, -52.88), "Frame.002", ()),
            "Points": ("GeometryNodePoints", (-296.72, 211.61), None, (("Count", "Reroute", "Output"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-92.42, 296.37), None, (("Geometry", "Points", "Points"), ("Iterations", "Integer Math.005", "Value"), ("Result", "Sample Index", "Value"), ("Weight", "Sample Index.002", "Value"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (889.83, 249.79), None, (("Geometry", "Capture Attribute", "Geometry"), ("Result", "Capture Attribute", "Value"), ("Weight", "Capture Attribute", "Result"), )),
            "Reroute": ("NodeReroute", (-552.54, 173.91), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (-664.92, -256.61), None, (("Input", "Group Input", "Point Count"), )),
            "Reroute.003": ("NodeReroute", (-683.71, -515.81), None, (("Input", "Group Input", "Position"), )),
            "Reroute.004": ("NodeReroute", (-349.56, -148.58), None, (("Input", "Group Input", "Control Geometry"), )),
            "Reroute.007": ("NodeReroute", (439.87, -349.22), None, (("Input", "Group Input", "Parameter"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-299.08, 12.05), None, (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Switch.002", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1541.42, -77.09), None, (("Geometry", "Repeat Output", "Geometry"), ("Value", "Switch.001", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-298.17, -195.75), None, (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Switch.003", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (505.97, -110.37), "Frame.002", (("Geometry", "Group Input", "Control Geometry"), ("Value", "Named Attribute", "Exists"), )),
            "Switch.001": ("GeometryNodeSwitch", (217.95, -62.27), "Frame.001", (("False", "Repeat Output", "Result"), ("Switch", "Sample Index.003", "Value"), ("True", "Vector Math", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (680.86, -42.63), "Frame.002", (("False", "Reroute.003", "Output"), ("Switch", "Sample Index.003", "Value"), ("True", "Vector Math.001", "Vector"), )),
            "Switch.003": ("GeometryNodeSwitch", (365.82, -29.95), "Frame.002", (("False", "Named Attribute", "Attribute"), ("Switch", "Compare", "Result"), )),
            "Vector Math": ("ShaderNodeVectorMath", (38.94, -34.23), "Frame.001", (("Scale", "Math", "Value"), ("Vector", "Repeat Output", "Result"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (506.19, -57.88), "Frame.002", (("Scale", "Switch.003", "Output"), ("Vector", "Reroute.003", "Output"), )),
        }