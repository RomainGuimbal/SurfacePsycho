from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInvertCentrosymmetricMatrix import SPInvertCentrosymmetricMatrix
from nodebpy_lib.SPMatrixMultiplication import SPMatrixMultiplication
from nodebpy_lib.SPRaiseDegreeMatrix import SPRaiseDegreeMatrix
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.math_utils.SPTransposeMatrix import SPTransposeMatrix
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class OLDLowerCurveOf1OrderAccurate(CustomGeometryGroup):
    _name = "OLD Lower Curve of 1 Order Accurate"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_lower_curve_of_1_order_accurate_old", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        value = tree.inputs.vector("Value", (0.0, 0.0, 0.0), hide_value=True)
        point_count = tree.inputs.integer("Point Count", 0)
        value_1 = tree.outputs.vector("Value")

        sp_raise_degree_matrix = SPRaiseDegreeMatrix(**{"Current Point Count k": point_count - 1, "Sample Index": False}).props(width=248.19)
        sp_transpose_matrix = SPTransposeMatrix(m=sp_raise_degree_matrix.o.row_count_k_1, n=sp_raise_degree_matrix.o.col_count_k, Matrix=sp_raise_degree_matrix.o.matrix).props(width=206.98)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": sp_transpose_matrix.o.n, "n (col count)": sp_transpose_matrix.o.m}, Matrix=sp_transpose_matrix.o.matrix).props(width=195.78)
        _reroute = g.Reroute().props(label="TO OPTIMIZE", width=19.0)
        _reroute_1 = g.Reroute().props(label="TO OPTIMIZE", width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=sp_raise_degree_matrix.o.col_count_k).props(label="n", width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=sp_raise_degree_matrix.o.row_count_k_1).props(label="n+1", width=19.0).o.output).props(width=19.0)
        _sp_matrix_viewer_1 = SPMatrixViewer(**{"m (row count)": reroute_7, "n (col count)": reroute_2}, Matrix=g.Reroute(input=sp_raise_degree_matrix.o.matrix).props(width=19.0)).props(width=195.78)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        sp_matrix_multiplication = SPMatrixMultiplication(l=reroute_5, m=reroute_5, n=reroute_8, **{"Matrix m*n": sp_transpose_matrix.o.matrix, "Matrix n*l": sp_raise_degree_matrix.o.matrix}).props(width=381.09)
        _sp_matrix_viewer_2 = SPMatrixViewer(**{"m (row count)": reroute_6, "n (col count)": reroute_6}, Matrix=sp_matrix_multiplication.o.matrix_m_l).props(width=195.78)
        capture = g.CaptureAttribute.point(geometry=g.Points(reroute_8.o.output * reroute_3))
        capture.props(mute=True)
        matrix_m_l = capture.items.float(sp_matrix_multiplication.o.matrix_m_l, "Matrix m*l")
        sp_invert_centrosymmetric_matrix = SPInvertCentrosymmetricMatrix(Size=reroute_4, Matrix=matrix_m_l.output).props(width=313.13)
        sp_matrix_multiplication_1 = SPMatrixMultiplication(l=g.Reroute(input=sp_transpose_matrix.o.m).props(width=19.0), m=sp_matrix_multiplication.o.m, n=sp_matrix_multiplication.o.l, **{"Matrix m*n": sp_invert_centrosymmetric_matrix, "Matrix n*l": g.Reroute(input=sp_transpose_matrix.o.matrix).props(width=19.0)}).props(width=381.09)
        _sp_matrix_viewer_3 = SPMatrixViewer(**{"m (row count)": sp_matrix_multiplication_1.o.m, "n (col count)": sp_matrix_multiplication_1.o.l}, Matrix=sp_matrix_multiplication_1.o.matrix_m_l).props(width=195.78)
        reroute_9 = g.Reroute(input=sp_matrix_multiplication_1.o.l).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_9}, Index=g.Index())
        vector_math = value.point.at(sp_grid_coordinates.o.index_u) * g.Reroute(input=sp_matrix_multiplication_1.o.matrix_m_l).props(width=19.0)
        accumulate_field = vector_math.point.total(g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)).props(hide_outputs=["Leading", "Trailing"])
        (
            g.Reroute(input=capture.o.geometry).props(width=19.0)
            >> g.SampleIndex.point.vector(value=accumulate_field, index=reroute_9.o.output * g.Index())
            >> value_1
        )
        viewer = g.Viewer(domain="FACE")
        viewer.items.geometry(name="Geometry")
        viewer.items.float(name="Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1818.45, 201.25), None, (("Group ID", "Reroute.006", "Output"), ("Value", "Vector Math", "Vector"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-43.6, 244.58), None, (("Geometry", "Points.001", "Points"), ("Matrix m*l", "Group.010", "Matrix m*l"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1465.81, 229.22), None, (("Index", "Group.003", "Index U"), ("Value", "Group Input", "Value"), )),
            "Group": ("GeometryNodeGroup", (-1821.07, 73.56), None, (("Current Point Count k", "Integer Math", "Value"), )),
            "Group Input": ("NodeGroupInput", (-2199.96, 141.13), None, ()),
            "Group Output": ("NodeGroupOutput", (2285.52, 212.17), None, (("Value", "Sample Index.002", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (1128.74, 156.35), None, (("Index", "Index.006", "Index"), ("U Count", "Reroute.001", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (-1081.39, -347.72), None, (("Matrix", "Group.012", "Matrix"), ("m (row count)", "Group.012", "n"), ("n (col count)", "Group.012", "m"), )),
            "Group.006": ("GeometryNodeGroup", (-1096.58, 276.31), None, (("Matrix", "Reroute.020", "Output"), ("m (row count)", "Reroute.026", "Output"), ("n (col count)", "Reroute.027", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (-83.85, 7.58), None, (("Matrix", "Capture Attribute", "Matrix m*l"), ("Size", "Reroute.003", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (294.04, -52.02), None, (("Matrix m*n", "Group.007", "Output"), ("Matrix n*l", "Reroute.008", "Output"), ("l", "Reroute.007", "Output"), ("m", "Group.010", "m"), ("n", "Group.010", "l"), )),
            "Group.009": ("GeometryNodeGroup", (-335.89, 230.39), None, (("Matrix", "Group.010", "Matrix m*l"), ("m (row count)", "Reroute.046", "Output"), ("n (col count)", "Reroute.046", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-867.85, -30.03), None, (("Matrix m*n", "Group.012", "Matrix"), ("Matrix n*l", "Group", "Matrix"), ("l", "Reroute.028", "Output"), ("m", "Reroute.028", "Output"), ("n", "Reroute.043", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (1206.07, -191.86), None, (("Matrix", "Group.008", "Matrix m*l"), ("m (row count)", "Group.008", "m"), ("n (col count)", "Group.008", "l"), )),
            "Group.012": ("GeometryNodeGroup", (-1381.53, -247.45), None, (("Matrix", "Group", "Matrix"), ("m", "Group", "row count k+1"), ("n", "Group", "col count k"), )),
            "Index.006": ("GeometryNodeInputIndex", (929.79, 62.43), None, ()),
            "Index.007": ("GeometryNodeInputIndex", (1637.61, -85.49), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1991.37, 8.41), None, (("Value", "Group Input", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1824.07, 28.86), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Index.007", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-674.75, 338.41), None, (("Value", "Reroute.043", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Points.001": ("GeometryNodePoints", (-520.67, 351.17), None, (("Count", "Integer Math.003", "Value"), )),
            "Reroute": ("NodeReroute", (-1013.27, 16.35), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.001": ("NodeReroute", (1018.8, -92.81), None, (("Input", "Group.008", "l"), )),
            "Reroute.002": ("NodeReroute", (1394.22, -122.72), None, (("Input", "Group.008", "Matrix m*l"), )),
            "Reroute.003": ("NodeReroute", (-453.21, 2.99), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (-1350.14, 356.58), None, ()),
            "Reroute.005": ("NodeReroute", (51.0, 264.83), None, ()),
            "Reroute.006": ("NodeReroute", (1491.75, 58.76), None, (("Input", "Group.003", "Index V"), )),
            "Reroute.007": ("NodeReroute", (156.78, -333.99), None, (("Input", "Group.012", "m"), )),
            "Reroute.008": ("NodeReroute", (159.36, -358.84), None, (("Input", "Group.012", "Matrix"), )),
            "Reroute.014": ("NodeReroute", (1947.42, 251.24), None, (("Input", "Capture Attribute", "Geometry"), )),
            "Reroute.019": ("NodeReroute", (-1334.64, 21.14), None, (("Input", "Group", "col count k"), )),
            "Reroute.020": ("NodeReroute", (-1175.87, -11.47), None, (("Input", "Group", "Matrix"), )),
            "Reroute.026": ("NodeReroute", (-1214.91, 45.26), None, (("Input", "Reroute.047", "Output"), )),
            "Reroute.027": ("NodeReroute", (-1200.79, 22.7), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.028": ("NodeReroute", (-909.7, -109.91), None, (("Input", "Reroute", "Output"), )),
            "Reroute.043": ("NodeReroute", (-1069.71, 38.56), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.046": ("NodeReroute", (-374.28, 93.52), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.047": ("NodeReroute", (-1334.64, 45.34), None, (("Input", "Group", "row count k+1"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (2070.76, 182.89), None, (("Geometry", "Reroute.014", "Output"), ("Index", "Integer Math.002", "Value"), ("Value", "Accumulate Field", "Total"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1639.09, 209.73), None, (("Scale", "Reroute.002", "Output"), ("Vector", "Evaluate at Index", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (1465.72, -226.2), None, ()),
        }