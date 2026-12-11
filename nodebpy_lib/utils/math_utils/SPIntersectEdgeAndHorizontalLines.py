from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPIntersectEdgeAndHorizontalLines(CustomGeometryGroup):
    _name = "SP - Intersect Edge and horizontal lines"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_intersect_edge_and_horizontal_lines", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        y_line_height = tree.inputs.float("Y (Line height)", 0.0)
        x_max = tree.inputs.float("X max", 0.0)
        edge_point = tree.inputs.vector("Edge Point", (0.0, 0.0, 0.0), hide_value=True)
        edge_point_1 = tree.inputs.vector("Edge Point", (0.0, 0.0, 0.0), hide_value=True)
        p_sol = tree.outputs.vector("P sol")
        intersects = tree.outputs.boolean("Intersects")
        x_sol = tree.outputs.float("X sol")

        _clamp = g.Clamp()
        reroute = g.Reroute(input=y_line_height).props(width=19.0)
        reroute_1 = g.Reroute(input=edge_point).props(width=19.0)
        reroute_2 = g.Reroute(input=edge_point_1).props(width=19.0)
        separate_xyz = g.SeparateXYZ(reroute_1)
        vector_math = reroute_2.o.output - reroute_1
        vector = vector_math.normalize()
        vector_1 = g.CombineXYZ(x=vector.y, y=(vector.x * -1.0).props(hide=True)).o.vector
        math_1 = (vector_1.x * separate_xyz.o.x - vector_1.y * (reroute.o.output - separate_xyz.o.y)) / vector_1.x
        combine_xyz = g.CombineXYZ(x=math_1, y=reroute)
        reroute_3 = g.Reroute(input=math_1).props(width=19.0)
        with g.Frame("Intersect cond"):
            separate_xyz_1 = g.SeparateXYZ(reroute_1).props(label="xA", hide_outputs=["Y", "Z"])
            boolean_math = g.BooleanMath.equal((math_1 - separate_xyz_1.o.x).props(label="xP-xA") >= 0.0, (reroute_2.o.output.x - separate_xyz_1.o.x).props(label="xB-xA") >= 0.0)
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            (
                ((reroute_1.o.output.distance(combine_xyz) <= vector_math.length()) & boolean_math & ((reroute_4 <= g.Reroute(input=x_max).props(width=19.0)) & (reroute_4 >= 0.0)))
                >> intersects
            )

        combine_xyz >> p_sol
        reroute_3 >> x_sol