from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPInvertMatrixLUGaussianEliminationList import SPInvertMatrixLUGaussianEliminationList
from nodebpy_lib.SPParameterRangeFromKnotALT import SPParameterRangeFromKnotALT
from nodebpy_lib.SPPrepareNurbsPatchEval import SPPrepareNurbsPatchEval
from nodebpy_lib.utils.math_utils.SPProductOfCollocationsMatrices import SPProductOfCollocationsMatrices


class SPInterpolateNURBSPatchNonUniform(CustomGeometryGroup):
    _name = "SP - Interpolate NURBS Patch Non Uniform"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Evaluate NURBS at input UV points", "default_group_node_width": 260, "node_tool_idname": "geometry.sp_interpolate_nurbs_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        max_u = tree.inputs.float("Max U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        already_sorted_for_pivot = tree.inputs.boolean("Already sorted for pivot", False, structure_type="SINGLE", force_non_field=True)
        pivot = tree.inputs.boolean("Pivot", True, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=uv_mesh).props(width=19.0)
        sp_prepare_nurbs_patch_eval = SPPrepareNurbsPatchEval(**{"Geom Info": geom_info, "UV Mesh": reroute}).props(width=250.89)
        with g.Frame("structure"):
            _reroute_1 = g.Reroute().props(label="UV Point 1", width=19.0)
            _reroute_2 = g.Reroute().props(label="UV Point 2", width=19.0)
            _reroute_3 = g.Reroute().props(label="Cp1", width=19.0)
            _reroute_4 = g.Reroute().props(label="Cp1", width=19.0)
            _reroute_5 = g.Reroute().props(label="Cp2", width=19.0)
            _reroute_6 = g.Reroute().props(label="Cp2", width=19.0)
            _reroute_7 = g.Reroute().props(label="Cp3", width=19.0)
            _reroute_8 = g.Reroute().props(label="Cp3", width=19.0)
            _reroute_9 = g.Reroute().props(width=19.0)
        reroute_10 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.cp_index).props(label="CP index", width=19.0)
        reroute_11 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.t_index).props(label="Point index", width=19.0)
        _reroute_12 = g.Reroute().props(width=19.0)
        reroute_13 = g.Reroute(input=knot_u).props(width=19.0)
        reroute_14 = g.Reroute(input=knot_v).props(width=19.0)
        reroute_15 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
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
        reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        with g.Frame("Weights"):
            named_attribute = g.NamedAttribute.float("Weight")
            sample_index = g.SampleIndex.point.float(reroute_17, named_attribute.o.exists.switch.float(1.0, named_attribute.o.attribute), reroute_10)
        reroute_18 = g.Reroute(input=degree_u.output).props(width=19.0)
        reroute_19 = g.Reroute(input=degree_v.output).props(width=19.0)
        with g.Frame("t"):
            reroute_20 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            sp_parameter_range_from_knot_alt = SPParameterRangeFromKnotALT(t=g.Reroute(input=sp_prepare_nurbs_patch_eval.o.u).props(width=19.0), **{"Knot Support": reroute_20}, Knot=g.Reroute(input=reroute_13.o.output).props(width=19.0), Degree=g.Reroute(input=reroute_18.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_u_count).props(width=19.0)}).props(width=220.0)
            sp_parameter_range_from_knot_alt_1 = SPParameterRangeFromKnotALT(t=g.Reroute(input=sp_prepare_nurbs_patch_eval.o.v).props(width=19.0), **{"Knot Support": reroute_20}, Knot=g.Reroute(input=reroute_14.o.output).props(width=19.0), Degree=g.Reroute(input=reroute_19.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_v_count).props(width=19.0)}).props(width=220.0)
        with g.Frame():
            reroute_21 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.t_count).props(width=19.0)
            reroute_22 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_u_count).props(width=19.0)
            reroute_23 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.cp_virtual_count).props(width=19.0)
            sp_b_spline_basis = SPBSplineBasis(Degree=g.Reroute(input=reroute_18.o.output).props(width=19.0), **{"CP Count": reroute_22, "t Count": reroute_21}, t=sp_parameter_range_from_knot_alt, Knot=g.Reroute(input=reroute_13.o.output).props(width=19.0), **{"Max Parameter": g.Reroute(input=max_u).props(width=19.0)}).props(width=243.14)
            sp_b_spline_basis_1 = SPBSplineBasis(Degree=g.Reroute(input=reroute_19.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_v_count).props(width=19.0), "t Count": reroute_21}, t=sp_parameter_range_from_knot_alt_1, Knot=g.Reroute(input=reroute_14.o.output).props(width=19.0), **{"Max Parameter": g.Reroute(input=max_v).props(width=19.0)}).props(width=238.31)
            sp_product_of_collocations_matrices = SPProductOfCollocationsMatrices(**{"CP Count": reroute_23, "t Count": reroute_21, "U Count": reroute_22, "Basis U": sp_b_spline_basis, "Basis V": sp_b_spline_basis_1}).props(width=241.55)
        reroute_24 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
        math_1 = (sp_product_of_collocations_matrices.o.value * sample_index).props(width=126.46, hide=True)
        field_to_list = g.FieldToList(count=(reroute_24.o.output * reroute_24).props(hide=True), items={"Value": math_1})
        sp_invert_matrix_lu_gaussian_elimination_list = SPInvertMatrixLUGaussianEliminationList(Size=reroute_24, Matrix=field_to_list, **{"Already sorted for pivot": g.Reroute(input=already_sorted_for_pivot).props(width=19.0)}, Pivot=g.Reroute(input=pivot).props(width=19.0)).props(width=363.58)
        (
            SPEvaluateNURBS(**{"Control Geom": reroute_17, "CP Count": sp_prepare_nurbs_patch_eval.o.cp_virtual_count, "CP Index": reroute_10, "t Index": reroute_11, "Parametric Space Geom": reroute_15, "Basis support": sp_product_of_collocations_matrices}, Basis=sp_invert_matrix_lu_gaussian_elimination_list.o.inverted_matrix[g.Index()]).props(width=300.27)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Field to List": ("GeometryNodeFieldToList", (798.67, -115.76), None, (("Count", "Integer Math", "Value"), ("Value", "Math", "Value"), )),
            "Frame.001": ("NodeFrame", (1722.8, -2.15), None, ()),
            "Frame.002": ("NodeFrame", (-187.94, 627.92), None, ()),
            "Frame.004": ("NodeFrame", (-1244.98, -528.32), None, ()),
            "Frame.006": ("NodeFrame", (-349.88, -0.53), None, ()),
            "Get List Item": ("GeometryNodeListGetItem", (1373.2, 21.22), None, (("Index", "Index", "Index"), ("List", "Group.005", "Inverted Matrix"), )),
            "Group": ("GeometryNodeGroup", (533.98, -30.12), "Frame.006", (("Basis U", "Group.007", "Matrix (t_count*CP_count)"), ("Basis V", "Group.006", "Matrix (t_count*CP_count)"), ("CP Count", "Reroute.100", "Output"), ("U Count", "Reroute.098", "Output"), ("t Count", "Reroute.097", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2262.36, -284.3), None, ()),
            "Group Output": ("NodeGroupOutput", (1974.87, 341.42), None, (("Geometry", "Group.009", "Evaluated Geom"), )),
            "Group.001": ("GeometryNodeGroup", (473.41, -35.97), "Frame.004", (("CP Count", "Reroute.116", "Output"), ("Degree", "Reroute.115", "Output"), ("Knot", "Reroute.009", "Output"), ("Knot Support", "Reroute.052", "Output"), ("t", "Reroute.020", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (473.49, -276.0), "Frame.004", (("CP Count", "Reroute.114", "Output"), ("Degree", "Reroute.117", "Output"), ("Knot", "Reroute.031", "Output"), ("Knot Support", "Reroute.052", "Output"), ("t", "Reroute.021", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-1875.1, 314.43), None, (("Geom Info", "Group Input", "Geom Info"), ("UV Mesh", "Reroute.001", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (975.36, 26.81), None, (("Already sorted for pivot", "Reroute.014", "Output"), ("Matrix", "Field to List", "Value"), ("Pivot", "Reroute.002", "Output"), ("Size", "Reroute", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (230.28, -425.41), "Frame.006", (("CP Count", "Reroute.016", "Output"), ("Degree", "Reroute.095", "Output"), ("Knot", "Reroute.018", "Output"), ("Max Parameter", "Reroute.017", "Output"), ("t", "Group.002", "t"), ("t Count", "Reroute.097", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (227.1, -211.14), "Frame.006", (("CP Count", "Reroute.098", "Output"), ("Degree", "Reroute.096", "Output"), ("Knot", "Reroute.019", "Output"), ("Max Parameter", "Reroute.013", "Output"), ("t", "Group.001", "t"), ("t Count", "Reroute.097", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (1590.17, 359.65), None, (("Basis", "Get List Item", "Value"), ("Basis support", "Group", "Basis Support"), ("CP Count", "Group.004", "CP Virtual Count"), ("CP Index", "Reroute.015", "Output"), ("Control Geom", "Reroute.032", "Output"), ("Parametric Space Geom", "Reroute.094", "Output"), ("t Index", "Reroute.043", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1192.88, -147.15), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (799.28, -82.95), None, (("Value", "Reroute", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Math": ("ShaderNodeMath", (601.95, -88.52), None, (("Value", "Group", "Value"), ("Value#1", "Sample Index.002", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.04, -132.2), "Frame.002", ()),
            "Reroute": ("NodeReroute", (786.88, -60.69), None, (("Input", "Reroute.100", "Output"), )),
            "Reroute.001": ("NodeReroute", (-1986.78, -127.69), None, (("Input", "Group Input", "UV Mesh"), )),
            "Reroute.002": ("NodeReroute", (820.98, -529.52), None, (("Input", "Group Input", "Pivot"), )),
            "Reroute.003": ("NodeReroute", (35.21, -81.74), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (35.21, -238.74), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (73.13, -112.08), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (73.13, -262.95), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (73.13, -146.57), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (73.13, -297.43), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (330.1, -56.09), "Frame.004", (("Input", "Reroute.084", "Output"), )),
            "Reroute.010": ("NodeReroute", (73.13, -184.59), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (73.13, -330.33), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (55.01, -41.06), "Frame.001", ()),
            "Reroute.013": ("NodeReroute", (35.21, -434.61), "Frame.006", (("Input", "Group Input", "Max U"), )),
            "Reroute.014": ("NodeReroute", (810.67, -507.19), None, (("Input", "Group Input", "Already sorted for pivot"), )),
            "Reroute.015": ("NodeReroute", (-88.59, 245.35), None, (("Input", "Group.004", "CP Index"), )),
            "Reroute.016": ("NodeReroute", (65.45, -169.02), "Frame.006", (("Input", "Group.004", "Virtual V Count"), )),
            "Reroute.017": ("NodeReroute", (37.99, -459.01), "Frame.006", (("Input", "Group Input", "Max V"), )),
            "Reroute.018": ("NodeReroute", (38.16, -403.97), "Frame.006", (("Input", "Reroute.085", "Output"), )),
            "Reroute.019": ("NodeReroute", (38.16, -372.97), "Frame.006", (("Input", "Reroute.084", "Output"), )),
            "Reroute.020": ("NodeReroute", (53.62, -158.14), "Frame.004", (("Input", "Group.004", "u"), )),
            "Reroute.021": ("NodeReroute", (35.21, -184.6), "Frame.004", (("Input", "Group.004", "v"), )),
            "Reroute.031": ("NodeReroute", (308.11, -63.79), "Frame.004", (("Input", "Reroute.085", "Output"), )),
            "Reroute.032": ("NodeReroute", (-457.79, 291.63), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.037": ("NodeReroute", (-1045.58, -158.78), None, (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.043": ("NodeReroute", (-103.08, 222.91), None, (("Input", "Group.004", "t Index"), )),
            "Reroute.052": ("NodeReroute", (364.1, -46.55), "Frame.004", (("Input", "Reroute.037", "Output"), )),
            "Reroute.053": ("NodeReroute", (-1116.28, -193.57), None, (("Input", "Separate Bundle", "Degree U"), )),
            "Reroute.054": ("NodeReroute", (-1127.63, -212.15), None, (("Input", "Separate Bundle", "Degree V"), )),
            "Reroute.063": ("NodeReroute", (-1469.2, -2012.96), None, ()),
            "Reroute.078": ("NodeReroute", (-1050.56, -141.83), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.084": ("NodeReroute", (-1003.53, -360.01), None, (("Input", "Group Input", "Knot U"), )),
            "Reroute.085": ("NodeReroute", (-1018.68, -389.03), None, (("Input", "Group Input", "Knot V"), )),
            "Reroute.094": ("NodeReroute", (-601.49, 198.27), None, (("Input", "Reroute.078", "Output"), )),
            "Reroute.095": ("NodeReroute", (60.18, -282.04), "Frame.006", (("Input", "Reroute.054", "Output"), )),
            "Reroute.096": ("NodeReroute", (60.18, -259.11), "Frame.006", (("Input", "Reroute.053", "Output"), )),
            "Reroute.097": ("NodeReroute", (65.45, -123.15), "Frame.006", (("Input", "Group.004", "t Count"), )),
            "Reroute.098": ("NodeReroute", (65.45, -146.08), "Frame.006", (("Input", "Group.004", "Virtual U Count"), )),
            "Reroute.100": ("NodeReroute", (65.45, -100.22), "Frame.006", (("Input", "Group.004", "CP Virtual Count"), )),
            "Reroute.114": ("NodeReroute", (280.56, -231.54), "Frame.004", (("Input", "Group.004", "Virtual V Count"), )),
            "Reroute.115": ("NodeReroute", (327.51, -197.43), "Frame.004", (("Input", "Reroute.053", "Output"), )),
            "Reroute.116": ("NodeReroute", (296.21, -220.17), "Frame.004", (("Input", "Group.004", "Virtual U Count"), )),
            "Reroute.117": ("NodeReroute", (311.86, -208.8), "Frame.004", (("Input", "Reroute.054", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (421.22, -36.29), "Frame.002", (("Geometry", "Reroute.032", "Output"), ("Index", "Reroute.015", "Output"), ("Value", "Switch", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1920.34, -149.79), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Switch": ("GeometryNodeSwitch", (227.06, -120.76), "Frame.002", (("Switch", "Named Attribute", "Exists"), ("True", "Named Attribute", "Attribute"), )),
        }