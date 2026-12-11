from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurvatureSecondDerivative(CustomGeometryGroup):
    _name = "SP - Curvature Second Derivative"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        k = tree.inputs.float("k", 3.0, min_value=-10_000.0, max_value=10_000.0)
        k_1 = tree.inputs.float("k'", 3.0, min_value=-10_000.0, max_value=10_000.0)
        v = tree.inputs.float("v", 0.0)
        v_1 = tree.inputs.float("v'", 0.0)
        v_2 = tree.inputs.float("v''", 0.5, min_value=-10_000.0, max_value=10_000.0)
        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), hide_value=True)
        jerk = tree.inputs.vector("Jerk", (0.0, 0.0, 0.0), hide_value=True)
        snap = tree.inputs.vector("Snap", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        d2k_dt2 = tree.outputs.float("d²k/dt²")

        with g.Frame():
            math_1 = (3.0 * v_2 * k + 4.0 * v_1 * k_1) / v
        with g.Frame():
            reroute = g.Reroute(input=v).props(width=19.0)
            reroute_1 = g.Reroute(input=v_1).props(width=19.0)
            math_2 = 12.0 * (reroute_1.o.output * reroute_1).props(hide=True) * k / (reroute.o.output * reroute).props(hide=True)
        with g.Frame():
            vector_math = velocity.cross(acceleration)
            vector_math_1 = velocity.cross(snap).dot(vector_math)
            vector_math_2 = velocity.cross(jerk)
            vector_math_3 = vector_math_2.dot(vector_math_2)
        with g.Frame():
            with g.Frame():
                math_3 = 8.0 * v_1 * vector_math_2.dot(vector_math)
            with g.Frame():
                math_4 = vector_math.length() * v ** 5.0
            with g.Frame():
                math_5 = vector_math_1 + vector_math_3
            math_6 = (math_5 - math_3) / math_4
        math_6 + (math_2 - math_1) >> d2k_dt2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-790.41, 294.88), None, ()),
            "Frame.001": ("NodeFrame", (66.71, -30.18), "Frame.003", ()),
            "Frame.002": ("NodeFrame", (30.18, -641.12), "Frame.003", ()),
            "Frame.003": ("NodeFrame", (-102.71, 648.0), None, ()),
            "Frame.004": ("NodeFrame", (38.65, -256.24), "Frame.003", ()),
            "Frame.005": ("NodeFrame", (-189.0, -452.65), None, ()),
            "Frame.006": ("NodeFrame", (-176.65, -892.06), None, ()),
            "Group Input": ("NodeGroupInput", (-1383.86, -126.23), None, ()),
            "Group Output": ("NodeGroupOutput", (1470.06, 18.06), None, (("d²k/dt²", "Math.013", "Value"), )),
            "Math": ("ShaderNodeMath", (30.05, -30.13), "Frame.001", (("Value", "Vector Math.001", "Value"), ("Value#1", "Vector Math.004", "Value"), )),
            "Math.001": ("ShaderNodeMath", (621.42, -86.64), "Frame.005", (("Value", "Math.004", "Value"), ("Value#1", "Group Input", "v"), )),
            "Math.002": ("ShaderNodeMath", (33.16, -30.02), "Frame.002", (("Value#1", "Group Input", "v'"), )),
            "Math.003": ("ShaderNodeMath", (222.65, -59.13), "Frame.002", (("Value", "Math.002", "Value"), ("Value#1", "Vector Math.006", "Value"), )),
            "Math.004": ("ShaderNodeMath", (426.84, -99.35), "Frame.005", (("Value", "Math.010", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.005": ("ShaderNodeMath", (212.29, -30.1), "Frame.004", (("Value", "Vector Math.005", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.006": ("ShaderNodeMath", (29.94, -30.1), "Frame.005", (("Value#1", "Group Input", "v''"), )),
            "Math.007": ("ShaderNodeMath", (600.46, -70.26), "Frame.006", (("Value", "Math.019", "Value"), ("Value#1", "Math.017", "Value"), )),
            "Math.008": ("ShaderNodeMath", (30.28, -167.21), "Frame.004", (("Value", "Group Input", "v"), )),
            "Math.009": ("ShaderNodeMath", (766.65, -192.19), "Frame.003", (("Value", "Math.015", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.010": ("ShaderNodeMath", (241.69, -48.42), "Frame.005", (("Value", "Math.006", "Value"), ("Value#1", "Group Input", "k"), )),
            "Math.011": ("ShaderNodeMath", (55.45, -218.66), "Frame.005", (("Value#1", "Group Input", "v'"), )),
            "Math.012": ("ShaderNodeMath", (922.8, -442.04), None, (("Value", "Math.007", "Value"), ("Value#1", "Math.001", "Value"), )),
            "Math.013": ("ShaderNodeMath", (1302.34, 25.37), None, (("Value", "Math.009", "Value"), ("Value#1", "Math.012", "Value"), )),
            "Math.014": ("ShaderNodeMath", (256.63, -36.92), "Frame.006", (("Value#1", "Math.018", "Value"), )),
            "Math.015": ("ShaderNodeMath", (564.1, -127.23), "Frame.003", (("Value", "Math", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.016": ("ShaderNodeMath", (241.49, -215.95), "Frame.005", (("Value", "Math.011", "Value"), ("Value#1", "Group Input", "k'"), )),
            "Math.017": ("ShaderNodeMath", (78.05, -200.61), "Frame.006", (("Value", "Reroute", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Math.018": ("ShaderNodeMath", (60.39, -117.72), "Frame.006", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.019": ("ShaderNodeMath", (437.93, -30.22), "Frame.006", (("Value", "Math.014", "Value"), ("Value#1", "Group Input", "k"), )),
            "Reroute": ("NodeReroute", (53.73, -207.45), "Frame.006", (("Input", "Group Input", "v"), )),
            "Reroute.001": ("NodeReroute", (35.21, -115.95), "Frame.006", (("Input", "Group Input", "v'"), )),
            "Vector Math": ("ShaderNodeVectorMath", (40.51, -30.05), "Frame", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Snap"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (226.07, -63.25), "Frame", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (37.01, -167.62), "Frame", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Acceleration"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (30.39, -373.83), "Frame", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Jerk"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (201.03, -368.16), "Frame", (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (31.71, -43.27), "Frame.004", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (30.22, -205.54), "Frame.002", (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Vector Math.002", "Vector"), )),
        }