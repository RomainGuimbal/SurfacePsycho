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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1743.05, -90.46), "Frame.008", (("Geometry", "Repeat Input", "Geometry"), ("N_(i,n)", "Math.019", "Value"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (196.08, -126.67), None, (("CP i", "Reroute.001", "Output"), ("Geometry", "Points", "Points"), ("Knot", "Reroute.025", "Output"), ("Output", "Group.003", "Zero Basis"), ("t", "Evaluate at Index.002", "Value"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (3306.7, -120.68), None, (("CP i", "Reroute.050", "Output"), ("Geometry", "Repeat Output", "Geometry"), ("Knot", "Reroute.038", "Output"), )),
            "Compare": ("FunctionNodeCompare", (1834.28, -299.3), "Frame.008", (("A", "Reroute.049", "Output"), ("B", "Integer Math.012", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (1831.85, -470.31), "Frame.008", (("A", "Reroute.049", "Output"), ("B", "Integer Math.013", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (1841.74, -637.52), "Frame.008", (("A", "Reroute.049", "Output"), ("B", "Integer Math.014", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (1842.81, -795.83), "Frame.008", (("A", "Reroute.049", "Output"), ("B", "Integer Math.015", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1213.74, -440.58), "Frame.008", (("Index", "Integer Math.004", "Value"), ("Value", "Reroute.047", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (-432.14, -122.67), None, (("Index", "Reroute.032", "Output"), ("Value", "Group Input", "t"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (229.16, -64.05), "Frame.006", (("Index", "Reroute.018", "Output"), ("Value", "Reroute.029", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (297.8, -66.36), "Frame.007", (("Index", "Integer Math.001", "Value"), ("Value", "Reroute.030", "Output"), )),
            "Evaluate at Index.010": ("GeometryNodeFieldAtIndex", (217.49, -103.29), "Frame.006", (("Index", "Integer Math.005", "Value"), ("Value", "Reroute.029", "Output"), )),
            "Evaluate at Index.015": ("GeometryNodeFieldAtIndex", (286.14, -105.59), "Frame.007", (("Index", "Integer Math.006", "Value"), ("Value", "Reroute.030", "Output"), )),
            "Frame": ("NodeFrame", (5224.16, -22.24), None, ()),
            "Frame.001": ("NodeFrame", (602.78, -1178.76), None, ()),
            "Frame.002": ("NodeFrame", (-978.87, 334.91), None, ()),
            "Frame.003": ("NodeFrame", (3644.97, -426.71), None, ()),
            "Frame.006": ("NodeFrame", (475.78, -248.92), "Frame.008", ()),
            "Frame.007": ("NodeFrame", (406.59, -433.27), "Frame.008", ()),
            "Frame.008": ("NodeFrame", (536.82, -164.08), None, ()),
            "Group": ("GeometryNodeGroup", (381.67, -30.18), "Frame.003", (("CP Index", "Reroute.039", "Output"), ("Degree", "Reroute.002", "Output"), ("Knot", "Reroute.024", "Output"), ("N_(i,p-1)", "Repeat Output", "N_(i,n-1)"), )),
            "Group Input": ("NodeGroupInput", (-1545.37, -39.93), None, ()),
            "Group Output": ("NodeGroupOutput", (5989.01, -415.41), None, (("N", "Sample Index.003", "Value"), ("N'", "Sample Index", "Value"), ("N''", "Sample Index.001", "Value"), ("N'''", "Sample Index.004", "Value"), ("N''''", "Sample Index.005", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (379.56, -250.28), "Frame.003", (("CP Index", "Reroute.017", "Output"), ("Degree", "Integer Math.003", "Value"), ("Knot", "Reroute.026", "Output"), ("N_(i,p-1)", "Repeat Output", "N_(i,n-2)"), )),
            "Group.002": ("GeometryNodeGroup", (641.01, -256.03), "Frame.003", (("CP Index", "Reroute.017", "Output"), ("Degree", "Reroute.027", "Output"), ("Knot", "Reroute.026", "Output"), ("N_(i,p-1)", "Group.001", "N'_(i,p)"), )),
            "Group.003": ("GeometryNodeGroup", (-143.89, -328.51), None, (("CP Count", "Reroute.015", "Output"), ("CP i", "Reroute.001", "Output"), ("Max Parameter", "Group Input", "Max Parameter"), ("knot", "Reroute.025", "Output"), ("t", "Evaluate at Index.002", "Value"), )),
            "Group.004": ("GeometryNodeGroup", (374.68, -465.43), "Frame.003", (("CP Index", "Reroute.052", "Output"), ("Degree", "Integer Math.007", "Value"), ("Knot", "Reroute.051", "Output"), ("N_(i,p-1)", "Repeat Output", "N_(i,n-3)"), )),
            "Group.005": ("GeometryNodeGroup", (201.83, -108.58), "Frame.002", (("Index", "Index.003", "Index"), ("U Count", "Reroute.015", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (651.9, -470.82), "Frame.003", (("CP Index", "Reroute.052", "Output"), ("Degree", "Integer Math.008", "Value"), ("Knot", "Reroute.051", "Output"), ("N_(i,p-1)", "Group.004", "N'_(i,p)"), )),
            "Group.007": ("GeometryNodeGroup", (930.6, -457.56), "Frame.003", (("CP Index", "Reroute.052", "Output"), ("Degree", "Reroute.053", "Output"), ("Knot", "Reroute.051", "Output"), ("N_(i,p-1)", "Group.006", "N'_(i,p)"), )),
            "Group.008": ("GeometryNodeGroup", (648.89, -687.18), "Frame.003", (("CP Index", "Reroute.031", "Output"), ("Degree", "Integer Math.010", "Value"), ("Knot", "Reroute.034", "Output"), ("N_(i,p-1)", "Group.013", "N'_(i,p)"), )),
            "Group.009": ("GeometryNodeGroup", (937.37, -692.57), "Frame.003", (("CP Index", "Reroute.031", "Output"), ("Degree", "Integer Math.011", "Value"), ("Knot", "Reroute.034", "Output"), ("N_(i,p-1)", "Group.008", "N'_(i,p)"), )),
            "Group.010": ("GeometryNodeGroup", (5818.64, 249.84), None, (("Matrix", "Sample Index", "Value"), ("m (row count)", "Reroute.016", "Output"), ("n (col count)", "Reroute.015", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (645.18, 607.53), None, (("Matrix", "Sample Index.002", "Value"), ("m (row count)", "Reroute.016", "Output"), ("n (col count)", "Reroute.015", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (1216.08, -679.31), "Frame.003", (("CP Index", "Reroute.031", "Output"), ("Degree", "Reroute.035", "Output"), ("Knot", "Reroute.034", "Output"), ("N_(i,p-1)", "Group.009", "N'_(i,p)"), )),
            "Group.013": ("GeometryNodeGroup", (364.66, -694.12), "Frame.003", (("CP Index", "Reroute.031", "Output"), ("Degree", "Integer Math.016", "Value"), ("Knot", "Reroute.034", "Output"), ("N_(i,p-1)", "Reroute.036", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (94.0, -421.88), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (94.0, -640.56), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (1129.72, -520.06), "Frame.008", ()),
            "Index.003": ("GeometryNodeInputIndex", (35.87, -285.76), "Frame.002", ()),
            "Index.004": ("GeometryNodeInputIndex", (94.0, -859.24), "Frame", ()),
            "Index.005": ("GeometryNodeInputIndex", (94.0, -203.2), "Frame", ()),
            "Index.006": ("GeometryNodeInputIndex", (94.0, -1077.92), "Frame", ()),
            "Index.007": ("GeometryNodeInputIndex", (267.11, 291.32), None, ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.07, -40.07), "Frame.007", (("Value", "Reroute", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (281.03, -275.82), "Frame.008", (("Value", "Repeat Input", "Iteration"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (249.08, -364.9), "Frame.003", (("Value", "Reroute.027", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1170.58, -483.22), "Frame.008", (("Value", "Index.002", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (57.71, -82.18), "Frame.006", (("Value", "Reroute.018", "Output"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (165.82, -77.51), "Frame.007", (("Value", "Integer Math.001", "Value"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (226.14, -524.52), "Frame.003", (("Value", "Reroute.053", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (483.27, -648.47), "Frame.003", (("Value", "Reroute.053", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (93.85, -34.08), "Frame.002", (("Value", "Reroute.016", "Output"), ("Value#1", "Reroute.015", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (475.59, -887.73), "Frame.003", (("Value", "Reroute.035", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (785.87, -894.39), "Frame.003", (("Value", "Reroute.035", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (1604.95, -382.53), "Frame.008", (("Value", "Reroute.043", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (1604.95, -523.98), "Frame.008", (("Value", "Reroute.043", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (1604.95, -665.43), "Frame.008", (("Value", "Reroute.043", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (1604.95, -806.89), "Frame.008", (("Value", "Reroute.043", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (215.19, -776.68), "Frame.003", (("Value", "Reroute.035", "Output"), )),
            "Math.012": ("ShaderNodeMath", (371.75, -54.72), "Frame.006", (("Value", "Reroute.028", "Output"), ("Value#1", "Evaluate at Index.003", "Value"), )),
            "Math.013": ("ShaderNodeMath", (498.23, -72.55), "Frame.006", (("Value", "Math.012", "Value"), ("Value#1", "Math.014", "Value"), )),
            "Math.014": ("ShaderNodeMath", (372.4, -90.42), "Frame.006", (("Value", "Evaluate at Index.010", "Value"), ("Value#1", "Evaluate at Index.003", "Value"), )),
            "Math.015": ("ShaderNodeMath", (446.91, -50.09), "Frame.007", (("Value", "Evaluate at Index.015", "Value"), ("Value#1", "Reroute.028", "Output"), )),
            "Math.016": ("ShaderNodeMath", (566.88, -74.85), "Frame.007", (("Value", "Math.015", "Value"), ("Value#1", "Math.017", "Value"), )),
            "Math.017": ("ShaderNodeMath", (441.05, -92.72), "Frame.007", (("Value", "Evaluate at Index.015", "Value"), ("Value#1", "Evaluate at Index.004", "Value"), )),
            "Math.018": ("ShaderNodeMath", (1416.93, -200.72), "Frame.008", (("Value", "Math.013", "Value"), ("Value#1", "Reroute.047", "Output"), )),
            "Math.019": ("ShaderNodeMath", (1592.31, -214.02), "Frame.008", (("Value", "Math.018", "Value"), ("Value#1", "Math.020", "Value"), )),
            "Math.020": ("ShaderNodeMath", (1416.53, -239.68), "Frame.008", (("Value", "Math.016", "Value"), ("Value#1", "Evaluate at Index", "Value"), )),
            "Points": ("GeometryNodePoints", (211.83, -43.52), "Frame.002", (("Count", "Integer Math.009", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (30.11, -55.99), "Frame.008", (("Geometry", "Capture Attribute.001", "Geometry"), ("Iterations", "Reroute.045", "Output"), ("N_(i,n)", "Capture Attribute.001", "Output"), ("N_(i,n-1)", "Capture Attribute.001", "Output"), ("N_(i,n-2)", "Capture Attribute.001", "Output"), ("N_(i,n-3)", "Capture Attribute.001", "Output"), ("N_(i,n-4)", "Capture Attribute.001", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (2389.13, -69.6), "Frame.008", (("Geometry", "Capture Attribute", "Geometry"), ("N_(i,n)", "Capture Attribute", "N_(i,n)"), ("N_(i,n-1)", "Switch", "Output"), ("N_(i,n-2)", "Switch.001", "Output"), ("N_(i,n-3)", "Switch.002", "Output"), ("N_(i,n-4)", "Switch.003", "Output"), )),
            "Reroute": ("NodeReroute", (348.6, -366.79), "Frame.008", (("Input", "Capture Attribute.001", "CP i"), )),
            "Reroute.001": ("NodeReroute", (375.84, -188.07), "Frame.002", (("Input", "Group.005", "Index U"), )),
            "Reroute.002": ("NodeReroute", (54.97, -146.16), "Frame.003", (("Input", "Reroute.042", "Output"), )),
            "Reroute.004": ("NodeReroute", (36.15, -134.96), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (35.68, -175.35), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (36.15, -216.68), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (69.04, -62.32), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (110.08, -61.01), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (35.21, -93.64), "Frame.001", ()),
            "Reroute.010": ("NodeReroute", (35.21, -158.21), "Frame", (("Input", "Capture Attribute.002", "Geometry"), )),
            "Reroute.011": ("NodeReroute", (152.12, -59.37), "Frame.001", ()),
            "Reroute.013": ("NodeReroute", (37.03, -41.06), "Frame.001", ()),
            "Reroute.015": ("NodeReroute", (62.6, -88.05), "Frame.002", (("Input", "Group Input", "CP Count"), )),
            "Reroute.016": ("NodeReroute", (35.21, -80.71), "Frame.002", (("Input", "Group Input", "t Count"), )),
            "Reroute.017": ("NodeReroute", (74.16, -359.75), "Frame.003", (("Input", "Reroute.039", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -41.06), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.019": ("NodeReroute", (1128.41, -140.75), None, (("Input", "Reroute.046", "Output"), )),
            "Reroute.020": ("NodeReroute", (1310.31, -123.18), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.021": ("NodeReroute", (613.03, -423.61), "Frame.008", (("Input", "Reroute.019", "Output"), )),
            "Reroute.022": ("NodeReroute", (98.2, -270.67), "Frame.001", ()),
            "Reroute.024": ("NodeReroute", (35.21, -163.08), "Frame.003", (("Input", "Reroute.044", "Output"), )),
            "Reroute.025": ("NodeReroute", (-275.92, -155.61), None, (("Input", "Group Input", "Knot"), )),
            "Reroute.026": ("NodeReroute", (35.21, -385.3), "Frame.003", (("Input", "Reroute.024", "Output"), )),
            "Reroute.027": ("NodeReroute", (54.97, -371.04), "Frame.003", (("Input", "Reroute.002", "Output"), )),
            "Reroute.028": ("NodeReroute", (794.58, -420.56), "Frame.008", (("Input", "Reroute.020", "Output"), )),
            "Reroute.029": ("NodeReroute", (194.6, -124.47), "Frame.006", (("Input", "Reroute.021", "Output"), )),
            "Reroute.030": ("NodeReroute", (256.4, -126.41), "Frame.007", (("Input", "Reroute.021", "Output"), )),
            "Reroute.031": ("NodeReroute", (74.16, -735.5), "Frame.003", (("Input", "Reroute.052", "Output"), )),
            "Reroute.032": ("NodeReroute", (375.53, -222.39), "Frame.002", (("Input", "Group.005", "Index V"), )),
            "Reroute.033": ("NodeReroute", (538.43, -101.38), None, (("Input", "Capture Attribute.001", "CP i"), )),
            "Reroute.034": ("NodeReroute", (35.21, -762.4), "Frame.003", (("Input", "Reroute.051", "Output"), )),
            "Reroute.035": ("NodeReroute", (54.97, -748.95), "Frame.003", (("Input", "Reroute.053", "Output"), )),
            "Reroute.036": ("NodeReroute", (124.89, -692.64), "Frame.003", (("Input", "Repeat Output", "N_(i,n-4)"), )),
            "Reroute.037": ("NodeReroute", (554.15, -123.31), None, (("Input", "Capture Attribute.001", "t"), )),
            "Reroute.038": ("NodeReroute", (3149.18, -129.63), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.039": ("NodeReroute", (74.16, -129.24), "Frame.003", (("Input", "Reroute.041", "Output"), )),
            "Reroute.040": ("NodeReroute", (1688.15, -113.1), "Frame.008", (("Input", "Repeat Input", "Iteration"), )),
            "Reroute.041": ("NodeReroute", (3719.13, -207.24), None, (("Input", "Capture Attribute.002", "CP i"), )),
            "Reroute.042": ("NodeReroute", (3699.94, -68.24), None, (("Input", "Reroute.048", "Output"), )),
            "Reroute.043": ("NodeReroute", (1492.66, -478.73), "Frame.008", (("Input", "Reroute.048", "Output"), )),
            "Reroute.044": ("NodeReroute", (3680.18, -229.78), None, (("Input", "Capture Attribute.002", "Knot"), )),
            "Reroute.045": ("NodeReroute", (500.52, -76.22), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.046": ("NodeReroute", (590.65, -141.41), None, (("Input", "Capture Attribute.001", "Knot"), )),
            "Reroute.047": ("NodeReroute", (1132.81, -181.48), "Frame.008", (("Input", "Repeat Input", "N_(i,n)"), )),
            "Reroute.048": ("NodeReroute", (1996.92, -69.89), None, (("Input", "Reroute.045", "Output"), )),
            "Reroute.049": ("NodeReroute", (1791.29, -491.76), "Frame.008", (("Input", "Reroute.040", "Output"), )),
            "Reroute.050": ("NodeReroute", (3150.41, -93.92), None, (("Input", "Reroute.033", "Output"), )),
            "Reroute.051": ("NodeReroute", (35.21, -559.08), "Frame.003", (("Input", "Reroute.026", "Output"), )),
            "Reroute.052": ("NodeReroute", (74.16, -536.59), "Frame.003", (("Input", "Reroute.017", "Output"), )),
            "Reroute.053": ("NodeReroute", (54.97, -548.12), "Frame.003", (("Input", "Reroute.027", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (288.96, -262.04), "Frame", (("Geometry", "Reroute.010", "Output"), ("Index", "Index", "Index"), ("Value", "Group", "N'_(i,p)"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (288.96, -493.71), "Frame", (("Geometry", "Reroute.010", "Output"), ("Index", "Index.001", "Index"), ("Value", "Group.002", "N'_(i,p)"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (454.38, 434.44), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Index", "Index.007", "Index"), ("Value", "Capture Attribute.001", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (288.96, -30.38), "Frame", (("Geometry", "Reroute.010", "Output"), ("Index", "Index.005", "Index"), ("Value", "Repeat Output", "N_(i,n)"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (288.96, -725.38), "Frame", (("Geometry", "Reroute.010", "Output"), ("Index", "Index.004", "Index"), ("Value", "Group.007", "N'_(i,p)"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (288.96, -957.04), "Frame", (("Geometry", "Reroute.010", "Output"), ("Index", "Index.006", "Index"), ("Value", "Group.012", "N'_(i,p)"), )),
            "Switch": ("GeometryNodeSwitch", (2160.85, -160.45), "Frame.008", (("False", "Capture Attribute", "N_(i,n)"), ("Switch", "Compare", "Result"), ("True", "Repeat Input", "N_(i,n-1)"), )),
            "Switch.001": ("GeometryNodeSwitch", (2158.72, -330.48), "Frame.008", (("False", "Capture Attribute", "N_(i,n)"), ("Switch", "Compare.003", "Result"), ("True", "Repeat Input", "N_(i,n-2)"), )),
            "Switch.002": ("GeometryNodeSwitch", (2168.62, -497.69), "Frame.008", (("False", "Capture Attribute", "N_(i,n)"), ("Switch", "Compare.004", "Result"), ("True", "Repeat Input", "N_(i,n-3)"), )),
            "Switch.003": ("GeometryNodeSwitch", (2169.69, -656.0), "Frame.008", (("False", "Capture Attribute", "N_(i,n)"), ("Switch", "Compare.005", "Result"), ("True", "Repeat Input", "N_(i,n-4)"), )),
            "Viewer": ("GeometryNodeViewer", (872.55, 599.75), None, ()),
        }