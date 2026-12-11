from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPLeastSquaresSolveList import SPLeastSquaresSolveList
from nodebpy_lib.SPParameterRangeFromKnotALT import SPParameterRangeFromKnotALT
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.math_utils.SPProductOfCollocationsMatrices import SPProductOfCollocationsMatrices
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPFitNURBSPatchFromKnotIntern(CustomGeometryGroup):
    _name = "SP - Fit NURBS Patch from Knot [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Evaluate NURBS at input UV points", "default_group_node_width": 250, "node_tool_idname": "geometry.sp_fit_nurbs_patch_from_knot_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        degree_u = tree.inputs.integer("Degree U", 1, min_value=1)
        degree_v = tree.inputs.integer("Degree V", 1, min_value=1)
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        samples = tree.inputs.geometry("Samples")
        u_parameter = tree.inputs.float("U Parameter", 0.0)
        v_parameter = tree.inputs.float("V Parameter", 0.0)
        max_u = tree.inputs.float("Max U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        pivot = tree.inputs.boolean("Pivot", True, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("Weights"):
            named_attribute = g.NamedAttribute.float("Weight").props(mute=True)
            _sample_index = g.SampleIndex.point.float(value=named_attribute.o.exists.switch.float(1.0, named_attribute.o.attribute).props(mute=True)).props(mute=True)
        reroute = g.Reroute(input=samples).props(label="Samples", width=19.0)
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
        reroute_10 = g.Reroute(input=control_geom).props(width=19.0)
        _reroute_11 = g.Reroute().props(width=19.0)
        reroute_12 = g.Reroute(input=knot_u).props(width=19.0)
        reroute_13 = g.Reroute(input=knot_v).props(width=19.0)
        reroute_14 = g.Reroute(input=g.Reroute(input=degree_v).props(label="Degree V", width=19.0).o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=v_count).props(label="V Count", width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=u_count).props(label="U Count", width=19.0)
        with g.Frame():
            domain_size = g.DomainSize(reroute).props(width=100.0, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_18 = g.Reroute(input=domain_size.o.point_count).props(label="t count", width=19.0)
            reroute_19 = g.Reroute(input=(reroute_17.o.output * reroute_15).props(width=100.0, hide=True)).props(label="CP Count", width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_18}, Index=g.Index())
        reroute_20 = g.Reroute(input=g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="CP index", width=19.0).o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="Point index", width=19.0).o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=g.Reroute(input=reroute_18.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=g.Reroute(input=reroute_19.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_27 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=g.Reroute(input=degree_u).props(label="Degree U", width=19.0).o.output).props(width=19.0)
        with g.Frame("t"):
            reroute_30 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            sp_parameter_range_from_knot_alt = SPParameterRangeFromKnotALT(t=g.Reroute(input=u_parameter).props(width=19.0).o.output.clamp().props(hide=True), **{"Knot Support": reroute_30}, Knot=g.Reroute(input=reroute_12.o.output).props(width=19.0), Degree=g.Reroute(input=reroute_29.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=reroute_25.o.output).props(width=19.0)}).props(width=197.36)
            sp_parameter_range_from_knot_alt_1 = SPParameterRangeFromKnotALT(t=g.Reroute(input=v_parameter).props(width=19.0).o.output.clamp().props(hide=True), **{"Knot Support": reroute_30}, Knot=g.Reroute(input=reroute_13.o.output).props(width=19.0), Degree=g.Reroute(input=reroute_14.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=reroute_16.o.output).props(width=19.0)}).props(width=197.36)
        with g.Frame():
            reroute_31 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
            reroute_32 = g.Reroute(input=reroute_25.o.output).props(width=19.0)
            sp_b_spline_basis = SPBSplineBasis(Degree=g.Reroute(input=reroute_29.o.output).props(width=19.0), **{"CP Count": reroute_32, "t Count": reroute_31}, t=sp_parameter_range_from_knot_alt, Knot=g.Reroute(input=reroute_12.o.output).props(width=19.0), **{"Max Parameter": max_u}).props(width=243.14)
            sp_b_spline_basis_1 = SPBSplineBasis(Degree=g.Reroute(input=reroute_14.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=reroute_16.o.output).props(width=19.0), "t Count": reroute_31}, t=sp_parameter_range_from_knot_alt_1, Knot=g.Reroute(input=reroute_13.o.output).props(width=19.0), **{"Max Parameter": max_v}).props(width=238.31)
            sp_product_of_collocations_matrices = SPProductOfCollocationsMatrices(**{"CP Count": g.Reroute(input=reroute_26.o.output).props(width=19.0), "t Count": reroute_31, "U Count": reroute_32, "Basis U": sp_b_spline_basis, "Basis V": sp_b_spline_basis_1}).props(width=241.55)
        field_to_list = g.FieldToList(count=reroute_28.o.output * reroute_24, items={"Value": sp_product_of_collocations_matrices.o.value})
        sp_least_squares_solve_list = SPLeastSquaresSolveList(n=reroute_28, m=reroute_24, Matrix=field_to_list, Pivot=g.Reroute(input=g.Reroute(input=pivot).props(width=19.0).o.output).props(width=19.0)).props(width=368.34)
        get_list_item = sp_least_squares_solve_list.o.matrix_m_l[g.Index()]
        (
            SPEvaluateNURBS(**{"Control Geom": g.Reroute(input=reroute.o.output).props(width=19.0), "CP Count": reroute_23, "CP Index": reroute_21, "t Index": reroute_20, "Parametric Space Geom": g.Reroute(input=reroute_10.o.output).props(width=19.0), "Basis support": sp_product_of_collocations_matrices}, Basis=get_list_item).props(width=232.83)
            >> geometry
        )
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_27, "n (col count)": reroute_23}, Matrix=get_list_item).props(width=227.59)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Clamp": ("ShaderNodeClamp", (107.03, -354.55), "Frame.004", (("Value", "Reroute.020", "Output"), )),
            "Clamp.001": ("ShaderNodeClamp", (109.76, -315.42), "Frame.004", (("Value", "Reroute.002", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (30.19, -34.21), "Frame", (("Geometry", "Reroute.001", "Output"), )),
            "Field to List": ("GeometryNodeFieldToList", (-166.4, -555.22), None, (("Count", "Integer Math", "Value"), ("Value", "Group", "Value"), )),
            "Frame": ("NodeFrame", (-2656.59, 221.08), None, ()),
            "Frame.001": ("NodeFrame", (19.88, -773.45), None, ()),
            "Frame.002": ("NodeFrame", (-1707.35, 307.09), None, ()),
            "Frame.004": ("NodeFrame", (-2095.07, -567.49), None, ()),
            "Frame.006": ("NodeFrame", (-1288.6, -384.35), None, ()),
            "Get List Item": ("GeometryNodeListGetItem", (440.58, -453.29), None, (("Index", "Index", "Index"), ("List", "Group.005", "Matrix m*l"), )),
            "Group": ("GeometryNodeGroup", (547.34, -30.26), "Frame.006", (("Basis U", "Group.007", "Matrix (t_count*CP_count)"), ("Basis V", "Group.006", "Matrix (t_count*CP_count)"), ("CP Count", "Reroute.042", "Output"), ("U Count", "Reroute.036", "Output"), ("t Count", "Reroute.039", "Output"), )),
            "Group Input": ("NodeGroupInput", (-3127.3, -68.1), None, ()),
            "Group Output": ("NodeGroupOutput", (1031.0, -2.7), None, (("Geometry", "SP - Evaluate NURBS", "Evaluated Geom"), )),
            "Group.001": ("GeometryNodeGroup", (398.54, -36.03), "Frame.004", (("CP Count", "Reroute.116", "Output"), ("Degree", "Reroute.115", "Output"), ("Knot", "Reroute.009", "Output"), ("Knot Support", "Reroute.052", "Output"), ("t", "Clamp.001", "Result"), )),
            "Group.002": ("GeometryNodeGroup", (396.47, -272.21), "Frame.004", (("CP Count", "Reroute.114", "Output"), ("Degree", "Reroute.117", "Output"), ("Knot", "Reroute.031", "Output"), ("Knot Support", "Reroute.052", "Output"), ("t", "Clamp", "Result"), )),
            "Group.005": ("GeometryNodeGroup", (32.33, -441.07), None, (("Matrix", "Field to List", "Value"), ("Pivot", "Reroute.022", "Output"), ("m", "Reroute.021", "Output"), ("n", "Reroute.014", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (226.78, -427.97), "Frame.006", (("CP Count", "Reroute.029", "Output"), ("Degree", "Reroute.051", "Output"), ("Knot", "Reroute.018", "Output"), ("Max Parameter", "Group Input", "Max V"), ("t", "Group.002", "t"), ("t Count", "Reroute.039", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (223.06, -214.9), "Frame.006", (("CP Count", "Reroute.036", "Output"), ("Degree", "Reroute.033", "Output"), ("Knot", "Reroute.019", "Output"), ("Max Parameter", "Group Input", "Max U"), ("t", "Group.001", "t"), ("t Count", "Reroute.039", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-2189.32, 383.14), None, (("Index", "Index.001", "Index"), ("U Count", "Reroute.017", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (264.48, -601.44), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (-2375.04, 108.48), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-337.99, -543.54), None, (("Value", "Reroute.014", "Output"), ("Value#1", "Reroute.021", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.96, -79.21), "Frame", (("Value", "Reroute.107", "Output"), ("Value#1", "Reroute.104", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.13, -132.03), "Frame.002", ()),
            "Reroute": ("NodeReroute", (60.23, -123.84), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.001": ("NodeReroute", (-2753.82, -259.06), None, (("Input", "Group Input", "Samples"), )),
            "Reroute.002": ("NodeReroute", (36.63, -332.84), "Frame.004", (("Input", "Group Input", "U Parameter"), )),
            "Reroute.003": ("NodeReroute", (35.21, -81.74), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (35.21, -238.74), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (73.13, -112.08), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (73.13, -262.95), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (73.13, -146.57), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (73.13, -297.43), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (265.07, -163.79), "Frame.004", (("Input", "Reroute.084", "Output"), )),
            "Reroute.010": ("NodeReroute", (73.13, -184.59), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (73.13, -330.33), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (55.01, -41.06), "Frame.001", ()),
            "Reroute.013": ("NodeReroute", (-901.56, 316.09), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.014": ("NodeReroute", (-372.81, -456.59), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.015": ("NodeReroute", (-1960.31, 323.52), None, (("Input", "Group.010", "Index V"), )),
            "Reroute.016": ("NodeReroute", (-612.19, -92.15), None, (("Input", "Reroute.097", "Output"), )),
            "Reroute.017": ("NodeReroute", (170.06, -45.89), "Frame", (("Input", "Domain Size.001", "Point Count"), )),
            "Reroute.018": ("NodeReroute", (35.21, -316.56), "Frame.006", (("Input", "Reroute.085", "Output"), )),
            "Reroute.019": ("NodeReroute", (35.21, -288.01), "Frame.006", (("Input", "Reroute.084", "Output"), )),
            "Reroute.020": ("NodeReroute", (35.21, -349.84), "Frame.004", (("Input", "Group Input", "V Parameter"), )),
            "Reroute.021": ("NodeReroute", (-381.27, -467.62), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.022": ("NodeReroute", (-299.94, -1167.48), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.023": ("NodeReroute", (-2404.97, -1165.85), None, (("Input", "Group Input", "Pivot"), )),
            "Reroute.025": ("NodeReroute", (-601.53, -76.84), None, (("Input", "Reroute.100", "Output"), )),
            "Reroute.028": ("NodeReroute", (170.45, -90.84), "Frame", (("Input", "Integer Math.006", "Value"), )),
            "Reroute.029": ("NodeReroute", (44.78, -188.5), "Frame.006", (("Input", "Reroute.030", "Output"), )),
            "Reroute.030": ("NodeReroute", (-2085.61, -197.34), None, (("Input", "Reroute.104", "Output"), )),
            "Reroute.031": ("NodeReroute", (256.05, -176.33), "Frame.004", (("Input", "Reroute.085", "Output"), )),
            "Reroute.033": ("NodeReroute", (42.26, -130.42), "Frame.006", (("Input", "Reroute.053", "Output"), )),
            "Reroute.034": ("NodeReroute", (-2074.26, -178.77), None, (("Input", "Reroute.107", "Output"), )),
            "Reroute.035": ("NodeReroute", (-320.93, -276.88), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.036": ("NodeReroute", (43.52, -169.39), "Frame.006", (("Input", "Reroute.034", "Output"), )),
            "Reroute.037": ("NodeReroute", (-1987.5, -118.56), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.039": ("NodeReroute", (112.97, -151.98), "Frame.006", (("Input", "Reroute.097", "Output"), )),
            "Reroute.040": ("NodeReroute", (-894.08, 341.31), None, (("Input", "Reroute.043", "Output"), )),
            "Reroute.042": ("NodeReroute", (133.4, -127.59), "Frame.006", (("Input", "Reroute.100", "Output"), )),
            "Reroute.043": ("NodeReroute", (-1959.55, 344.45), None, (("Input", "Group.010", "Index U"), )),
            "Reroute.051": ("NodeReroute", (43.52, -150.14), "Frame.006", (("Input", "Reroute.054", "Output"), )),
            "Reroute.052": ("NodeReroute", (287.08, -42.75), "Frame.004", (("Input", "Reroute.037", "Output"), )),
            "Reroute.053": ("NodeReroute", (-2051.54, -141.63), None, (("Input", "Reroute.108", "Output"), )),
            "Reroute.054": ("NodeReroute", (-2062.9, -160.2), None, (("Input", "Reroute.103", "Output"), )),
            "Reroute.063": ("NodeReroute", (-1469.2, -2012.96), None, ()),
            "Reroute.076": ("NodeReroute", (-2372.37, -71.16), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.079": ("NodeReroute", (-2322.17, -90.27), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.084": ("NodeReroute", (-2106.48, -219.62), None, (("Input", "Group Input", "Knot U"), )),
            "Reroute.085": ("NodeReroute", (-2113.67, -240.7), None, (("Input", "Group Input", "Knot V"), )),
            "Reroute.097": ("NodeReroute", (-1503.11, -99.92), None, (("Input", "Reroute.079", "Output"), )),
            "Reroute.100": ("NodeReroute", (-1486.48, -76.18), None, (("Input", "Reroute.076", "Output"), )),
            "Reroute.103": ("NodeReroute", (-2939.67, -147.78), None, (("Input", "Group Input", "Degree V"), )),
            "Reroute.104": ("NodeReroute", (-2939.67, -193.3), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.107": ("NodeReroute", (-2939.67, -170.54), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.108": ("NodeReroute", (-2939.67, -125.01), None, (("Input", "Group Input", "Degree U"), )),
            "Reroute.114": ("NodeReroute", (219.97, -226.46), "Frame.004", (("Input", "Reroute.030", "Output"), )),
            "Reroute.115": ("NodeReroute", (247.03, -188.86), "Frame.004", (("Input", "Reroute.053", "Output"), )),
            "Reroute.116": ("NodeReroute", (228.99, -213.93), "Frame.004", (("Input", "Reroute.034", "Output"), )),
            "Reroute.117": ("NodeReroute", (238.01, -201.4), "Frame.004", (("Input", "Reroute.054", "Output"), )),
            "SP - Evaluate NURBS": ("GeometryNodeGroup", (711.08, -6.27), None, (("Basis", "Get List Item", "Value"), ("Basis support", "Group", "Basis Support"), ("CP Count", "Reroute.016", "Output"), ("CP Index", "Reroute.040", "Output"), ("Control Geom", "Reroute.035", "Output"), ("Parametric Space Geom", "Reroute", "Output"), ("t Index", "Reroute.013", "Output"), )),
            "SP - Matrix viewer": ("GeometryNodeGroup", (892.69, -345.6), None, (("Matrix", "Get List Item", "Value"), ("m (row count)", "Reroute.025", "Output"), ("n (col count)", "Reroute.016", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (421.31, -36.12), "Frame.002", (("Value", "Switch.005", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (227.15, -120.6), "Frame.002", (("Switch", "Named Attribute", "Exists"), ("True", "Named Attribute", "Attribute"), )),
        }