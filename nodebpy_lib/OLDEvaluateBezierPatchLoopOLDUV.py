from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class OLDEvaluateBezierPatchLoopOLDUV(CustomGeometryGroup):
    _name = "OLD Evaluate Bezier Patch loop OLD UV"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_evaluate_bezier_patch_loop_old_uv", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_grid = tree.inputs.geometry("Control Grid")
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        uv_space_geometry = tree.inputs.geometry("UV Space Geometry")
        cp = tree.inputs.vector("CP", (0.0, 0.0, 0.0), hide_value=True, subtype="TRANSLATION", default_input="POSITION")
        geometry = tree.outputs.geometry("Geometry")
        position = tree.outputs.vector("Position")

        with g.Frame():
            sp_get_weight = SPGetWeight(Geometry=control_grid).props(width=174.0)
            reroute = g.Reroute(input=cp).props(width=19.0)
            switch = sp_get_weight.o.exists.switch.vector(reroute, (reroute.o.output * 1.0).props(hide=True))
        index = g.Index()
        integer_math = index.o.index + 1
        integer_math_1 = index.o.index + u_count
        reroute_1 = g.Reroute(input=u_count).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=uv_space_geometry).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=v_count).props(width=19.0)
        integer_math_2 = (reroute_1.o.output * reroute_5).props(label="CP Count")
        with g.Frame():
            reroute_6 = g.Reroute(input=integer_math_2).props(width=19.0)
            value = g.SampleIndex.point.vector(reroute_4, g.Position(), g.Index().o.index // reroute_6).o.value
        with g.Frame("CP Position"):
            integer_math_3 = (g.Index().o.index % integer_math_2).props(hide=True)
            reroute_7 = g.Reroute(input=control_grid).props(width=19.0)
            sample_index = g.SampleIndex.point.float(reroute_7, sp_get_weight.o.weights, integer_math_3).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute_7, switch, integer_math_3).props(hide=True)
        with g.Frame("Support geom"):
            domain_size = g.DomainSize(reroute_3).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            points = g.Points((integer_math_2 * domain_size.o.point_count).props(hide=True))
        reroute_8 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        compare = reroute_2 < reroute_8
        with g.Frame():
            reroute_9 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            integer_math_4 = reroute_9.o.output.min(reroute_10).props(hide=True)
            integer_math_5 = (integer_math_4 - 1).props(hide=True)
            integer_math_6 = (reroute_9.o.output.max(reroute_10).props(hide=True) - integer_math_4).props(hide=True)
        reroute_11 = g.Reroute(input=integer_math_6).props(width=19.0)
        repeat_zone = g.RepeatZone(integer_math_5)
        geometry_1 = repeat_zone.items.geometry(points, "Geometry")
        cp_1 = repeat_zone.items.vector(sample_index_1, "CP")
        weight = repeat_zone.items.float(sample_index, "Weight")
        with g.Frame("Weight"):
            reroute_12 = g.Reroute(input=value.x).props(width=19.0)
            reroute_13 = g.Reroute(input=value.y).props(width=19.0)
            reroute_14 = g.Reroute(input=weight.current).props(width=19.0)
            mix = g.Mix.float(reroute_13, reroute_14, reroute_14.o.output.point.at(integer_math).props(hide=True), clamp_factor=False)
            mix_1 = g.Mix.float(reroute_12, mix.o.result_float, mix.o.result_float.point.at(integer_math_1).props(hide=True), clamp_factor=False)
        mix_2 = g.Mix.vector(reroute_13, cp_1.current, cp_1.current.point.at(integer_math).props(hide=True), clamp_factor=False)
        mix_3 = g.Mix.vector(reroute_12, mix_2.o.result_vector, mix_2.o.result_vector.point.at(integer_math_1).props(hide=True), clamp_factor=False)
        capture = g.CaptureAttribute.point(geometry=geometry_1.current)
        value_1 = capture.items.vector(mix_3.o.result_vector, "Value")
        result = capture.items.float(mix_1.o.result_float, "Result")
        capture.o.geometry >> geometry_1.next
        value_1.output >> cp_1.next
        result.output >> weight.next
        with g.Frame("Triangle part (difference between degrees)"):
            reroute_15 = g.Reroute(input=g.Reroute(input=compare).props(width=19.0).o.output).props(width=19.0)
            switch_1 = reroute_15.o.output.switch.float(g.Reroute(input=reroute_13.o.output).props(width=19.0), g.Reroute(input=reroute_12.o.output).props(width=19.0))
            switch_2 = reroute_15.o.output.switch.integer(g.Reroute(input=integer_math).props(width=19.0), g.Reroute(input=integer_math_1).props(width=19.0))
            repeat_zone_1 = g.RepeatZone(reroute_11)
            geometry_2 = repeat_zone_1.items.geometry(geometry_1.result, "Geometry")
            attribute = repeat_zone_1.items.vector(cp_1.result, "Attribute")
            weight_1 = repeat_zone_1.items.float(weight.result, "Weight")
            mix_4 = g.Mix.vector(switch_1, attribute.current, attribute.current.point.at(switch_2).props(hide=True), clamp_factor=False)
            mix_5 = g.Mix.float(switch_1, weight_1.current, g.EvaluateAtIndex.point.float(attribute.current, switch_2).props(hide=True), clamp_factor=False)
            capture_1 = g.CaptureAttribute.point(geometry=geometry_2.current)
            value_2 = capture_1.items.vector(mix_4.o.result_vector, "Value")
            result_1 = capture_1.items.float(mix_5.o.result_float, "Result")
            capture_1.o.geometry >> geometry_2.next
            value_2.output >> attribute.next
            result_1.output >> weight_1.next
        with g.Frame():
            reroute_16 = g.Reroute(input=attribute.result).props(width=19.0)
            switch_3 = sp_get_weight.o.exists.switch.vector(reroute_16, (reroute_16.o.output * (1.0 / weight_1.result)).props(hide=True))
        sample_index_2 = (
            geometry_2.result
            >> g.SampleIndex.point.vector(value=switch_3, index=g.Index().o.index * reroute_6)
        )
        set_position = g.SetPosition(geometry=reroute_4, position=sample_index_2)

        set_position >> geometry
        sample_index_2 >> position

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1159.65, -49.15), "Frame.001", (("Geometry", "Repeat Input", "Geometry"), ("Result", "Mix.004", "Result"), ("Value", "Mix.002", "Result#1"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (654.3, -86.79), "Frame.005", (("Geometry", "Repeat Input.001", "Geometry"), ("Result", "Mix.005", "Result"), ("Value", "Mix.001", "Result#1"), )),
            "Compare": ("FunctionNodeCompare", (-479.65, 2026.33), None, (("A", "Reroute.003", "Output"), ("B", "Reroute.019", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (29.95, -140.89), "Frame.006", (("Geometry", "Reroute.010", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (427.34, -302.89), "Frame.001", (("Index", "Integer Math", "Value"), ("Value", "Repeat Input", "CP"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (801.11, -286.29), "Frame.001", (("Index", "Integer Math.001", "Value"), ("Value", "Mix", "Result#1"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (282.63, -350.58), "Frame.005", (("Index", "Switch.001", "Output"), ("Value", "Repeat Input.001", "Attribute"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (47.7, -233.91), "Frame.004", (("Index", "Integer Math", "Value"), ("Value", "Reroute.004", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (400.18, -221.23), "Frame.004", (("Index", "Integer Math.001", "Value"), ("Value", "Mix.003", "Result"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (292.69, -481.91), "Frame.005", (("Index", "Switch.001", "Output"), ("Value", "Repeat Input.001", "Attribute"), )),
            "Frame": ("NodeFrame", (-2397.08, 2111.61), None, ()),
            "Frame.001": ("NodeFrame", (-1834.41, 1825.45), None, ()),
            "Frame.002": ("NodeFrame", (-2820.71, 1104.76), None, ()),
            "Frame.003": ("NodeFrame", (842.29, 1013.29), None, ()),
            "Frame.004": ("NodeFrame", (-1273.7, 1417.27), None, ()),
            "Frame.005": ("NodeFrame", (-142.56, 1951.45), None, ()),
            "Frame.006": ("NodeFrame", (-2417.82, 1875.62), None, ()),
            "Frame.007": ("NodeFrame", (-2412.53, 1518.32), None, ()),
            "Frame.008": ("NodeFrame", (-2372.29, 942.35), None, ()),
            "Group Input": ("NodeGroupInput", (-3453.42, 1318.36), None, ()),
            "Group Output": ("NodeGroupOutput", (1881.91, 1083.51), None, (("Geometry", "Set Position", "Geometry"), ("Position", "Sample Index.001", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (30.32, -50.02), "Frame.002", (("Geometry", "Group Input", "Control Grid"), )),
            "Index": ("GeometryNodeInputIndex", (30.36, -116.16), "Frame.008", ()),
            "Index.004": ("GeometryNodeInputIndex", (30.31, -133.35), "Frame.007", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.11, -497.4), "Frame.001", ()),
            "Index.008": ("GeometryNodeInputIndex", (1055.27, 752.71), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (206.24, -375.48), "Frame.001", (("Value", "Index.005", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (209.53, -516.49), "Frame.001", (("Value", "Index.005", "Index"), ("Value#1", "Group Input", "U Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-2634.94, 1787.56), None, (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (96.95, -79.23), "Frame", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (288.77, -77.11), "Frame", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (96.79, -34.01), "Frame", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (287.22, -41.25), "Frame", (("Value", "Integer Math.005", "Value"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (223.04, -101.0), "Frame.008", (("Value", "Index", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1238.21, 782.43), None, (("Value", "Index.008", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (215.87, -168.22), "Frame.007", (("Value", "Index.004", "Index"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (212.4, -120.59), "Frame.006", (("Value", "Integer Math.002", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Math": ("ShaderNodeMath", (30.0, -30.0), "Frame.003", (("Value#1", "Repeat Output.001", "Weight"), )),
            "Mix": ("ShaderNodeMix", (613.76, -131.12), "Frame.001", (("A#1", "Repeat Input", "CP"), ("B#1", "Evaluate at Index.001", "Value"), ("Factor", "Reroute.015", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (470.18, -180.73), "Frame.005", (("A#1", "Repeat Input.001", "Attribute"), ("B#1", "Evaluate at Index.003", "Value"), ("Factor", "Switch", "Output"), )),
            "Mix.002": ("ShaderNodeMix", (983.07, -132.0), "Frame.001", (("A#1", "Mix", "Result#1"), ("B#1", "Evaluate at Index.002", "Value"), ("Factor", "Reroute.009", "Output"), )),
            "Mix.003": ("ShaderNodeMix", (231.05, -89.61), "Frame.004", (("A", "Reroute.004", "Output"), ("B", "Evaluate at Index.004", "Value"), ("Factor", "Reroute.015", "Output"), )),
            "Mix.004": ("ShaderNodeMix", (583.54, -36.08), "Frame.004", (("A", "Mix.003", "Result"), ("B", "Evaluate at Index.005", "Value"), ("Factor", "Reroute.009", "Output"), )),
            "Mix.005": ("ShaderNodeMix", (466.61, -390.62), "Frame.005", (("A", "Repeat Input.001", "Weight"), ("B", "Evaluate at Index.006", "Value"), ("Factor", "Switch", "Output"), )),
            "Points": ("GeometryNodePoints", (387.47, -56.24), "Frame.006", (("Count", "Integer Math.010", "Value"), )),
            "Position.001": ("GeometryNodeInputPosition", (225.33, -43.05), "Frame.008", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (168.88, -56.09), "Frame.001", (("CP", "Sample Index", "Value"), ("Geometry", "Points", "Points"), ("Iterations", "Integer Math.004", "Value"), ("Weight", "Sample Index.003", "Value"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (105.12, -86.08), "Frame.005", (("Attribute", "Repeat Output", "CP"), ("Geometry", "Repeat Output", "Geometry"), ("Iterations", "Reroute.006", "Output"), ("Weight", "Repeat Output", "Weight"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1341.16, -74.93), "Frame.001", (("CP", "Capture Attribute", "Value"), ("Geometry", "Capture Attribute", "Geometry"), ("Weight", "Capture Attribute", "Result"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (827.34, -56.39), "Frame.005", (("Attribute", "Capture Attribute.001", "Value"), ("Geometry", "Capture Attribute.001", "Geometry"), ("Weight", "Capture Attribute.001", "Result"), )),
            "Reroute": ("NodeReroute", (38.96, -273.75), "Frame.008", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.001": ("NodeReroute", (-1996.24, 996.15), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.002": ("NodeReroute", (207.34, -136.52), "Frame.003", (("Input", "Repeat Output.001", "Attribute"), )),
            "Reroute.003": ("NodeReroute", (-2555.74, 1930.29), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -217.44), "Frame.004", (("Input", "Repeat Input", "Weight"), )),
            "Reroute.005": ("NodeReroute", (-2989.02, 1697.54), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.006": ("NodeReroute", (-336.27, 2058.98), None, (("Input", "Integer Math.006", "Value"), )),
            "Reroute.007": ("NodeReroute", (54.48, -200.56), "Frame.002", (("Input", "Group Input", "CP"), )),
            "Reroute.008": ("NodeReroute", (59.3, -146.98), "Frame.005", (("Input", "Compare", "Result"), )),
            "Reroute.009": ("NodeReroute", (196.39, -44.43), "Frame.004", (("Input", "Separate XYZ", "X"), )),
            "Reroute.010": ("NodeReroute", (-2497.91, 1194.16), None, (("Input", "Group Input", "UV Space Geometry"), )),
            "Reroute.011": ("NodeReroute", (-2988.35, 1674.61), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.012": ("NodeReroute", (342.39, -89.74), "Frame.007", (("Input", "Group Input", "Control Grid"), )),
            "Reroute.015": ("NodeReroute", (67.65, -178.05), "Frame.004", (("Input", "Separate XYZ", "Y"), )),
            "Reroute.018": ("NodeReroute", (71.11, -565.94), "Frame.005", (("Input", "Reroute.008", "Output"), )),
            "Reroute.019": ("NodeReroute", (-2556.88, 1907.47), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.020": ("NodeReroute", (35.21, -509.77), "Frame.005", (("Input", "Integer Math.001", "Value"), )),
            "Reroute.021": ("NodeReroute", (35.21, -482.31), "Frame.005", (("Input", "Integer Math", "Value"), )),
            "Reroute.023": ("NodeReroute", (35.21, -639.55), "Frame.005", (("Input", "Reroute.015", "Output"), )),
            "Reroute.024": ("NodeReroute", (35.21, -663.06), "Frame.005", (("Input", "Reroute.009", "Output"), )),
            "Reroute.026": ("NodeReroute", (38.14, -89.66), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.027": ("NodeReroute", (35.21, -112.34), "Frame", (("Input", "Reroute.019", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (400.19, -64.86), "Frame.007", (("Geometry", "Reroute.012", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Switch.004", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1462.41, 938.72), None, (("Geometry", "Repeat Output.001", "Geometry"), ("Index", "Integer Math.008", "Value"), ("Value", "Switch.003", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (420.29, -33.35), "Frame.008", (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (398.61, -112.85), "Frame.007", (("Geometry", "Reroute.012", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Group.001", "Weights"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (602.72, -30.35), "Frame.008", (("Vector", "Sample Index.002", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (1708.26, 1093.21), None, (("Geometry", "Reroute.001", "Output"), ("Position", "Sample Index.001", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (108.49, -532.86), "Frame.005", (("False", "Reroute.023", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Reroute.024", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (108.27, -378.72), "Frame.005", (("False", "Reroute.021", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Reroute.020", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (363.33, -30.6), "Frame.003", (("False", "Reroute.002", "Output"), ("Switch", "Group.001", "Exists"), ("True", "Vector Math.001", "Vector"), )),
            "Switch.004": ("GeometryNodeSwitch", (224.75, -91.64), "Frame.002", (("False", "Reroute.007", "Output"), ("Switch", "Group.001", "Exists"), ("True", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (60.49, -213.34), "Frame.002", (("Vector", "Reroute.007", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (208.36, -149.41), "Frame.003", (("Scale", "Math", "Value"), ("Vector", "Reroute.002", "Output"), )),
        }