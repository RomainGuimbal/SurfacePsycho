from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPThirdFundamentalFormFromHAndK(CustomGeometryGroup):
    _name = "SP - Third Fundamental Form [From H and K]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 270, "node_tool_idname": "geometry.sp_third_fundamental_form_from_h_k_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        h = tree.inputs.float("H", 0.5, min_value=-10_000.0, max_value=10_000.0)
        k = tree.inputs.float("K", 0.0)
        with tree.inputs.panel("First Form"):
            e = tree.inputs.float("E'", 0.5, min_value=-10_000.0, max_value=10_000.0)
            f = tree.inputs.float("F'", 0.5, min_value=-10_000.0, max_value=10_000.0)
            g_ = tree.inputs.float("G'", 0.5, min_value=-10_000.0, max_value=10_000.0)
        with tree.inputs.panel("Second Form"):
            l = tree.inputs.float("L'", 0.5, min_value=-10_000.0, max_value=10_000.0)
            m = tree.inputs.float("M'", 0.5, min_value=-10_000.0, max_value=10_000.0)
            n = tree.inputs.float("N'", 0.5, min_value=-10_000.0, max_value=10_000.0)
        e_1 = tree.outputs.float("e")
        f_1 = tree.outputs.float("f")
        g__1 = tree.outputs.float("g")

        math_1 = h * 2.0
        reroute = g.Reroute(input=k).props(width=9.5)
        math_1 * l - reroute.o.output * e >> e_1
        math_1 * m - reroute.o.output * f >> f_1
        math_1 * n - reroute.o.output * g_ >> g__1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-603.4, 300.48), None, ()),
            "Group Output": ("NodeGroupOutput", (479.81, 0.0), None, (("e", "Math.024", "Value"), ("f", "Math.027", "Value"), ("g", "Math.028", "Value"), )),
            "Math.018": ("ShaderNodeMath", (-313.22, 487.39), None, (("Value", "Group Input", "H"), )),
            "Math.019": ("ShaderNodeMath", (-66.42, -51.4), None, (("Value", "Reroute", "Output"), ("Value#1", "Group Input", "E'"), )),
            "Math.020": ("ShaderNodeMath", (-36.67, 398.2), None, (("Value", "Math.018", "Value"), ("Value#1", "Group Input", "M'"), )),
            "Math.021": ("ShaderNodeMath", (-32.94, 553.57), None, (("Value", "Math.018", "Value"), ("Value#1", "Group Input", "L'"), )),
            "Math.023": ("ShaderNodeMath", (-42.89, 241.6), None, (("Value", "Math.018", "Value"), ("Value#1", "Group Input", "N'"), )),
            "Math.024": ("ShaderNodeMath", (289.81, 157.74), None, (("Value", "Math.021", "Value"), ("Value#1", "Math.019", "Value"), )),
            "Math.025": ("ShaderNodeMath", (-59.53, -214.65), None, (("Value", "Reroute", "Output"), ("Value#1", "Group Input", "F'"), )),
            "Math.026": ("ShaderNodeMath", (-57.23, -380.21), None, (("Value", "Reroute", "Output"), ("Value#1", "Group Input", "G'"), )),
            "Math.027": ("ShaderNodeMath", (285.87, -3.59), None, (("Value", "Math.020", "Value"), ("Value#1", "Math.025", "Value"), )),
            "Math.028": ("ShaderNodeMath", (284.89, -168.86), None, (("Value", "Math.023", "Value"), ("Value#1", "Math.026", "Value"), )),
            "Reroute": ("NodeReroute", (-125.87, -99.36), None, (("Input", "Group Input", "K"), )),
        }