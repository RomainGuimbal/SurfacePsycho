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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.004": ("FunctionNodeBooleanMath", (208.98, -86.72), "Frame.006", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Named Attribute.001", "Exists"), )),
            "Compare.002": ("FunctionNodeCompare", (35.76, -93.88), "Frame.006", (("A", "Named Attribute.001", "Attribute"), )),
            "Frame.001": ("NodeFrame", (-12.52, -318.91), None, ()),
            "Frame.006": ("NodeFrame", (-1284.88, 599.33), None, ()),
            "Group": ("GeometryNodeGroup", (-778.78, -134.26), None, (("Basis U", "Group.007", "N'"), ("Basis V", "Group.006", "N"), ("CP Count", "Reroute.016", "Output"), ("U Count", "Reroute.025", "Output"), ("t Count", "Reroute", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2413.45, -68.1), None, ()),
            "Group Output": ("NodeGroupOutput", (12.72, 265.22), None, (("Basis Support", "Group.018", "Basis Support"), ("Basis Support#1", "Group", "Basis Support"), ("Basis Support#2", "Group.003", "Basis Support"), ("Basis Support#3", "Group.004", "Basis Support"), ("Basis Support#4", "Group.014", "Basis Support"), ("Basis Support#5", "Group.005", "Basis Support"), ("CP Index", "Reroute.014", "Output"), ("Control Geom", "Reroute.009", "Output"), ("N", "Math.005", "Value"), ("Sample Index", "Group.011", "t Index"), ("UV Mesh", "Reroute.094", "Output"), ("Virtual Total CP Count", "Group.011", "CP Virtual Count"), ("dN/(du*dv)", "Math.004", "Value"), ("dN/du", "Math", "Value"), ("dN/du²", "Math.002", "Value"), ("dN/dv", "Math.001", "Value"), ("dN/dv²", "Math.003", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (-766.16, -1235.13), None, (("Basis U", "Reroute.021", "Output"), ("Basis V", "Reroute.023", "Output"), ("CP Count", "Reroute.016", "Output"), ("U Count", "Reroute.017", "Output"), ("t Count", "Reroute", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-780.94, -350.53), None, (("Basis U", "Group.007", "N"), ("Basis V", "Group.006", "N'"), ("CP Count", "Reroute.016", "Output"), ("U Count", "Reroute.025", "Output"), ("t Count", "Reroute", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-784.14, -565.31), None, (("Basis U", "Group.007", "N''"), ("Basis V", "Group.006", "N"), ("CP Count", "Reroute.016", "Output"), ("U Count", "Reroute.025", "Output"), ("t Count", "Reroute", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (-783.74, -996.75), None, (("Basis U", "Group.007", "N"), ("Basis V", "Group.006", "N''"), ("CP Count", "Reroute.016", "Output"), ("U Count", "Reroute.025", "Output"), ("t Count", "Reroute", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (-1374.7, -589.48), None, (("CP Count", "Reroute.015", "Output"), ("Degree", "Reroute.020", "Output"), ("Knot", "Reroute.018", "Output"), ("Max Parameter", "Group Input", "Max V"), ("t", "Reroute.013", "Output"), ("t Count", "Reroute.002", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (-1374.58, -331.81), None, (("CP Count", "Reroute.022", "Output"), ("Degree", "Reroute.029", "Output"), ("Knot", "Reroute.019", "Output"), ("Max Parameter", "Group Input", "Max U"), ("t", "Reroute.001", "Output"), ("t Count", "Reroute.002", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (-429.6, 456.02), None, (("Matrix", "Group.018", "Value"), ("m (row count)", "Reroute", "Output"), ("n (col count)", "Reroute.016", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-1373.5, -876.11), None, (("Matrix", "Group.007", "N"), ("m (row count)", "Reroute.002", "Output"), ("n (col count)", "Reroute.022", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (-2097.6, 215.58), None, (("Geom Info", "Group Input", "Geom Info"), ("UV Mesh", "Group Input", "UV Mesh"), )),
            "Group.012": ("GeometryNodeGroup", (-1369.86, -1053.5), None, (("Matrix", "Group.006", "N"), ("m (row count)", "Reroute.002", "Output"), ("n (col count)", "Reroute.015", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (-783.44, -777.73), None, (("Basis U", "Group.007", "N'"), ("Basis V", "Group.006", "N'"), ("CP Count", "Reroute.016", "Output"), ("U Count", "Reroute.025", "Output"), ("t Count", "Reroute", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (-780.86, 87.54), None, (("Basis U", "Group.007", "N"), ("Basis V", "Group.006", "N"), ("CP Count", "Reroute.016", "Output"), ("U Count", "Reroute.025", "Output"), ("t Count", "Reroute", "Output"), )),
            "Math": ("ShaderNodeMath", (-355.63, -30.79), None, (("Value", "Reroute.087", "Output"), ("Value#1", "Group", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-355.63, -92.29), None, (("Value", "Reroute.087", "Output"), ("Value#1", "Group.003", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-355.63, -153.79), None, (("Value", "Reroute.087", "Output"), ("Value#1", "Group.004", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-355.63, -276.79), None, (("Value", "Reroute.087", "Output"), ("Value#1", "Group.005", "Value"), )),
            "Math.004": ("ShaderNodeMath", (-355.63, -215.29), None, (("Value", "Reroute.087", "Output"), ("Value#1", "Group.014", "Value"), )),
            "Math.005": ("ShaderNodeMath", (-355.63, 30.71), None, (("Value", "Reroute.087", "Output"), ("Value#1", "Group.018", "Value"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.0, -131.83), "Frame.006", ()),
            "Reroute": ("NodeReroute", (-1120.2, -70.67), None, (("Input", "Group.011", "t Count"), )),
            "Reroute.001": ("NodeReroute", (-1669.46, -530.74), None, (("Input", "Group.011", "u"), )),
            "Reroute.002": ("NodeReroute", (-1634.43, -450.55), None, (("Input", "Group.011", "t Count"), )),
            "Reroute.003": ("NodeReroute", (35.21, -81.74), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (35.21, -238.74), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (73.13, -112.08), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (73.13, -262.95), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (73.13, -146.57), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (73.13, -297.43), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (-932.67, 262.58), None, (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.010": ("NodeReroute", (73.13, -184.59), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (73.13, -330.33), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (55.01, -41.06), "Frame.001", ()),
            "Reroute.013": ("NodeReroute", (-1677.08, -542.31), None, (("Input", "Group.011", "v"), )),
            "Reroute.014": ("NodeReroute", (-936.08, 183.69), None, (("Input", "Group.011", "CP Index"), )),
            "Reroute.015": ("NodeReroute", (-1659.92, -516.19), None, (("Input", "Group.011", "Virtual V Count"), )),
            "Reroute.016": ("NodeReroute", (-1119.4, -47.91), None, (("Input", "Group.011", "CP Virtual Count"), )),
            "Reroute.017": ("NodeReroute", (-982.79, -1208.77), None, (("Input", "Group.011", "Virtual V Count"), )),
            "Reroute.018": ("NodeReroute", (-1692.32, -565.46), None, (("Input", "Group Input", "Knot V"), )),
            "Reroute.019": ("NodeReroute", (-1684.7, -553.89), None, (("Input", "Group Input", "Knot U"), )),
            "Reroute.020": ("NodeReroute", (-1651.73, -499.12), None, (("Input", "Separate Bundle", "Degree V"), )),
            "Reroute.021": ("NodeReroute", (-872.72, -1446.77), None, (("Input", "Group.006", "N"), )),
            "Reroute.022": ("NodeReroute", (-1646.0, -487.41), None, (("Input", "Group.011", "Virtual U Count"), )),
            "Reroute.023": ("NodeReroute", (-869.35, -1421.87), None, (("Input", "Group.007", "N'"), )),
            "Reroute.025": ("NodeReroute", (-1121.21, -215.46), None, (("Input", "Group.011", "Virtual U Count"), )),
            "Reroute.029": ("NodeReroute", (-1637.84, -472.66), None, (("Input", "Separate Bundle", "Degree U"), )),
            "Reroute.087": ("NodeReroute", (-409.73, -38.07), None, (("Input", "Sample Index.005", "Value"), )),
            "Reroute.094": ("NodeReroute", (-1026.29, 124.89), None, (("Input", "Group Input", "UV Mesh"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (405.25, -35.92), "Frame.006", (("Geometry", "Reroute.009", "Output"), ("Index", "Reroute.014", "Output"), ("Value", "Switch.005", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-2005.96, -77.33), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Switch.005": ("GeometryNodeSwitch", (211.09, -120.39), "Frame.006", (("Switch", "Boolean Math.004", "Boolean"), ("True", "Named Attribute.001", "Attribute"), )),
        }