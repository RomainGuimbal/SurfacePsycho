from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPInvert2x2Matrix import SPInvert2x2Matrix
from nodebpy_lib.utils.math_utils.SPMultiplyMatrix2x21x2 import SPMultiplyMatrix2x21x2


class SPPlanePlaneIntersectionForNonNormalized(CustomGeometryGroup):
    _name = "SP - Plane-Plane Intersection [For non normalized]"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 310, "node_tool_idname": "geometry.sp_plane_plane_intersection", "show_modifier_manage_panel": False}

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

        sp_invert_2x2_matrix = SPInvert2x2Matrix(a=normal.y, b=normal.z, c=normal_1.y, d=normal_1.z).props(width=205.73)
        sp_invert_2x2_matrix_1 = SPInvert2x2Matrix(a=normal.z, b=normal.x, c=normal_1.z, d=normal_1.x).props(width=205.73)
        sp_invert_2x2_matrix_2 = SPInvert2x2Matrix(a=normal.x, b=normal.y, c=normal_1.x, d=normal_1.y).props(width=205.73)
        vector_math = normal.cross(normal_1)
        g.Reroute(input=vector_math).props(width=19.0) >> line_direction
        with g.Frame():
            vector = abs(vector_math)
            switch = ((vector.z > vector.x) & (vector.z > vector.y)).switch.integer((vector.y > vector.x).switch.integer(true=1), 2)
        reroute = g.Reroute(input=point.dot(normal)).props(label="d1", width=19.0)
        reroute_1 = g.Reroute(input=point_1.dot(normal_1)).props(label="d2", width=19.0)
        sp_multiply_matrix_2x2_1x2 = SPMultiplyMatrix2x21x2(a=sp_invert_2x2_matrix.o.a, b=sp_invert_2x2_matrix.o.b, c=sp_invert_2x2_matrix.o.c, d=sp_invert_2x2_matrix.o.d, x=reroute, y=reroute_1).props(width=248.3)
        sp_multiply_matrix_2x2_1x2_1 = SPMultiplyMatrix2x21x2(a=sp_invert_2x2_matrix_1.o.a, b=sp_invert_2x2_matrix_1.o.b, c=sp_invert_2x2_matrix_1.o.c, d=sp_invert_2x2_matrix_1.o.d, x=reroute, y=reroute_1).props(width=248.3)
        sp_multiply_matrix_2x2_1x2_2 = SPMultiplyMatrix2x21x2(a=sp_invert_2x2_matrix_2.o.a, b=sp_invert_2x2_matrix_2.o.b, c=sp_invert_2x2_matrix_2.o.c, d=sp_invert_2x2_matrix_2.o.d, x=reroute, y=reroute_1).props(width=248.3)
        (
            g.IndexSwitch.vector(switch, (g.CombineXYZ(y=sp_multiply_matrix_2x2_1x2.o.a, z=sp_multiply_matrix_2x2_1x2.o.b), g.CombineXYZ(x=sp_multiply_matrix_2x2_1x2_1.o.b, z=sp_multiply_matrix_2x2_1x2_1.o.a), g.CombineXYZ(x=sp_multiply_matrix_2x2_1x2_2.o.a, y=sp_multiply_matrix_2x2_1x2_2.o.b)))
            >> line_point
        )