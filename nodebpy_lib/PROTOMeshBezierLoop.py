from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOMeshBezierLoop(CustomGeometryGroup):
    _name = "PROTO Mesh bezier loop"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.proto_mesh_bezier_loop", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.inputs.geometry("Geometry")
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        geometry_2 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=geometry_1).props(width=19.0)
        reroute_1 = g.Reroute(input=u_count).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=v_count).props(width=19.0)
        math_1 = g.Math.multiply(reroute_1, reroute_3).props(label="CP Count")
        with g.Frame("Support geom"):
            domain_size = g.DomainSize(geometry_1).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            points = g.Points((math_1.o.value * domain_size.o.point_count).props(hide=True))
        with g.Frame("CP Position"):
            sample_index = g.SampleIndex.point.vector(geometry, g.Position(), g.Index().o.index % math_1)
        reroute_4 = g.Reroute(input=math_1.o.value).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        compare = reroute_2 < reroute_5
        reroute_6 = g.Reroute(input=g.Reroute(input=u_count).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            reroute_7 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            math_2 = g.Math.minimum(reroute_7, reroute_8)
            math_3 = math_2.o.value - 1.0
            math_4 = g.Math.maximum(reroute_7, reroute_8).o.value - math_2
        reroute_9 = g.Reroute(input=math_4).props(width=19.0)
        value = g.SampleIndex.point.vector(reroute, vector, (g.Index().o.index / reroute_4).floor()).o.value
        reroute_10 = g.Reroute(input=value.y).props(width=19.0)
        reroute_11 = g.Reroute(input=value.x).props(width=19.0)
        with g.Frame("Pyramid part (square grid)"):
            index = g.Index()
            math_5 = index.o.index + 1.0
            math_6 = g.Math(value=index, value_001=reroute_6)
            repeat_zone = g.RepeatZone(math_3)
            geometry_3 = repeat_zone.items.geometry(points, "Geometry")
            cp = repeat_zone.items.vector(sample_index, "CP")
            mix = g.Mix.vector(reroute_10, cp.current, cp.current.point.at(math_5), clamp_factor=False)
            mix_1 = g.Mix.vector(reroute_11, mix.o.result_vector, mix.o.result_vector.point.at(math_6), clamp_factor=False)
            capture = g.CaptureAttribute.point(geometry=geometry_3.current)
            value_1 = capture.items.vector(mix_1.o.result_vector, "Value")
            capture.o.geometry >> geometry_3.next
            value_1.output >> cp.next
        with g.Frame("Triangle part (difference between orders)"):
            reroute_12 = g.Reroute(input=g.Reroute(input=compare).props(width=19.0).o.output).props(width=19.0)
            repeat_zone_1 = g.RepeatZone(reroute_9)
            geometry_4 = repeat_zone_1.items.geometry(geometry_3.result, "Geometry")
            attribute = repeat_zone_1.items.vector(cp.result, "Attribute")
            switch = reroute_12.o.output.switch.float(g.Reroute(input=reroute_10.o.output).props(width=19.0), g.Reroute(input=reroute_11.o.output).props(width=19.0))
            switch_1 = reroute_12.o.output.switch.float(g.Reroute(input=math_5).props(width=19.0), g.Reroute(input=math_6.o.value).props(width=19.0))
            mix_2 = g.Mix.vector(switch, attribute.current, attribute.current.point.at(switch_1), clamp_factor=False)
            capture_1 = g.CaptureAttribute.point(geometry=geometry_4.current)
            value_2 = capture_1.items.vector(mix_2.o.result_vector, "Value")
            capture_1.o.geometry >> geometry_4.next
            value_2.output >> attribute.next
        sample_index_1 = (
            geometry_4.result
            >> g.SampleIndex.point.vector(value=attribute.result, index=g.Index().o.index * reroute_4)
        )
        set_position = g.SetPosition(geometry=reroute, position=sample_index_1)

        set_position >> geometry_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1159.86, -64.29), "Frame.001", (("Geometry", "Repeat Input", "Geometry"), ("Value", "Mix.002", "Result#1"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (679.72, -86.62), "Frame.005", (("Geometry", "Repeat Input.001", "Geometry"), ("Value", "Mix.001", "Result#1"), )),
            "Compare": ("FunctionNodeCompare", (-256.92, 2012.49), None, (("A", "Reroute.003", "Output"), ("B", "Reroute.019", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (29.95, -129.89), "Frame.006", (("Geometry", "Group Input", "Geometry#1"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (410.1, -278.48), "Frame.001", (("Index", "Math.015", "Value"), ("Value", "Repeat Input", "CP"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (782.41, -249.67), "Frame.001", (("Index", "Math.020", "Value"), ("Value", "Mix", "Result#1"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (289.66, -323.09), "Frame.005", (("Index", "Switch.001", "Output"), ("Value", "Repeat Input.001", "Attribute"), )),
            "Frame": ("NodeFrame", (-2392.68, 2413.59), None, ()),
            "Frame.001": ("NodeFrame", (-1729.59, 1837.09), None, ()),
            "Frame.005": ("NodeFrame", (-46.56, 2032.45), None, ()),
            "Frame.006": ("NodeFrame", (-2417.82, 1864.62), None, ()),
            "Frame.007": ("NodeFrame", (-2236.76, 1589.33), None, ()),
            "Group Input": ("NodeGroupInput", (-3854.06, 1318.36), None, ()),
            "Group Output": ("NodeGroupOutput", (1919.33, 1143.12), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-2223.16, 889.57), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (30.62, -40.57), "Frame.007", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.31, -512.54), "Frame.001", ()),
            "Index.008": ("GeometryNodeInputIndex", (1130.03, 864.12), None, ()),
            "Math": ("ShaderNodeMath", (80.01, -30.37), "Frame", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Math.003": ("ShaderNodeMath", (-2036.44, 938.2), None, (("Value", "Index", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Math.004": ("ShaderNodeMath", (211.82, -81.43), "Frame.006", (("Value", "Math.019", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Math.005": ("ShaderNodeMath", (268.43, -191.33), "Frame", (("Value", "Math.013", "Value"), )),
            "Math.007": ("ShaderNodeMath", (1340.22, 868.55), None, (("Value", "Index.008", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Math.013": ("ShaderNodeMath", (74.14, -195.12), "Frame", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Math.014": ("ShaderNodeMath", (32.53, -173.25), "Frame.007", (("Value", "Index.004", "Index"), ("Value#1", "Math.019", "Value"), )),
            "Math.015": ("ShaderNodeMath", (229.34, -393.29), "Frame.001", (("Value", "Index.005", "Index"), )),
            "Math.016": ("ShaderNodeMath", (270.99, -35.71), "Frame", (("Value", "Math", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.017": ("ShaderNodeMath", (-1869.19, 931.59), None, (("Value", "Math.003", "Value"), )),
            "Math.019": ("ShaderNodeMath", (-2764.7, 1772.81), None, (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Math.020": ("ShaderNodeMath", (538.72, -429.95), "Frame.001", (("Value", "Index.005", "Index"), ("Value#1", "Reroute.025", "Output"), )),
            "Mix": ("ShaderNodeMix", (613.96, -146.26), "Frame.001", (("A#1", "Repeat Input", "CP"), ("B#1", "Evaluate at Index.001", "Value"), ("Factor", "Reroute.015", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (500.51, -228.11), "Frame.005", (("A#1", "Repeat Input.001", "Attribute"), ("B#1", "Evaluate at Index.003", "Value"), ("Factor", "Switch", "Output"), )),
            "Mix.002": ("ShaderNodeMix", (982.28, -106.33), "Frame.001", (("A#1", "Mix", "Result#1"), ("B#1", "Evaluate at Index.002", "Value"), ("Factor", "Reroute.022", "Output"), )),
            "Points": ("GeometryNodePoints", (375.62, -36.11), "Frame.006", (("Count", "Math.004", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (30.05, -105.14), "Frame.007", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (150.32, -132.9), "Frame.001", (("CP", "Sample Index", "Value"), ("Geometry", "Points", "Points"), ("Iterations", "Math.005", "Value"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (114.15, -167.08), "Frame.005", (("Attribute", "Repeat Output", "CP"), ("Geometry", "Repeat Output", "Geometry"), ("Iterations", "Reroute.006", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1323.92, -56.34), "Frame.001", (("CP", "Capture Attribute", "Value"), ("Geometry", "Capture Attribute", "Geometry"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (852.76, -56.23), "Frame.005", (("Attribute", "Capture Attribute.001", "Value"), ("Geometry", "Capture Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (-2276.13, 736.75), None, (("Input", "Math.019", "Value"), )),
            "Reroute.001": ("NodeReroute", (-1815.0, 1129.09), None, (("Input", "Group Input", "Geometry#1"), )),
            "Reroute.003": ("NodeReroute", (-2598.28, 2051.63), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.005": ("NodeReroute", (-3088.79, 1697.54), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.006": ("NodeReroute", (42.98, 2185.27), None, (("Input", "Math.016", "Value"), )),
            "Reroute.008": ("NodeReroute", (35.21, -88.16), "Frame.005", (("Input", "Compare", "Result"), )),
            "Reroute.011": ("NodeReroute", (-3088.12, 1674.61), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.012": ("NodeReroute", (-2232.63, 1212.48), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.015": ("NodeReroute", (-1171.28, 1029.17), None, (("Input", "Separate XYZ", "Y"), )),
            "Reroute.018": ("NodeReroute", (45.76, -646.94), "Frame.005", (("Input", "Reroute.008", "Output"), )),
            "Reroute.019": ("NodeReroute", (-2599.43, 2028.82), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.020": ("NodeReroute", (44.23, -590.77), "Frame.005", (("Input", "Math.020", "Value"), )),
            "Reroute.021": ("NodeReroute", (44.23, -563.31), "Frame.005", (("Input", "Math.015", "Value"), )),
            "Reroute.022": ("NodeReroute", (-800.53, 1037.13), None, (("Input", "Separate XYZ", "X"), )),
            "Reroute.023": ("NodeReroute", (44.23, -720.55), "Frame.005", (("Input", "Reroute.015", "Output"), )),
            "Reroute.024": ("NodeReroute", (44.23, -744.06), "Frame.005", (("Input", "Reroute.022", "Output"), )),
            "Reroute.025": ("NodeReroute", (-1221.59, 1219.02), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.026": ("NodeReroute", (38.14, -207.69), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.027": ("NodeReroute", (35.21, -230.36), "Frame", (("Input", "Reroute.019", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (201.84, -35.8), "Frame.007", (("Geometry", "Group Input", "Geometry"), ("Index", "Math.014", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1556.8, 966.09), None, (("Geometry", "Repeat Output.001", "Geometry"), ("Index", "Math.007", "Value"), ("Value", "Repeat Output.001", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-1684.46, 1075.88), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Math.017", "Value"), ("Value", "Group Input", "Vector"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-1505.04, 1093.73), None, (("Vector", "Sample Index.002", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (1745.68, 1152.83), None, (("Geometry", "Reroute.001", "Output"), ("Position", "Sample Index.001", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (117.52, -613.86), "Frame.005", (("False", "Reroute.023", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Reroute.024", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (117.3, -459.72), "Frame.005", (("False", "Reroute.021", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Reroute.020", "Output"), )),
        }