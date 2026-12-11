from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCrownControlALTNormal(CustomGeometryGroup):
    _name = "SP - Crown Control [ALT normal]"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 220, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        end_1 = tree.inputs.vector("End 1", (0.0, 0.0, 0.0), hide_value=True)
        end_2 = tree.inputs.vector("End 2", (0.0, 0.0, 0.0), hide_value=True)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        ratio = tree.inputs.float("Ratio", 0.1, min_value=0.0, max_value=1.0, subtype="FACTOR")
        bias = tree.inputs.float("Bias", 0.0, min_value=-1.0, max_value=1.0, subtype="FACTOR")
        spread = tree.inputs.float("Spread", 0.0, min_value=0.0, max_value=1.0)
        config = tree.inputs.integer("Config", 0, structure_type="SINGLE", force_non_field=True)
        input = tree.inputs.boolean("Input", False, structure_type="SINGLE", force_non_field=True)
        position = tree.outputs.vector("Position")

        with g.Frame("Factor between ends"):
            with g.Frame("Bias"):
                math_1 = bias / 2.0 + 0.5
            with g.Frame("Bias and spread"):
                reroute = g.Reroute(input=spread).props(width=9.5)
                reroute_1 = g.Reroute(input=bias).props(width=9.5)
                math_2 = (1.0 + reroute_1 - reroute) / 3.0
                math_3 = (2.0 + reroute_1 + reroute) / 3.0
            switch = input.switch.float(math_1, math_2)
        reroute_2 = g.Reroute(input=normal).props(width=9.5)
        reroute_3 = g.Reroute(input=spread).props(width=9.5)
        reroute_4 = g.Reroute(input=bias).props(width=9.5)
        reroute_5 = g.Reroute(input=ratio).props(width=9.5)
        with g.Frame("Points info"):
            reroute_6 = g.Reroute(input=end_2).props(width=9.5)
            reroute_7 = g.Reroute(input=end_1).props(width=9.5)
        with g.Frame():
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=9.5)
            reroute_9 = g.Reroute(input=reroute_7.o.output).props(width=9.5)
            mix = g.Mix.vector(math_3, reroute_9, reroute_8, clamp_factor=False).props(hide=True)
            mix_1 = g.Mix.vector(switch, reroute_9, reroute_8, clamp_factor=False).props(hide=True)
        with g.Frame("Tangent"):
            vector_math = (reroute_6.o.output - reroute_7).props(hide=True)
        reroute_10 = g.Reroute(input=reroute_7.o.output.distance(reroute_6).props(hide=True)).props(label="Length", width=9.5)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=9.5)
        with g.Frame("Max height point"):
            with g.Frame():
                mix_2 = g.Mix.vector((math_1 + 0.5) / 2.0, reroute_9, reroute_8, clamp_factor=False)
            math_4 = (reroute_5.o.output * reroute_11).props(hide=True)
            switch_1 = input.switch.float((math_4 * 2.0).props(label="*2", hide=True), (math_4 * 1.3333334).props(label="*4/3", hide=True))
            vector_math_1 = (mix_2.o.result_vector + (reroute_2.o.output * math_4).props(hide=True)).props(hide=True)
        with g.Frame("Gizmos"):
            reroute_12 = g.Reroute(input=vector_math).props(width=9.5, mute=True)
            reroute_13 = g.Reroute(input=vector_math_1).props(width=9.5)
            _linear_gizmo = g.LinearGizmo(value=((reroute_4.o.output * (reroute_11.o.output / 4.0).props(hide=True)).props(hide=True),), position=reroute_13, direction=reroute_12, color_id="X")
            _linear_gizmo_1 = g.LinearGizmo(value=(math_4,), position=reroute_13, direction=reroute_2, color_id="Z")
            _linear_gizmo_2 = g.LinearGizmo(value=(reroute_3,), position=reroute_13, direction=((0.0, 0.0, 0.0) - reroute_12).props(width=100.0, hide=True), draw_style="BOX")
        reroute_14 = g.Reroute(input=(reroute_2.o.output * switch_1).props(hide=True)).props(width=9.5)
        vector_math_2 = (mix_1.o.result_vector + reroute_14).props(hide=True)
        vector_math_3 = (mix.o.result_vector + reroute_14).props(hide=True)
        with g.Frame():
            index = g.Index()
            reroute_15 = g.Reroute(input=reroute_6.o.output).props(width=9.5)
            reroute_16 = g.Reroute(input=reroute_7.o.output).props(width=9.5)
            index_switch = g.IndexSwitch.vector(index, (reroute_16, reroute_15))
            index_switch_1 = g.IndexSwitch.vector(index, (reroute_16, vector_math_2, reroute_15))
            index_switch_2 = g.IndexSwitch.vector(index, (reroute_16, vector_math_2, vector_math_3, reroute_15))
        (
            g.IndexSwitch.vector(g.Reroute(input=config).props(width=9.5), (index_switch, index_switch_1, index_switch_2))
            >> position
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (171.59, -36.04), "Frame.011", ()),
            "Frame.002": ("NodeFrame", (1217.12, -781.38), None, ()),
            "Frame.004": ("NodeFrame", (1569.01, 1017.0), None, ()),
            "Frame.005": ("NodeFrame", (834.88, -295.59), None, ()),
            "Frame.006": ("NodeFrame", (-72.72, 498.76), None, ()),
            "Frame.007": ("NodeFrame", (30.18, -36.04), "Frame.008", ()),
            "Frame.008": ("NodeFrame", (-112.24, -464.26), None, ()),
            "Frame.009": ("NodeFrame", (30.18, -270.04), "Frame.011", ()),
            "Frame.010": ("NodeFrame", (-1023.37, 783.05), None, ()),
            "Frame.011": ("NodeFrame", (-1384.47, 319.84), None, ()),
            "Group Input": ("NodeGroupInput", (-2312.45, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2567.06, 625.48), None, (("Position", "Index Switch.003", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (317.63, -205.83), "Frame.004", (("0", "Reroute.024", "Output"), ("1", "Vector Math.002", "Vector"), ("2", "Reroute.019", "Output"), ("Index", "Index.002", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (314.84, -408.24), "Frame.004", (("0", "Reroute.024", "Output"), ("1", "Vector Math.002", "Vector"), ("2", "Vector Math.008", "Vector"), ("3", "Reroute.019", "Output"), ("Index", "Index.002", "Index"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (318.46, -30.27), "Frame.004", (("0", "Reroute.024", "Output"), ("1", "Reroute.019", "Output"), ("Index", "Index.002", "Index"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (2227.16, 662.06), None, (("0", "Index Switch.002", "Output"), ("1", "Index Switch", "Output"), ("2", "Index Switch.001", "Output"), ("Index", "Reroute.007", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (85.85, -63.62), "Frame.004", ()),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (225.84, -215.49), "Frame.002", (("Direction", "Reroute.003", "Output"), ("Position", "Reroute.001", "Output"), ("Value", "Math", "Value"), )),
            "Linear Gizmo.001": ("GeometryNodeGizmoLinear", (225.84, -36.23), "Frame.002", (("Direction", "Reroute.002", "Output"), ("Position", "Reroute.001", "Output"), ("Value", "Math.001", "Value"), )),
            "Linear Gizmo.002": ("GeometryNodeGizmoLinear", (226.12, -394.05), "Frame.002", (("Direction", "Vector Math.004", "Vector"), ("Position", "Reroute.001", "Output"), ("Value", "Reroute.004", "Output"), )),
            "Math": ("ShaderNodeMath", (34.18, -295.69), "Frame.002", (("Value", "Reroute.009", "Output"), ("Value#1", "Math.010", "Value"), )),
            "Math.001": ("ShaderNodeMath", (44.91, -374.6), "Frame.008", (("Value", "Reroute.010", "Output"), ("Value#1", "Reroute.008", "Output"), )),
            "Math.002": ("ShaderNodeMath", (196.12, -38.97), "Frame", (("Value", "Math.012", "Value"), )),
            "Math.003": ("ShaderNodeMath", (428.62, -210.36), "Frame.009", (("Value", "Math.011", "Value"), )),
            "Math.004": ("ShaderNodeMath", (424.8, -46.87), "Frame.009", (("Value", "Math.009", "Value"), )),
            "Math.005": ("ShaderNodeMath", (205.88, -63.88), "Frame.007", (("Value", "Math.008", "Value"), )),
            "Math.006": ("ShaderNodeMath", (268.81, -426.84), "Frame.008", (("Value", "Math.001", "Value"), )),
            "Math.007": ("ShaderNodeMath", (267.59, -462.68), "Frame.008", (("Value", "Math.001", "Value"), )),
            "Math.008": ("ShaderNodeMath", (30.47, -61.57), "Frame.007", (("Value", "Math.002", "Value"), )),
            "Math.009": ("ShaderNodeMath", (257.99, -45.48), "Frame.009", (("Value", "Math.016", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.010": ("ShaderNodeMath", (29.89, -254.74), "Frame.002", (("Value", "Reroute.008", "Output"), )),
            "Math.011": ("ShaderNodeMath", (259.28, -210.52), "Frame.009", (("Value", "Math.017", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.012": ("ShaderNodeMath", (30.67, -35.99), "Frame", (("Value", "Group Input", "Bias"), )),
            "Math.016": ("ShaderNodeMath", (87.63, -36.36), "Frame.009", (("Value#1", "Reroute.017", "Output"), )),
            "Math.017": ("ShaderNodeMath", (88.92, -201.4), "Frame.009", (("Value#1", "Reroute.017", "Output"), )),
            "Mix": ("ShaderNodeMix", (116.51, -39.66), "Frame.006", (("A#1", "Reroute", "Output"), ("B#1", "Reroute.006", "Output"), ("Factor", "Switch.002", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (115.44, -96.97), "Frame.006", (("A#1", "Reroute", "Output"), ("B#1", "Reroute.006", "Output"), ("Factor", "Math.003", "Value"), )),
            "Mix.002": ("ShaderNodeMix", (380.66, -30.39), "Frame.007", (("A#1", "Reroute", "Output"), ("B#1", "Reroute.006", "Output"), ("Factor", "Math.005", "Value"), )),
            "Reroute": ("NodeReroute", (35.71, -64.03), "Frame.006", (("Input", "Reroute.014", "Output"), )),
            "Reroute.001": ("NodeReroute", (64.87, -159.57), "Frame.002", (("Input", "Vector Math.009", "Vector"), )),
            "Reroute.002": ("NodeReroute", (394.1, -198.16), None, (("Input", "Group Input", "Normal"), )),
            "Reroute.003": ("NodeReroute", (56.83, -201.6), "Frame.002", (("Input", "Vector Math", "Vector"), )),
            "Reroute.004": ("NodeReroute", (-737.01, -1277.92), None, (("Input", "Group Input", "Spread"), )),
            "Reroute.006": ("NodeReroute", (35.21, -99.81), "Frame.006", (("Input", "Reroute.012", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1010.57, 574.71), None, (("Input", "Group Input", "Config"), )),
            "Reroute.008": ("NodeReroute", (-215.84, -983.04), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.009": ("NodeReroute", (-872.89, -1092.67), None, (("Input", "Group Input", "Bias"), )),
            "Reroute.010": ("NodeReroute", (-1053.07, -882.54), None, (("Input", "Group Input", "Ratio"), )),
            "Reroute.011": ("NodeReroute", (1078.15, 371.87), None, (("Input", "Vector Math.010", "Vector"), )),
            "Reroute.012": ("NodeReroute", (35.21, -92.18), "Frame.010", (("Input", "Group Input", "End 2"), )),
            "Reroute.014": ("NodeReroute", (37.48, -41.06), "Frame.010", (("Input", "Group Input", "End 1"), )),
            "Reroute.015": ("NodeReroute", (35.21, -231.33), "Frame.009", (("Input", "Group Input", "Spread"), )),
            "Reroute.016": ("NodeReroute", (-416.33, -981.67), None, (("Input", "Vector Math.001", "Value"), )),
            "Reroute.017": ("NodeReroute", (38.95, -187.79), "Frame.009", (("Input", "Group Input", "Bias"), )),
            "Reroute.019": ("NodeReroute", (35.21, -328.47), "Frame.004", (("Input", "Reroute.012", "Output"), )),
            "Reroute.024": ("NodeReroute", (36.39, -291.63), "Frame.004", (("Input", "Reroute.014", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (811.49, -138.37), "Frame.011", (("False", "Math.002", "Value"), ("Switch", "Group Input", "Input"), ("True", "Math.004", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (475.25, -314.13), "Frame.008", (("False", "Math.006", "Value"), ("Switch", "Group Input", "Input"), ("True", "Math.007", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.38, -39.78), "Frame.005", (("Vector", "Reroute.012", "Output"), ("Vector#1", "Reroute.014", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-606.36, -971.64), None, (("Vector", "Reroute.014", "Output"), ("Vector#1", "Reroute.012", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1125.3, 408.0), None, (("Vector", "Mix", "Result#1"), ("Vector#1", "Reroute.011", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (88.74, -448.31), "Frame.002", (("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (1127.41, 354.76), None, (("Vector", "Mix.001", "Result#1"), ("Vector#1", "Reroute.011", "Output"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (909.02, -218.27), "Frame.008", (("Vector", "Mix.002", "Result#1"), ("Vector#1", "Vector Math.011", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (877.68, -162.8), None, (("Scale", "Switch.003", "Output"), ("Vector", "Reroute.002", "Output"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (706.59, -245.95), "Frame.008", (("Scale", "Math.001", "Value"), ("Vector", "Reroute.002", "Output"), )),
        }