from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPBasisDerivative import SPBasisDerivative
from nodebpy_lib.utils.SPInitBasis import SPInitBasis
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPBSplineDerivativesBasisUpTo5th(CustomGeometryGroup):
    _name = "SP - B-Spline Derivatives Basis [Up to 5th]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 270, "node_tool_idname": "geometry.sp_b_spline_derivatives_basis_up_to_5th_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        degree = tree.inputs.integer("Degree", 0)
        cp_count = tree.inputs.integer("CP Count", 1, min_value=0)
        t_count = tree.inputs.integer("t Count", 0)
        t = tree.inputs.float("t", 1.0)
        knot = tree.inputs.float("Knot", 1.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0)
        n = tree.outputs.float("N")
        n_1 = tree.outputs.float("N'", 1.0)
        n_2 = tree.outputs.float("N''")
        n_3 = tree.outputs.float("N'''")
        n_4 = tree.outputs.float("N''''")

        with g.Frame():
            reroute = g.Reroute(input=cp_count).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute}, Index=g.Index())
            reroute_1 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="CP i", width=19.0)
            reroute_2 = g.Reroute(input=t_count).props(width=19.0)
            points = g.Points((reroute_2.o.output * reroute).props(width=100.0, hide=True)).props(hide=True)
            reroute_3 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="t index", width=19.0)
        with g.Frame("structure"):
            _reroute_4 = g.Reroute().props(label="t1", width=19.0)
            _reroute_5 = g.Reroute().props(label="t2", width=19.0)
            _reroute_6 = g.Reroute().props(label="t3", width=19.0)
            _reroute_7 = g.Reroute().props(label="k0", width=19.0)
            _reroute_8 = g.Reroute().props(label="k2", width=19.0)
            _reroute_9 = g.Reroute().props(label="t0", width=19.0)
            _reroute_10 = g.Reroute().props(label="Cp3 U", width=19.0)
            _reroute_11 = g.Reroute().props(width=19.0)
            _reroute_12 = g.Reroute().props(label="ki = CP or knot in this case", width=19.0)
        reroute_13 = g.Reroute(input=knot).props(width=19.0)
        evaluate_at_index = t.point.at(reroute_3).props(label="t", hide=True)
        sp_init_basis = SPInitBasis(knot=reroute_13, t=evaluate_at_index, **{"CP Count": reroute, "CP i": reroute_1, "Max Parameter": max_parameter}).props(width=180.38)
        capture = g.CaptureAttribute.point(geometry=points)
        cp_i = capture.items.integer(reroute_1, "CP i")
        t_1 = capture.items.float(evaluate_at_index, "t")
        knot_1 = capture.items.float(reroute_13, "Knot")
        output = capture.items.float(sp_init_basis, "Output")
        reroute_14 = g.Reroute(input=g.Reroute(input=capture.o["t"]).props(width=19.0).o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=degree).props(width=19.0)
        reroute_16 = g.Reroute(input=g.Reroute(input=capture.o["Knot"]).props(width=19.0).o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        with g.Frame("N_(i,p-1)"):
            reroute_18 = g.Reroute(input=capture.o["CP i"]).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            repeat_zone = g.RepeatZone(reroute_15)
            geometry = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
            n_i_n = repeat_zone.items.float(output.output, "N_(i,n)")
            n_i_n_1 = repeat_zone.items.float(output.output, "N_(i,n-1)")
            n_i_n_2 = repeat_zone.items.float(output.output, "N_(i,n-2)")
            n_i_n_3 = repeat_zone.items.float(output.output, "N_(i,n-3)")
            n_i_n_4 = repeat_zone.items.float(output.output, "N_(i,n-4)")
            integer_math = (repeat_zone.iteration + 1).props(label="Degree (n)", hide=True)
            reroute_20 = g.Reroute(input=reroute_16.o.output).props(label="Knot", width=19.0)
            with g.Frame("g_(i+1,n) (t)"):
                integer_math_1 = (reroute_18.o.output + 1).props(label="i+1", width=100.0, hide=True)
                reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
                evaluate_at_index_1 = reroute_21.o.output.point.at((integer_math_1 + integer_math).props(width=100.0, hide=True)).props(label="k_(i+n)", width=100.0, hide=True)
                math_1 = (evaluate_at_index_1 - reroute_21.o.output.point.at(integer_math_1).props(label="k_i", width=100.0, hide=True)).props(width=100.0, hide=True)
                math_2 = ((evaluate_at_index_1 - reroute_19).props(width=100.0, hide=True) / math_1).props(width=100.0, hide=True)
            with g.Frame("f_(i,n) (t)"):
                reroute_22 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
                reroute_23 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
                evaluate_at_index_2 = reroute_23.o.output.point.at(reroute_22).props(label="k_i", width=100.0, hide=True)
                evaluate_at_index_3 = reroute_23.o.output.point.at((reroute_22.o.output + integer_math).props(width=100.0, hide=True)).props(label="k_(i+n)", width=100.0, hide=True)
                math_3 = ((reroute_19.o.output - evaluate_at_index_2).props(width=100.0, hide=True) / (evaluate_at_index_3 - evaluate_at_index_2).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            reroute_24 = g.Reroute(input=n_i_n.current).props(width=19.0)
            evaluate_at_index_4 = reroute_24.o.output.point.at((g.Index().o.index + 1).props(width=100.0, hide=True)).props(hide=True)
            math_4 = ((math_3 * reroute_24).props(hide=True) + (math_2 * evaluate_at_index_4).props(hide=True)).props(width=100.0, hide=True)
            capture_1 = g.CaptureAttribute.point(geometry=geometry.current)
            n_i_n_1 = capture_1.items.float(math_4, "N_(i,n)")
            reroute_25 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
            reroute_26 = g.Reroute(input=g.Reroute(input=repeat_zone.iteration).props(width=19.0).o.output).props(width=19.0)
            capture_1.o.geometry >> geometry.next
            n_i_n_1.output >> n_i_n.next
            (
                (reroute_26 >= reroute_25.o.output - 1).switch.float(n_i_n_1.output, n_i_n_1.current)
                >> n_i_n_1.next
            )
            (
                (reroute_26 >= reroute_25.o.output - 2).switch.float(n_i_n_1.output, n_i_n_2.current)
                >> n_i_n_2.next
            )
            (
                (reroute_26 >= reroute_25.o.output - 3).switch.float(n_i_n_1.output, n_i_n_3.current)
                >> n_i_n_3.next
            )
            (
                (reroute_26 >= reroute_25.o.output - 4).switch.float(n_i_n_1.output, n_i_n_4.current)
                >> n_i_n_4.next
            )
        reroute_27 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=g.Reroute(input=capture.o["CP i"]).props(width=19.0).o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.float(capture.o.geometry, output.output, g.Index()).props(label="N0(i,t)")
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_2, "n (col count)": reroute}, Matrix=sample_index)
        capture_2 = g.CaptureAttribute.point(geometry=geometry.result)
        cp_i_1 = capture_2.items.integer(reroute_28, "CP i")
        knot_2 = capture_2.items.float(g.Reroute(input=reroute_16.o.output).props(width=19.0), "Knot")
        reroute_29 = g.Reroute(input=cp_i_1.output).props(width=19.0)
        reroute_30 = g.Reroute(input=knot_2.output).props(width=19.0)
        with g.Frame():
            reroute_31 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
            reroute_32 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
            reroute_33 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
            reroute_34 = g.Reroute(input=reroute_33.o.output).props(width=19.0)
            reroute_35 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
            reroute_36 = g.Reroute(input=reroute_35.o.output).props(width=19.0)
            reroute_37 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
            sp_basis_derivative = SPBasisDerivative(**{"N_(i,p-1)": n_i_n_1.result, "CP Index": reroute_35}, Degree=reroute_31, Knot=reroute_37).props(width=222.53)
            reroute_38 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
            sp_basis_derivative_1 = SPBasisDerivative(**{"N_(i,p-1)": n_i_n_2.result, "CP Index": reroute_36}, Degree=(reroute_32.o.output - 1).props(width=100.0, hide=True), Knot=reroute_38).props(width=221.34)
            sp_basis_derivative_2 = SPBasisDerivative(**{"N_(i,p-1)": sp_basis_derivative_1, "CP Index": reroute_36}, Degree=reroute_32, Knot=reroute_38).props(width=218.96)
            reroute_39 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
            reroute_40 = g.Reroute(input=reroute_39.o.output).props(width=19.0)
            reroute_41 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
            sp_basis_derivative_3 = SPBasisDerivative(**{"N_(i,p-1)": n_i_n_3.result, "CP Index": reroute_41}, Degree=(reroute_33.o.output - 2).props(width=100.0), Knot=reroute_39).props(width=221.34)
            sp_basis_derivative_4 = SPBasisDerivative(**{"N_(i,p-1)": sp_basis_derivative_3, "CP Index": reroute_41}, Degree=(reroute_33.o.output - 1).props(width=100.0, hide=True), Knot=reroute_39).props(width=218.96)
            sp_basis_derivative_5 = SPBasisDerivative(**{"N_(i,p-1)": sp_basis_derivative_4, "CP Index": reroute_41}, Degree=reroute_33, Knot=reroute_39).props(width=218.96)
            reroute_42 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
            sp_basis_derivative_6 = SPBasisDerivative(**{"N_(i,p-1)": g.Reroute(input=n_i_n_4.result).props(width=19.0), "CP Index": reroute_42}, Degree=(reroute_34.o.output - 3).props(width=100.0), Knot=reroute_40).props(width=221.34)
            sp_basis_derivative_7 = SPBasisDerivative(**{"N_(i,p-1)": sp_basis_derivative_6, "CP Index": reroute_42}, Degree=(reroute_34.o.output - 2).props(width=100.0), Knot=reroute_40).props(width=221.34)
            sp_basis_derivative_8 = SPBasisDerivative(**{"N_(i,p-1)": sp_basis_derivative_7, "CP Index": reroute_42}, Degree=(reroute_34.o.output - 1).props(width=100.0, hide=True), Knot=reroute_40).props(width=218.96)
            sp_basis_derivative_9 = SPBasisDerivative(**{"N_(i,p-1)": sp_basis_derivative_8, "CP Index": reroute_42}, Degree=reroute_34, Knot=reroute_40).props(width=218.96)
        with g.Frame():
            reroute_43 = g.Reroute(input=capture_2.o.geometry).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.float(reroute_43, sp_basis_derivative, g.Index()).props(label="N'(i,p,t)")
            sample_index_2 = g.SampleIndex.point.float(reroute_43, sp_basis_derivative_2, g.Index()).props(label="N''(i,p,t)")
            sample_index_3 = g.SampleIndex.point.float(reroute_43, n_i_n.result, g.Index()).props(label="N'(i,p,t)")
            sample_index_4 = g.SampleIndex.point.float(reroute_43, sp_basis_derivative_5, g.Index()).props(label="N''(i,p,t)")
            sample_index_5 = g.SampleIndex.point.float(reroute_43, sp_basis_derivative_9, g.Index()).props(label="N''(i,p,t)")
        _sp_matrix_viewer_1 = SPMatrixViewer(**{"m (row count)": reroute_2, "n (col count)": reroute}, Matrix=sample_index_1)
        _viewer = g.Viewer()

        sample_index_3 >> n
        sample_index_1 >> n_1
        sample_index_2 >> n_2
        sample_index_4 >> n_3
        sample_index_5 >> n_4