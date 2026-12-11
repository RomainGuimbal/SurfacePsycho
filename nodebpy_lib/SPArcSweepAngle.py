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