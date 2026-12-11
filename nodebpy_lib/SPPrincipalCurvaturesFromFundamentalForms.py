from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEigenValuesOf2x2Matrix import SPEigenValuesOf2x2Matrix
from nodebpy_lib.SPEigenVectorsOf2x2Matrix import SPEigenVectorsOf2x2Matrix
from nodebpy_lib.SPGaussianCurvature import SPGaussianCurvature
from nodebpy_lib.SPMeanCurvature import SPMeanCurvature
from nodebpy_lib.SPShapeOperator import SPShapeOperator
from nodebpy_lib.SPThirdFundamentalFormFromShapeOperator import SPThirdFundamentalFormFromShapeOperator


class SPPrincipalCurvaturesFromFundamentalForms(CustomGeometryGroup):
    _name = "SP - Principal Curvatures from Fundamental Forms"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 300}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        fundamental_forms = tree.inputs.bundle("Fundamental Forms")
        normal = tree.outputs.vector("Normal")
        max_principal_direction = tree.outputs.vector("Max Principal Direction")
        min_principal_direction = tree.outputs.vector("Min Principal Direction")
        max_curvature = tree.outputs.float("Max Curvature")
        min_curvature = tree.outputs.float("Min Curvature")
        e = tree.outputs.float("e")
        u_derivative = tree.outputs.vector("U Derivative")
        v_derivative = tree.outputs.vector("V Derivative")
        mean_curvature = tree.outputs.float("Mean Curvature")
        gaussian_curvature = tree.outputs.float("Gaussian Curvature")

        separate_bundle = g.SeparateBundle(fundamental_forms)
        e_1 = separate_bundle.items.float("E")
        f = separate_bundle.items.float("F")
        g_ = separate_bundle.items.float("G")
        l = separate_bundle.items.float("L")
        m = separate_bundle.items.float("M")
        n = separate_bundle.items.float("N")
        normal_1 = separate_bundle.items.vector("Normal")
        u_derivative_1 = separate_bundle.items.vector("U Derivative")
        v_derivative_1 = separate_bundle.items.vector("V Derivative")
        sp_shape_operator = SPShapeOperator(E=e_1.output, F=f.output, G=g_.output, L=l.output, M=m.output, N=n.output).props(width=191.67)
        sp_eigen_values_of_2x2_matrix = SPEigenValuesOf2x2Matrix(a=sp_shape_operator.o.s11, b=sp_shape_operator.o.s12, c=sp_shape_operator.o.s21, d=sp_shape_operator.o.s22).props(width=247.14)
        sp_eigen_vectors_of_2x2_matrix = SPEigenVectorsOf2x2Matrix(λ1=sp_eigen_values_of_2x2_matrix.o._1, λ2=sp_eigen_values_of_2x2_matrix.o._2, a=sp_shape_operator.o.s11, b=sp_shape_operator.o.s12, c=sp_shape_operator.o.s21, d=sp_shape_operator.o.s22).props(width=259.3)
        (
            SPThirdFundamentalFormFromShapeOperator(**{"1,1": sp_shape_operator.o.s11, "1,2": sp_shape_operator.o.s12, "2,1": sp_shape_operator.o.s21, "2,2": sp_shape_operator.o.s22}).props(width=363.76)
            >> e
        )
        with g.Frame():
            reroute = g.Reroute(input=u_derivative_1.output).props(label="Tangent plane u", width=19.0, hide=True)
            reroute_1 = g.Reroute(input=v_derivative_1.output).props(label="Tangent plane v", width=19.0, hide=True)
            (
                ((reroute.o.output * sp_eigen_vectors_of_2x2_matrix.o.x1).props(hide=True) + (reroute_1.o.output * sp_eigen_vectors_of_2x2_matrix.o.y1).props(hide=True)).props(hide=True)
                >> max_principal_direction
            )
            (
                ((reroute.o.output * sp_eigen_vectors_of_2x2_matrix.o.x2).props(hide=True) + (reroute_1.o.output * sp_eigen_vectors_of_2x2_matrix.o.y2).props(hide=True)).props(hide=True)
                >> min_principal_direction
            )
        with g.Frame():
            reroute_2 = g.Reroute(input=n.output).props(width=19.0)
            reroute_3 = g.Reroute(input=f.output).props(width=19.0)
            reroute_4 = g.Reroute(input=e_1.output).props(width=19.0)
            reroute_5 = g.Reroute(input=m.output).props(width=19.0)
            reroute_6 = g.Reroute(input=l.output).props(width=19.0)
            reroute_7 = g.Reroute(input=g_.output).props(width=19.0)
            (
                SPGaussianCurvature(E=reroute_4, F=reroute_3, G=reroute_7, L=reroute_6, M=reroute_5, N=reroute_2).props(width=189.24)
                >> gaussian_curvature
            )
            sp_mean_curvature = SPMeanCurvature(E=reroute_4, F=reroute_3, G=reroute_7, L=reroute_6, M=reroute_5, N=reroute_2).props(width=188.49)
        0.0 - sp_mean_curvature >> mean_curvature

        normal_1.output >> normal
        sp_eigen_values_of_2x2_matrix >> max_curvature
        sp_eigen_values_of_2x2_matrix.o._2 >> min_curvature
        reroute >> u_derivative
        reroute_1 >> v_derivative

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-590.72, -329.82), None, ()),
            "Frame.005": ("NodeFrame", (266.3, 76.02), None, ()),
            "Group Input": ("NodeGroupInput", (-1487.77, 115.86), None, ()),
            "Group Output": ("NodeGroupOutput", (1089.33, 143.12), None, (("Gaussian Curvature", "Group.001", "K"), ("Max Curvature", "Group.005", "λ1"), ("Max Principal Direction", "Vector Math.002", "Vector"), ("Mean Curvature", "Math", "Value"), ("Min Curvature", "Group.005", "λ2"), ("Min Principal Direction", "Vector Math.006", "Vector"), ("Normal", "Separate Bundle", "Normal"), ("U Derivative", "Reroute", "Output"), ("V Derivative", "Reroute.002", "Output"), ("e", "Group.007", "e"), )),
            "Group.001": ("GeometryNodeGroup", (134.27, -245.05), "Frame", (("E", "Reroute.004", "Output"), ("F", "Reroute.003", "Output"), ("G", "Reroute.007", "Output"), ("L", "Reroute.006", "Output"), ("M", "Reroute.005", "Output"), ("N", "Reroute.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (133.88, -30.03), "Frame", (("E", "Reroute.004", "Output"), ("F", "Reroute.003", "Output"), ("G", "Reroute.007", "Output"), ("L", "Reroute.006", "Output"), ("M", "Reroute.005", "Output"), ("N", "Reroute.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-811.85, 466.55), None, (("E", "Separate Bundle", "E"), ("F", "Separate Bundle", "F"), ("G", "Separate Bundle", "G"), ("L", "Separate Bundle", "L"), ("M", "Separate Bundle", "M"), ("N", "Separate Bundle", "N"), )),
            "Group.005": ("GeometryNodeGroup", (-392.22, 566.81), None, (("a", "Group.004", "S11"), ("b", "Group.004", "S12"), ("c", "Group.004", "S21"), ("d", "Group.004", "S22"), )),
            "Group.006": ("GeometryNodeGroup", (-85.22, 394.76), None, (("a", "Group.004", "S11"), ("b", "Group.004", "S12"), ("c", "Group.004", "S21"), ("d", "Group.004", "S22"), ("λ1", "Group.005", "λ1"), ("λ2", "Group.005", "λ2"), )),
            "Group.007": ("GeometryNodeGroup", (-434.08, -93.68), None, (("1,1", "Group.004", "S11"), ("1,2", "Group.004", "S12"), ("2,1", "Group.004", "S21"), ("2,2", "Group.004", "S22"), )),
            "Math": ("ShaderNodeMath", (64.45, -264.8), None, (("Value#1", "Group.002", "H"), )),
            "Reroute": ("NodeReroute", (37.44, -115.46), "Frame.005", (("Input", "Separate Bundle", "U Derivative"), )),
            "Reroute.001": ("NodeReroute", (35.21, -230.21), "Frame", (("Input", "Separate Bundle", "N"), )),
            "Reroute.002": ("NodeReroute", (35.21, -145.59), "Frame.005", (("Input", "Separate Bundle", "V Derivative"), )),
            "Reroute.003": ("NodeReroute", (40.04, -150.92), "Frame", (("Input", "Separate Bundle", "F"), )),
            "Reroute.004": ("NodeReroute", (41.61, -131.26), "Frame", (("Input", "Separate Bundle", "E"), )),
            "Reroute.005": ("NodeReroute", (37.21, -210.94), "Frame", (("Input", "Separate Bundle", "M"), )),
            "Reroute.006": ("NodeReroute", (38.98, -191.52), "Frame", (("Input", "Separate Bundle", "L"), )),
            "Reroute.007": ("NodeReroute", (39.63, -171.33), "Frame", (("Input", "Separate Bundle", "G"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1264.12, 329.74), None, (("Bundle", "Group Input", "Fundamental Forms"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (145.92, -34.06), "Frame.005", (("Scale", "Group.006", "x1"), ("Vector", "Reroute", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (306.81, -53.56), "Frame.005", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (148.26, -69.14), "Frame.005", (("Scale", "Group.006", "y1"), ("Vector", "Reroute.002", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (134.4, -147.89), "Frame.005", (("Scale", "Group.006", "x2"), ("Vector", "Reroute", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (309.73, -167.44), "Frame.005", (("Vector", "Vector Math.005", "Vector"), ("Vector#1", "Vector Math.010", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (135.41, -185.64), "Frame.005", (("Scale", "Group.006", "y2"), ("Vector", "Reroute.002", "Output"), )),
        }