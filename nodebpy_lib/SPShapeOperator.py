from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPShapeOperator(CustomGeometryGroup):
    _name = "SP - Shape Operator"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_shape_operator", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        with tree.inputs.panel("First Form"):
            e = tree.inputs.float("E", 0.0)
            f = tree.inputs.float("F", 0.0)
            g_ = tree.inputs.float("G", 0.0)
        with tree.inputs.panel("Second Form"):
            l = tree.inputs.float("L", 0.0)
            m = tree.inputs.float("M", 0.0)
            n = tree.inputs.float("N", 0.0)
        s11 = tree.outputs.float("S11")
        s12 = tree.outputs.float("S12")
        s21 = tree.outputs.float("S21")
        s22 = tree.outputs.float("S22")

        with g.Frame("Deteminant (EG-F**2)"):
            math_1 = e * g_ - f * f
        with g.Frame("Inverse(First form)@(Second Form)"):
            math_2 = f * m
            (g_ * l - math_2) / math_1 >> s11
            (g_ * m - f * n) / math_1 >> s12
            (e * m - f * l) / math_1 >> s21
            (e * n - math_2) / math_1 >> s22

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.001": ("NodeFrame", (-80.93, 205.26), None, ()),
            "Frame.003": ("NodeFrame", (-85.95, 55.12), None, ()),
            "Group Input": ("NodeGroupInput", (-488.2, 11.58), None, ()),
            "Group Output": ("NodeGroupOutput", (559.8, -36.28), None, (("S11", "Math.003", "Value"), ("S12", "Math.004", "Value"), ("S21", "Math.005", "Value"), ("S22", "Math.006", "Value"), )),
            "Math": ("ShaderNodeMath", (29.99, -40.22), "Frame.001", (("Value", "Group Input", "E"), ("Value#1", "Group Input", "G"), )),
            "Math.001": ("ShaderNodeMath", (31.69, -74.23), "Frame.001", (("Value", "Group Input", "F"), ("Value#1", "Group Input", "F"), )),
            "Math.002": ("ShaderNodeMath", (184.7, -52.55), "Frame.001", (("Value", "Math", "Value"), ("Value#1", "Math.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (406.03, -76.01), "Frame.003", (("Value", "Math.012", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.004": ("ShaderNodeMath", (404.98, -150.12), "Frame.003", (("Value", "Math.015", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.005": ("ShaderNodeMath", (403.92, -221.06), "Frame.003", (("Value", "Math.018", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.006": ("ShaderNodeMath", (407.43, -294.46), "Frame.003", (("Value", "Math.021", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.011": ("ShaderNodeMath", (31.84, -40.3), "Frame.003", (("Value", "Group Input", "G"), ("Value#1", "Group Input", "L"), )),
            "Math.012": ("ShaderNodeMath", (212.24, -82.54), "Frame.003", (("Value", "Math.011", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.013": ("ShaderNodeMath", (30.28, -76.98), "Frame.003", (("Value", "Group Input", "F"), ("Value#1", "Group Input", "M"), )),
            "Math.014": ("ShaderNodeMath", (33.66, -138.97), "Frame.003", (("Value", "Group Input", "G"), ("Value#1", "Group Input", "M"), )),
            "Math.015": ("ShaderNodeMath", (212.24, -153.9), "Frame.003", (("Value", "Math.014", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.016": ("ShaderNodeMath", (32.16, -174.46), "Frame.003", (("Value", "Group Input", "F"), ("Value#1", "Group Input", "N"), )),
            "Math.017": ("ShaderNodeMath", (31.79, -247.66), "Frame.003", (("Value", "Group Input", "E"), ("Value#1", "Group Input", "M"), )),
            "Math.018": ("ShaderNodeMath", (212.24, -225.26), "Frame.003", (("Value", "Math.017", "Value"), ("Value#1", "Math.019", "Value"), )),
            "Math.019": ("ShaderNodeMath", (31.81, -285.52), "Frame.003", (("Value", "Group Input", "F"), ("Value#1", "Group Input", "L"), )),
            "Math.020": ("ShaderNodeMath", (31.04, -329.41), "Frame.003", (("Value", "Group Input", "E"), ("Value#1", "Group Input", "N"), )),
            "Math.021": ("ShaderNodeMath", (212.24, -296.62), "Frame.003", (("Value", "Math.020", "Value"), ("Value#1", "Math.013", "Value"), )),
        }