from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMeanCurvature(CustomGeometryGroup):
    _name = "SP - Mean Curvature"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_mean_curvature", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        e = tree.inputs.float("E", 0.0)
        f = tree.inputs.float("F", 0.0)
        g_ = tree.inputs.float("G", 0.0)
        l = tree.inputs.float("L", 0.0)
        m = tree.inputs.float("M", 0.0)
        n = tree.inputs.float("N", 0.0)
        h = tree.outputs.float("H")

        math_1 = (((g_ * l).props(hide=True) - 2.0 * (f * m).props(hide=True)).props(hide=True) + (e * n).props(hide=True)).props(hide=True)
        (
            (math_1 / (2.0 * ((e * g_).props(hide=True) - (f * f).props(hide=True)).props(hide=True))).props(hide=True)
            >> h
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-931.44, -402.01), None, ()),
            "Group Output": ("NodeGroupOutput", (281.86, -455.92), None, (("H", "Math.006", "Value"), )),
            "Math": ("ShaderNodeMath", (-630.76, -308.22), None, (("Value", "Group Input", "G"), ("Value#1", "Group Input", "L"), )),
            "Math.001": ("ShaderNodeMath", (-274.43, -314.44), None, (("Value", "Math", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-428.34, -343.03), None, (("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-625.03, -424.33), None, (("Value", "Group Input", "F"), ("Value#1", "Group Input", "M"), )),
            "Math.004": ("ShaderNodeMath", (-95.75, -417.05), None, (("Value", "Math.001", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (-624.56, -532.2), None, (("Value", "Group Input", "E"), ("Value#1", "Group Input", "N"), )),
            "Math.006": ("ShaderNodeMath", (108.72, -473.36), None, (("Value", "Math.004", "Value"), ("Value#1", "Math.007", "Value"), )),
            "Math.007": ("ShaderNodeMath", (-260.09, -573.97), None, (("Value#1", "Math.011", "Value"), )),
            "Math.009": ("ShaderNodeMath", (-615.81, -651.56), None, (("Value", "Group Input", "E"), ("Value#1", "Group Input", "G"), )),
            "Math.010": ("ShaderNodeMath", (-614.14, -707.62), None, (("Value", "Group Input", "F"), ("Value#1", "Group Input", "F"), )),
            "Math.011": ("ShaderNodeMath", (-434.42, -676.59), None, (("Value", "Math.009", "Value"), ("Value#1", "Math.010", "Value"), )),
        }