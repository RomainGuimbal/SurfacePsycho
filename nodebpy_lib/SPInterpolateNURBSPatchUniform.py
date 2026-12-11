from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateInterpolatedPatchSingleDirection import SPEvaluateInterpolatedPatchSingleDirection
from nodebpy_lib.SPInvertCentrosymmetricMatrixList import SPInvertCentrosymmetricMatrixList
from nodebpy_lib.SPInvertMatrixLUGaussianEliminationList import SPInvertMatrixLUGaussianEliminationList
from nodebpy_lib.SPParameterRangeFromKnotALT import SPParameterRangeFromKnotALT
from nodebpy_lib.SPSetNURBSAttributes import SPSetNURBSAttributes
from nodebpy_lib.SPWrapBasisMatrix import SPWrapBasisMatrix
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.SPVirtualCPCount import SPVirtualCPCount
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPInterpolateNURBSPatchUniform(CustomGeometryGroup):
    _name = "SP - Interpolate NURBS Patch Uniform"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Evaluate NURBS at input UV points", "default_group_node_width": 240, "node_tool_idname": "geometry.sp_interpolate_nurbs_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        max_u = tree.inputs.float("Max U", 0.0, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        max_v = tree.inputs.float("Max V", 0.0, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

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
        reroute_9 = g.Reroute(input=knot_u).props(width=19.0)
        reroute_10 = g.Reroute(input=knot_v).props(width=19.0)
        reroute_11 = g.Reroute(input=max_v).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=max_u).props(width=19.0)
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
        degree_u = separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        degree_v = separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        clamped_u = separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        clamped_v = separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        cyclic_u = separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        cyclic_v = separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        reroute_15 = g.Reroute(input=grid.output).props(width=19.0)
        reroute_16 = g.Reroute(input=g.Reroute(input=reroute_15.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=cyclic_v.output).props(width=19.0)
        reroute_18 = g.Reroute(input=clamped_v.output).props(width=19.0)
        reroute_19 = g.Reroute(input=clamped_u.output).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=cyclic_u.output).props(width=19.0)
        reroute_23 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        reroute_27 = g.Reroute(input=v_count.output).props(width=19.0)
        reroute_28 = g.Reroute(input=u_count.output).props(width=19.0)
        reroute_29 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
        reroute_30 = g.Reroute(input=degree_v.output).props(label="Degree V", width=19.0)
        reroute_31 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
        reroute_32 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
        reroute_33 = g.Reroute(input=g.Reroute(input=reroute_31.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_34 = g.Reroute(input=reroute_33.o.output).props(width=19.0)
        reroute_35 = g.Reroute(input=reroute_27.o.output).props(label="V Count", width=19.0)
        reroute_36 = g.Reroute(input=reroute_28.o.output).props(label="U Count", width=19.0)
        reroute_37 = g.Reroute(input=degree_u.output).props(label="Degree U", width=19.0)
        with g.Frame("Virtual CP Count"):
            sp_virtual_cp_count = SPVirtualCPCount(**{"CP Count": reroute_35}, Degree=reroute_30, Clamped=reroute_18, Cyclic=reroute_17).props(width=201.11)
            reroute_38 = g.Reroute(input=sp_virtual_cp_count.o.virtual_cp_count).props(label="Virtual V Count", width=19.0)
            sp_virtual_cp_count_1 = SPVirtualCPCount(**{"CP Count": reroute_36}, Degree=reroute_37, Clamped=reroute_19, Cyclic=reroute_22).props(width=201.11)
            reroute_39 = g.Reroute(input=sp_virtual_cp_count_1.o.virtual_cp_count).props(label="Virtual U Count", width=19.0)
        reroute_40 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
        reroute_41 = g.Reroute(input=reroute_40.o.output).props(width=19.0)
        reroute_42 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
        reroute_43 = g.Reroute(input=reroute_42.o.output).props(width=19.0)
        reroute_44 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
        reroute_45 = g.Reroute(input=reroute_44.o.output).props(width=19.0)
        reroute_46 = g.Reroute(input=reroute_44.o.output).props(width=19.0)
        reroute_47 = g.Reroute(input=reroute_46.o.output).props(width=19.0)
        reroute_48 = g.Reroute(input=reroute_46.o.output).props(width=19.0)
        reroute_49 = g.Reroute(input=reroute_47.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": (reroute_39.o.output * reroute_38).props(width=100.0, hide=True)})
        reroute_50 = g.Reroute(input=reroute_39.o.output).props(width=19.0)
        with g.Frame("t"):
            index = g.Index().props(width=100.0, hide=True)
            reroute_51 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            integer_math = g.IntegerMath.subtract(reroute_27, (~cyclic_v.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            integer_math_1 = g.IntegerMath.subtract(reroute_28, (~cyclic_u.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            sp_parameter_range_from_knot_alt = SPParameterRangeFromKnotALT(t=(index.o.index / integer_math_1).props(width=100.0, hide=True), **{"Knot Support": reroute_51}, Knot=g.Reroute(input=reroute_9.o.output).props(width=19.0), Degree=g.Reroute(input=reroute_45.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=reroute_50.o.output).props(width=19.0)}).props(width=197.36)
            sp_parameter_range_from_knot_alt_1 = SPParameterRangeFromKnotALT(t=(index.o.index / integer_math).props(width=100.0, hide=True), **{"Knot Support": reroute_51}, Knot=g.Reroute(input=reroute_10.o.output).props(width=19.0), Degree=g.Reroute(input=reroute_32.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=reroute_40.o.output).props(width=19.0)}).props(width=200.0)
        reroute_52 = g.Reroute(input=reroute_50.o.output).props(width=19.0)
        reroute_53 = g.Reroute(input=reroute_52.o.output).props(width=19.0)
        reroute_54 = g.Reroute(input=reroute_53.o.output).props(width=19.0)
        reroute_55 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
        reroute_56 = g.Reroute(input=reroute_55.o.output).props(width=19.0)
        reroute_57 = g.Reroute(input=reroute_55.o.output).props(width=19.0)
        reroute_58 = g.Reroute(input=reroute_57.o.output).props(width=19.0)
        reroute_59 = g.Reroute(input=reroute_35.o.output).props(width=19.0)
        reroute_60 = g.Reroute(input=reroute_59.o.output).props(width=19.0)
        with g.Frame("Index periodic U"):
            sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": reroute_39}, Index=sp_grid_coordinates.o.index_u)
            reroute_61 = g.Reroute(input=g.Reroute(input=reroute_56.o.output).props(width=19.0).o.output).props(width=19.0)
            integer_math_2 = g.IntegerMath.multiply((sp_grid_coordinates_1.o.index_u >= reroute_61).props(hide=True), reroute_61).props(width=100.0, hide=True)
            reroute_62 = g.Reroute(input=reroute_60.o.output).props(width=19.0)
            reroute_63 = g.Reroute(input=reroute_62.o.output).props(width=19.0)
            integer_math_3 = (reroute_63.o.output - (reroute_62.o.output - 1).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            _reroute_64 = g.Reroute(input=reroute_63.o.output).props(width=19.0)
            switch = g.Reroute(input=reroute_26.o.output).props(width=19.0).o.output.switch.integer(g.Reroute(input=reroute_48.o.output).props(width=19.0), integer_math_3).props(hide=True)
            integer_math_4 = (g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0).o.output - (sp_grid_coordinates_1.o.index_v * switch).props(hide=True)).props(width=100.0, hide=True)
            integer_math_5 = (integer_math_4 - integer_math_2).props(width=100.0, hide=True)
        with g.Frame("Index periodic V"):
            integer_math_6 = sp_grid_coordinates.o.index_u % (reroute_56.o.output * reroute_60).props(width=100.0, hide=True)
        reroute_65 = g.Reroute(input=reroute_59.o.output).props(width=19.0)
        with g.Frame("t count"):
            integer_math_7 = g.IntegerMath(value=(~reroute_23.o.output).props(hide=True), value_001=reroute_57).props(hide=True)
            integer_math_8 = g.IntegerMath(value=(~reroute_20.o.output).props(hide=True), value_001=reroute_65).props(hide=True)
        with g.Frame():
            sp_b_spline_basis = SPBSplineBasis(Degree=g.Reroute(input=reroute_47.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=reroute_52.o.output).props(width=19.0), "t Count": g.Reroute(input=integer_math_7.o.value).props(width=19.0)}, t=g.Reroute(input=sp_parameter_range_from_knot_alt.o.t).props(width=19.0), Knot=g.Reroute(input=reroute_13.o.output).props(width=19.0), **{"Max Parameter": g.Reroute(input=reroute_14.o.output).props(width=19.0)}).props(width=243.14)
            sp_b_spline_basis_1 = SPBSplineBasis(Degree=g.Reroute(input=reroute_33.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=reroute_41.o.output).props(width=19.0), "t Count": g.Reroute(input=integer_math_8.o.value).props(width=19.0)}, t=g.Reroute(input=sp_parameter_range_from_knot_alt_1.o.t).props(width=19.0), Knot=g.Reroute(input=reroute_12.o.output).props(width=19.0), **{"Max Parameter": g.Reroute(input=reroute_11.o.output).props(width=19.0)}).props(width=238.31)
        reroute_66 = g.Reroute(input=integer_math_7.o.value).props(width=19.0)
        reroute_67 = g.Reroute(input=reroute_66.o.output).props(width=19.0)
        reroute_68 = g.Reroute(input=reroute_65.o.output).props(width=19.0)
        reroute_69 = g.Reroute(input=integer_math_8.o.value).props(width=19.0)
        with g.Frame("Wrap basis"):
            reroute_70 = g.Reroute(input=g.Reroute(input=reroute_42.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_71 = g.Reroute(input=g.Reroute(input=reroute_53.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_72 = g.Reroute(input=reroute_66.o.output).props(width=19.0)
            points = g.Points((reroute_72.o.output * reroute_71).props(hide=True)).props(width=126.38, hide=True)
            reroute_73 = g.Reroute(input=reroute_69.o.output).props(width=19.0)
            points_1 = g.Points((reroute_73.o.output * reroute_70).props(hide=True)).props(width=130.19, hide=True)
            capture = g.CaptureAttribute.point(geometry=points)
            matrix_t_count_cp_count = capture.items.float(sp_b_spline_basis, "Matrix (t_count*CP_count)")
            sp_wrap_basis_matrix = SPWrapBasisMatrix(**{"virtual cp count": g.Reroute(input=reroute_54.o.output).props(width=19.0), "cp count": g.Reroute(input=reroute_58.o.output).props(width=19.0)}, Degree=g.Reroute(input=reroute_49.o.output).props(width=19.0), **{"basis support": capture.o.geometry}, Basis=matrix_t_count_cp_count.output).props(width=216.92)
            capture_1 = g.CaptureAttribute.point(geometry=points_1)
            matrix_t_count_cp_count_1 = capture_1.items.float(sp_b_spline_basis_1, "Matrix (t_count*CP_count)")
            sp_wrap_basis_matrix_1 = SPWrapBasisMatrix(**{"virtual cp count": g.Reroute(input=reroute_43.o.output).props(width=19.0), "cp count": g.Reroute(input=reroute_68.o.output).props(width=19.0)}, Degree=g.Reroute(input=reroute_34.o.output).props(width=19.0), **{"basis support": capture_1.o.geometry}, Basis=matrix_t_count_cp_count_1.output).props(width=216.92)
            switch_1 = g.Reroute(input=reroute_29.o.output).props(width=19.0).o.output.switch.float(sp_b_spline_basis_1, sp_wrap_basis_matrix_1.o.basis)
            switch_2 = g.Reroute(input=reroute_25.o.output).props(width=19.0).o.output.switch.float(sp_b_spline_basis, sp_wrap_basis_matrix.o.basis)
        reroute_74 = g.Reroute(input=reroute_69.o.output).props(width=19.0)
        sp_set_nurbs_attributes = SPSetNURBSAttributes(**{"CP Grid": reroute_16, "Degree U": g.Reroute(input=reroute_49.o.output).props(width=19.0), "Degree V": g.Reroute(input=reroute_34.o.output).props(width=19.0), "Clamped U": g.Reroute(input=reroute_26.o.output).props(width=19.0), "Clamped V": g.Reroute(input=reroute_18.o.output).props(width=19.0), "Cyclic U": g.Reroute(input=reroute_24.o.output).props(width=19.0), "Cyclic V": g.Reroute(input=reroute_21.o.output).props(width=19.0)}).props(width=287.72)
        with g.Frame():
            index_1 = g.Index()
            boolean_math = (~g.Reroute(input=reroute_25.o.output).props(width=19.0).o.output).props(hide=True)
            reroute_75 = g.Reroute(input=reroute_58.o.output).props(width=19.0)
            reroute_76 = g.Reroute(input=g.Reroute(input=reroute_75.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_77 = g.Reroute(input=reroute_76.o.output).props(width=19.0)
            reroute_78 = g.Reroute(input=reroute_76.o.output).props(width=19.0)
            reroute_79 = g.Reroute(input=reroute_68.o.output).props(width=19.0)
            reroute_80 = g.Reroute(input=g.Reroute(input=reroute_79.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_81 = g.Reroute(input=reroute_80.o.output).props(width=19.0)
            sp_switch_u_and_v = SPSwitchUAndV(**{"U Count": reroute_77, "V Count": reroute_81}).props(width=159.96, hide=True)
            reroute_82 = g.Reroute(input=reroute_80.o.output).props(width=19.0)
            sp_switch_u_and_v_1 = SPSwitchUAndV(**{"U Count": reroute_82, "V Count": reroute_78}).props(width=157.57, hide=True)
            reroute_83 = g.Reroute(input=reroute_79.o.output).props(width=19.0)
            reroute_84 = g.Reroute(input=sp_set_nurbs_attributes.o.cp_grid).props(width=19.0)
            reroute_85 = g.Reroute(input=reroute_84.o.output).props(width=19.0)
            reroute_86 = g.Reroute(input=reroute_75.o.output).props(width=19.0)
            field_to_list = g.FieldToList(count=(reroute_83.o.output * reroute_83).props(hide=True), items={"Value": switch_1})
            sp_invert_centrosymmetric_matrix_list = SPInvertCentrosymmetricMatrixList(Size=reroute_83, Matrix=field_to_list, Pivot=False).props(width=313.13, warning_propagation="NONE")
            sp_invert_matrix_lu_gaussian_elimination_list = SPInvertMatrixLUGaussianEliminationList(Size=reroute_83, Matrix=field_to_list, **{"Already sorted for pivot": True}, Pivot=False).props(width=313.13, warning_propagation="NONE")
            field_to_list_1 = g.FieldToList(count=(reroute_86.o.output * reroute_86).props(hide=True), items={"Value": switch_2})
            sp_invert_centrosymmetric_matrix_list_1 = SPInvertCentrosymmetricMatrixList(Size=reroute_86, Matrix=field_to_list_1, Pivot=False).props(width=313.13, warning_propagation="NONE")
            sp_invert_matrix_lu_gaussian_elimination_list_1 = SPInvertMatrixLUGaussianEliminationList(Size=reroute_86, Matrix=field_to_list_1, **{"Already sorted for pivot": True}, Pivot=False).props(width=313.13, warning_propagation="NONE")
            switch_3 = (~g.Reroute(input=reroute_29.o.output).props(width=19.0).o.output).props(hide=True).switch.float(sp_invert_matrix_lu_gaussian_elimination_list, sp_invert_centrosymmetric_matrix_list)
            get_list_item = switch_3[index_1]
            switch_4 = boolean_math.switch.float(sp_invert_matrix_lu_gaussian_elimination_list_1, sp_invert_centrosymmetric_matrix_list_1)
            get_list_item_1 = switch_4[index_1]
            sp_evaluate_interpolated_patch_single_direction = SPEvaluateInterpolatedPatchSingleDirection(**{"Sample Grid": reroute_84}, Position=g.Position().props(width=100.0, hide=True), Value=get_list_item_1, **{"Interpolation Direction Count": reroute_78, "Other Direction Count": reroute_82}).props(width=300.0)
            evaluate_at_index = sp_evaluate_interpolated_patch_single_direction.o.value.point.at(sp_switch_u_and_v_1.o.index)
            sp_evaluate_interpolated_patch_single_direction_1 = SPEvaluateInterpolatedPatchSingleDirection(**{"Sample Grid": reroute_85}, Position=evaluate_at_index, Value=get_list_item, **{"Interpolation Direction Count": reroute_81, "Other Direction Count": reroute_77}).props(width=300.0)
            evaluate_at_index_1 = sp_evaluate_interpolated_patch_single_direction_1.o.value.point.at(sp_switch_u_and_v.o.index)
            (
                g.Reroute(input=reroute_85.o.output).props(width=19.0)
                >> g.SetPosition(position=evaluate_at_index_1)
                >> geometry
            )
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_73, "n (col count)": reroute_70}, Matrix=sp_b_spline_basis_1)
        _sp_matrix_viewer_1 = SPMatrixViewer(**{"m (row count)": reroute_72, "n (col count)": reroute_71}, Matrix=sp_b_spline_basis)
        _sp_matrix_viewer_2 = SPMatrixViewer(**{"m (row count)": reroute_69, "n (col count)": reroute_69}, Matrix=switch_1)
        _sp_matrix_viewer_3 = SPMatrixViewer(**{"m (row count)": reroute_74, "n (col count)": reroute_74}, Matrix=get_list_item)
        switch_5 = reroute_21.o.output.switch.integer(reroute_24.o.output.switch.integer(sp_grid_coordinates.o.index_u, integer_math_5), integer_math_6)
        with g.Frame("Weights"):
            named_attribute = g.NamedAttribute.float("Weight")
            sample_index = g.SampleIndex.point.float(reroute_16, named_attribute.o.exists.switch.float(1.0, named_attribute.o.attribute), switch_5)
        _math_1 = (sp_b_spline_basis.o.matrix_t_count_cp_count * sample_index).props(width=126.46, hide=True)
        _sp_matrix_viewer_4 = SPMatrixViewer(**{"m (row count)": reroute_67, "n (col count)": reroute_67}, Matrix=get_list_item_1)
        _viewer = g.Viewer(1)
        viewer_1 = g.Viewer()
        viewer_1.items.boolean(boolean_math, "Boolean")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (30.26, -91.32), "Frame.005", (("Boolean", "Reroute.061", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (30.21, -335.65), "Frame.004", (("Boolean", "Separate Bundle.001", "Cyclic V"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (33.19, -297.29), "Frame.004", (("Boolean", "Separate Bundle.001", "Cyclic U"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (31.51, -40.06), "Frame.005", (("Boolean", "Reroute.071", "Output"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (554.78, -529.78), "Frame", (("Boolean", "Reroute.131", "Output"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (547.15, -103.36), "Frame", (("Boolean", "Reroute.091", "Output"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (555.78, -647.44), "Frame.010", (("Geometry", "Points", "Points"), ("Matrix (t_count*CP_count)", "Group.006", "Matrix (t_count*CP_count)"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (566.52, -315.37), "Frame.010", (("Geometry", "Points.001", "Points"), ("Matrix (t_count*CP_count)", "Group.007", "Matrix (t_count*CP_count)"), )),
            "Compare.001": ("FunctionNodeCompare", (749.19, -235.84), "Frame.008", (("A", "Group.008", "Index U"), ("B", "Reroute.078", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (1562.28, -187.59), "Frame", (("Index", "Group.022", "Index"), ("Value", "Group.015", "Value"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (2135.42, -302.2), "Frame", (("Index", "Group.024", "Index"), ("Value", "Group.023", "Value"), )),
            "Field to List.002": ("GeometryNodeFieldToList", (206.74, -648.9), "Frame", (("Count", "Integer Math.002", "Value"), ("Value", "Switch.002", "Output"), )),
            "Field to List.004": ("GeometryNodeFieldToList", (199.11, -222.48), "Frame", (("Count", "Integer Math.013", "Value"), ("Value", "Switch.004", "Output"), )),
            "Frame": ("NodeFrame", (91.32, -32.58), None, ()),
            "Frame.001": ("NodeFrame", (80.29, -1044.58), None, ()),
            "Frame.002": ("NodeFrame", (-95.29, 1168.45), None, ()),
            "Frame.004": ("NodeFrame", (-2908.59, -523.97), None, ()),
            "Frame.005": ("NodeFrame", (-2382.88, 585.88), None, ()),
            "Frame.006": ("NodeFrame", (-1905.7, -372.58), None, ()),
            "Frame.007": ("NodeFrame", (-3134.12, 1368.56), None, ()),
            "Frame.008": ("NodeFrame", (-2389.97, 1599.92), None, ()),
            "Frame.009": ("NodeFrame", (-1712.12, 1017.56), None, ()),
            "Frame.010": ("NodeFrame", (-1238.97, -204.85), None, ()),
            "Get List Item.002": ("GeometryNodeListGetItem", (946.02, -450.34), "Frame", (("Index", "Index.002", "Index"), ("List", "Switch.005", "Output"), )),
            "Get List Item.003": ("GeometryNodeListGetItem", (922.29, -238.39), "Frame", (("Index", "Index.002", "Index"), ("List", "Switch.007", "Output"), )),
            "Group": ("GeometryNodeGroup", (30.05, -36.18), "Frame.007", (("CP Count", "Reroute.107", "Output"), ("Clamped", "Reroute.060", "Output"), ("Cyclic", "Reroute.083", "Output"), ("Degree", "Reroute.108", "Output"), )),
            "Group Input": ("NodeGroupInput", (-4395.89, -309.85), None, ()),
            "Group Output": ("NodeGroupOutput", (3305.09, -168.73), None, (("Geometry", "Set Position.002", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (546.26, -48.56), "Frame.004", (("CP Count", "Reroute.116", "Output"), ("Degree", "Reroute.115", "Output"), ("Knot", "Reroute.009", "Output"), ("Knot Support", "Reroute.052", "Output"), ("t", "Math.001", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (546.33, -288.59), "Frame.004", (("CP Count", "Reroute.114", "Output"), ("Degree", "Reroute.117", "Output"), ("Knot", "Reroute.031", "Output"), ("Knot Support", "Reroute.052", "Output"), ("t", "Math.002", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (36.89, -242.29), "Frame.007", (("CP Count", "Reroute.104", "Output"), ("Clamped", "Reroute.055", "Output"), ("Cyclic", "Reroute.046", "Output"), ("Degree", "Reroute.103", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (266.32, -264.63), "Frame.006", (("CP Count", "Reroute.023", "Output"), ("Degree", "Reroute.095", "Output"), ("Knot", "Reroute.018", "Output"), ("Max Parameter", "Reroute.062", "Output"), ("t", "Reroute.020", "Output"), ("t Count", "Reroute.057", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (260.43, -48.73), "Frame.006", (("CP Count", "Reroute.074", "Output"), ("Degree", "Reroute.096", "Output"), ("Knot", "Reroute.019", "Output"), ("Max Parameter", "Reroute.121", "Output"), ("t", "Reroute.017", "Output"), ("t Count", "Reroute.015", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (472.94, -36.13), "Frame.008", (("Index", "Group.010", "Index U"), ("U Count", "Reroute.101", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (768.84, -518.97), "Frame.010", (("Basis", "Capture Attribute", "Matrix (t_count*CP_count)"), ("Degree", "Reroute.112", "Output"), ("basis support", "Capture Attribute", "Geometry"), ("cp count", "Reroute.100", "Output"), ("virtual cp count", "Reroute.054", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-2091.18, 1115.19), None, (("U Count", "Integer Math.006", "Value"), )),
            "Group.011": ("GeometryNodeGroup", (778.09, -189.46), "Frame.010", (("Basis", "Capture Attribute.001", "Matrix (t_count*CP_count)"), ("Degree", "Reroute.105", "Output"), ("basis support", "Capture Attribute.001", "Geometry"), ("cp count", "Reroute.102", "Output"), ("virtual cp count", "Reroute.053", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (-470.98, 746.9), None, (("CP Grid", "Reroute.027", "Output"), ("Clamped U", "Reroute.129", "Output"), ("Clamped V", "Reroute.128", "Output"), ("Cyclic U", "Reroute.126", "Output"), ("Cyclic V", "Reroute.125", "Output"), ("Degree U", "Reroute.124", "Output"), ("Degree V", "Reroute.127", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (1221.87, -80.23), "Frame", (("Interpolation Direction Count", "Reroute.036", "Output"), ("Other Direction Count", "Reroute.038", "Output"), ("Position", "Position.002", "Position"), ("Sample Grid", "Reroute.029", "Output"), ("Value", "Get List Item.003", "Value"), )),
            "Group.022": ("GeometryNodeGroup", (1332.93, -298.42), "Frame", (("U Count", "Reroute.038", "Output"), ("V Count", "Reroute.036", "Output"), )),
            "Group.023": ("GeometryNodeGroup", (1761.31, -225.81), "Frame", (("Interpolation Direction Count", "Reroute.034", "Output"), ("Other Direction Count", "Reroute.035", "Output"), ("Position", "Evaluate at Index.002", "Value"), ("Sample Grid", "Reroute.039", "Output"), ("Value", "Get List Item.002", "Value"), )),
            "Group.024": ("GeometryNodeGroup", (1893.15, -442.77), "Frame", (("U Count", "Reroute.035", "Output"), ("V Count", "Reroute.034", "Output"), )),
            "Group.025": ("GeometryNodeGroup", (388.77, -739.99), "Frame", (("Matrix", "Field to List.002", "Value"), ("Size", "Reroute.040", "Output"), )),
            "Group.027": ("GeometryNodeGroup", (385.7, -564.86), "Frame", (("Matrix", "Field to List.002", "Value"), ("Size", "Reroute.040", "Output"), )),
            "Group.028": ("GeometryNodeGroup", (381.14, -313.57), "Frame", (("Matrix", "Field to List.004", "Value"), ("Size", "Reroute.130", "Output"), )),
            "Group.029": ("GeometryNodeGroup", (378.07, -138.44), "Frame", (("Matrix", "Field to List.004", "Value"), ("Size", "Reroute.130", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (186.29, -238.44), "Frame.004", ()),
            "Index.002": ("GeometryNodeInputIndex", (746.41, -440.75), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (168.62, -373.35), "Frame.008", (("Value", "Reroute.065", "Output"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (151.91, -413.59), "Frame.008", (("Value", "Reroute.044", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (205.58, -616.81), "Frame", (("Value", "Reroute.040", "Output"), ("Value#1", "Reroute.040", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (231.03, -674.81), "Frame.010", (("Value", "Reroute", "Output"), ("Value#1", "Reroute.080", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (187.5, -104.36), "Frame.005", (("Value", "Boolean Math", "Boolean"), ("Value#1", "Reroute.094", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (-2256.89, 1023.6), None, (("Value", "Reroute.101", "Output"), ("Value#1", "Reroute.106", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (218.88, -342.29), "Frame.010", (("Value", "Reroute.028", "Output"), ("Value#1", "Reroute.087", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (748.96, -184.37), "Frame.008", (("Value", "Group.008", "Index V"), ("Value#1", "Switch.001", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (920.15, -157.5), "Frame.008", (("Value", "Reroute.070", "Output"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (911.5, -268.62), "Frame.008", (("Value", "Compare.001", "Result"), ("Value#1", "Reroute.078", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (1042.0, -212.36), "Frame.008", (("Value", "Integer Math.009", "Value"), ("Value#1", "Integer Math.010", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (188.75, -53.1), "Frame.005", (("Value", "Boolean Math.003", "Boolean"), ("Value#1", "Reroute.090", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (197.95, -190.39), "Frame", (("Value", "Reroute.130", "Output"), ("Value#1", "Reroute.130", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (30.13, -130.0), "Frame.009", (("Value", "Reroute.049", "Output"), ("Value#1", "Reroute.037", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (146.71, -36.11), "Frame.009", (("Value", "Group.010", "Index U"), ("Value#1", "Integer Math.016", "Value"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (181.76, -290.15), "Frame.004", (("Value", "Reroute.089", "Output"), ("Value#1", "Boolean Math.002", "Boolean"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (179.5, -334.66), "Frame.004", (("Value", "Reroute.088", "Output"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Math": ("ShaderNodeMath", (683.48, 1064.9), None, (("Value", "Group.007", "Matrix (t_count*CP_count)"), ("Value#1", "Sample Index.002", "Value"), )),
            "Math.001": ("ShaderNodeMath", (316.1, -290.78), "Frame.004", (("Value", "Index", "Index"), ("Value#1", "Integer Math.019", "Value"), )),
            "Math.002": ("ShaderNodeMath", (315.48, -329.58), "Frame.004", (("Value", "Index", "Index"), ("Value#1", "Integer Math.020", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.08, -132.18), "Frame.002", ()),
            "Points": ("GeometryNodePoints", (384.69, -692.76), "Frame.010", (("Count", "Integer Math.004", "Value"), )),
            "Points.001": ("GeometryNodePoints", (382.34, -356.15), "Frame.010", (("Count", "Integer Math.007", "Value"), )),
            "Position.002": ("GeometryNodeInputPosition", (1078.8, -166.84), "Frame", ()),
            "Reroute": ("NodeReroute", (170.02, -688.87), "Frame.010", (("Input", "Reroute.075", "Output"), )),
            "Reroute.001": ("NodeReroute", (-2551.97, 818.02), None, (("Input", "Separate Bundle.001", "Grid"), )),
            "Reroute.002": ("NodeReroute", (-2700.81, 33.41), None, (("Input", "Reroute.106", "Output"), )),
            "Reroute.003": ("NodeReroute", (35.21, -81.74), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (35.21, -238.74), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (73.13, -112.08), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (73.13, -262.95), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (73.13, -146.57), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (73.13, -297.43), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (438.12, -57.35), "Frame.004", (("Input", "Reroute.084", "Output"), )),
            "Reroute.010": ("NodeReroute", (73.13, -184.59), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (73.13, -330.33), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (55.01, -41.06), "Frame.001", ()),
            "Reroute.013": ("NodeReroute", (1146.01, 208.78), None, (("Input", "Reroute.079", "Output"), )),
            "Reroute.014": ("NodeReroute", (-2679.0, 47.19), None, (("Input", "Reroute.101", "Output"), )),
            "Reroute.015": ("NodeReroute", (59.49, -88.3), "Frame.006", (("Input", "Integer Math.012", "Value"), )),
            "Reroute.016": ("NodeReroute", (-1938.98, 17.72), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.017": ("NodeReroute", (35.21, -146.23), "Frame.006", (("Input", "Group.001", "t"), )),
            "Reroute.018": ("NodeReroute", (35.21, -230.17), "Frame.006", (("Input", "Reroute.118", "Output"), )),
            "Reroute.019": ("NodeReroute", (35.21, -202.19), "Frame.006", (("Input", "Reroute.119", "Output"), )),
            "Reroute.020": ("NodeReroute", (35.21, -174.21), "Frame.006", (("Input", "Group.002", "t"), )),
            "Reroute.021": ("NodeReroute", (889.4, -63.43), "Frame", (("Input", "Reroute.059", "Output"), )),
            "Reroute.022": ("NodeReroute", (887.21, -46.24), "Frame", (("Input", "Reroute.025", "Output"), )),
            "Reroute.023": ("NodeReroute", (88.12, -61.06), "Frame.006", (("Input", "Reroute.016", "Output"), )),
            "Reroute.024": ("NodeReroute", (-1350.22, 13.59), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.025": ("NodeReroute", (46.82, -47.4), "Frame", (("Input", "Reroute.072", "Output"), )),
            "Reroute.026": ("NodeReroute", (-733.85, 13.23), None, (("Input", "Reroute.076", "Output"), )),
            "Reroute.027": ("NodeReroute", (-723.62, 809.98), None, (("Input", "Reroute.043", "Output"), )),
            "Reroute.028": ("NodeReroute", (160.44, -320.61), "Frame.010", (("Input", "Reroute.079", "Output"), )),
            "Reroute.029": ("NodeReroute", (1140.46, -38.93), "Frame", (("Input", "Group.012", "CP Grid"), )),
            "Reroute.030": ("NodeReroute", (1097.76, -345.78), "Frame", (("Input", "Reroute.021", "Output"), )),
            "Reroute.031": ("NodeReroute", (418.62, -73.64), "Frame.004", (("Input", "Reroute.085", "Output"), )),
            "Reroute.032": ("NodeReroute", (-2004.41, 787.61), None, (("Input", "Reroute.064", "Output"), )),
            "Reroute.033": ("NodeReroute", (1092.12, -325.12), "Frame", (("Input", "Reroute.022", "Output"), )),
            "Reroute.034": ("NodeReroute", (1676.95, -431.28), "Frame", (("Input", "Reroute.030", "Output"), )),
            "Reroute.035": ("NodeReroute", (1677.59, -416.38), "Frame", (("Input", "Reroute.033", "Output"), )),
            "Reroute.036": ("NodeReroute", (1163.9, -273.95), "Frame", (("Input", "Reroute.033", "Output"), )),
            "Reroute.037": ("NodeReroute", (-2578.84, 920.69), None, (("Input", "Reroute.110", "Output"), )),
            "Reroute.038": ("NodeReroute", (1164.83, -288.64), "Frame", (("Input", "Reroute.030", "Output"), )),
            "Reroute.039": ("NodeReroute", (1522.9, -38.32), "Frame", (("Input", "Reroute.029", "Output"), )),
            "Reroute.040": ("NodeReroute", (167.37, -586.29), "Frame", (("Input", "Reroute.059", "Output"), )),
            "Reroute.041": ("NodeReroute", (-357.92, -73.09), None, (("Input", "Reroute.082", "Output"), )),
            "Reroute.042": ("NodeReroute", (2186.82, -35.21), "Frame", (("Input", "Reroute.039", "Output"), )),
            "Reroute.043": ("NodeReroute", (-1945.05, 821.77), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.044": ("NodeReroute", (41.5, -408.98), "Frame.008", (("Input", "Reroute.037", "Output"), )),
            "Reroute.045": ("NodeReroute", (-2647.0, 80.47), None, (("Input", "Reroute.097", "Output"), )),
            "Reroute.046": ("NodeReroute", (-3299.75, 637.17), None, (("Input", "Separate Bundle.001", "Cyclic V"), )),
            "Reroute.047": ("NodeReroute", (-2632.5, 82.02), None, (("Input", "Reroute.099", "Output"), )),
            "Reroute.048": ("NodeReroute", (385.49, -307.39), "Frame.008", (("Input", "Reroute.065", "Output"), )),
            "Reroute.049": ("NodeReroute", (-2589.58, 936.31), None, (("Input", "Reroute.109", "Output"), )),
            "Reroute.050": ("NodeReroute", (123.62, -288.52), "Frame.008", (("Input", "Reroute.049", "Output"), )),
            "Reroute.051": ("NodeReroute", (-2687.04, 766.0), None, (("Input", "Reroute.097", "Output"), )),
            "Reroute.052": ("NodeReroute", (457.61, -41.06), "Frame.004", (("Input", "Reroute.001", "Output"), )),
            "Reroute.053": ("NodeReroute", (675.06, -79.13), "Frame.010", (("Input", "Reroute.026", "Output"), )),
            "Reroute.054": ("NodeReroute", (659.46, -82.89), "Frame.010", (("Input", "Reroute.063", "Output"), )),
            "Reroute.055": ("NodeReroute", (-3296.71, 677.47), None, (("Input", "Separate Bundle.001", "Clamped V"), )),
            "Reroute.056": ("NodeReroute", (1142.56, 180.17), None, (("Input", "Reroute.075", "Output"), )),
            "Reroute.057": ("NodeReroute", (44.83, -112.15), "Frame.006", (("Input", "Integer Math.005", "Value"), )),
            "Reroute.058": ("NodeReroute", (-2600.33, 951.93), None, (("Input", "Reroute.064", "Output"), )),
            "Reroute.059": ("NodeReroute", (46.59, -70.03), "Frame", (("Input", "Reroute.073", "Output"), )),
            "Reroute.060": ("NodeReroute", (-3390.42, 704.83), None, (("Input", "Separate Bundle.001", "Clamped U"), )),
            "Reroute.061": ("NodeReroute", (-2506.8, 637.25), None, (("Input", "Reroute.046", "Output"), )),
            "Reroute.062": ("NodeReroute", (35.21, -286.13), "Frame.006", (("Input", "Reroute.113", "Output"), )),
            "Reroute.063": ("NodeReroute", (-738.01, -5.99), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.064": ("NodeReroute", (-2686.25, 787.91), None, (("Input", "Reroute.099", "Output"), )),
            "Reroute.065": ("NodeReroute", (131.49, -309.74), "Frame.008", (("Input", "Reroute.044", "Output"), )),
            "Reroute.066": ("NodeReroute", (-2016.99, 771.7), None, (("Input", "Reroute.051", "Output"), )),
            "Reroute.067": ("NodeReroute", (-1289.32, 779.45), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.068": ("NodeReroute", (-1299.61, 762.05), None, (("Input", "Reroute.066", "Output"), )),
            "Reroute.069": ("NodeReroute", (44.04, -383.18), "Frame.010", (("Input", "Reroute.076", "Output"), )),
            "Reroute.070": ("NodeReroute", (732.65, -159.47), "Frame.008", (("Input", "Group.010", "Index U"), )),
            "Reroute.071": ("NodeReroute", (-2500.99, 655.83), None, (("Input", "Reroute.083", "Output"), )),
            "Reroute.072": ("NodeReroute", (-1178.55, 729.92), None, (("Input", "Reroute.090", "Output"), )),
            "Reroute.073": ("NodeReroute", (-1190.3, 709.22), None, (("Input", "Reroute.094", "Output"), )),
            "Reroute.074": ("NodeReroute", (107.18, -49.53), "Frame.006", (("Input", "Reroute.098", "Output"), )),
            "Reroute.075": ("NodeReroute", (-1302.33, 401.74), None, (("Input", "Integer Math.005", "Value"), )),
            "Reroute.076": ("NodeReroute", (-1339.88, 31.32), None, (("Input", "Reroute.098", "Output"), )),
            "Reroute.077": ("NodeReroute", (133.09, -341.6), "Frame.008", (("Input", "Reroute.086", "Output"), )),
            "Reroute.078": ("NodeReroute", (717.36, -282.13), "Frame.008", (("Input", "Reroute.050", "Output"), )),
            "Reroute.079": ("NodeReroute", (-1272.87, 421.48), None, (("Input", "Integer Math.012", "Value"), )),
            "Reroute.080": ("NodeReroute", (153.95, -720.25), "Frame.010", (("Input", "Reroute.092", "Output"), )),
            "Reroute.081": ("NodeReroute", (-1050.89, 619.58), None, (("Input", "Reroute.061", "Output"), )),
            "Reroute.082": ("NodeReroute", (-1034.6, 641.63), None, (("Input", "Reroute.071", "Output"), )),
            "Reroute.083": ("NodeReroute", (-3398.33, 661.65), None, (("Input", "Separate Bundle.001", "Cyclic U"), )),
            "Reroute.084": ("NodeReroute", (-2478.0, -419.99), None, (("Input", "Group Input", "Knot U"), )),
            "Reroute.085": ("NodeReroute", (-2494.9, -437.67), None, (("Input", "Group Input", "Knot V"), )),
            "Reroute.086": ("NodeReroute", (-2684.24, 700.85), None, (("Input", "Reroute.060", "Output"), )),
            "Reroute.087": ("NodeReroute", (173.99, -353.66), "Frame.010", (("Input", "Reroute.069", "Output"), )),
            "Reroute.088": ("NodeReroute", (-3510.42, 725.04), None, (("Input", "Separate Bundle.001", "V Count"), )),
            "Reroute.089": ("NodeReroute", (-3501.27, 746.11), None, (("Input", "Separate Bundle.001", "U Count"), )),
            "Reroute.090": ("NodeReroute", (-2391.46, 734.86), None, (("Input", "Reroute.109", "Output"), )),
            "Reroute.091": ("NodeReroute", (35.21, -101.53), "Frame", (("Input", "Reroute.041", "Output"), )),
            "Reroute.092": ("NodeReroute", (35.21, -404.24), "Frame.010", (("Input", "Reroute.024", "Output"), )),
            "Reroute.093": ("NodeReroute", (-374.98, -94.95), None, (("Input", "Reroute.081", "Output"), )),
            "Reroute.094": ("NodeReroute", (-2409.84, 713.39), None, (("Input", "Reroute.110", "Output"), )),
            "Reroute.095": ("NodeReroute", (153.4, -37.21), "Frame.006", (("Input", "Reroute.066", "Output"), )),
            "Reroute.096": ("NodeReroute", (169.12, -35.21), "Frame.006", (("Input", "Reroute.032", "Output"), )),
            "Reroute.097": ("NodeReroute", (-2756.25, 767.62), None, (("Input", "Reroute.103", "Output"), )),
            "Reroute.098": ("NodeReroute", (-1913.52, 34.28), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.099": ("NodeReroute", (-2745.73, 786.77), None, (("Input", "Reroute.108", "Output"), )),
            "Reroute.100": ("NodeReroute", (611.97, -96.75), "Frame.010", (("Input", "Reroute.073", "Output"), )),
            "Reroute.101": ("NodeReroute", (271.99, -68.55), "Frame.007", (("Input", "Group", "Virtual CP Count"), )),
            "Reroute.102": ("NodeReroute", (634.8, -90.13), "Frame.010", (("Input", "Reroute.072", "Output"), )),
            "Reroute.103": ("NodeReroute", (-3261.27, 768.42), None, (("Input", "Separate Bundle.001", "Degree V"), )),
            "Reroute.104": ("NodeReroute", (-3326.72, 722.9), None, (("Input", "Reroute.088", "Output"), )),
            "Reroute.105": ("NodeReroute", (579.43, -104.35), "Frame.010", (("Input", "Reroute.067", "Output"), )),
            "Reroute.106": ("NodeReroute", (281.24, -276.86), "Frame.007", (("Input", "Group.003", "Virtual CP Count"), )),
            "Reroute.107": ("NodeReroute", (-3413.27, 745.66), None, (("Input", "Reroute.089", "Output"), )),
            "Reroute.108": ("NodeReroute", (-3359.66, 789.57), None, (("Input", "Separate Bundle.001", "Degree U"), )),
            "Reroute.109": ("NodeReroute", (-2687.83, 744.09), None, (("Input", "Reroute.107", "Output"), )),
            "Reroute.110": ("NodeReroute", (-2688.63, 722.18), None, (("Input", "Reroute.104", "Output"), )),
            "Reroute.111": ("NodeReroute", (35.21, -356.44), "Frame.008", (("Input", "Reroute.058", "Output"), )),
            "Reroute.112": ("NodeReroute", (565.19, -111.17), "Frame.010", (("Input", "Reroute.068", "Output"), )),
            "Reroute.113": ("NodeReroute", (-2076.87, -493.11), None, (("Input", "Group Input", "Max V"), )),
            "Reroute.114": ("NodeReroute", (340.64, -138.79), "Frame.004", (("Input", "Reroute.002", "Output"), )),
            "Reroute.115": ("NodeReroute", (399.13, -89.93), "Frame.004", (("Input", "Reroute.047", "Output"), )),
            "Reroute.116": ("NodeReroute", (360.13, -122.5), "Frame.004", (("Input", "Reroute.014", "Output"), )),
            "Reroute.117": ("NodeReroute", (379.63, -106.21), "Frame.004", (("Input", "Reroute.045", "Output"), )),
            "Reroute.118": ("NodeReroute", (-2054.5, -457.64), None, (("Input", "Reroute.085", "Output"), )),
            "Reroute.119": ("NodeReroute", (-2047.47, -439.47), None, (("Input", "Reroute.084", "Output"), )),
            "Reroute.120": ("NodeReroute", (-2071.01, -482.9), None, (("Input", "Group Input", "Max U"), )),
            "Reroute.121": ("NodeReroute", (35.21, -258.15), "Frame.006", (("Input", "Reroute.120", "Output"), )),
            "Reroute.122": ("NodeReroute", (1012.55, -74.44), "Frame.010", (("Input", "Reroute.093", "Output"), )),
            "Reroute.123": ("NodeReroute", (1032.78, -63.94), "Frame.010", (("Input", "Reroute.041", "Output"), )),
            "Reroute.124": ("NodeReroute", (-732.08, 780.31), None, (("Input", "Reroute.067", "Output"), )),
            "Reroute.125": ("NodeReroute", (-745.79, 617.27), None, (("Input", "Reroute.081", "Output"), )),
            "Reroute.126": ("NodeReroute", (-748.55, 639.8), None, (("Input", "Reroute.082", "Output"), )),
            "Reroute.127": ("NodeReroute", (-736.67, 757.04), None, (("Input", "Reroute.068", "Output"), )),
            "Reroute.128": ("NodeReroute", (-753.04, 663.14), None, (("Input", "Reroute.055", "Output"), )),
            "Reroute.129": ("NodeReroute", (-754.52, 686.6), None, (("Input", "Reroute.086", "Output"), )),
            "Reroute.130": ("NodeReroute", (159.74, -159.87), "Frame", (("Input", "Reroute.025", "Output"), )),
            "Reroute.131": ("NodeReroute", (41.93, -133.41), "Frame", (("Input", "Reroute.093", "Output"), )),
            "SP - Matrix viewer": ("GeometryNodeGroup", (-966.36, -1354.0), None, (("Matrix", "Group.006", "Matrix (t_count*CP_count)"), ("m (row count)", "Reroute", "Output"), ("n (col count)", "Reroute.080", "Output"), )),
            "SP - Matrix viewer.001": ("GeometryNodeGroup", (1208.22, 412.33), None, (("Matrix", "Get List Item.003", "Value"), ("m (row count)", "Reroute.013", "Output"), ("n (col count)", "Reroute.013", "Output"), )),
            "SP - Matrix viewer.002": ("GeometryNodeGroup", (1211.07, 226.39), None, (("Matrix", "Get List Item.002", "Value"), ("m (row count)", "Reroute.056", "Output"), ("n (col count)", "Reroute.056", "Output"), )),
            "SP - Matrix viewer.003": ("GeometryNodeGroup", (-957.12, -1158.99), None, (("Matrix", "Group.007", "Matrix (t_count*CP_count)"), ("m (row count)", "Reroute.028", "Output"), ("n (col count)", "Reroute.087", "Output"), )),
            "SP - Matrix viewer.004": ("GeometryNodeGroup", (426.33, -1064.41), None, (("Matrix", "Switch.002", "Output"), ("m (row count)", "Reroute.075", "Output"), ("n (col count)", "Reroute.075", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (421.27, -36.27), "Frame.002", (("Geometry", "Reroute.027", "Output"), ("Index", "Switch.003", "Output"), ("Value", "Switch", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-3751.17, 851.29), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (2368.32, -157.59), "Frame", (("Geometry", "Reroute.042", "Output"), ("Position", "Evaluate at Index.003", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (227.1, -120.74), "Frame.002", (("Switch", "Named Attribute", "Exists"), ("True", "Named Attribute", "Attribute"), )),
            "Switch.001": ("GeometryNodeSwitch", (291.45, -344.72), "Frame.008", (("False", "Reroute.111", "Output"), ("Switch", "Reroute.077", "Output"), ("True", "Integer Math", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (1035.59, -382.52), "Frame.010", (("False", "Group.006", "Matrix (t_count*CP_count)"), ("Switch", "Reroute.122", "Output"), ("True", "Group.009", "Basis"), )),
            "Switch.003": ("GeometryNodeSwitch", (-728.31, 1148.21), None, (("False", "Switch.006", "Output"), ("Switch", "Reroute.081", "Output"), ("True", "Integer Math.017", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (1050.42, -35.9), "Frame.010", (("False", "Group.007", "Matrix (t_count*CP_count)"), ("Switch", "Reroute.123", "Output"), ("True", "Group.011", "Basis"), )),
            "Switch.005": ("GeometryNodeSwitch", (753.91, -638.14), "Frame", (("False", "Group.027", "Inverted Matrix"), ("Switch", "Boolean Math.004", "Boolean"), ("True", "Group.025", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (-895.03, 1217.87), None, (("False", "Group.010", "Index U"), ("Switch", "Reroute.082", "Output"), ("True", "Integer Math.011", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (746.28, -211.72), "Frame", (("False", "Group.029", "Inverted Matrix"), ("Switch", "Boolean Math.005", "Boolean"), ("True", "Group.028", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (1372.47, 323.88), None, ()),
            "Viewer.002": ("GeometryNodeViewer", (858.82, -549.51), None, (("Boolean", "Boolean Math.005", "Boolean"), )),
        }