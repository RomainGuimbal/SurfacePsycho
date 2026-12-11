from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInvertMatrixLUGaussianElimination import SPInvertMatrixLUGaussianElimination
from nodebpy_lib.SPMatrixMultiplication import SPMatrixMultiplication
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.math_utils.SPTransposeMatrix import SPTransposeMatrix


class SPLeastSquaresSolve(CustomGeometryGroup):
    _name = "SP - Least Squares Solve"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_least_squares_solve", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp_count = tree.inputs.integer("CP Count", 0)
        sample_count = tree.inputs.integer("Sample Count", 0)
        matrix = tree.inputs.float("Matrix", 0.0)
        matrix_m_l = tree.outputs.float("Matrix m*l")

        reroute = g.Reroute(input=cp_count).props(width=19.0)
        reroute_1 = g.Reroute(input=sample_count).props(width=19.0)
        reroute_2 = g.Reroute(input=matrix).props(width=19.0)
        sp_transpose_matrix = SPTransposeMatrix(m=reroute_1, n=reroute, Matrix=reroute_2)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": sp_transpose_matrix.o.n, "n (col count)": sp_transpose_matrix.o.m}, Matrix=sp_transpose_matrix.o.matrix)
        reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sp_matrix_multiplication = SPMatrixMultiplication(l=reroute_3, m=reroute_3, n=reroute_1, **{"Matrix m*n": sp_transpose_matrix.o.matrix, "Matrix n*l": reroute_2}).props(width=211.42)
        sp_invert_matrix_lu_gaussian_elimination = SPInvertMatrixLUGaussianElimination(Size=sp_matrix_multiplication.o.l, Matrix=sp_matrix_multiplication.o.matrix_m_l).props(width=313.13, warning_propagation="NONE")
        reroute_4 = g.Reroute(input=g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output).props(width=19.0)
        (
            SPMatrixMultiplication(l=reroute_1, m=reroute_4, n=reroute_4, **{"Matrix m*n": sp_invert_matrix_lu_gaussian_elimination, "Matrix n*l": sp_transpose_matrix.o.matrix}).props(width=211.42).o.matrix_m_l
            >> matrix_m_l
        )
        _viewer = g.Viewer()

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-879.46, 58.92), None, ()),
            "Group Output": ("NodeGroupOutput", (870.38, 0.0), None, (("Matrix m*l", "Group.012", "Matrix m*l"), )),
            "Group.002": ("GeometryNodeGroup", (-363.26, 58.8), None, (("Matrix m*n", "Group.009", "Matrix"), ("Matrix n*l", "Reroute.005", "Output"), ("l", "Reroute.017", "Output"), ("m", "Reroute.017", "Output"), ("n", "Reroute.004", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-96.77, 40.65), None, (("Matrix", "Group.002", "Matrix m*l"), ("Size", "Group.002", "l"), )),
            "Group.009": ("GeometryNodeGroup", (-560.56, -148.09), None, (("Matrix", "Reroute.005", "Output"), ("m", "Reroute.004", "Output"), ("n", "Reroute.002", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-318.79, -227.77), None, (("Matrix", "Group.009", "Matrix"), ("m (row count)", "Group.009", "n"), ("n (col count)", "Group.009", "m"), )),
            "Group.012": ("GeometryNodeGroup", (392.5, 31.31), None, (("Matrix m*n", "Group.004", "Inverted Matrix"), ("Matrix n*l", "Group.009", "Matrix"), ("l", "Reroute.004", "Output"), ("m", "Reroute.019", "Output"), ("n", "Reroute.019", "Output"), )),
            "Reroute.002": ("NodeReroute", (-680.97, 29.97), None, (("Input", "Group Input", "CP Count"), )),
            "Reroute.004": ("NodeReroute", (-645.19, -3.02), None, (("Input", "Group Input", "Sample Count"), )),
            "Reroute.005": ("NodeReroute", (-680.38, -111.04), None, (("Input", "Group Input", "Matrix"), )),
            "Reroute.006": ("NodeReroute", (210.55, 76.85), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.017": ("NodeReroute", (-593.01, 68.72), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.019": ("NodeReroute", (344.74, -67.71), None, (("Input", "Reroute.006", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (624.89, 136.53), None, ()),
        }