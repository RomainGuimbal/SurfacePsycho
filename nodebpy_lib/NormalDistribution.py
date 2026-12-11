import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class NormalDistribution(CustomGeometryGroup):
    _name = "Normal Distribution"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.normal_distribution", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        x = tree.inputs.float("x", 0.5, min_value=-10_000.0, max_value=10_000.0)
        mean = tree.inputs.float("Mean", 0.5, min_value=-10_000.0, max_value=10_000.0)
        variance = tree.inputs.float("Variance", 0.0)
        value = tree.outputs.float("Value")

        math_1 = x - mean
        reroute = g.Reroute(input=variance).props(width=16.0)
        (
            math.e ** ((math_1 * math_1).props(hide=True) / (-2.0 * reroute)) / (reroute.o.output * math.tau).sqrt()
            >> value
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-580.72, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (570.72, 0.0), None, (("Value", "Math.005", "Value"), )),
            "Math": ("ShaderNodeMath", (-380.72, 188.34), None, (("Value", "Group Input", "x"), ("Value#1", "Group Input", "Mean"), )),
            "Math.001": ("ShaderNodeMath", (-198.54, 159.23), None, (("Value", "Math", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (38.27, 182.25), None, (("Value", "Math.001", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-183.55, 57.61), None, (("Value#1", "Reroute", "Output"), )),
            "Math.004": ("ShaderNodeMath", (210.34, 185.18), None, (("Value#1", "Math.002", "Value"), )),
            "Math.005": ("ShaderNodeMath", (388.01, 97.81), None, (("Value", "Math.004", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (216.16, -27.85), None, (("Value", "Math.007", "Value"), )),
            "Math.007": ("ShaderNodeMath", (34.13, -42.08), None, (("Value", "Reroute", "Output"), )),
            "Reroute": ("NodeReroute", (-298.19, -150.82), None, (("Input", "Group Input", "Variance"), )),
        }