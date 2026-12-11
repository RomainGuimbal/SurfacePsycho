from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineDerivativesBasis import SPBSplineDerivativesBasis
from nodebpy_lib.SPPrepareNurbsPatchEval import SPPrepareNurbsPatchEval
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.math_utils.SPProductOfCollocationsMatrices import SPProductOfCollocationsMatrices


class SPEvaluateNURBSPatchPartialDerivatives(CustomGeometryGroup):
    _name = "SP - Evaluate NURBS Patch Partial Derivatives"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Evaluate NURBS at input UV points", "default_group_node_width": 280, "node_tool_idname": "geometry.sp_evaluate_nurbs_patch_partial_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        max_u = tree.inputs.float("Max U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        control_geom = tree.outputs.geometry("Control Geom")
        virtual_total_cp_count = tree.outputs.integer("Virtual Total CP Count")
        cp_index = tree.outputs.integer("CP Index")
        sample_index = tree.outputs.integer("Sample Index")
        uv_mesh_1 = tree.outputs.geometry("UV Mesh")
        basis_support = tree.outputs.geometry("Basis Support")
        n = tree.outputs.float("N")
        basis_support_1 = tree.outputs.geometry("Basis Support")
        dn_du = tree.outputs.float("dN/du")
        basis_support_2 = tree.outputs.geometry("Basis Support")
        dn_dv = tree.outputs.float("dN/dv")
        basis_support_3 = tree.outputs.geometry("Basis Support")
        dn_du2 = tree.outputs.float("dN/du²")
        basis_support_4 = tree.outputs.geometry("Basis Support")
        dn_du_dv = tree.outputs.float("dN/(du*dv)")
        basis_support_5 = tree.outputs.geometry("Basis Support")
        dn_dv2 = tree.outputs.float("dN/dv²")

        sp_prepare_nurbs_patch_eval = SPPrepareNurbsPatchEval(**{"Geom Info": geom_info, "UV Mesh": uv_mesh}).props(width=250.89)
        reroute = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.t_count).props(width=19.0)
        reroute_1 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.t_count).props(label="t count", width=19.0)
        with g.Frame("structure"):
            _reroute_2 = g.Reroute().props(label="UV Point 1", width=19.0)
            _reroute_3 = g.Reroute().props(label="UV Point 2", width=19.0)
            _reroute_4 = g.Reroute().props(label="Cp1", width=19.0)
            _reroute_5 = g.Reroute().props(label="Cp1", width=19.0)
            _reroute_6 = g.Reroute().props(label="Cp2", width=19.0)
            _reroute_7 = g.Reroute().props(label="Cp2", width=19.0)
            _reroute_8 = g.Reroute().props(label="Cp3", width=19.0)
            _reroute_9 = g.Reroute().props(label="Cp3", width=19.0)
            _reroute_10 = g.Reroute().props(width=19.0)
        reroute_11 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.cp_index).props(width=19.0)
        reroute_12 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_v_count).props(width=19.0)
        reroute_13 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.cp_virtual_count).props(width=19.0)
        reroute_14 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_u_count).props(width=19.0)
        reroute_15 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_u_count).props(width=19.0)
        g.Reroute(input=uv_mesh).props(width=19.0) >> uv_mesh_1
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid")
        degree_u = separate_bundle.items.integer("Degree U")
        degree_v = separate_bundle.items.integer("Degree V")
        separate_bundle.items.integer("U Count")
        separate_bundle.items.integer("V Count")
        separate_bundle.items.boolean("Clamped U")
        separate_bundle.items.boolean("Clamped V")
        separate_bundle.items.boolean("Cyclic U")
        separate_bundle.items.boolean("Cyclic V")
        reroute_16 = g.Reroute(input=grid.output).props(width=19.0)
        with g.Frame("Weights"):
            named_attribute = g.NamedAttribute.float("Weight")
            boolean_math = (g.Compare.float.not_equal(named_attribute.o.attribute, 0.0, 0.0).props(hide=True).o.result & named_attribute.o.exists).props(hide=True)
            sample_index_1 = g.SampleIndex.point.float(reroute_16, boolean_math.switch.float(1.0, named_attribute.o.attribute), reroute_11)
        sp_b_spline_derivatives_basis = SPBSplineDerivativesBasis(Degree=g.Reroute(input=degree_v.output).props(width=19.0), **{"CP Count": reroute_12, "t Count": reroute_1}, t=g.Reroute(input=sp_prepare_nurbs_patch_eval.o.v).props(width=19.0), Knot=g.Reroute(input=knot_v).props(width=19.0), **{"Max Parameter": max_v}).props(width=238.31)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_1, "n (col count)": reroute_12}, Matrix=sp_b_spline_derivatives_basis.o.n).props(width=241.55)
        sp_b_spline_derivatives_basis_1 = SPBSplineDerivativesBasis(Degree=g.Reroute(input=degree_u.output).props(width=19.0), **{"CP Count": reroute_14, "t Count": reroute_1}, t=g.Reroute(input=sp_prepare_nurbs_patch_eval.o.u).props(width=19.0), Knot=g.Reroute(input=knot_u).props(width=19.0), **{"Max Parameter": max_u}).props(width=243.14)
        sp_product_of_collocations_matrices = SPProductOfCollocationsMatrices(**{"CP Count": reroute_13, "t Count": reroute, "U Count": reroute_15, "Basis U": sp_b_spline_derivatives_basis_1.o.n, "Basis V": sp_b_spline_derivatives_basis.o.n}).props(width=241.55)
        sp_product_of_collocations_matrices_1 = SPProductOfCollocationsMatrices(**{"CP Count": reroute_13, "t Count": reroute, "U Count": reroute_15, "Basis U": sp_b_spline_derivatives_basis_1.o.n, "Basis V": sp_b_spline_derivatives_basis.o.n}).props(width=241.55)
        sp_product_of_collocations_matrices_2 = SPProductOfCollocationsMatrices(**{"CP Count": reroute_13, "t Count": reroute, "U Count": reroute_15, "Basis U": sp_b_spline_derivatives_basis_1.o.n, "Basis V": sp_b_spline_derivatives_basis.o.n}).props(width=241.55)
        sp_product_of_collocations_matrices_3 = SPProductOfCollocationsMatrices(**{"CP Count": reroute_13, "t Count": reroute, "U Count": reroute_15, "Basis U": sp_b_spline_derivatives_basis_1.o.n, "Basis V": sp_b_spline_derivatives_basis.o.n}).props(width=241.55)
        _sp_matrix_viewer_1 = SPMatrixViewer(**{"m (row count)": reroute_1, "n (col count)": reroute_14}, Matrix=sp_b_spline_derivatives_basis_1.o.n).props(width=241.55)
        sp_product_of_collocations_matrices_4 = SPProductOfCollocationsMatrices(**{"CP Count": reroute_13, "t Count": reroute, "U Count": reroute_15, "Basis U": sp_b_spline_derivatives_basis_1.o.n, "Basis V": sp_b_spline_derivatives_basis.o.n}).props(width=241.55)
        sp_product_of_collocations_matrices_5 = SPProductOfCollocationsMatrices(**{"CP Count": reroute_13, "t Count": reroute, "U Count": reroute_15, "Basis U": sp_b_spline_derivatives_basis_1.o.n, "Basis V": sp_b_spline_derivatives_basis.o.n}).props(width=241.55)
        _sp_matrix_viewer_2 = SPMatrixViewer(**{"m (row count)": reroute, "n (col count)": reroute_13}, Matrix=sp_product_of_collocations_matrices_5.o.value).props(width=241.55)
        _sp_product_of_collocations_matrices_6 = SPProductOfCollocationsMatrices(**{"CP Count": reroute_13, "t Count": reroute, "U Count": g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_v_count).props(width=19.0), "Basis U": g.Reroute(input=sp_b_spline_derivatives_basis.o.n).props(width=19.0), "Basis V": g.Reroute(input=sp_b_spline_derivatives_basis_1.o.n).props(width=19.0)}).props(width=241.55)
        reroute_17 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        (
            (reroute_17.o.output * sp_product_of_collocations_matrices.o.value).props(hide=True)
            >> dn_du
        )
        (
            (reroute_17.o.output * sp_product_of_collocations_matrices_1.o.value).props(hide=True)
            >> dn_dv
        )
        (
            (reroute_17.o.output * sp_product_of_collocations_matrices_2.o.value).props(hide=True)
            >> dn_du2
        )
        (
            (reroute_17.o.output * sp_product_of_collocations_matrices_3.o.value).props(hide=True)
            >> dn_dv2
        )
        (
            (reroute_17.o.output * sp_product_of_collocations_matrices_4.o.value).props(hide=True)
            >> dn_du_dv
        )
        (
            (reroute_17.o.output * sp_product_of_collocations_matrices_5.o.value).props(hide=True)
            >> n
        )

        reroute_16 >> control_geom
        sp_prepare_nurbs_patch_eval >> virtual_total_cp_count
        reroute_11 >> cp_index
        sp_prepare_nurbs_patch_eval.o.t_index >> sample_index
        sp_product_of_collocations_matrices_5 >> basis_support
        sp_product_of_collocations_matrices >> basis_support_1
        sp_product_of_collocations_matrices_1 >> basis_support_2
        sp_product_of_collocations_matrices_2 >> basis_support_3
        sp_product_of_collocations_matrices_4 >> basis_support_4
        sp_product_of_collocations_matrices_3 >> basis_support_5