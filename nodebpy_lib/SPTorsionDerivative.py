from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPTorsionDerivative(CustomGeometryGroup):
    _name = "SP - Torsion Derivative"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        node = tree.inputs.float("τ", 0.5, min_value=-10_000.0, max_value=10_000.0)
        k = tree.inputs.float("k", 0.5, min_value=-10_000.0, max_value=10_000.0)
        dk_dt = tree.inputs.float("dk/dt", 0.5, min_value=-10_000.0, max_value=10_000.0)
        v = tree.inputs.float("v", 0.5, min_value=-10_000.0, max_value=10_000.0)
        v_1 = tree.inputs.float("v'", 0.5, min_value=-10_000.0, max_value=10_000.0)
        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), hide_value=True)
        jerk = tree.inputs.vector("Jerk", (0.0, 0.0, 0.0), hide_value=True)
        snap = tree.inputs.vector("Snap", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        d_dt = tree.outputs.float("dτ/dt")

        with g.Frame("h"):
            vector_math = velocity.cross(acceleration)
        vector_math_1 = vector_math.dot(vector_math).props(label="h2")
        reroute = g.Reroute(input=vector_math_1).props(width=19.0)
        vector_math_2 = vector_math.dot(snap)
        with g.Frame():
            with g.Frame():
                reroute_1 = g.Reroute(input=k).props(width=19.0)
                math_1 = (v * (reroute_1.o.output * reroute_1).props(hide=True)).props(hide=True)
            _math_2 = vector_math_2 / math_1 - dk_dt * 2.0 * node / k
        math_3 = vector_math.dot(jerk) * 2.0 * vector_math.dot(velocity.cross(jerk)) / (reroute.o.output * reroute).props(label="h^4")
        math_4 = vector_math.dot(snap) / vector_math_1 - math_3
        with g.Frame():
            reroute_2 = g.Reroute(input=vector_math).props(width=19.0)
            math_5 = (vector_math_2 - node * 2.0 * vector_math.dot(velocity.cross(jerk))) / (reroute_2.o.output.dot(reroute_2).props(hide=True) * v).props(mute=True)
            _math_6 = (math_5 - node * v_1 / v).props(mute=True)
            viewer = g.Viewer()
            viewer.items.float(math_4, "Value")

        math_5 >> d_dt

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (30.18, -237.39), "Frame.002", ()),
            "Frame.001": ("NodeFrame", (156.71, 891.53), None, ()),
            "Frame.002": ("NodeFrame", (497.5, 166.76), None, ()),
            "Frame.003": ("NodeFrame", (-335.12, 869.33), None, ()),
            "Group Input": ("NodeGroupInput", (-562.39, 172.91), None, ()),
            "Group Output": ("NodeGroupOutput", (1937.4, -86.97), None, (("dτ/dt", "Math.003", "Value"), )),
            "Math": ("ShaderNodeMath", (639.11, -1247.53), "Frame.001", (("Value", "Vector Math.006", "Value"), ("Value#1", "Math.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (436.19, -1363.43), "Frame.001", (("Value", "Math.002", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.002": ("ShaderNodeMath", (240.5, -1335.46), "Frame.001", (("Value", "Group Input", "τ"), )),
            "Math.003": ("ShaderNodeMath", (1102.87, -1546.38), "Frame.001", (("Value", "Math", "Value"), ("Value#1", "Math.004", "Value"), )),
            "Math.004": ("ShaderNodeMath", (575.63, -1772.33), "Frame.001", (("Value", "Vector Math.002", "Value"), ("Value#1", "Group Input", "v"), )),
            "Math.005": ("ShaderNodeMath", (1330.79, -1866.87), "Frame.001", (("Value", "Math.003", "Value"), ("Value#1", "Math.030", "Value"), )),
            "Math.006": ("ShaderNodeMath", (419.7, -226.51), "Frame.002", (("Value", "Group Input", "dk/dt"), )),
            "Math.007": ("ShaderNodeMath", (442.13, -30.36), "Frame.002", (("Value", "Vector Math.006", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.008": ("ShaderNodeMath", (52.36, -76.97), "Frame", (("Value", "Group Input", "v"), ("Value#1", "Math.009", "Value"), )),
            "Math.009": ("ShaderNodeMath", (75.28, -34.43), "Frame", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.010": ("ShaderNodeMath", (996.11, -115.22), "Frame.002", (("Value", "Math.007", "Value"), ("Value#1", "Math.011", "Value"), )),
            "Math.011": ("ShaderNodeMath", (760.43, -255.46), "Frame.002", (("Value", "Math.012", "Value"), ("Value#1", "Group Input", "k"), )),
            "Math.012": ("ShaderNodeMath", (583.66, -243.35), "Frame.002", (("Value", "Math.006", "Value"), ("Value#1", "Group Input", "τ"), )),
            "Math.013": ("ShaderNodeMath", (768.09, 1121.88), None, (("Value", "Vector Math", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.014": ("ShaderNodeMath", (1125.65, 1039.2), None, (("Value", "Math.013", "Value"), ("Value#1", "Math.017", "Value"), )),
            "Math.015": ("ShaderNodeMath", (485.25, 794.13), None, (("Value", "Vector Math.004", "Value"), )),
            "Math.016": ("ShaderNodeMath", (680.92, 800.04), None, (("Value", "Math.015", "Value"), ("Value#1", "Vector Math.005", "Value"), )),
            "Math.017": ("ShaderNodeMath", (927.9, 809.52), None, (("Value", "Math.016", "Value"), ("Value#1", "Math.018", "Value"), )),
            "Math.018": ("ShaderNodeMath", (684.13, 596.55), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.030": ("ShaderNodeMath", (535.23, -2010.61), "Frame.001", (("Value", "Math.031", "Value"), ("Value#1", "Group Input", "v"), )),
            "Math.031": ("ShaderNodeMath", (368.38, -2032.53), "Frame.001", (("Value", "Group Input", "τ"), ("Value#1", "Group Input", "v'"), )),
            "Reroute": ("NodeReroute", (293.83, -1826.02), "Frame.001", (("Input", "Vector Math.023", "Vector"), )),
            "Reroute.001": ("NodeReroute", (35.21, -41.23), "Frame", (("Input", "Group Input", "k"), )),
            "Reroute.002": ("NodeReroute", (656.04, 515.64), None, (("Input", "Vector Math.003", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (297.03, 455.61), None, (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Group Input", "Snap"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (246.67, -1508.46), "Frame.001", (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Vector Math.024", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (326.0, -1819.91), "Frame.001", (("Vector", "Reroute", "Output"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (298.63, 914.16), None, (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Vector Math.023", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (307.16, 752.84), None, (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Group Input", "Jerk"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (300.3, 611.63), None, (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (234.56, 192.67), None, (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Group Input", "Snap"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (30.41, -36.29), "Frame.003", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Acceleration"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (30.12, -1576.81), "Frame.001", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Jerk"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (107.33, 558.71), None, (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Jerk"), )),
            "Viewer": ("GeometryNodeViewer", (1207.7, -30.23), "Frame.001", (("Value", "Math.014", "Value"), )),
        }