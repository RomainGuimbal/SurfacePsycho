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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (670.87, -219.01), "Frame", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (437.51, 453.37), None, (("Y", "Group.001", "a"), ("Z", "Group.001", "b"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (428.63, 218.44), None, (("X", "Group.009", "b"), ("Z", "Group.009", "a"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (440.24, -47.2), None, (("X", "Group.011", "a"), ("Y", "Group.011", "b"), )),
            "Compare.002": ("FunctionNodeCompare", (458.78, -30.29), "Frame", (("A", "Separate XYZ", "Y"), ("B", "Separate XYZ", "X"), )),
            "Compare.003": ("FunctionNodeCompare", (462.07, -349.5), "Frame", (("A", "Separate XYZ", "Z"), ("B", "Separate XYZ", "Y"), )),
            "Compare.004": ("FunctionNodeCompare", (454.84, -187.37), "Frame", (("A", "Separate XYZ", "Z"), ("B", "Separate XYZ", "X"), )),
            "Frame": ("NodeFrame", (-453.18, -450.53), None, ()),
            "Group": ("GeometryNodeGroup", (-92.33, 447.3), None, (("a", "Separate XYZ.001", "Y"), ("b", "Separate XYZ.001", "Z"), ("c", "Separate XYZ.002", "Y"), ("d", "Separate XYZ.002", "Z"), )),
            "Group Input": ("NodeGroupInput", (-1249.55, 155.73), None, ()),
            "Group Output": ("NodeGroupOutput", (1046.93, 70.06), None, (("Line Direction", "Reroute", "Output"), ("Line Point", "Index Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (147.03, 477.31), None, (("a", "Group", "a"), ("b", "Group", "b"), ("c", "Group", "c"), ("d", "Group", "d"), ("x", "Reroute.005", "Output"), ("y", "Reroute.006", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-83.74, 193.69), None, (("a", "Separate XYZ.001", "Z"), ("b", "Separate XYZ.001", "X"), ("c", "Separate XYZ.002", "Z"), ("d", "Separate XYZ.002", "X"), )),
            "Group.009": ("GeometryNodeGroup", (155.62, 223.7), None, (("a", "Group.002", "a"), ("b", "Group.002", "b"), ("c", "Group.002", "c"), ("d", "Group.002", "d"), ("x", "Reroute.005", "Output"), ("y", "Reroute.006", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-85.98, -51.46), None, (("a", "Separate XYZ.001", "X"), ("b", "Separate XYZ.001", "Y"), ("c", "Separate XYZ.002", "X"), ("d", "Separate XYZ.002", "Y"), )),
            "Group.011": ("GeometryNodeGroup", (153.37, -21.45), None, (("a", "Group.010", "a"), ("b", "Group.010", "b"), ("c", "Group.010", "c"), ("d", "Group.010", "d"), ("x", "Reroute.005", "Output"), ("y", "Reroute.006", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (721.89, 180.3), None, (("0", "Combine XYZ", "Vector"), ("1", "Combine XYZ.001", "Vector"), ("2", "Combine XYZ.002", "Vector"), ("Index", "Switch.001", "Output"), )),
            "Reroute": ("NodeReroute", (761.05, -393.54), None, (("Input", "Vector Math.002", "Vector"), )),
            "Reroute.005": ("NodeReroute", (-466.53, 346.45), None, (("Input", "Vector Math.003", "Value"), )),
            "Reroute.006": ("NodeReroute", (-445.6, -75.86), None, (("Input", "Vector Math.004", "Value"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (194.89, -199.82), "Frame", (("Vector", "Vector Math", "Vector"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (-658.34, 239.19), None, (("Vector", "Group Input", "Normal"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (-659.58, 113.44), None, (("Vector", "Group Input", "Normal#1"), )),
            "Switch": ("GeometryNodeSwitch", (676.96, -33.8), "Frame", (("Switch", "Compare.002", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (884.76, -106.78), "Frame", (("False", "Switch", "Output"), ("Switch", "Boolean Math", "Boolean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.22, -220.35), "Frame", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-660.85, -167.84), None, (("Vector", "Group Input", "Normal"), ("Vector#1", "Group Input", "Normal#1"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-657.47, 387.05), None, (("Vector", "Group Input", "Point"), ("Vector#1", "Group Input", "Normal"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-657.25, -28.28), None, (("Vector", "Group Input", "Point#1"), ("Vector#1", "Group Input", "Normal#1"), )),
        }