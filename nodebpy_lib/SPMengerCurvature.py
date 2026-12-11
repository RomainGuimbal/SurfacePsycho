from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMengerCurvature(CustomGeometryGroup):
    _name = "SP - Menger curvature"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        p1 = tree.inputs.vector("P1", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        center = tree.inputs.vector("Center", (0.0, 0.0, 0.0), hide_value=True)
        p2 = tree.inputs.vector("P2", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        menger_curvature = tree.outputs.float("Menger curvature")

        reroute = g.Reroute(input=center).props(width=19.0)
        math_1 = ((p1.distance(center) * center.distance(p2)).props(hide=True) * p1.distance(p2)).props(hide=True)
        vector_math = (p1 - reroute).cross(p2 - reroute).length()
        (vector_math + vector_math).props(hide=True) / math_1 >> menger_curvature

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-576.98, -233.4), None, ()),
            "Group Output": ("NodeGroupOutput", (986.62, -72.47), None, (("Menger curvature", "Math.001", "Value"), )),
            "Math": ("ShaderNodeMath", (345.31, 36.44), None, (("Value", "Vector Math.006", "Value"), ("Value#1", "Vector Math.006", "Value"), )),
            "Math.001": ("ShaderNodeMath", (546.61, -58.26), None, (("Value", "Math", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.002": ("ShaderNodeMath", (6.47, -362.04), None, (("Value", "Vector Math.003", "Value"), ("Value#1", "Vector Math.004", "Value"), )),
            "Math.003": ("ShaderNodeMath", (5.2, -405.23), None, (("Value", "Math.002", "Value"), ("Value#1", "Vector Math.005", "Value"), )),
            "Reroute": ("NodeReroute", (-233.25, -70.64), None, (("Input", "Group Input", "Center"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-14.16, 60.42), None, (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-201.1, 99.82), None, (("Vector", "Group Input", "P1"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-201.98, -37.62), None, (("Vector", "Group Input", "P2"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-225.34, -183.48), None, (("Vector", "Group Input", "P1"), ("Vector#1", "Group Input", "Center"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-228.29, -321.46), None, (("Vector", "Group Input", "Center"), ("Vector#1", "Group Input", "P2"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (-228.37, -455.55), None, (("Vector", "Group Input", "P1"), ("Vector#1", "Group Input", "P2"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (168.12, 62.79), None, (("Vector", "Vector Math", "Vector"), )),
        }