from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInvertCentrosymmetricMatrixList import SPInvertCentrosymmetricMatrixList
from nodebpy_lib.SPMatrixMultiplicationList import SPMatrixMultiplicationList
from nodebpy_lib.SPRaiseDegreeMatrix import SPRaiseDegreeMatrix
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.math_utils.SPTransposeMatrixList import SPTransposeMatrixList
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPLowerCurveOf1DegreeAccurate(CustomGeometryGroup):
    _name = "SP - Lower Curve of 1 Degree Accurate"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_lower_curve_of_1_degree_accurate", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        value = tree.inputs.vector("Value", (0.0, 0.0, 0.0), hide_value=True)
        point_count = tree.inputs.integer("Point Count", 0)
        value_1 = tree.outputs.vector("Value")

        sp_raise_degree_matrix = SPRaiseDegreeMatrix(**{"Current Point Count k": point_count - 1, "Sample Index": False}).props(width=248.19)
        integer_math = (sp_raise_degree_matrix.o.row_count_k_1 * sp_raise_degree_matrix.o.col_count_k).props(hide=True)
        reroute = g.Reroute(input=g.FieldToList(count=integer_math, items={"Matrix m*l": sp_raise_degree_matrix.o.matrix}).o.matrix_m_l).props(width=19.0)
        sp_transpose_matrix_list = SPTransposeMatrixList(m=g.Reroute(input=sp_raise_degree_matrix.o.row_count_k_1).props(width=19.0), n=g.Reroute(input=sp_raise_degree_matrix.o.col_count_k).props(width=19.0), Matrix=reroute).props(width=206.98)
        reroute_1 = g.Reroute(input=sp_raise_degree_matrix.o.row_count_k_1).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_raise_degree_matrix.o.col_count_k).props(width=19.0)
        field_to_list = g.FieldToList(count=(reroute_1.o.output * reroute_2).props(hide=True), items={"Matrix": g.Reroute(input=sp_raise_degree_matrix.o.matrix).props(width=19.0)})
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_1, "n (col count)": reroute_2}, Matrix=field_to_list.o.matrix[g.Index()]).props(width=195.78)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(width=19.0)
        sp_matrix_multiplication_list = SPMatrixMultiplicationList(m=reroute_4, n=reroute_5, l=reroute_4, **{"Matrix A": sp_transpose_matrix_list.o.matrix, "Matrix B": field_to_list}).props(width=381.09)
        sp_invert_centrosymmetric_matrix_list = SPInvertCentrosymmetricMatrixList(Size=g.Reroute(input=reroute_3.o.output).props(width=19.0), Matrix=sp_matrix_multiplication_list.o.selection, **{"Already sorted for pivot": False}, Pivot=False).props(width=313.13)
        sp_matrix_multiplication_list_1 = SPMatrixMultiplicationList(m=sp_matrix_multiplication_list.o.m, n=sp_matrix_multiplication_list.o.l, l=sp_transpose_matrix_list.o.m, **{"Matrix A": sp_invert_centrosymmetric_matrix_list, "Matrix B": sp_transpose_matrix_list.o.matrix}).props(width=381.09)
        get_list_item = sp_matrix_multiplication_list_1.o.selection[g.Index()]
        reroute_6 = g.Reroute(input=sp_matrix_multiplication_list_1.o.l).props(width=19.0)
        _sp_matrix_viewer_1 = SPMatrixViewer(**{"m (row count)": g.Reroute(input=sp_matrix_multiplication_list_1.o.m).props(width=19.0), "n (col count)": reroute_6}, Matrix=get_list_item).props(width=195.78)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_7}).props(width=235.23)
        vector_math = value.point.at(sp_grid_coordinates.o.index_u) * g.Reroute(input=get_list_item).props(width=19.0)
        accumulate_field = vector_math.point.total(sp_grid_coordinates.o.index_v).props(hide_outputs=["Leading", "Trailing"])
        accumulate_field.point.at(reroute_7.o.output * g.Index()) >> value_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1712.79, 196.94), None, (("Group ID", "Group.004", "Index V"), ("Value", "Vector Math", "Vector"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1360.15, 224.91), None, (("Index", "Group.004", "Index U"), ("Value", "Group Input", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1892.02, 149.04), None, (("Index", "Integer Math.002", "Value"), ("Value", "Accumulate Field", "Total"), )),
            "Field to List.002": ("GeometryNodeFieldToList", (-1152.11, -120.86), None, (("Count", "Integer Math.004", "Value"), ("Matrix", "Reroute.020", "Output"), )),
            "Field to List.003": ("GeometryNodeFieldToList", (-1483.6, -356.05), None, (("Count", "Integer Math.005", "Value"), ("Matrix m*l", "Group", "Matrix"), )),
            "Get List Item.002": ("GeometryNodeListGetItem", (-818.84, 284.14), None, (("Index", "Index.002", "Index"), ("List", "Field to List.002", "Matrix"), )),
            "Get List Item.003": ("GeometryNodeListGetItem", (634.14, -157.91), None, (("Index", "Index.003", "Index"), ("List", "Group.016", "Selection"), )),
            "Group": ("GeometryNodeGroup", (-1821.07, 73.56), None, (("Current Point Count k", "Integer Math", "Value"), )),
            "Group Input": ("NodeGroupInput", (-2199.96, 141.13), None, ()),
            "Group Output": ("NodeGroupOutput", (2112.39, 127.89), None, (("Value", "Evaluate at Index.001", "Value"), )),
            "Group.004": ("GeometryNodeGroup", (1012.51, 118.48), None, (("U Count", "Reroute.001", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (-653.91, 496.94), None, (("Matrix", "Get List Item.002", "Value"), ("m (row count)", "Reroute.026", "Output"), ("n (col count)", "Reroute.027", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (1100.41, -196.18), None, (("Matrix", "Get List Item.003", "Value"), ("m (row count)", "Reroute.011", "Output"), ("n (col count)", "Reroute.012", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (-325.11, -116.33), None, (("Matrix", "Group.014", "Selection"), ("Size", "Reroute.003", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (-842.26, -47.17), None, (("Matrix A", "Group.015", "Matrix"), ("Matrix B", "Field to List.002", "Matrix"), ("l", "Reroute.028", "Output"), ("m", "Reroute.028", "Output"), ("n", "Reroute.005", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (-1274.46, -253.96), None, (("Matrix", "Reroute.009", "Output"), ("m", "Reroute.007", "Output"), ("n", "Reroute.008", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (198.99, -56.37), None, (("Matrix A", "Group.013", "Output"), ("Matrix B", "Group.015", "Matrix"), ("l", "Group.015", "m"), ("m", "Group.014", "m"), ("n", "Group.014", "l"), )),
            "Index.002": ("GeometryNodeInputIndex", (-821.66, 157.32), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (631.32, -284.74), None, ()),
            "Index.007": ("GeometryNodeInputIndex", (1531.95, -89.8), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1991.37, 8.41), None, (("Value", "Group Input", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1718.41, 24.55), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Index.007", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-1152.26, -88.66), None, (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-1483.76, -323.84), None, (("Value", "Group", "row count k+1"), ("Value#1", "Group", "col count k"), )),
            "Reroute": ("NodeReroute", (-1013.27, 16.35), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.001": ("NodeReroute", (913.15, -97.12), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.002": ("NodeReroute", (1288.56, -127.03), None, (("Input", "Get List Item.003", "Value"), )),
            "Reroute.003": ("NodeReroute", (-437.57, 19.42), None, (("Input", "Reroute", "Output"), )),
            "Reroute.005": ("NodeReroute", (-891.07, -153.38), None, (("Input", "Reroute.043", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1321.73, -312.62), None, (("Input", "Group", "row count k+1"), )),
            "Reroute.008": ("NodeReroute", (-1323.26, -332.26), None, (("Input", "Group", "col count k"), )),
            "Reroute.009": ("NodeReroute", (-1321.91, -415.2), None, (("Input", "Field to List.003", "Matrix m*l"), )),
            "Reroute.011": ("NodeReroute", (799.81, -114.2), None, (("Input", "Group.016", "m"), )),
            "Reroute.012": ("NodeReroute", (799.76, -129.59), None, (("Input", "Group.016", "l"), )),
            "Reroute.020": ("NodeReroute", (-1216.52, -1.74), None, (("Input", "Group", "Matrix"), )),
            "Reroute.026": ("NodeReroute", (-1210.24, 42.14), None, (("Input", "Group", "row count k+1"), )),
            "Reroute.027": ("NodeReroute", (-1212.15, 19.58), None, (("Input", "Group", "col count k"), )),
            "Reroute.028": ("NodeReroute", (-877.88, -134.83), None, (("Input", "Reroute", "Output"), )),
            "Reroute.043": ("NodeReroute", (-1069.71, 38.56), None, (("Input", "Reroute.026", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1533.44, 205.42), None, (("Scale", "Reroute.002", "Output"), ("Vector", "Evaluate at Index", "Value"), )),
        }