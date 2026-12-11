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