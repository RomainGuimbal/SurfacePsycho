from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurvatureColoring(CustomGeometryGroup):
    _name = "SP - Curvature Coloring"
    _color_tag = "COLOR"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_curvature_coloring", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        bundle = tree.inputs.bundle("Bundle")
        data = tree.inputs.menu("Data", "Principal Direction", optional_label=True, structure_type="SINGLE", force_non_field=True)
        color_scale = tree.inputs.menu("Color Scale", "Heat Map", optional_label=True, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.0, structure_type="SINGLE", force_non_field=True)
        cpu_color = tree.outputs.color("CPU Color", (0.8, 0.8, 0.8, 1.0))
        output = tree.outputs.float("Output")
        output_1 = tree.outputs.boolean("Output")
        min_curvature = tree.outputs.float("Min Curvature")
        max_curvature = tree.outputs.float("Max Curvature")
        result = tree.outputs.boolean("Result")
        principal = tree.outputs.boolean("Principal", description="True if this item is chosen by the menu input")

        menu_switch = g.MenuSwitch.boolean(color_scale, {"Heat Map": False, "Positive-Negative": True})
        menu_switch_1 = g.MenuSwitch.integer(data, {"Mean": (1, "Red : Orientation (compared with UV), Green : Max, Blue Min"), "Gaussian": 2, "Principal Direction": 0})
        reroute = g.Reroute(input=menu_switch_1.o.output).props(width=19.0)
        g.Compare.integer.equal(reroute, 0) >> result
        reroute_1 = g.Reroute(input=scale).props(width=19.0)
        separate_bundle = g.SeparateBundle(bundle)
        separate_bundle.items.vector("Normal")
        max_principal_direction = separate_bundle.items.vector("Max Principal Direction")
        separate_bundle.items.vector("Min Principal Direction")
        max_curvature_1 = separate_bundle.items.float("Max Curvature")
        min_curvature_1 = separate_bundle.items.float("Min Curvature")
        first_derivative_u = separate_bundle.items.vector("First Derivative U")
        first_derivative_v = separate_bundle.items.vector("First Derivative V")
        mean_curvature = separate_bundle.items.float("Mean Curvature")
        gaussian_curvature = separate_bundle.items.float("Gaussian Curvature")
        with g.Frame("Principal curvature crazy color"):
            vector_math = max_principal_direction.output.normalize().props(hide=True)
            reroute_2 = g.Reroute(input=vector_math.dot(first_derivative_u.output.normalize().props(hide=True))).props(label="Pseudo Cosine", width=19.0)
            reroute_3 = g.Reroute(input=vector_math.dot(first_derivative_v.output.normalize().props(hide=True))).props(label="Pseudo Sine", width=19.0)
            with g.Frame():
                math_1 = g.CombineXYZ(x=max_curvature_1.output, y=min_curvature_1.output).o.vector.length().atan()
                color_ramp = g.ColorRamp(reroute_2.o.output.atan2(reroute_3).map_range(-1.5708, 1.5708), items=((0.0, (0.25, 0.0, 0.0, 1.0)), (0.08, (0.0, 0.05000019, 0.5, 1.0)), (0.2, (0.0, 0.30369455, 0.8, 1.0)), (0.35, (0.0, 0.6261116, 0.2898397, 1.0)), (0.5, (0.012583318, 1.0, 0.0, 1.0)), (0.65, (0.5, 1.0, 0.0, 1.0)), (0.8, (1.0, 0.333, 0.0, 1.0)), (0.9215504, (0.7, 0.0, 0.0, 1.0)), (1.0, (0.25, 0.0, 0.0, 1.0))), color_interpolation="B_SPLINE", hue_interpolation="CCW").props(width=665.29)
                mix = g.Mix.color(math_1, (0.0, 0.0, 0.0, 1.0), color_ramp.o.color, blend_type="DIFFERENCE")
        index_switch = g.IndexSwitch.float(menu_switch_1.o.output, (0.0, mean_curvature.output, gaussian_curvature.output))
        index_switch.o.output * scale >> output
        reroute_4 = g.Reroute(input=mean_curvature.output).props(width=19.0)
        map_range = (reroute_4.o.output * reroute_1).props(hide=True).map_range(-1.0, interpolation_type="SMOOTHERSTEP")
        color_ramp_1 = g.ColorRamp(map_range, items=((0.0, (0.12499988, 0.0, 0.25, 1.0)), (0.08, (0.0, 0.05000019, 0.5, 1.0)), (0.2, (0.0, 0.30369455, 0.8, 1.0)), (0.35, (0.0, 0.6261116, 0.2898397, 1.0)), (0.5, (0.012583318, 1.0, 0.0, 1.0)), (0.65, (0.5, 1.0, 0.0, 1.0)), (0.8, (1.0, 0.333, 0.0, 1.0)), (0.9215504, (0.7, 0.0, 0.0, 1.0)), (1.0, (0.25, 0.0, 0.0, 1.0))), color_interpolation="B_SPLINE", hue_interpolation="CCW").props(width=665.29)
        reroute_5 = g.Reroute(input=gaussian_curvature.output).props(width=19.0)
        map_range_1 = (reroute_5.o.output * reroute_1).props(hide=True).map_range(-1.0, interpolation_type="SMOOTHERSTEP")
        color_ramp_2 = g.ColorRamp(map_range_1, items=((0.0, (0.12499988, 0.0, 0.25, 1.0)), (0.08, (0.0, 0.05000019, 0.5, 1.0)), (0.2, (0.0, 0.30369455, 0.8, 1.0)), (0.35, (0.0, 0.6261116, 0.2898397, 1.0)), (0.5, (0.012583318, 1.0, 0.0, 1.0)), (0.65, (0.5, 1.0, 0.0, 1.0)), (0.8, (1.0, 0.333, 0.0, 1.0)), (0.9215504, (0.7, 0.0, 0.0, 1.0)), (1.0, (0.25, 0.0, 0.0, 1.0))), color_interpolation="B_SPLINE", hue_interpolation="CCW").props(width=665.29)
        with g.Frame():
            reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            combine_color = g.CombineColor(red=0.0 - reroute_6.o.output.min(0.0), blue=reroute_6.o.output.max(0.0))
            reroute_7 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            combine_color_1 = g.CombineColor(red=0.0 - reroute_7.o.output.min(0.0), blue=reroute_7.o.output.max(0.0))
        (
            g.IndexSwitch.color(reroute, (mix.o.result_color, menu_switch.o.output.switch.color(color_ramp_1.o.color, combine_color), menu_switch.o.output.switch.color(color_ramp_2.o.color, combine_color_1)))
            >> cpu_color
        )

        menu_switch >> output_1
        max_curvature_1.output >> min_curvature
        min_curvature_1.output >> max_curvature
        menu_switch_1.o.principal_direction >> principal

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "ColorRamp.001": ("ShaderNodeValToRGB", (-7.28, -540.57), None, (("Factor", "Map Range.002", "Result"), )),
            "ColorRamp.002": ("ShaderNodeValToRGB", (6.16, -812.95), None, (("Factor", "Map Range.004", "Result"), )),
            "ColorRamp.003": ("ShaderNodeValToRGB", (455.34, -329.94), "Frame", (("Factor", "Map Range.005", "Result"), )),
            "Combine Color.003": ("FunctionNodeCombineColor", (449.25, -92.35), "Frame.004", (("Blue", "Math.010", "Value"), ("Red", "Math.011", "Value"), )),
            "Combine Color.004": ("FunctionNodeCombineColor", (451.03, -425.28), "Frame.004", (("Blue", "Math.013", "Value"), ("Red", "Math.014", "Value"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (62.76, -42.29), "Frame", (("X", "Separate Bundle", "Max Curvature"), ("Y", "Separate Bundle", "Min Curvature"), )),
            "Compare.002": ("FunctionNodeCompare", (1913.94, -168.56), None, (("A", "Reroute.005", "Output"), )),
            "Frame": ("NodeFrame", (450.0, -36.04), "Frame.003", ()),
            "Frame.003": ("NodeFrame", (-1218.71, 759.21), None, ()),
            "Frame.004": ("NodeFrame", (-185.81, -1148.29), None, ()),
            "Group Input": ("NodeGroupInput", (-1993.15, 191.83), None, ()),
            "Group Output": ("NodeGroupOutput", (2192.22, 61.09), None, (("CPU Color", "Index Switch.002", "Output"), ("Max Curvature", "Separate Bundle", "Min Curvature"), ("Min Curvature", "Separate Bundle", "Max Curvature"), ("Output", "Math.002", "Value"), ("Output#1", "Menu Switch", "Output"), ("Principal", "Menu Switch.003", "Principal Direction"), ("Result", "Compare.002", "Result"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (1866.68, 253.13), None, (("0", "Mix.001", "Result#2"), ("1", "Switch", "Output"), ("2", "Switch.001", "Output"), ("Index", "Reroute.005", "Output"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (1035.9, -36.74), None, (("1", "Separate Bundle", "Mean Curvature"), ("2", "Separate Bundle", "Gaussian Curvature"), ("Index", "Menu Switch.003", "Output"), )),
            "Map Range.002": ("ShaderNodeMapRange", (-204.62, -552.32), None, (("Value", "Math.003", "Value"), )),
            "Map Range.004": ("ShaderNodeMapRange", (-191.17, -824.71), None, (("Value", "Math.004", "Value"), )),
            "Map Range.005": ("ShaderNodeMapRange", (217.56, -286.88), "Frame", (("Value", "Math.015", "Value"), )),
            "Math.002": ("ShaderNodeMath", (1205.42, -129.11), None, (("Value", "Index Switch.003", "Output"), ("Value#1", "Group Input", "Scale"), )),
            "Math.003": ("ShaderNodeMath", (-396.42, -625.11), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.004": ("ShaderNodeMath", (-395.56, -873.06), None, (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.009": ("ShaderNodeMath", (83.58, -199.66), "Frame.004", (("Value", "Reroute.007", "Output"), )),
            "Math.010": ("ShaderNodeMath", (89.1, -30.16), "Frame.004", (("Value", "Reroute.007", "Output"), )),
            "Math.011": ("ShaderNodeMath", (247.86, -201.06), "Frame.004", (("Value#1", "Math.009", "Value"), )),
            "Math.012": ("ShaderNodeMath", (71.12, -559.54), "Frame.004", (("Value", "Reroute.008", "Output"), )),
            "Math.013": ("ShaderNodeMath", (76.64, -390.03), "Frame.004", (("Value", "Reroute.008", "Output"), )),
            "Math.014": ("ShaderNodeMath", (235.41, -560.94), "Frame.004", (("Value#1", "Math.012", "Value"), )),
            "Math.015": ("ShaderNodeMath", (29.97, -323.04), "Frame", (("Value", "Reroute.016", "Output"), ("Value#1", "Reroute.017", "Output"), )),
            "Math.016": ("ShaderNodeMath", (400.23, -30.35), "Frame", (("Value", "Vector Math", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (499.25, -313.4), None, (("Menu", "Group Input", "Color Scale"), )),
            "Menu Switch.003": ("GeometryNodeMenuSwitch", (824.87, 141.25), None, (("Menu", "Group Input", "Data"), )),
            "Mix.001": ("ShaderNodeMix", (1197.8, -170.3), "Frame", (("B#2", "ColorRamp.003", "Color"), ("Factor", "Math.016", "Value"), )),
            "Reroute.002": ("NodeReroute", (-705.4, -632.29), None, (("Input", "Separate Bundle", "Mean Curvature"), )),
            "Reroute.004": ("NodeReroute", (-709.45, -671.04), None, (("Input", "Separate Bundle", "Gaussian Curvature"), )),
            "Reroute.005": ("NodeReroute", (1582.89, 30.31), None, (("Input", "Menu Switch.003", "Output"), )),
            "Reroute.006": ("NodeReroute", (-454.25, -591.86), None, (("Input", "Group Input", "Scale"), )),
            "Reroute.007": ("NodeReroute", (38.51, -197.06), "Frame.004", (("Input", "Reroute.002", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -556.94), "Frame.004", (("Input", "Reroute.004", "Output"), )),
            "Reroute.016": ("NodeReroute", (390.74, -418.66), "Frame.003", (("Input", "Vector Math.001", "Value"), )),
            "Reroute.017": ("NodeReroute", (393.61, -562.35), "Frame.003", (("Input", "Vector Math.005", "Value"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1779.58, 20.55), None, (("Bundle", "Group Input", "Bundle"), )),
            "Switch": ("GeometryNodeSwitch", (799.1, -436.2), None, (("False", "ColorRamp.001", "Color"), ("Switch", "Menu Switch", "Output"), ("True", "Combine Color.003", "Color"), )),
            "Switch.001": ("GeometryNodeSwitch", (802.47, -633.49), None, (("False", "ColorRamp.002", "Color"), ("Switch", "Menu Switch", "Output"), ("True", "Combine Color.004", "Color"), )),
            "Vector Math": ("ShaderNodeVectorMath", (237.01, -42.77), "Frame", (("Vector", "Combine XYZ", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (201.88, -384.62), "Frame.003", (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (30.08, -524.59), "Frame.003", (("Vector", "Separate Bundle", "First Derivative U"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (30.08, -481.05), "Frame.003", (("Vector", "Separate Bundle", "Max Principal Direction"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (30.08, -568.12), "Frame.003", (("Vector", "Separate Bundle", "First Derivative V"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (209.0, -525.71), "Frame.003", (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Vector Math.004", "Vector"), )),
        }