import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPAngleBetween2DVectors import SPAngleBetween2DVectors
from nodebpy_lib.utils.math_utils.SPSignedDistanceFrom2dLine import SPSignedDistanceFrom2dLine


class SPArcSweepAngle(CustomGeometryGroup):
    _name = "SP - Arc Sweep Angle"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_angle_between_2d_vectors", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        p0 = tree.inputs.vector("P0", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        p1 = tree.inputs.vector("P1", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        p2 = tree.inputs.vector("P2", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        center = tree.inputs.vector("Center", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        angle = tree.outputs.float("Angle")
        boolean = tree.outputs.boolean("Boolean")

        reroute = g.Reroute(input=g.Reroute(input=p1).props(label="P", width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=p2).props(label="C", width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=center).props(label="B", width=19.0).o.output).props(width=19.0)
        sp_angle_between_2d_vectors = SPAngleBetween2DVectors(_named_links=[("Vector", p0), ("Vector", p1)]).props(width=220.0)
        sp_signed_distance_from_2d_line = SPSignedDistanceFrom2dLine(**{"Line Point 1": reroute_2, "Line point 2": g.Reroute(input=p0).props(label="A", width=19.0)}, Point=reroute)
        sp_signed_distance_from_2d_line_1 = SPSignedDistanceFrom2dLine(**{"Line Point 1": reroute_2, "Line point 2": reroute_1}, Point=reroute)
        boolean_math = ((sp_signed_distance_from_2d_line > 0.0) ^ (sp_signed_distance_from_2d_line_1 > 0.0)).props(width=110.72)
        reroute_3 = g.Reroute(input=boolean_math ^ (p2.x > 0.0)).props(width=19.0)
        (
            reroute_3.o.output.switch.float(sp_angle_between_2d_vectors, sp_angle_between_2d_vectors.o.angle + math.tau)
            >> angle
        )
        _sp_angle_between_2d_vectors_1 = SPAngleBetween2DVectors(_named_links=[("Vector", p0 - center), ("Vector", p2 - center)]).props(width=265.55)

        reroute_3 >> boolean

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (640.55, 314.75), None, (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (415.14, 478.51), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (213.06, 529.16), None, (("A", "SP - Signed distance from 2d line", "Signed distance"), )),
            "Compare.001": ("FunctionNodeCompare", (213.06, 365.33), None, (("A", "SP - Signed distance from 2d line.001", "Signed distance"), )),
            "Compare.002": ("FunctionNodeCompare", (120.45, 117.14), None, (("A", "Separate XYZ", "X"), )),
            "Group Input": ("NodeGroupInput", (-495.0, 48.08), None, ()),
            "Group Output": ("NodeGroupOutput", (1326.0, 16.24), None, (("Angle", "Switch", "Output"), ("Boolean", "Reroute.004", "Output"), )),
            "Math": ("ShaderNodeMath", (577.31, -220.38), None, (("Value", "SP - Angle between 2D vectors", "Angle"), )),
            "Reroute": ("NodeReroute", (-245.4, -42.43), None, (("Input", "Group Input", "P2"), )),
            "Reroute.001": ("NodeReroute", (-245.4, -15.65), None, (("Input", "Group Input", "Center"), )),
            "Reroute.002": ("NodeReroute", (-245.4, 11.12), None, (("Input", "Group Input", "P0"), )),
            "Reroute.003": ("NodeReroute", (-248.18, -71.99), None, (("Input", "Group Input", "P1"), )),
            "Reroute.004": ("NodeReroute", (880.32, -44.73), None, (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.005": ("NodeReroute", (-42.86, 249.57), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.006": ("NodeReroute", (-47.44, 273.07), None, (("Input", "Reroute", "Output"), )),
            "Reroute.007": ("NodeReroute", (-45.1, 354.17), None, (("Input", "Reroute.001", "Output"), )),
            "SP - Angle between 2D vectors": ("GeometryNodeGroup", (-70.49, -184.56), None, (("Vector", "Group Input", "P0"), ("Vector#1", "Group Input", "P1"), )),
            "SP - Signed distance from 2d line": ("GeometryNodeGroup", (45.21, 527.31), None, (("Line Point 1", "Reroute.007", "Output"), ("Line point 2", "Reroute.002", "Output"), ("Point", "Reroute.005", "Output"), )),
            "SP - Signed distance from 2d line.001": ("GeometryNodeGroup", (43.9, 365.15), None, (("Line Point 1", "Reroute.007", "Output"), ("Line point 2", "Reroute.006", "Output"), ("Point", "Reroute.005", "Output"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-40.36, 90.79), None, (("Vector", "Group Input", "P2"), )),
            "Switch": ("GeometryNodeSwitch", (996.53, -72.14), None, (("False", "SP - Angle between 2D vectors", "Angle"), ("Switch", "Reroute.004", "Output"), ("True", "Math", "Value"), )),
            "Vector Math.002": ("GeometryNodeGroup", (-3.82, 778.23), None, (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Vector Math.004", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-189.67, 811.77), None, (("Vector", "Group Input", "P0"), ("Vector#1", "Group Input", "Center"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-189.88, 680.76), None, (("Vector", "Group Input", "P2"), ("Vector#1", "Group Input", "Center"), )),
        }