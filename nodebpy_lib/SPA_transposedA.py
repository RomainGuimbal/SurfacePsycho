from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPA_transposedA(CustomGeometryGroup):
    _name = "SP - A_transposed @ A"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_a_transposed_a", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        a = tree.inputs.float("a", 0.0)
        b = tree.inputs.float("b", 0.0)
        c_ = tree.inputs.float("c", 0.0)
        d = tree.inputs.float("d", 0.0)
        a_1 = tree.outputs.float("a")
        b_c = tree.outputs.float("b, c")
        d_1 = tree.outputs.float("d")

        with g.Frame("A_transposed @ A"):
            reroute = g.Reroute(input=a).props(label="a", width=19.0)
            reroute_1 = g.Reroute(input=d).props(label="d", width=19.0)
            reroute_2 = g.Reroute(input=b).props(label="b", width=19.0)
            reroute_2.o.output * reroute_2 + reroute_1.o.output * reroute_1 >> d_1
            reroute_3 = g.Reroute(input=c_).props(label="c", width=19.0)
            reroute.o.output * reroute + reroute_3.o.output * reroute_3 >> a_1
            reroute.o.output * reroute_2 + reroute_3.o.output * reroute_1 >> b_c

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.004": ("NodeFrame", (-118.76, 53.29), None, ()),
            "Group Input": ("NodeGroupInput", (-349.85, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (391.89, 0.0), None, (("a", "Math.001", "Value"), ("b, c", "Math.007", "Value"), ("d", "Math.004", "Value"), )),
            "Math": ("ShaderNodeMath", (142.14, -39.87), "Frame.004", (("Value", "Reroute.027", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Math.001": ("ShaderNodeMath", (299.75, -52.82), "Frame.004", (("Value", "Math", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (141.38, -81.0), "Frame.004", (("Value", "Reroute.030", "Output"), ("Value#1", "Reroute.030", "Output"), )),
            "Math.003": ("ShaderNodeMath", (132.29, -202.81), "Frame.004", (("Value", "Reroute.029", "Output"), ("Value#1", "Reroute.029", "Output"), )),
            "Math.004": ("ShaderNodeMath", (289.9, -215.76), "Frame.004", (("Value", "Math.003", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (131.53, -243.94), "Frame.004", (("Value", "Reroute.028", "Output"), ("Value#1", "Reroute.028", "Output"), )),
            "Math.006": ("ShaderNodeMath", (139.98, -119.89), "Frame.004", (("Value", "Reroute.027", "Output"), ("Value#1", "Reroute.029", "Output"), )),
            "Math.007": ("ShaderNodeMath", (297.59, -132.84), "Frame.004", (("Value", "Math.006", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.008": ("ShaderNodeMath", (139.21, -161.01), "Frame.004", (("Value", "Reroute.030", "Output"), ("Value#1", "Reroute.028", "Output"), )),
            "Reroute.027": ("NodeReroute", (35.21, -103.29), "Frame.004", (("Input", "Group Input", "a"), )),
            "Reroute.028": ("NodeReroute", (35.21, -202.29), "Frame.004", (("Input", "Group Input", "d"), )),
            "Reroute.029": ("NodeReroute", (35.21, -136.29), "Frame.004", (("Input", "Group Input", "b"), )),
            "Reroute.030": ("NodeReroute", (35.21, -169.28), "Frame.004", (("Input", "Group Input", "c"), )),
        }