from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPPrepareNurbsPatchEval import SPPrepareNurbsPatchEval
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.math_utils.SPProductOfCollocationsMatrices import SPProductOfCollocationsMatrices


class SPEvaluateNURBSPatch(CustomGeometryGroup):
    _name = "SP - Evaluate NURBS Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Evaluate NURBS at input UV points", "default_group_node_width": 190, "node_tool_idname": "geometry.sp_evaluate_nurbs_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        max_u = tree.inputs.float("Max U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        geometry = tree.outputs.geometry("Geometry")

        _field_to_list = g.FieldToList(items={"Knot U": knot_u})
        _field_to_list_1 = g.FieldToList(items={"Knot U": knot_v})
        sp_prepare_nurbs_patch_eval = SPPrepareNurbsPatchEval(**{"Geom Info": geom_info, "UV Mesh": uv_mesh}).props(width=250.89)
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
        reroute_9 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.cp_index).props(width=19.0)
        _reroute_10 = g.Reroute().props(width=19.0)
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
        with g.Frame():
            reroute_11 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.virtual_u_count).props(width=19.0)
            reroute_12 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.t_count).props(width=19.0)
            reroute_13 = g.Reroute(input=sp_prepare_nurbs_patch_eval.o.cp_virtual_count).props(width=19.0)
            sp_b_spline_basis = SPBSplineBasis(Degree=degree_v.output, **{"CP Count": sp_prepare_nurbs_patch_eval.o.virtual_v_count, "t Count": reroute_12}, t=sp_prepare_nurbs_patch_eval.o.v, Knot=knot_v, **{"Max Parameter": max_v}).props(width=238.31)
            sp_b_spline_basis_1 = SPBSplineBasis(Degree=degree_u.output, **{"CP Count": reroute_11, "t Count": reroute_12}, t=sp_prepare_nurbs_patch_eval.o.u, Knot=knot_u, **{"Max Parameter": max_u}).props(width=243.14)
            sp_product_of_collocations_matrices = SPProductOfCollocationsMatrices(**{"CP Count": reroute_13, "t Count": reroute_12, "U Count": reroute_11, "Basis U": sp_b_spline_basis_1, "Basis V": sp_b_spline_basis}).props(width=241.55)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_12, "n (col count)": reroute_11}, Matrix=sp_b_spline_basis_1).props(width=241.55)
        _sp_matrix_viewer_1 = SPMatrixViewer(**{"m (row count)": reroute_12, "n (col count)": sp_prepare_nurbs_patch_eval.o.virtual_v_count}, Matrix=sp_b_spline_basis).props(width=241.55)
        reroute_14 = g.Reroute(input=grid.output).props(width=19.0)
        with g.Frame("Weights"):
            named_attribute = g.NamedAttribute.float("Weight")
            boolean_math = (g.Compare.float.not_equal(named_attribute.o.attribute, 0.0, 0.0).props(hide=True).o.result & named_attribute.o.exists).props(hide=True)
            sample_index = g.SampleIndex.point.float(reroute_14, boolean_math.switch.float(1.0, named_attribute.o.attribute), reroute_9)
        _sp_matrix_viewer_2 = SPMatrixViewer(**{"m (row count)": g.Reroute(input=reroute_12.o.output).props(width=19.0), "n (col count)": g.Reroute(input=reroute_13.o.output).props(width=19.0)}, Matrix=g.Reroute(input=sp_product_of_collocations_matrices.o.value).props(width=19.0)).props(width=241.55)
        math_1 = (sample_index.o.value * sp_product_of_collocations_matrices.o.value).props(width=100.0, hide=True)
        (
            SPEvaluateNURBS(**{"Control Geom": reroute_14, "CP Count": sp_prepare_nurbs_patch_eval.o.cp_virtual_count, "CP Index": reroute_9, "t Index": sp_prepare_nurbs_patch_eval.o.t_index, "Parametric Space Geom": g.Reroute(input=uv_mesh).props(width=19.0), "Basis support": sp_product_of_collocations_matrices}, Basis=math_1).props(width=300.27)
            >> geometry
        )
        _viewer = g.Viewer()

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.004": ("FunctionNodeBooleanMath", (209.38, -40.42), "Frame.002", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Named Attribute.001", "Exists"), )),
            "Compare.002": ("FunctionNodeCompare", (36.16, -47.58), "Frame.002", (("A", "Named Attribute.001", "Attribute"), )),
            "Field to List": ("GeometryNodeFieldToList", (-1515.69, -270.87), None, (("Knot U", "Group Input", "Knot U"), )),
            "Field to List.001": ("GeometryNodeFieldToList", (-1517.19, -375.01), None, (("Knot U", "Group Input", "Knot V"), )),
            "Frame.001": ("NodeFrame", (-1021.77, -238.93), None, ()),
            "Frame.002": ("NodeFrame", (-505.59, 742.27), None, ()),
            "Frame.006": ("NodeFrame", (-620.51, 171.0), None, ()),
            "Group": ("GeometryNodeGroup", (393.66, -30.07), "Frame.006", (("Basis U", "Group.007", "Matrix (t_count*CP_count)"), ("Basis V", "Group.006", "Matrix (t_count*CP_count)"), ("CP Count", "Reroute.100", "Output"), ("U Count", "Reroute.009", "Output"), ("t Count", "Reroute.097", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2029.66, 14.94), None, ()),
            "Group Output": ("NodeGroupOutput", (876.99, 456.62), None, (("Geometry", "Group.009", "Evaluated Geom"), )),
            "Group.003": ("GeometryNodeGroup", (336.44, -183.21), None, (("Matrix", "Reroute.016", "Output"), ("m (row count)", "Reroute.020", "Output"), ("n (col count)", "Reroute.022", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-1274.33, 420.49), None, (("Geom Info", "Group Input", "Geom Info"), ("UV Mesh", "Group Input", "UV Mesh"), )),
            "Group.005": ("GeometryNodeGroup", (-203.81, -594.8), None, (("Matrix", "Group.007", "Matrix (t_count*CP_count)"), ("m (row count)", "Reroute.097", "Output"), ("n (col count)", "Reroute.009", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (91.98, -429.39), "Frame.006", (("CP Count", "Group.004", "Virtual V Count"), ("Degree", "Separate Bundle", "Degree V"), ("Knot", "Group Input", "Knot V"), ("Max Parameter", "Group Input", "Max V"), ("t", "Group.004", "v"), ("t Count", "Reroute.097", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (95.49, -202.53), "Frame.006", (("CP Count", "Reroute.009", "Output"), ("Degree", "Separate Bundle", "Degree U"), ("Knot", "Group Input", "Knot U"), ("Max Parameter", "Group Input", "Max U"), ("t", "Group.004", "u"), ("t Count", "Reroute.097", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (-218.69, -800.05), None, (("Matrix", "Group.006", "Matrix (t_count*CP_count)"), ("m (row count)", "Reroute.097", "Output"), ("n (col count)", "Group.004", "Virtual V Count"), )),
            "Group.009": ("GeometryNodeGroup", (492.29, 474.86), None, (("Basis", "Math", "Value"), ("Basis support", "Group", "Basis Support"), ("CP Count", "Group.004", "CP Virtual Count"), ("CP Index", "Reroute.015", "Output"), ("Control Geom", "Reroute.001", "Output"), ("Parametric Space Geom", "Reroute.002", "Output"), ("t Index", "Group.004", "t Index"), )),
            "Math": ("ShaderNodeMath", (253.89, 112.93), None, (("Value", "Sample Index.002", "Value"), ("Value#1", "Group", "Value"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.41, -85.52), "Frame.002", ()),
            "Reroute.001": ("NodeReroute", (-163.91, 420.76), None, (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.002": ("NodeReroute", (-289.7, 297.54), None, (("Input", "Group Input", "UV Mesh"), )),
            "Reroute.003": ("NodeReroute", (35.21, -81.74), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (35.21, -238.74), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (73.13, -112.08), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (73.13, -262.95), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (73.13, -146.57), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (73.13, -297.43), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (35.21, -204.07), "Frame.006", (("Input", "Group.004", "Virtual U Count"), )),
            "Reroute.010": ("NodeReroute", (73.13, -184.59), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (73.13, -330.33), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (55.01, -41.06), "Frame.001", ()),
            "Reroute.015": ("NodeReroute", (-167.15, 353.8), None, (("Input", "Group.004", "CP Index"), )),
            "Reroute.016": ("NodeReroute", (268.44, -320.82), None, (("Input", "Group", "Value"), )),
            "Reroute.020": ("NodeReroute", (268.44, -298.47), None, (("Input", "Reroute.097", "Output"), )),
            "Reroute.022": ("NodeReroute", (268.44, -276.12), None, (("Input", "Reroute.100", "Output"), )),
            "Reroute.063": ("NodeReroute", (-1469.2, -2012.96), None, ()),
            "Reroute.097": ("NodeReroute", (43.14, -172.13), "Frame.006", (("Input", "Group.004", "t Count"), )),
            "Reroute.100": ("NodeReroute", (47.07, -138.35), "Frame.006", (("Input", "Group.004", "CP Virtual Count"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (390.5, -36.15), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Index", "Reroute.015", "Output"), ("Value", "Switch.005", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1744.25, 390.02), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Switch.005": ("GeometryNodeSwitch", (211.5, -74.09), "Frame.002", (("Switch", "Boolean Math.004", "Boolean"), ("True", "Named Attribute.001", "Attribute"), )),
            "Viewer": ("GeometryNodeViewer", (598.91, -77.88), None, ()),
        }