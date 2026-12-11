from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPGaussianCurvature(CustomGeometryGroup):
    _name = "SP - Gaussian Curvature"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_gaussian_curvature", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        e = tree.inputs.float("E", 0.0)
        f = tree.inputs.float("F", 0.0)
        g_ = tree.inputs.float("G", 0.0)
        l = tree.inputs.float("L", 0.0)
        m = tree.inputs.float("M", 0.0)
        n = tree.inputs.float("N", 0.0)
        k = tree.outputs.float("K")

        (l * n - m * m) / (e * g_ - f * f) >> k

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-552.52, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (364.31, -75.92), None, (("K", "Math.017", "Value"), )),
            "Math.008": ("ShaderNodeMath", (-240.42, 121.31), None, (("Value", "Group Input", "L"), ("Value#1", "Group Input", "N"), )),
            "Math.012": ("ShaderNodeMath", (-250.45, -42.29), None, (("Value", "Group Input", "M"), ("Value#1", "Group Input", "M"), )),
            "Math.013": ("ShaderNodeMath", (-63.09, 58.7), None, (("Value", "Math.008", "Value"), ("Value#1", "Math.012", "Value"), )),
            "Math.014": ("ShaderNodeMath", (-251.41, -207.61), None, (("Value", "Group Input", "E"), ("Value#1", "Group Input", "G"), )),
            "Math.015": ("ShaderNodeMath", (-261.43, -371.21), None, (("Value", "Group Input", "F"), ("Value#1", "Group Input", "F"), )),
            "Math.016": ("ShaderNodeMath", (-74.08, -270.22), None, (("Value", "Math.014", "Value"), ("Value#1", "Math.015", "Value"), )),
            "Math.017": ("ShaderNodeMath", (138.41, -108.47), None, (("Value", "Math.013", "Value"), ("Value#1", "Math.016", "Value"), )),
        }