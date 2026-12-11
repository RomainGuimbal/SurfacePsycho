from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPIntersectLineSegmentAndCylinder(CustomGeometryGroup):
    _name = "SP - Intersect Line Segment and Cylinder"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_intersect_line_segment_and_cylinder", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        edge_vertex_1 = tree.inputs.vector("Edge vertex 1", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        edge_vertex_2 = tree.inputs.vector("Edge vertex 2", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        with tree.inputs.panel("Cylinder"):
            radius = tree.inputs.float("Radius", 0.0)
            height = tree.inputs.float("Height", 0.0)
            axis = tree.inputs.vector("Axis", (0.0, 0.0, 0.0), hide_value=True)
            origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        intersect_sol1 = tree.outputs.vector("Intersect Sol1")
        intersect_sol2 = tree.outputs.vector("Intersect Sol2")
        intersects_sol1 = tree.outputs.boolean("Intersects Sol1")
        intersects_sol2 = tree.outputs.boolean("Intersects Sol2")
        z_sol_1 = tree.outputs.float("Z Sol 1")
        z_sol_2 = tree.outputs.float("Z Sol 2")

        reroute = g.Reroute(input=axis).props(width=19.0)
        reroute_1 = g.Reroute(input=origin).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Line info"):
            reroute_5 = g.Reroute(input=edge_vertex_2).props(label="o", width=19.0)
            vector_math = edge_vertex_1 - edge_vertex_2
            reroute_6 = g.Reroute(input=vector_math.normalize()).props(label="n", width=19.0)
        with g.Frame("Cylinder Info"):
            reroute_7 = g.Reroute(input=radius).props(label="Radius", width=19.0)
            reroute_8 = g.Reroute(input=height).props(label="Height", width=19.0)
            reroute_9 = g.Reroute(input=reroute.o.output).props(label="a", width=19.0)
            reroute_10 = g.Reroute(input=reroute_1.o.output - reroute_5).props(label="b", width=19.0)
        reroute_11 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        vector_math_1 = reroute_6.o.output.cross(reroute_9).props(label="n ^ a")
        vector_math_2 = vector_math_1.dot(reroute_10.o.output.cross(reroute_9).props(label="b^a"))
        vector_math_3 = vector_math_1.dot(vector_math_1)
        reroute_14 = g.Reroute(input=vector_math_3).props(width=19.0)
        vector_math_4 = reroute_10.o.output.dot(vector_math_1).props(label="b . (n^a)")
        math_1 = vector_math_3 * (reroute_11.o.output * reroute_11).props(label="r**2") - vector_math_4 * vector_math_4
        math_2 = math_1.sqrt()
        reroute_15 = g.Reroute(input=math_1).props(width=19.0)
        reroute_16 = g.Reroute(input=(vector_math_2 + math_2) / reroute_14).props(label="t Sol 2", width=19.0)
        reroute_17 = g.Reroute(input=(vector_math_2 - math_2) / reroute_14).props(label="t Sol 1", width=19.0)
        reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_13.o.output * reroute_17 + reroute_12).props(label="Sol 1", width=19.0)
        vector_math_5 = (reroute_19.o.output - reroute_4).dot(reroute_3)
        reroute_20 = g.Reroute(input=reroute_13.o.output * reroute_16 + reroute_12).props(label="Sol 2", width=19.0)
        vector_math_6 = (reroute_20.o.output - reroute_4).dot(reroute_3)
        with g.Frame("Intersect cond"):
            reroute_21 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            vector_math_7 = vector_math.length()
            reroute_22 = g.Reroute(input=reroute_15 >= 0.0).props(width=19.0)
            reroute_23 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            reroute_24 = g.Reroute(input=vector_math_5).props(width=19.0)
            (
                (reroute_22.o.output & ((reroute_18 <= vector_math_7) & (reroute_18 >= 0.0)) & ((reroute_24 <= reroute_21) & (reroute_24 >= 0.0)))
                >> intersects_sol1
            )
            reroute_25 = g.Reroute(input=vector_math_6).props(width=19.0)
            (
                (reroute_22.o.output & ((reroute_23 <= vector_math_7) & (reroute_23 >= 0.0)) & ((reroute_25 <= reroute_21) & (reroute_25 >= 0.0)))
                >> intersects_sol2
            )

        reroute_19 >> intersect_sol1
        reroute_20 >> intersect_sol2
        vector_math_5 >> z_sol_1
        vector_math_6 >> z_sol_2