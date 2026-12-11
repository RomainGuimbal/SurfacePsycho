from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNURBSDerivativesBasisUpTo5th import SPNURBSDerivativesBasisUpTo5th
from nodebpy_lib.evaluate.SPEvaluateNURBSAW import SPEvaluateNURBSAW


class SPBSplineDerivatives(CustomGeometryGroup):
    _name = "SP - B-spline Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_b_spline_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        bezier_cp = tree.inputs.geometry("Bezier CP")
        degree = tree.inputs.integer("Degree", 0)
        knot = tree.inputs.float("Knot", 0.0)
        parameter = tree.inputs.float("Parameter", 0.0)
        point_count = tree.inputs.integer("Point Count", 0)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        min_parameter = tree.inputs.float("Min Parameter", 0.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0)
        position = tree.outputs.vector("Position")
        tangent = tree.outputs.vector("Tangent")
        acceleration = tree.outputs.vector("Acceleration")
        jerk = tree.outputs.vector("Jerk")
        snap = tree.outputs.vector("Snap")

        sp_nurbs_derivatives_basis_up_to_5th = SPNURBSDerivativesBasisUpTo5th(CP=bezier_cp, Degree=degree, Knot=knot, Resolution=(point_count - 1).props(hide=True), Clamped=clamped, Cyclic=cyclic, **{"Use Custom t": True, "Custom t": parameter, "Min Parameter": min_parameter, "Max Parameter": max_parameter}).props(width=240.56)
        with g.Frame():
            sp_evaluate_nurbs_a_w = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        with g.Frame("'"):
            sp_evaluate_nurbs_a_w_1 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        with g.Frame("''"):
            sp_evaluate_nurbs_a_w_2 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        with g.Frame("'''"):
            sp_evaluate_nurbs_a_w_3 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        with g.Frame("''''"):
            sp_evaluate_nurbs_a_w_4 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        reroute = g.Reroute(input=sp_evaluate_nurbs_a_w.o.w).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.w).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_evaluate_nurbs_a_w_2.o.w).props(width=19.0)
        reroute_6 = g.Reroute(input=sp_evaluate_nurbs_a_w_3.o.w).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=sp_evaluate_nurbs_a_w)
        vector = capture.items.vector((sp_evaluate_nurbs_a_w.o.a / sp_evaluate_nurbs_a_w.o.w).props(hide=True), "Vector")
        reroute_11 = g.Reroute(input=vector.output).props(width=19.0)
        reroute_12 = g.Reroute(input=capture.o.geometry).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute_12, reroute_11, g.Index())
        with g.Frame("First deriv"):
            vector_math = (sp_evaluate_nurbs_a_w_1.o.a - (reroute_13.o.output * sp_evaluate_nurbs_a_w_1.o.w).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            reroute_17 = g.Reroute(input=(vector_math / reroute).props(width=100.0, hide=True)).props(label="C'", width=19.0)
        capture_1 = g.CaptureAttribute.point(geometry=reroute_12)
        vector_1 = capture_1.items.vector(reroute_17, "Vector")
        reroute_18 = g.Reroute(input=capture_1.o.geometry).props(width=19.0)
        reroute_19 = g.Reroute(input=vector_1.output).props(width=19.0)
        with g.Frame("Second deriv"):
            vector_math_1 = (reroute_19.o.output * (reroute_2.o.output * 2.0).props(label="*2", hide=True)).props(hide=True)
            vector_math_2 = (vector_math_1 + (reroute_14.o.output * sp_evaluate_nurbs_a_w_2.o.w).props(hide=True)).props(hide=True)
            vector_math_3 = ((sp_evaluate_nurbs_a_w_2.o.a - vector_math_2).props(hide=True) / reroute_1).props(hide=True)
            reroute_20 = g.Reroute(input=vector_math_3).props(label="C''", width=19.0)
        sample_index_1 = g.SampleIndex.point.vector(reroute_18, vector_1.output, g.Index())
        capture_2 = g.CaptureAttribute.point(geometry=reroute_18)
        vector_2 = capture_2.items.vector(reroute_20, "Vector")
        reroute_21 = g.Reroute(input=capture_2.o.geometry).props(width=19.0)
        reroute_22 = g.Reroute(input=vector_2.output).props(width=19.0)
        with g.Frame("Third deriv"):
            vector_math_4 = (reroute_22.o.output * (reroute_3.o.output * 3.0).props(label="*3", hide=True)).props(hide=True)
            vector_math_5 = (reroute_19.o.output * (reroute_5.o.output * 3.0).props(label="*3", hide=True)).props(hide=True)
            vector_math_6 = ((vector_math_4 + vector_math_5).props(hide=True) + (reroute_15.o.output * reroute_6).props(hide=True)).props(hide=True)
            vector_math_7 = ((sp_evaluate_nurbs_a_w_3.o.a - vector_math_6).props(hide=True) / reroute_4).props(hide=True)
            reroute_23 = g.Reroute(input=vector_math_7).props(label="C'''", width=19.0)
        sample_index_2 = g.SampleIndex.point.vector(reroute_21, vector_2.output, g.Index())
        capture_3 = g.CaptureAttribute.point(geometry=reroute_21)
        vector_3 = capture_3.items.vector(reroute_23, "Vector")
        with g.Frame("Third deriv"):
            vector_math_8 = (reroute_19.o.output * (reroute_10.o.output * 4.0).props(label="*4", hide=True)).props(hide=True)
            vector_math_9 = (vector_3.output * (reroute_8.o.output * 3.0).props(label="*3", hide=True)).props(hide=True)
            vector_math_10 = (vector_math_8 + (reroute_16.o.output * sp_evaluate_nurbs_a_w_4.o.w).props(hide=True)).props(hide=True)
            vector_math_11 = (reroute_22.o.output * (reroute_7.o.output * 6.0).props(label="*6", hide=True)).props(hide=True)
            vector_math_12 = (sp_evaluate_nurbs_a_w_4.o.a - ((vector_math_9 + vector_math_11).props(hide=True) + vector_math_10).props(hide=True)).props(hide=True)
            vector_math_13 = (vector_math_12 / reroute_9).props(hide=True)
        reroute_24 = g.Reroute(input=capture_3.o.geometry).props(width=19.0)
        sample_index_3 = g.SampleIndex.point.vector(reroute_24, vector_3.output, g.Index())
        sample_index_4 = g.SampleIndex.point.vector(reroute_24, vector_math_13, g.Index())

        sample_index >> position
        sample_index_1 >> tangent
        sample_index_2 >> acceleration
        sample_index_3 >> jerk
        sample_index_4 >> snap