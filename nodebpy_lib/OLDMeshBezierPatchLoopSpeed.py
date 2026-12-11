from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class OLDMeshBezierPatchLoopSpeed(CustomGeometryGroup):
    _name = "OLD Mesh Bezier Patch loop speed"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_mesh_bezier_patch_loop_speed", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry")
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        uv_space_geometry = tree.inputs.geometry("UV Space Geometry")
        uv_space_position = tree.inputs.vector("UV Space Position", (0.0, 0.0, 0.0), hide_value=True)
        custom_cp_vector = tree.inputs.boolean("Custom CP Vector", False)
        cp_vector = tree.inputs.vector("CP Vector", (0.0, 0.0, 0.0), hide_value=True)
        support_geom = tree.inputs.geometry("Support Geom")
        n_3d_position = tree.outputs.vector("3D Position")

        _position = g.Position()
        reroute = g.Reroute(input=u_count).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=v_count).props(width=19.0)
        math_1 = g.Math.multiply(reroute, reroute_2).props(label="CP Count")
        reroute_3 = g.Reroute(input=math_1.o.value).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        compare = reroute_1 < reroute_4
        reroute_5 = g.Reroute(input=u_count).props(width=19.0)
        with g.Frame():
            reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_7 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            math_2 = g.Math.minimum(reroute_6, reroute_7)
            math_3 = math_2.o.value - 1.0
            math_4 = g.Math.maximum(reroute_6, reroute_7).o.value - math_2
        reroute_8 = g.Reroute(input=math_4).props(width=19.0)
        sample_index = (
            g.Reroute(input=uv_space_geometry).props(width=19.0)
            >> g.SampleIndex.point.vector(value=g.Reroute(input=uv_space_position).props(width=19.0), index=(g.Index().o.index / reroute_3).floor())
        )
        reroute_9 = g.Reroute(input=sample_index.o.value.y).props(width=19.0)
        reroute_10 = g.Reroute(input=sample_index.o.value.x).props(width=19.0)
        switch = custom_cp_vector.switch.vector(g.Position(), cp_vector)
        with g.Frame("CP Position"):
            sample_index_1 = g.SampleIndex.point.vector(control_geometry, switch, g.Index().o.index % math_1)
        with g.Frame("Pyramid part (square grid)"):
            index = g.Index()
            math_5 = index.o.index + 1.0
            math_6 = g.Math(value=index, value_001=reroute_5)
            repeat_zone = g.RepeatZone(math_3)
            geometry = repeat_zone.items.geometry(support_geom, "Geometry")
            cp = repeat_zone.items.vector(sample_index_1, "CP")
            mix = g.Mix.vector(reroute_9, cp.current, cp.current.point.at(math_5), clamp_factor=False)
            mix_1 = g.Mix.vector(reroute_10, mix.o.result_vector, mix.o.result_vector.point.at(math_6), clamp_factor=False)
            capture = g.CaptureAttribute.point(geometry=geometry.current)
            value = capture.items.vector(mix_1.o.result_vector, "Value")
            capture.o.geometry >> geometry.next
            value.output >> cp.next
        with g.Frame("Triangle part (difference between orders)"):
            reroute_11 = g.Reroute(input=g.Reroute(input=compare).props(width=19.0).o.output).props(width=19.0)
            switch_1 = reroute_11.o.output.switch.float(g.Reroute(input=reroute_9.o.output).props(width=19.0), g.Reroute(input=reroute_10.o.output).props(width=19.0))
            switch_2 = reroute_11.o.output.switch.float(g.Reroute(input=math_5).props(width=19.0), g.Reroute(input=math_6.o.value).props(width=19.0))
            repeat_zone_1 = g.RepeatZone(reroute_8)
            geometry_1 = repeat_zone_1.items.geometry(geometry.result, "Geometry")
            attribute = repeat_zone_1.items.vector(cp.result, "Attribute")
            mix_2 = g.Mix.vector(switch_1, attribute.current, attribute.current.point.at(switch_2), clamp_factor=False)
            capture_1 = g.CaptureAttribute.point(geometry=geometry_1.current)
            value_1 = capture_1.items.vector(mix_2.o.result_vector, "Value")
            capture_1.o.geometry >> geometry_1.next
            value_1.output >> attribute.next
        (
            geometry_1.result
            >> g.SampleIndex.point.vector(value=attribute.result, index=g.Index().o.index * reroute_3)
            >> n_3d_position
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1159.86, -36.23), "Frame.001", (("Geometry", "Repeat Input", "Geometry"), ("Value", "Mix.002", "Result#1"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (679.72, -86.62), "Frame.005", (("Geometry", "Repeat Input.001", "Geometry"), ("Value", "Mix.001", "Result#1"), )),
            "Compare": ("FunctionNodeCompare", (-256.92, 2012.49), None, (("A", "Reroute.003", "Output"), ("B", "Reroute.019", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (410.1, -250.42), "Frame.001", (("Index", "Math.015", "Value"), ("Value", "Repeat Input", "CP"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (782.41, -221.61), "Frame.001", (("Index", "Math.020", "Value"), ("Value", "Mix", "Result#1"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (289.66, -323.09), "Frame.005", (("Index", "Switch.001", "Output"), ("Value", "Repeat Input.001", "Attribute"), )),
            "Frame": ("NodeFrame", (-2392.68, 2413.59), None, ()),
            "Frame.001": ("NodeFrame", (-1729.59, 1809.04), None, ()),
            "Frame.005": ("NodeFrame", (-46.56, 2032.45), None, ()),
            "Frame.007": ("NodeFrame", (-2236.24, 1588.8), None, ()),
            "Group Input": ("NodeGroupInput", (-3854.06, 1318.36), None, ()),
            "Group Output": ("NodeGroupOutput", (1760.75, 937.01), None, (("3D Position", "Sample Index.001", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (-2232.49, 865.97), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (30.09, -41.04), "Frame.007", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.31, -484.48), "Frame.001", ()),
            "Index.008": ("GeometryNodeInputIndex", (1130.03, 864.12), None, ()),
            "Math": ("ShaderNodeMath", (80.01, -30.37), "Frame", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Math.003": ("ShaderNodeMath", (-2045.76, 914.6), None, (("Value", "Index", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Math.005": ("ShaderNodeMath", (268.43, -191.33), "Frame", (("Value", "Math.013", "Value"), )),
            "Math.007": ("ShaderNodeMath", (1340.22, 868.55), None, (("Value", "Index.008", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Math.013": ("ShaderNodeMath", (74.14, -195.12), "Frame", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Math.014": ("ShaderNodeMath", (32.0, -173.72), "Frame.007", (("Value", "Index.004", "Index"), ("Value#1", "Math.019", "Value"), )),
            "Math.015": ("ShaderNodeMath", (229.34, -365.23), "Frame.001", (("Value", "Index.005", "Index"), )),
            "Math.016": ("ShaderNodeMath", (270.99, -35.71), "Frame", (("Value", "Math", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.017": ("ShaderNodeMath", (-1878.51, 907.99), None, (("Value", "Math.003", "Value"), )),
            "Math.019": ("ShaderNodeMath", (-2907.19, 1635.65), None, (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Math.020": ("ShaderNodeMath", (538.72, -401.89), "Frame.001", (("Value", "Index.005", "Index"), ("Value#1", "Reroute.025", "Output"), )),
            "Mix": ("ShaderNodeMix", (613.96, -118.2), "Frame.001", (("A#1", "Repeat Input", "CP"), ("B#1", "Evaluate at Index.001", "Value"), ("Factor", "Reroute.015", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (500.51, -228.11), "Frame.005", (("A#1", "Repeat Input.001", "Attribute"), ("B#1", "Evaluate at Index.003", "Value"), ("Factor", "Switch", "Output"), )),
            "Mix.002": ("ShaderNodeMix", (982.28, -78.27), "Frame.001", (("A#1", "Mix", "Result#1"), ("B#1", "Evaluate at Index.002", "Value"), ("Factor", "Reroute.022", "Output"), )),
            "Position.001": ("GeometryNodeInputPosition", (-2045.34, 993.34), None, ()),
            "Position.003": ("GeometryNodeInputPosition", (-2651.04, 1336.43), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (150.32, -104.85), "Frame.001", (("CP", "Sample Index", "Value"), ("Geometry", "Group Input", "Support Geom"), ("Iterations", "Math.005", "Value"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (114.15, -167.08), "Frame.005", (("Attribute", "Repeat Output", "CP"), ("Geometry", "Repeat Output", "Geometry"), ("Iterations", "Reroute.006", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1331.13, -64.34), "Frame.001", (("CP", "Capture Attribute", "Value"), ("Geometry", "Capture Attribute", "Geometry"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (852.76, -56.23), "Frame.005", (("Attribute", "Capture Attribute.001", "Value"), ("Geometry", "Capture Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (-2276.13, 736.75), None, (("Input", "Math.019", "Value"), )),
            "Reroute.001": ("NodeReroute", (-1770.28, 1054.62), None, (("Input", "Group Input", "UV Space Geometry"), )),
            "Reroute.002": ("NodeReroute", (-1779.93, 1023.21), None, (("Input", "Group Input", "UV Space Position"), )),
            "Reroute.003": ("NodeReroute", (-2595.8, 2033.41), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.005": ("NodeReroute", (-3088.79, 1697.54), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.006": ("NodeReroute", (42.98, 2185.27), None, (("Input", "Math.016", "Value"), )),
            "Reroute.008": ("NodeReroute", (35.21, -88.16), "Frame.005", (("Input", "Compare", "Result"), )),
            "Reroute.011": ("NodeReroute", (-3088.12, 1674.61), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.015": ("NodeReroute", (-1171.28, 1029.17), None, (("Input", "Separate XYZ", "Y"), )),
            "Reroute.018": ("NodeReroute", (45.76, -646.94), "Frame.005", (("Input", "Reroute.008", "Output"), )),
            "Reroute.019": ("NodeReroute", (-2596.94, 2010.6), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.020": ("NodeReroute", (44.23, -590.77), "Frame.005", (("Input", "Math.020", "Value"), )),
            "Reroute.021": ("NodeReroute", (44.23, -563.31), "Frame.005", (("Input", "Math.015", "Value"), )),
            "Reroute.022": ("NodeReroute", (-800.53, 1037.13), None, (("Input", "Separate XYZ", "X"), )),
            "Reroute.023": ("NodeReroute", (44.23, -720.55), "Frame.005", (("Input", "Reroute.015", "Output"), )),
            "Reroute.024": ("NodeReroute", (44.23, -744.06), "Frame.005", (("Input", "Reroute.022", "Output"), )),
            "Reroute.025": ("NodeReroute", (-1221.59, 1219.02), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.026": ("NodeReroute", (38.14, -207.69), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.027": ("NodeReroute", (35.21, -230.36), "Frame", (("Input", "Reroute.019", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (201.31, -36.27), "Frame.007", (("Geometry", "Group Input", "Control Geometry"), ("Index", "Math.014", "Value"), ("Value", "Switch.002", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1556.8, 966.09), None, (("Geometry", "Repeat Output.001", "Geometry"), ("Index", "Math.007", "Value"), ("Value", "Repeat Output.001", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-1667.92, 1007.91), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Math.017", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-1485.5, 1010.9), None, (("Vector", "Sample Index.002", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (117.52, -613.86), "Frame.005", (("False", "Reroute.023", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Reroute.024", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (117.3, -459.72), "Frame.005", (("False", "Reroute.021", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Reroute.020", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (-2438.86, 1413.67), None, (("False", "Position.003", "Position"), ("Switch", "Group Input", "Custom CP Vector"), ("True", "Group Input", "CP Vector"), )),
        }