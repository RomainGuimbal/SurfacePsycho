from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurvatureDerivative(CustomGeometryGroup):
    _name = "SP - Curvature Derivative"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        k = tree.inputs.float("k", 3.0, description="Curvature", min_value=-10_000.0, max_value=10_000.0)
        v = tree.inputs.float("v", 0.0)
        v_1 = tree.inputs.float("v'", 0.0)
        n = tree.inputs.vector("N", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        jerk = tree.inputs.vector("Jerk", (0.0, 0.0, 0.0), hide_value=True)
        dk_dt = tree.outputs.float("dk/dt")

        reroute = g.Reroute(input=v).props(width=19.0)
        with g.Frame():
            reroute_1 = g.Reroute(input=v).props(width=19.0)
            math_1 = ((reroute_1.o.output * reroute_1).props(hide=True) * acceleration.dot(jerk)).props(hide=True)
        math_2 = (g.Reroute(input=k).props(width=19.0).o.output * g.Reroute(input=v_1).props(width=19.0)).props(hide=True)
        (
            jerk.dot(n) / (reroute.o.output * reroute) - 3.0 * math_2 / g.Reroute(input=v).props(width=19.0)
            >> dk_dt
        )
        with g.Frame():
            vector_math = velocity.dot(acceleration)
            math_3 = (vector_math * velocity.dot(jerk)).props(hide=True)
        with g.Frame("h"):
            vector_math_1 = velocity.cross(acceleration).length()
        with g.Frame():
            math_4 = (vector_math_1 * v ** 3.0).props(hide=True)
        _math_5 = (math_1 - math_3) / math_4 - vector_math_1 * 3.0 * vector_math / v ** 5.0

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-256.39, 982.91), None, ()),
            "Frame.001": ("NodeFrame", (-183.71, 729.53), None, ()),
            "Frame.002": ("NodeFrame", (-69.88, 373.55), None, ()),
            "Frame.003": ("NodeFrame", (-236.65, 97.45), None, ()),
            "Group Input": ("NodeGroupInput", (-760.26, -49.39), None, ()),
            "Group Output": ("NodeGroupOutput", (1813.68, -69.49), None, (("dk/dt", "Math.003", "Value"), )),
            "Math": ("ShaderNodeMath", (415.83, -299.92), None, (("Value", "Vector Math", "Value"), ("Value#1", "Math.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (214.38, -316.84), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.002": ("ShaderNodeMath", (71.85, -34.38), "Frame", (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.003": ("ShaderNodeMath", (655.25, -284.53), None, (("Value", "Math", "Value"), ("Value#1", "Math.010", "Value"), )),
            "Math.004": ("ShaderNodeMath", (270.7, -71.51), "Frame", (("Value", "Math.002", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.005": ("ShaderNodeMath", (221.84, -99.57), "Frame.001", (("Value", "Vector Math.002", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.006": ("ShaderNodeMath", (367.86, 818.29), None, (("Value", "Math.004", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.007": ("ShaderNodeMath", (222.61, -505.78), None, (("Value#1", "Math.009", "Value"), )),
            "Math.008": ("ShaderNodeMath", (566.86, 568.05), None, (("Value", "Math.006", "Value"), ("Value#1", "Math.011", "Value"), )),
            "Math.009": ("ShaderNodeMath", (44.73, -620.52), None, (("Value", "Reroute", "Output"), ("Value#1", "Reroute.030", "Output"), )),
            "Math.010": ("ShaderNodeMath", (394.56, -536.81), None, (("Value", "Math.007", "Value"), ("Value#1", "Reroute.033", "Output"), )),
            "Math.011": ("ShaderNodeMath", (259.93, -34.37), "Frame.002", (("Value", "Vector Math.005", "Value"), ("Value#1", "Math.012", "Value"), )),
            "Math.012": ("ShaderNodeMath", (29.96, -72.77), "Frame.002", (("Value", "Group Input", "v"), )),
            "Math.013": ("ShaderNodeMath", (1160.5, 375.74), None, (("Value", "Math.008", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.014": ("ShaderNodeMath", (577.3, 223.57), None, (("Value", "Vector Math.005", "Value"), )),
            "Math.015": ("ShaderNodeMath", (817.5, 176.56), None, (("Value", "Math.014", "Value"), ("Value#1", "Vector Math.002", "Value"), )),
            "Math.016": ("ShaderNodeMath", (1065.49, 113.1), None, (("Value", "Math.015", "Value"), ("Value#1", "Math.017", "Value"), )),
            "Math.017": ("ShaderNodeMath", (810.17, -15.51), None, (("Value", "Group Input", "v"), )),
            "Reroute": ("NodeReroute", (-49.61, -622.7), None, (("Input", "Group Input", "k"), )),
            "Reroute.001": ("NodeReroute", (173.33, -428.22), None, (("Input", "Group Input", "v"), )),
            "Reroute.002": ("NodeReroute", (35.21, -55.0), "Frame", (("Input", "Group Input", "v"), )),
            "Reroute.030": ("NodeReroute", (-81.03, -638.73), None, (("Input", "Group Input", "v'"), )),
            "Reroute.033": ("NodeReroute", (-28.71, -668.99), None, (("Input", "Group Input", "v"), )),
            "Vector Math": ("ShaderNodeVectorMath", (212.49, -169.06), None, (("Vector", "Group Input", "Jerk"), ("Vector#1", "Group Input", "N"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (81.72, -72.26), "Frame", (("Vector", "Group Input", "Acceleration"), ("Vector#1", "Group Input", "Jerk"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (30.23, -30.08), "Frame.001", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Acceleration"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (33.39, -170.37), "Frame.001", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Jerk"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (30.38, -36.07), "Frame.003", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Acceleration"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (187.97, -39.5), "Frame.003", (("Vector", "Vector Math.004", "Vector"), )),
        }