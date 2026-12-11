from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPEvaluateBezierPatchLoop(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier Patch [loop]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_evaluate_bezier_patch_loop", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_grid = tree.inputs.geometry("Control Grid")
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        cp = tree.inputs.vector("CP", (0.0, 0.0, 0.0), hide_value=True, subtype="TRANSLATION", default_input="POSITION")
        uv_space_geometry = tree.inputs.geometry("UV Space Geometry")
        geometry = tree.outputs.geometry("Geometry")
        position = tree.outputs.vector("Position")

        with g.Frame():
            index = g.Index()
            integer_math = (index.o.index + 1).props(hide=True)
            integer_math_1 = (index.o.index + u_count).props(hide=True)
        reroute = g.Reroute(input=u_count).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=uv_space_geometry).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=v_count).props(width=19.0)
        integer_math_2 = (reroute.o.output * reroute_4).props(label="CP Count", hide=True)
        with g.Frame():
            reroute_5 = g.Reroute(input=integer_math_2).props(width=19.0)
            value = g.SampleIndex.point.vector(reroute_3, g.Position(), g.Index().o.index // reroute_5).o.value
        with g.Frame("CP Position"):
            integer_math_3 = (g.Index().o.index % integer_math_2).props(hide=True)
            reroute_6 = g.Reroute(input=control_grid).props(width=19.0)
            with g.Frame():
                reroute_7 = g.Reroute(input=cp).props(width=19.0)
                sp_get_weight = SPGetWeight(Geometry=reroute_6).props(width=174.0)
                switch = sp_get_weight.o.exists.switch.vector(reroute_7, (reroute_7.o.output * sp_get_weight.o.weights).props(hide=True))
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            sample_index = g.SampleIndex.point.float(reroute_8, sp_get_weight.o.weights, integer_math_3).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute_8, switch, integer_math_3).props(hide=True)
        integer_math_4 = (g.Index().o.index * reroute_5).props(hide=True)
        reroute_9 = g.Reroute(input=sp_get_weight.o.exists).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        compare = reroute_1 < reroute_10
        reroute_11 = g.Reroute(input=integer_math_1).props(width=19.0)
        reroute_12 = g.Reroute(input=integer_math).props(width=19.0)
        with g.Frame("Support geom"):
            reroute_13 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            domain_size = g.DomainSize(reroute_13).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_1 = g.DomainSize(geometry=reroute_13, component="CURVE").props(hide=True, hide_outputs=["Spline Count"])
            integer_math_5 = (integer_math_2 * (domain_size_1.o.point_count + domain_size.o.point_count).props(hide=True)).props(hide=True)
            points = g.Points(integer_math_5).props(hide=True)
        with g.Frame():
            reroute_14 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            integer_math_6 = reroute_14.o.output.min(reroute_15).props(hide=True)
            integer_math_7 = (integer_math_6 - 1).props(hide=True)
            integer_math_8 = (reroute_14.o.output.max(reroute_15).props(hide=True) - integer_math_6).props(hide=True)
        reroute_16 = g.Reroute(input=integer_math_8).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=points)
        x = capture.items.float(value.x, "X")
        y = capture.items.float(value.y, "Y")
        with g.Frame("Pyramid part (square grid)"):
            reroute_17 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_18 = g.Reroute(input=x.output).props(width=19.0)
            reroute_19 = g.Reroute(input=y.output).props(width=19.0)
            repeat_zone = g.RepeatZone(integer_math_7)
            geometry_1 = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
            cp_1 = repeat_zone.items.vector(sample_index_1, "CP")
            weight = repeat_zone.items.float(sample_index, "Weight")
            with g.Frame("Weight"):
                reroute_20 = g.Reroute(input=integer_math_1).props(width=19.0)
                reroute_21 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
                reroute_22 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
                reroute_23 = g.Reroute(input=weight.current).props(width=19.0)
                mix = g.Mix.float(reroute_21, reroute_23, reroute_23.o.output.point.at(reroute_17).props(hide=True), clamp_factor=False)
                mix_1 = g.Mix.float(reroute_22, mix.o.result_float, mix.o.result_float.point.at(reroute_20).props(hide=True), clamp_factor=False)
            mix_2 = g.Mix.vector(reroute_21, cp_1.current, cp_1.current.point.at(reroute_17).props(hide=True), clamp_factor=False)
            mix_3 = g.Mix.vector(reroute_22, mix_2.o.result_vector, mix_2.o.result_vector.point.at(reroute_20).props(hide=True), clamp_factor=False)
            capture_1 = g.CaptureAttribute.point(geometry=geometry_1.current)
            cp_2 = capture_1.items.vector(mix_3.o.result_vector, "CP")
            result = capture_1.items.float(mix_1.o.result_float, "Result")
            capture_1.o.geometry >> geometry_1.next
            cp_2.output >> cp_1.next
            result.output >> weight.next
        capture_2 = g.CaptureAttribute.point(geometry=geometry_1.result)
        x_1 = capture_2.items.float(g.Reroute(input=value.x).props(width=19.0), "X")
        y_1 = capture_2.items.float(g.Reroute(input=value.y).props(width=19.0), "Y")
        with g.Frame("Triangle part (difference between degrees)"):
            reroute_24 = g.Reroute(input=g.Reroute(input=compare).props(width=19.0).o.output).props(width=19.0)
            switch_1 = reroute_24.o.output.switch.integer(reroute_12, reroute_11)
            repeat_zone_1 = g.RepeatZone(reroute_16)
            geometry_2 = repeat_zone_1.items.geometry(capture_2.o.geometry, "Geometry")
            cp_3 = repeat_zone_1.items.vector(cp_1.result, "CP")
            weight_1 = repeat_zone_1.items.float(weight.result, "Weight")
            switch_2 = reroute_24.o.output.switch.float(g.Reroute(input=x_1.output).props(width=19.0), g.Reroute(input=y_1.output).props(width=19.0))
            mix_4 = g.Mix.vector(switch_2, cp_3.current, cp_3.current.point.at(switch_1).props(hide=True), clamp_factor=False)
            mix_5 = g.Mix.float(switch_2, weight_1.current, weight_1.current.point.at(switch_1).props(hide=True), clamp_factor=False)
            capture_3 = g.CaptureAttribute.point(geometry=geometry_2.current)
            cp_4 = capture_3.items.vector(mix_4.o.result_vector, "CP")
            weight_2 = capture_3.items.float(mix_5.o.result_float, "Weight")
            capture_3.o.geometry >> geometry_2.next
            cp_4.output >> cp_3.next
            weight_2.output >> weight_1.next
        with g.Frame():
            reroute_25 = g.Reroute(input=cp_3.result).props(width=19.0)
            switch_3 = reroute_9.o.output.switch.vector(reroute_25, (reroute_25.o.output / weight_1.result).props(width=100.0, hide=True))
        _sample_index_2 = g.SampleIndex.point.float(geometry_2.result, weight_1.result, integer_math_4)
        sample_index_3 = g.SampleIndex.point.vector(geometry_2.result, switch_3, integer_math_4)
        set_position = g.SetPosition(geometry=reroute_3, position=sample_index_3)

        set_position >> geometry
        sample_index_3 >> position

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1020.73, -49.27), "Frame.001", (("CP", "Mix.002", "Result#1"), ("Geometry", "Repeat Input", "Geometry"), ("Result", "Mix.004", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (630.21, -56.86), "Frame.005", (("CP", "Mix.001", "Result#1"), ("Geometry", "Repeat Input.001", "Geometry"), ("Weight", "Mix.005", "Result"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (-1716.05, 1773.87), None, (("Geometry", "Points", "Points"), ("X", "Separate XYZ", "X"), ("Y", "Separate XYZ", "Y"), )),
            "Capture Attribute.003": ("GeometryNodeCaptureAttribute", (-2.57, 1677.84), None, (("Geometry", "Repeat Output", "Geometry"), ("X", "Reroute.030", "Output"), ("Y", "Reroute.029", "Output"), )),
            "Compare": ("FunctionNodeCompare", (-302.55, 2066.14), None, (("A", "Reroute.003", "Output"), ("B", "Reroute.019", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (56.24, -90.7), "Frame.006", (("Geometry", "Reroute.022", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (48.66, -40.02), "Frame.006", (("Geometry", "Reroute.022", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (288.41, -303.01), "Frame.001", (("Index", "Reroute.017", "Output"), ("Value", "Repeat Input", "CP"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (662.19, -286.4), "Frame.001", (("Index", "Reroute.016", "Output"), ("Value", "Mix", "Result#1"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (258.53, -320.66), "Frame.005", (("Index", "Switch.001", "Output"), ("Value", "Repeat Input.001", "CP"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (48.38, -187.47), "Frame.004", (("Index", "Reroute.017", "Output"), ("Value", "Reroute.004", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (440.27, -203.47), "Frame.004", (("Index", "Reroute.016", "Output"), ("Value", "Mix.003", "Result"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (253.16, -365.89), "Frame.005", (("Index", "Switch.001", "Output"), ("Value", "Repeat Input.001", "Weight"), )),
            "Frame": ("NodeFrame", (-2397.08, 2111.61), None, ()),
            "Frame.001": ("NodeFrame", (-1515.18, 1874.15), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -140.38), "Frame.007", ()),
            "Frame.003": ("NodeFrame", (1461.12, 1026.0), None, ()),
            "Frame.004": ("NodeFrame", (249.56, -337.76), "Frame.001", ()),
            "Frame.005": ("NodeFrame", (196.86, 1894.27), None, ()),
            "Frame.006": ("NodeFrame", (-2609.02, 1797.71), None, ()),
            "Frame.007": ("NodeFrame", (-2691.0, 1600.5), None, ()),
            "Frame.008": ("NodeFrame", (-2806.94, 985.24), None, ()),
            "Frame.009": ("NodeFrame", (-1732.76, 1224.0), None, ()),
            "Group Input": ("NodeGroupInput", (-3448.05, 1284.33), None, ()),
            "Group Output": ("NodeGroupOutput", (2301.08, 1083.51), None, (("Geometry", "Set Position", "Geometry"), ("Position", "Sample Index.001", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (30.16, -30.32), "Frame.002", (("Geometry", "Reroute.014", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (30.2, -115.98), "Frame.008", ()),
            "Index.004": ("GeometryNodeInputIndex", (309.97, -39.33), "Frame.007", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.01, -30.23), "Frame.009", ()),
            "Index.008": ("GeometryNodeInputIndex", (1418.09, 749.6), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (213.69, -59.55), "Frame.009", (("Value", "Index.005", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (211.66, -93.5), "Frame.009", (("Value", "Index.005", "Index"), ("Value#1", "Group Input", "U Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-2934.16, 1508.49), None, (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (96.95, -79.23), "Frame", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (288.77, -77.11), "Frame", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (96.79, -34.01), "Frame", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (287.22, -41.25), "Frame", (("Value", "Integer Math.005", "Value"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (222.88, -100.82), "Frame.008", (("Value", "Index", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1594.56, 699.87), None, (("Value", "Index.008", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (481.04, -83.12), "Frame.007", (("Value", "Index.004", "Index"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (416.27, -55.01), "Frame.006", (("Value", "Integer Math.002", "Value"), ("Value#1", "Integer Math.011", "Value"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (232.2, -60.43), "Frame.006", (("Value", "Domain Size.001", "Point Count"), ("Value#1", "Domain Size", "Point Count"), )),
            "Mix": ("ShaderNodeMix", (474.83, -131.24), "Frame.001", (("A#1", "Repeat Input", "CP"), ("B#1", "Evaluate at Index.001", "Value"), ("Factor", "Reroute.015", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (446.08, -150.8), "Frame.005", (("A#1", "Repeat Input.001", "CP"), ("B#1", "Evaluate at Index.003", "Value"), ("Factor", "Switch", "Output"), )),
            "Mix.002": ("ShaderNodeMix", (844.14, -132.11), "Frame.001", (("A#1", "Mix", "Result#1"), ("B#1", "Evaluate at Index.002", "Value"), ("Factor", "Reroute.009", "Output"), )),
            "Mix.003": ("ShaderNodeMix", (213.43, -43.17), "Frame.004", (("A", "Reroute.004", "Output"), ("B", "Evaluate at Index.004", "Value"), ("Factor", "Reroute.015", "Output"), )),
            "Mix.004": ("ShaderNodeMix", (608.71, -36.24), "Frame.004", (("A", "Mix.003", "Result"), ("B", "Evaluate at Index.005", "Value"), ("Factor", "Reroute.009", "Output"), )),
            "Mix.005": ("ShaderNodeMix", (442.52, -360.7), "Frame.005", (("A", "Repeat Input.001", "Weight"), ("B", "Evaluate at Index.006", "Value"), ("Factor", "Switch", "Output"), )),
            "Points": ("GeometryNodePoints", (584.55, -89.57), "Frame.006", (("Count", "Integer Math.010", "Value"), )),
            "Position.001": ("GeometryNodeInputPosition", (225.17, -42.87), "Frame.008", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (29.95, -56.2), "Frame.001", (("CP", "Sample Index", "Value"), ("Geometry", "Capture Attribute.002", "Geometry"), ("Iterations", "Integer Math.004", "Value"), ("Weight", "Sample Index.003", "Value"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (81.02, -56.16), "Frame.005", (("CP", "Repeat Output", "CP"), ("Geometry", "Capture Attribute.003", "Geometry"), ("Iterations", "Reroute.006", "Output"), ("Weight", "Repeat Output", "Weight"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1202.23, -75.05), "Frame.001", (("CP", "Capture Attribute", "CP"), ("Geometry", "Capture Attribute", "Geometry"), ("Weight", "Capture Attribute", "Result"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (801.61, -81.15), "Frame.005", (("CP", "Capture Attribute.001", "CP"), ("Geometry", "Capture Attribute.001", "Geometry"), ("Weight", "Capture Attribute.001", "Weight"), )),
            "Reroute": ("NodeReroute", (186.59, -250.5), "Frame.008", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.001": ("NodeReroute", (-2444.04, 1003.38), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.21, -134.53), "Frame.003", (("Input", "Repeat Output.001", "CP"), )),
            "Reroute.003": ("NodeReroute", (-2507.76, 1921.62), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -157.7), "Frame.004", (("Input", "Repeat Input", "Weight"), )),
            "Reroute.005": ("NodeReroute", (-3031.07, 1492.28), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.006": ("NodeReroute", (-154.71, 2090.99), None, (("Input", "Integer Math.006", "Value"), )),
            "Reroute.007": ("NodeReroute", (249.47, -139.14), "Frame.002", (("Input", "Group Input", "CP"), )),
            "Reroute.008": ("NodeReroute", (35.21, -117.06), "Frame.005", (("Input", "Compare", "Result"), )),
            "Reroute.009": ("NodeReroute", (539.31, -109.72), "Frame.004", (("Input", "Reroute.028", "Output"), )),
            "Reroute.010": ("NodeReroute", (-2617.65, 1152.39), None, (("Input", "Group Input", "UV Space Geometry"), )),
            "Reroute.011": ("NodeReroute", (-3030.4, 1469.34), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.012": ("NodeReroute", (618.64, -70.23), "Frame.007", (("Input", "Reroute.014", "Output"), )),
            "Reroute.013": ("NodeReroute", (-1097.28, 883.55), None, (("Input", "Group.001", "Exists"), )),
            "Reroute.014": ("NodeReroute", (36.22, -66.57), "Frame.007", (("Input", "Group Input", "Control Grid"), )),
            "Reroute.015": ("NodeReroute", (174.03, -85.91), "Frame.004", (("Input", "Reroute.025", "Output"), )),
            "Reroute.016": ("NodeReroute", (384.43, -144.1), "Frame.004", (("Input", "Integer Math.001", "Value"), )),
            "Reroute.017": ("NodeReroute", (230.6, -467.76), "Frame.001", (("Input", "Integer Math", "Value"), )),
            "Reroute.018": ("NodeReroute", (43.24, -514.88), "Frame.005", (("Input", "Reroute.008", "Output"), )),
            "Reroute.019": ("NodeReroute", (-2508.9, 1898.81), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.020": ("NodeReroute", (158.84, 1145.04), None, (("Input", "Integer Math.001", "Value"), )),
            "Reroute.021": ("NodeReroute", (158.84, 1172.5), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.022": ("NodeReroute", (35.21, -85.45), "Frame.006", (("Input", "Reroute.010", "Output"), )),
            "Reroute.023": ("NodeReroute", (45.12, -644.79), "Frame.005", (("Input", "Capture Attribute.003", "Y"), )),
            "Reroute.024": ("NodeReroute", (45.91, -619.46), "Frame.005", (("Input", "Capture Attribute.003", "X"), )),
            "Reroute.025": ("NodeReroute", (108.75, -421.72), "Frame.001", (("Input", "Capture Attribute.002", "X"), )),
            "Reroute.026": ("NodeReroute", (38.14, -89.66), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.027": ("NodeReroute", (35.21, -112.34), "Frame", (("Input", "Reroute.019", "Output"), )),
            "Reroute.028": ("NodeReroute", (99.93, -439.17), "Frame.001", (("Input", "Capture Attribute.002", "Y"), )),
            "Reroute.029": ("NodeReroute", (-399.41, 916.89), None, (("Input", "Separate XYZ", "Y"), )),
            "Reroute.030": ("NodeReroute", (-412.19, 934.93), None, (("Input", "Separate XYZ", "X"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (676.44, -45.35), "Frame.007", (("Geometry", "Reroute.012", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Switch.004", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1886.36, 983.36), None, (("Geometry", "Repeat Output.001", "Geometry"), ("Index", "Integer Math.008", "Value"), ("Value", "Switch.003", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (420.13, -33.18), "Frame.008", (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (674.87, -93.34), "Frame.007", (("Geometry", "Reroute.012", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Group.001", "Weights"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1910.51, 743.28), None, (("Geometry", "Repeat Output.001", "Geometry"), ("Index", "Integer Math.008", "Value"), ("Value", "Repeat Output.001", "Weight"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (602.56, -30.18), "Frame.008", (("Vector", "Sample Index.002", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (2127.42, 1093.21), None, (("Geometry", "Reroute.001", "Output"), ("Position", "Sample Index.001", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (84.4, -502.94), "Frame.005", (("False", "Reroute.024", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Reroute.023", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (84.18, -348.79), "Frame.005", (("False", "Reroute.021", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Reroute.020", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (161.45, -30.33), "Frame.003", (("False", "Reroute.002", "Output"), ("Switch", "Reroute.013", "Output"), ("True", "Vector Math.001", "Vector"), )),
            "Switch.004": ("GeometryNodeSwitch", (419.74, -30.22), "Frame.002", (("False", "Reroute.007", "Output"), ("Switch", "Group.001", "Exists"), ("True", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (255.48, -151.92), "Frame.002", (("Scale", "Group.001", "Weights"), ("Vector", "Reroute.007", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (34.58, -152.81), "Frame.003", (("Vector", "Reroute.002", "Output"), ("Vector#1", "Repeat Output.001", "Weight"), )),
        }