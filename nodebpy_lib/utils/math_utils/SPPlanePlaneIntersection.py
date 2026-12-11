from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPPlanePlaneIntersection(CustomGeometryGroup):
    _name = "SP - Plane-Plane Intersection"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_plane_plane_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        with tree.inputs.panel("Plane 1"):
            point = tree.inputs.vector("Point", (0.0, 0.0, 0.0), hide_value=True)
            normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        with tree.inputs.panel("Plane 2"):
            point_1 = tree.inputs.vector("Point", (0.0, 0.0, 0.0), hide_value=True)
            normal_1 = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        line_point = tree.outputs.vector("Line Point")
        line_direction = tree.outputs.vector("Line Direction")

        vector_math = normal.dot(normal_1)
        math_1 = 1.0 - (vector_math * vector_math).props(hide=True)
        normal.cross(normal_1) >> line_direction
        reroute = g.Reroute(input=point.dot(normal)).props(label="d1", width=19.0)
        reroute_1 = g.Reroute(input=point_1.dot(normal_1)).props(label="d2", width=19.0)
        math_2 = ((reroute_1.o.output - (reroute.o.output * vector_math).props(hide=True)) / math_1).props(label="c2")
        math_3 = ((reroute.o.output - (reroute_1.o.output * vector_math).props(hide=True)) / math_1).props(label="c1")
        normal * math_3 + normal_1 * math_2 >> line_point