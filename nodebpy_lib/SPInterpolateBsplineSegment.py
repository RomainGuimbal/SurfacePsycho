from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPInvertCentrosymmetricMatrixList import SPInvertCentrosymmetricMatrixList
from nodebpy_lib.SPInvertMatrixLUGaussianElimination import SPInvertMatrixLUGaussianElimination
from nodebpy_lib.SPInvertMatrixLUGaussianEliminationList import SPInvertMatrixLUGaussianEliminationList
from nodebpy_lib.SPPrepareNURBSCurveEval import SPPrepareNURBSCurveEval
from nodebpy_lib.SPWrapBasisMatrix import SPWrapBasisMatrix
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPInterpolateBsplineSegment(CustomGeometryGroup):
    _name = "SP - Interpolate Bspline Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_interpolate_bspline_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        t_k = tree.inputs.float("t_k", 0.0)
        is_symmetric = tree.inputs.boolean("Is Symmetric", False, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.inputs.bundle("Segment Info")
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry).props(label="P count", hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute = g.Reroute(input=geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=domain_size.o.point_count).props(label="j", width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle.items.float("Knot", structure_type="FIELD")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        sp_prepare_nurbs_curve_eval = SPPrepareNURBSCurveEval(**{"Control Geom": geometry}, Resolution=(domain_size.o.point_count - 1).props(width=100.0, hide=True), Degree=degree.output, Clamped=clamped.output, Cyclic=cyclic.output, **{"Use Custom t": True, "Custom t": t_k, "Min Parameter": min_parameter.output, "Max Parameter": max_parameter.output}, Switch=True).props(width=261.38)
        sp_b_spline_basis = SPBSplineBasis(Degree=degree.output, **{"CP Count": sp_prepare_nurbs_curve_eval.o.virtual_cp_count, "t Count": sp_prepare_nurbs_curve_eval.o.t_count}, t=sp_prepare_nurbs_curve_eval.o.t, Knot=knot.output, **{"Max Parameter": max_parameter.output}).props(width=261.38)
        with g.Frame():
            integer_math = (sp_prepare_nurbs_curve_eval.o.virtual_cp_count * sp_prepare_nurbs_curve_eval.o.t_count).props(hide=True)
            points = g.Points(integer_math).props(hide=True)
        reroute_5 = g.Reroute(input=points.o.points).props(width=19.0)
        reroute_6 = g.Reroute(input=g.BooleanMath.subtract(is_symmetric, cyclic.output).props(width=100.0, hide=True).o.boolean).props(width=19.0)
        reroute_7 = g.Reroute(input=cyclic.output).props(width=19.0)
        with g.Frame("Cyclic"):
            combine_bundle = g.CombineBundle()
            combine_bundle.items.integer(sp_prepare_nurbs_curve_eval.o.cp_index, "CP Index")
            combine_bundle.items.integer(sp_prepare_nurbs_curve_eval.o.t_index, "t Index")
            combine_bundle.items.float(sp_b_spline_basis, "Basis")
            combine_bundle.items.boolean(True, "Has solution")
            sp_wrap_basis_matrix = SPWrapBasisMatrix(**{"virtual cp count": sp_prepare_nurbs_curve_eval.o.virtual_cp_count, "cp count": domain_size.o.point_count}, Degree=degree.output, **{"basis support": points}, Basis=sp_b_spline_basis).props(width=216.92)
            combine_bundle_1 = g.CombineBundle()
            combine_bundle_1.items.integer(sp_wrap_basis_matrix.o.cp_index, "CP Index")
            combine_bundle_1.items.integer(sp_wrap_basis_matrix.o.t_index, "t Index")
            combine_bundle_1.items.float(sp_wrap_basis_matrix.o.basis, "Basis")
            combine_bundle_1.items.boolean(sp_wrap_basis_matrix.o.has_solution, "Has solution")
            separate_bundle_1 = g.SeparateBundle(reroute_7.o.output.switch.bundle(combine_bundle.o.bundle, combine_bundle_1.o.bundle))
            cp_index = separate_bundle_1.items.integer("CP Index")
            t_index = separate_bundle_1.items.integer("t Index")
            basis = separate_bundle_1.items.float("Basis")
            has_solution = separate_bundle_1.items.boolean("Has solution")
            field_to_list = g.FieldToList(count=(reroute_2.o.output * reroute_2).props(hide=True), items={"Basis": basis.output})
        boolean_math = (~reroute_7.o.output).props(hide=True)
        _sp_invert_matrix_lu_gaussian_elimination = SPInvertMatrixLUGaussianElimination(Size=reroute_2, Matrix=basis.output).props(width=313.13, warning_propagation="NONE")
        sp_invert_matrix_lu_gaussian_elimination_list = SPInvertMatrixLUGaussianEliminationList(Size=reroute_2, Matrix=field_to_list, **{"Already sorted for pivot": boolean_math}).props(width=313.13, warning_propagation="NONE")
        sp_invert_centrosymmetric_matrix_list = SPInvertCentrosymmetricMatrixList(Size=reroute_2, Matrix=field_to_list, **{"Already sorted for pivot": boolean_math}).props(width=313.13, warning_propagation="NONE")
        switch = reroute_6.o.output.switch.float(sp_invert_matrix_lu_gaussian_elimination_list, sp_invert_centrosymmetric_matrix_list)
        get_list_item = switch[g.Index()]
        sp_evaluate_nurbs = SPEvaluateNURBS(**{"Control Geom": reroute, "CP Count": reroute_3, "CP Index": cp_index.output, "t Index": t_index.output, "Parametric Space Geom": reroute, "Basis support": reroute_5}, Basis=get_list_item).props(width=300.27)
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": sp_evaluate_nurbs, "Knot support": knot_support.output, "Unique Knot": unique_knot.output}, Multiplicity=multiplicity.output).props(width=221.1)
        sample_index = g.SampleIndex.point.float(reroute_5, get_list_item.point.total(t_index.output), g.Index())
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_4, "n (col count)": reroute_4}, Matrix=sample_index)
        has_solution.output.switch.geometry(reroute, sp_store_segment_knot) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (3742.94, -110.59), None, (("Group ID", "Separate Bundle.001", "t Index"), ("Value", "Get List Item.001", "Value"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (904.02, 143.74), None, (("Boolean", "Group Input", "Is Symmetric"), ("Boolean#1", "Separate Bundle.002", "Cyclic"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (2480.29, -456.95), None, (("Boolean", "Reroute.003", "Output"), )),
            "Combine Bundle": ("NodeCombineBundle", (298.65, -212.42), "Frame.001", (("Basis", "Group.008", "Basis"), ("CP Index", "Group.008", "CP Index"), ("Has solution", "Group.008", "Has solution"), ("t Index", "Group.008", "t Index"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (298.09, -36.17), "Frame.001", (("Basis", "Group.022", "Matrix (t_count*CP_count)"), ("CP Index", "Group.023", "CP index"), ("t Index", "Group.023", "t index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (502.84, 179.77), None, (("Geometry", "Group Input", "Geometry"), )),
            "Field to List": ("GeometryNodeFieldToList", (850.44, -311.93), "Frame.001", (("Basis", "Separate Bundle.001", "Basis"), ("Count", "Integer Math", "Value"), )),
            "Frame": ("NodeFrame", (1266.35, 353.44), None, ()),
            "Frame.001": ("NodeFrame", (1597.24, 31.8), None, ()),
            "Get List Item.001": ("GeometryNodeListGetItem", (3263.66, -98.25), None, (("Index", "Index.002", "Index"), ("List", "Switch.003", "Output"), )),
            "Group": ("GeometryNodeGroup", (3626.29, -328.47), None, (("Matrix", "Sample Index", "Value"), ("m (row count)", "Reroute.012", "Output"), ("n (col count)", "Reroute.012", "Output"), )),
            "Group Input": ("NodeGroupInput", (232.48, 228.43), None, ()),
            "Group Output": ("NodeGroupOutput", (4677.68, 81.85), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (4113.77, 236.89), None, (("Knot support", "Separate Bundle.002", "Knot Support"), ("Multiplicity", "Separate Bundle.002", "Multiplicity"), ("Segment CP", "Group.010", "Evaluated Geom"), ("Unique Knot", "Separate Bundle.002", "Unique Knot"), )),
            "Group.006": ("GeometryNodeGroup", (2797.25, 470.84), None, (("Matrix", "Separate Bundle.001", "Basis"), ("Size", "Reroute", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (2675.72, -22.54), None, (("Already sorted for pivot", "Boolean Math.001", "Boolean"), ("Matrix", "Field to List", "Basis"), ("Size", "Reroute", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (30.07, -162.7), "Frame.001", (("Basis", "Group.022", "Matrix (t_count*CP_count)"), ("Degree", "Separate Bundle.002", "Degree"), ("basis support", "Points", "Points"), ("cp count", "Domain Size", "Point Count"), ("virtual cp count", "Group.023", "Virtual CP Count"), )),
            "Group.009": ("GeometryNodeGroup", (2667.59, -183.74), None, (("Already sorted for pivot", "Boolean Math.001", "Boolean"), ("Matrix", "Field to List", "Basis"), ("Size", "Reroute", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (3685.45, 352.62), None, (("Basis", "Get List Item.001", "Value"), ("Basis support", "Reroute.001", "Output"), ("CP Count", "Reroute.030", "Output"), ("CP Index", "Separate Bundle.001", "CP Index"), ("Control Geom", "Reroute.022", "Output"), ("Parametric Space Geom", "Reroute.022", "Output"), ("t Index", "Separate Bundle.001", "t Index"), )),
            "Group.022": ("GeometryNodeGroup", (1245.14, -78.23), None, (("CP Count", "Group.023", "Virtual CP Count"), ("Degree", "Separate Bundle.002", "Degree"), ("Knot", "Separate Bundle.002", "Knot"), ("Max Parameter", "Separate Bundle.002", "Max Parameter"), ("t", "Group.023", "t"), ("t Count", "Group.023", "t count"), )),
            "Group.023": ("GeometryNodeGroup", (874.89, 9.34), None, (("Clamped", "Separate Bundle.002", "Clamped"), ("Control Geom", "Group Input", "Geometry"), ("Custom t", "Group Input", "t_k"), ("Cyclic", "Separate Bundle.002", "Cyclic"), ("Degree", "Separate Bundle.002", "Degree"), ("Max Parameter", "Separate Bundle.002", "Max Parameter"), ("Min Parameter", "Separate Bundle.002", "Min Parameter"), ("Resolution", "Integer Math.002", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (3902.13, -218.79), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (3047.96, -308.35), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (849.63, -278.95), "Frame.001", (("Value", "Reroute", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (506.26, 130.59), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (30.22, -34.38), "Frame", (("Value", "Group.023", "Virtual CP Count"), ("Value#1", "Group.023", "t count"), )),
            "Points": ("GeometryNodePoints", (34.23, -84.5), "Frame", (("Count", "Integer Math.003", "Value"), )),
            "Reroute": ("NodeReroute", (2478.65, 39.59), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.001": ("NodeReroute", (3187.66, 256.87), None, (("Input", "Points", "Points"), )),
            "Reroute.002": ("NodeReroute", (2920.47, 127.46), None, (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.003": ("NodeReroute", (2030.99, -420.85), None, (("Input", "Separate Bundle.002", "Cyclic"), )),
            "Reroute.004": ("NodeReroute", (2469.33, 177.71), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.012": ("NodeReroute", (3572.98, -387.99), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.022": ("NodeReroute", (3189.5, 202.69), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.025": ("NodeReroute", (2400.82, 177.71), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.030": ("NodeReroute", (3182.76, 177.71), None, (("Input", "Reroute.004", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (4138.09, -50.87), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Index.001", "Index"), ("Value", "Accumulate Field", "Total"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (671.68, -110.2), "Frame.001", (("Bundle", "Switch.002", "Output"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (415.31, -57.5), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Switch.001": ("GeometryNodeSwitch", (4478.97, 95.73), None, (("False", "Reroute.022", "Output"), ("Switch", "Separate Bundle.001", "Has solution"), ("True", "Group.001", "Segment CP"), )),
            "Switch.002": ("GeometryNodeSwitch", (493.79, -105.56), "Frame.001", (("False", "Combine Bundle.001", "Bundle"), ("Switch", "Reroute.003", "Output"), ("True", "Combine Bundle", "Bundle"), )),
            "Switch.003": ("GeometryNodeSwitch", (3068.85, -107.81), None, (("False", "Group.007", "Inverted Matrix"), ("Switch", "Reroute.002", "Output"), ("True", "Group.009", "Output"), )),
        }