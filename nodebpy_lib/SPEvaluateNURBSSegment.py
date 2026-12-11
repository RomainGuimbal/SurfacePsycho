from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPPrepareNURBSCurveEval import SPPrepareNURBSCurveEval
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class SPEvaluateNURBSSegment(CustomGeometryGroup):
    _name = "SP - Evaluate NURBS Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_evaluate_nurbs_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        resolution = tree.inputs.integer("Resolution", 0)
        degree = tree.inputs.integer("Degree", 1, min_value=1)
        knot = tree.inputs.float("Knot", 1.0)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t = tree.inputs.float("Custom t", 0.0)
        min_parameter = tree.inputs.float("Min Parameter", 0.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0)
        geometry = tree.outputs.geometry("Geometry")

        sp_prepare_nurbs_curve_eval = SPPrepareNURBSCurveEval(**{"Control Geom": control_geom}, Resolution=resolution, Degree=degree, Clamped=clamped, Cyclic=cyclic, **{"Use Custom t": use_custom_t, "Custom t": custom_t, "Min Parameter": min_parameter, "Max Parameter": max_parameter}).props(width=242.65)
        sp_b_spline_basis = SPBSplineBasis(Degree=degree, **{"CP Count": sp_prepare_nurbs_curve_eval.o.virtual_cp_count, "t Count": sp_prepare_nurbs_curve_eval.o.t_count}, t=sp_prepare_nurbs_curve_eval.o.t, Knot=knot, **{"Max Parameter": max_parameter}).props(width=224.31)
        with g.Frame("Weights"):
            named_attribute = g.NamedAttribute.float("Weight")
            boolean_math = (g.Compare.float.not_equal(named_attribute.o.attribute, 0.0, 0.0).props(hide=True).o.result & named_attribute.o.exists).props(hide=True)
            sample_index = g.SampleIndex.point.float(control_geom, boolean_math.switch.float(1.0, named_attribute.o.attribute), sp_prepare_nurbs_curve_eval.o.cp_index)
        with g.Frame("structure"):
            _reroute = g.Reroute().props(label="UV Point 1", width=19.0)
            _reroute_1 = g.Reroute().props(label="UV Point 2", width=19.0)
            _reroute_2 = g.Reroute().props(label="Cp1", width=19.0)
            _reroute_3 = g.Reroute().props(label="Cp1", width=19.0)
            _reroute_4 = g.Reroute().props(label="Cp2", width=19.0)
            _reroute_5 = g.Reroute().props(label="Cp2", width=19.0)
            _reroute_6 = g.Reroute().props(label="Cp3", width=19.0)
            _reroute_7 = g.Reroute().props(label="Cp3", width=19.0)
            _reroute_8 = g.Reroute().props(width=19.0)
        reroute_9 = g.Reroute(input=sp_prepare_nurbs_curve_eval.o.virtual_cp_count).props(width=19.0)
        points = g.Points((reroute_9.o.output * sp_prepare_nurbs_curve_eval.o.t_count).props(hide=True)).props(hide=True)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": g.Reroute(input=sp_prepare_nurbs_curve_eval.o.t_count).props(width=19.0), "n (col count)": g.Reroute(input=sp_prepare_nurbs_curve_eval.o.virtual_cp_count).props(width=19.0)}, Matrix=sp_b_spline_basis).props(width=216.17)
        (
            SPEvaluateNURBS(**{"Control Geom": g.Reroute(input=control_geom).props(width=19.0), "CP Count": reroute_9, "CP Index": sp_prepare_nurbs_curve_eval.o.cp_index, "t Index": sp_prepare_nurbs_curve_eval.o.t_index, "Parametric Space Geom": sp_prepare_nurbs_curve_eval.o.parametric_space_support, "Basis support": points}, Basis=(sp_b_spline_basis.o.matrix_t_count_cp_count * sample_index).props(hide=True)).props(width=300.27)
            >> geometry
        )