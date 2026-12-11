from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPThirdFundamentalFormFromShapeOperator(CustomGeometryGroup):
    _name = "SP - Third Fundamental Form [From Shape operator]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 300, "node_tool_idname": "geometry.sp_third_fundamental_form_from_shape_operator_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        n_1_1 = tree.inputs.float("1,1", 0.0)
        n_1_2 = tree.inputs.float("1,2", 0.0)
        n_2_1 = tree.inputs.float("2,1", 0.0)
        n_2_2 = tree.inputs.float("2,2", 0.0)
        e = tree.outputs.float("e")
        f = tree.outputs.float("f")
        g_ = tree.outputs.float("g")

        n_1_1 * n_1_1 + n_2_1 * n_2_1 >> e
        n_1_1 * n_1_2 + n_2_1 * n_2_2 >> f
        n_1_2 * n_1_2 + n_2_2 * n_2_2 >> g_

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-432.16, 51.37), None, ()),
            "Group Output": ("NodeGroupOutput", (373.99, 27.01), None, (("e", "Math.012", "Value"), ("f", "Math.015", "Value"), ("g", "Math.021", "Value"), )),
            "Math.011": ("ShaderNodeMath", (-78.0, 134.42), None, (("Value", "Group Input", "1,1"), ("Value#1", "Group Input", "1,1"), )),
            "Math.012": ("ShaderNodeMath", (75.62, 118.4), None, (("Value", "Math.011", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.013": ("ShaderNodeMath", (-81.27, 96.6), None, (("Value", "Group Input", "2,1"), ("Value#1", "Group Input", "2,1"), )),
            "Math.014": ("ShaderNodeMath", (-80.25, 26.44), None, (("Value", "Group Input", "1,1"), ("Value#1", "Group Input", "1,2"), )),
            "Math.015": ("ShaderNodeMath", (98.33, 11.52), None, (("Value", "Math.014", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.016": ("ShaderNodeMath", (-81.75, -9.05), None, (("Value", "Group Input", "2,1"), ("Value#1", "Group Input", "2,2"), )),
            "Math.020": ("ShaderNodeMath", (-85.39, -81.81), None, (("Value", "Group Input", "1,2"), ("Value#1", "Group Input", "1,2"), )),
            "Math.021": ("ShaderNodeMath", (87.84, -94.05), None, (("Value", "Math.020", "Value"), ("Value#1", "Math.022", "Value"), )),
            "Math.022": ("ShaderNodeMath", (-87.66, -120.57), None, (("Value", "Group Input", "2,2"), ("Value#1", "Group Input", "2,2"), )),
        }