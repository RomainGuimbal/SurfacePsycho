from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInvertMatrixLUGaussianEliminationList import SPInvertMatrixLUGaussianEliminationList
from nodebpy_lib.SPMatrixMultiplicationList import SPMatrixMultiplicationList
from nodebpy_lib.utils.math_utils.SPTransposeMatrixList import SPTransposeMatrixList


class SPLeastSquaresSolveList(CustomGeometryGroup):
    _name = "SP - Least Squares Solve [List]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_least_squares_solve", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        n = tree.inputs.integer("n", 0)
        m = tree.inputs.integer("m", 0)
        matrix = tree.inputs.float("Matrix", 0.0)
        pivot = tree.inputs.boolean("Pivot", True, structure_type="SINGLE", force_non_field=True)
        matrix_m_l = tree.outputs.float("Matrix m*l")

        sp_transpose_matrix_list = SPTransposeMatrixList(m=m, n=n, Matrix=matrix).props(width=229.2)
        reroute = g.Reroute(input=n).props(width=19.0)
        sp_matrix_multiplication_list = SPMatrixMultiplicationList(m=reroute, n=m, l=reroute, **{"Matrix A": sp_transpose_matrix_list.o.matrix, "Matrix B": matrix}).props(width=211.42)
        sp_invert_matrix_lu_gaussian_elimination_list = SPInvertMatrixLUGaussianEliminationList(Size=sp_matrix_multiplication_list.o.l, Matrix=sp_matrix_multiplication_list.o.selection, Pivot=pivot).props(width=313.13, warning_propagation="NONE")
        reroute_1 = g.Reroute(input=n).props(width=19.0)
        (
            SPMatrixMultiplicationList(m=reroute_1, n=reroute_1, l=m, **{"Matrix A": sp_invert_matrix_lu_gaussian_elimination_list, "Matrix B": sp_transpose_matrix_list.o.matrix}).props(width=211.42).o.selection
            >> matrix_m_l
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-879.46, 58.92), None, ()),
            "Group Output": ("NodeGroupOutput", (818.4, 0.0), None, (("Matrix m*l", "Group.006", "Selection"), )),
            "Group.003": ("GeometryNodeGroup", (-317.01, 275.15), None, (("Matrix A", "Group.011", "Matrix"), ("Matrix B", "Group Input", "Matrix"), ("l", "Reroute", "Output"), ("m", "Reroute", "Output"), ("n", "Group Input", "m"), )),
            "Group.006": ("GeometryNodeGroup", (413.22, 150.83), None, (("Matrix A", "Group.007", "Inverted Matrix"), ("Matrix B", "Group.011", "Matrix"), ("l", "Group Input", "m"), ("m", "Reroute.003", "Output"), ("n", "Reroute.003", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (-16.92, 197.86), None, (("Matrix", "Group.003", "Selection"), ("Pivot", "Group Input", "Pivot"), ("Size", "Group.003", "l"), )),
            "Group.011": ("GeometryNodeGroup", (-605.97, -66.17), None, (("Matrix", "Group Input", "Matrix"), ("m", "Group Input", "m"), ("n", "Group Input", "n"), )),
            "Reroute": ("NodeReroute", (-367.97, 133.13), None, (("Input", "Group Input", "n"), )),
            "Reroute.003": ("NodeReroute", (396.83, 13.94), None, (("Input", "Group Input", "n"), )),
        }