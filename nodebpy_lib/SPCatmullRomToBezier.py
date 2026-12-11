from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCatmullRomToBezier(CustomGeometryGroup):
    _name = "SP - Catmull-Rom to Bezier"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.catmull_rom_to_bezier", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        p0 = tree.inputs.vector("P0'", (0.0, 0.0, 0.0), hide_value=True)
        p1 = tree.inputs.vector("P1'", (0.0, 0.0, 0.0), hide_value=True)
        p2 = tree.inputs.vector("P2'", (0.0, 0.0, 0.0), hide_value=True)
        p3 = tree.inputs.vector("P3'", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        tension = tree.inputs.float("Tension", 1.0, min_value=-10_000.0, max_value=10_000.0)
        p0_1 = tree.outputs.vector("P0")
        p1_1 = tree.outputs.vector("P1")
        p2_1 = tree.outputs.vector("P2")
        p3_1 = tree.outputs.vector("P3")

        math_1 = tension * 6.0
        (
            g.Reroute(input=g.Reroute(input=p1).props(width=19.0).o.output).props(width=19.0)
            >> p0_1
        )
        reroute = g.Reroute(input=p2).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        g.Reroute(input=reroute_1.o.output).props(width=19.0) >> p3_1
        (reroute.o.output - p0) / math_1 + p1 >> p1_1
        reroute_1.o.output - (p3 - p1) / math_1 >> p2_1