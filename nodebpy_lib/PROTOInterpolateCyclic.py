from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPInvertCentrosymmetricMatrix import SPInvertCentrosymmetricMatrix
from nodebpy_lib.SPInvertMatrixLUGaussianElimination import SPInvertMatrixLUGaussianElimination
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples
from nodebpy_lib.SPPrepareNURBSCurveEval import SPPrepareNURBSCurveEval
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPWrapBasisMatrix import SPWrapBasisMatrix
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class PROTOInterpolateCyclic(CustomGeometryGroup):
    _name = "PROTO Interpolate Cyclic"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.proto_interpolate_cyclic", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        parametrization = tree.inputs.menu("Parametrization", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(parametrization, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3})
        curve_to_mesh = ((geometry >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh}, Clamped=False, **{"On Closed Wire": True}).props(width=180.0)
        reroute = g.Reroute(input=menu_switch.o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            separate_bundle = g.SeparateBundle(sp_segment_info)
            separate_bundle.items.integer("Type", structure_type="SINGLE")
            point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle.items.geometry("Knot Support", structure_type="")
            separate_bundle.items.float("Knot", structure_type="FIELD")
            separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            integer_math = point_count.output - 1
            extrude_mesh = g.ExtrudeMesh.vertices(reroute_2, g.Compare.integer.equal(g.Index(), integer_math), g.Position().o.position.point.at() - g.Position().o.position.point.at(integer_math))
            switch = (g.Compare.integer.equal(reroute, 0).o.result & cyclic.output).switch.geometry(reroute_2, extrude_mesh).props(hide=True)
            sp_parametrize_segment_samples = SPParametrizeSegmentSamples(**{"Segment CP": switch}, Method=reroute).props(width=285.56)
            boolean_math = sp_parametrize_segment_samples.o.is_symmetric & (~cyclic.output).props(hide=True)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        domain_size = g.DomainSize(reroute_3).props(label="P count", hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=domain_size.o.point_count).props(label="j", width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        boolean_math_1 = cyclic.output & g.Compare.integer.equal(menu_switch.o.output, 3)
        separate_bundle_1 = g.SeparateBundle(g.Reroute(input=sp_segment_info.o.segment_info).props(width=19.0))
        separate_bundle_1.items.integer("Type", structure_type="SINGLE")
        separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle_1.items.geometry("Knot Support", structure_type="")
        knot = separate_bundle_1.items.float("Knot", structure_type="FIELD")
        separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter_1 = separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
        cyclic_1 = separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
        sp_prepare_nurbs_curve_eval = SPPrepareNURBSCurveEval(**{"Control Geom": reroute_3}, Resolution=(domain_size.o.point_count - 1).props(hide=True), Degree=degree.output, Clamped=clamped.output, Cyclic=cyclic_1.output, **{"Use Custom t": True, "Custom t": sp_parametrize_segment_samples.o.t_k, "Min Parameter": min_parameter_1.output, "Max Parameter": max_parameter.output}, Switch=True).props(width=261.38)
        sp_b_spline_basis = SPBSplineBasis(Degree=degree.output, **{"CP Count": sp_prepare_nurbs_curve_eval.o.virtual_cp_count, "t Count": sp_prepare_nurbs_curve_eval.o.t_count}, t=sp_prepare_nurbs_curve_eval.o.t, Knot=knot.output, **{"Max Parameter": max_parameter.output}).props(width=261.38)
        with g.Frame():
            integer_math_1 = (sp_prepare_nurbs_curve_eval.o.virtual_cp_count * sp_prepare_nurbs_curve_eval.o.t_count).props(hide=True)
            points = g.Points(integer_math_1).props(hide=True)
        sp_wrap_basis_matrix = SPWrapBasisMatrix(**{"virtual cp count": sp_prepare_nurbs_curve_eval.o.virtual_cp_count, "cp count": domain_size.o.point_count}, Degree=degree.output, **{"basis support": points}, Basis=sp_b_spline_basis).props(width=216.92)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_7, "n (col count)": reroute_7}, Matrix=sp_wrap_basis_matrix.o.basis)
        reroute_8 = g.Reroute(input=sp_wrap_basis_matrix.o.basis).props(width=19.0)
        sp_invert_centrosymmetric_matrix = SPInvertCentrosymmetricMatrix(Size=reroute_5, Matrix=reroute_8).props(width=313.13, warning_propagation="NONE")
        sp_invert_matrix_lu_gaussian_elimination = SPInvertMatrixLUGaussianElimination(Size=reroute_5, Matrix=reroute_8).props(width=313.13, warning_propagation="NONE")
        switch_1 = boolean_math.switch.float(sp_invert_matrix_lu_gaussian_elimination, sp_invert_centrosymmetric_matrix)
        sp_evaluate_nurbs = SPEvaluateNURBS(**{"Control Geom": reroute_4, "CP Count": reroute_6, "CP Index": g.Reroute(input=sp_wrap_basis_matrix.o.cp_index).props(width=19.0), "t Index": g.Reroute(input=sp_wrap_basis_matrix.o.t_index).props(width=19.0), "Parametric Space Geom": reroute_4, "Basis support": points}, Basis=switch_1).props(width=300.27)
        (
            (sp_wrap_basis_matrix.o.has_solution & ~boolean_math_1).switch.geometry(reroute_4, sp_evaluate_nurbs)
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.float(min_parameter.output, "Min Parameter")
        _warning = g.Warning(show=boolean_math_1, message="Chebyshev not supported for cyclic curves").props(width=266.75)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1457.64, -479.5), "Frame", (("Boolean", "Group.003", "Is Symmetric"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1266.54, -592.18), "Frame", (("Boolean", "Separate Bundle", "Cyclic"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (630.59, -56.14), "Frame", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Separate Bundle", "Cyclic"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1576.0, -1738.71), None, (("Boolean", "Separate Bundle", "Cyclic"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (5685.49, -1088.12), None, (("Boolean", "Group.008", "Has solution"), ("Boolean#1", "Boolean Math.007", "Boolean"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (5436.38, -1216.45), None, (("Boolean", "Boolean Math.003", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (583.72, -306.03), "Frame", (("A", "Index.001", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (450.41, -36.98), "Frame", (("A", "Reroute.006", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (1391.61, -1751.66), None, (("A", "Menu Switch.001", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (334.01, -543.23), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (2982.12, -433.1), None, (("Geometry", "Reroute.008", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (577.57, -479.34), "Frame", (("Value", "Position", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (574.61, -609.35), "Frame", (("Index", "Integer Math", "Value"), ("Value", "Position.001", "Position"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (947.12, -250.94), "Frame", (("Mesh", "Reroute.001", "Output"), ("Offset", "Vector Math", "Vector"), ("Selection", "Compare", "Result"), )),
            "Frame": ("NodeFrame", (1060.94, -804.35), None, ()),
            "Frame.001": ("NodeFrame", (3922.94, -252.74), None, ()),
            "Group": ("GeometryNodeGroup", (654.91, -347.57), None, (("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Group Input": ("NodeGroupInput", (62.36, -472.99), None, ()),
            "Group Output": ("NodeGroupOutput", (6638.84, -427.8), None, (("Geometry", "Switch.002", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (5683.81, -632.86), None, (("Matrix", "Group.008", "Basis"), ("m (row count)", "Reroute.012", "Output"), ("n (col count)", "Reroute.012", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1284.9, -88.05), "Frame", (("Method", "Reroute.006", "Output"), ("Segment CP", "Switch", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (5031.52, -648.51), None, (("Matrix", "Reroute.003", "Output"), ("Size", "Reroute.004", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (5030.89, -501.13), None, (("Matrix", "Reroute.003", "Output"), ("Size", "Reroute.004", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (4336.08, -623.41), None, (("Basis", "Group.022", "Matrix (t_count*CP_count)"), ("Degree", "Separate Bundle.001", "Degree"), ("basis support", "Points.001", "Points"), ("cp count", "Domain Size", "Point Count"), ("virtual cp count", "Group.023", "Virtual CP Count"), )),
            "Group.010": ("GeometryNodeGroup", (5899.13, -220.41), None, (("Basis", "Switch.001", "Output"), ("Basis support", "Points.001", "Points"), ("CP Count", "Reroute.030", "Output"), ("CP Index", "Reroute.002", "Output"), ("Control Geom", "Reroute.022", "Output"), ("Parametric Space Geom", "Reroute.022", "Output"), ("t Index", "Reroute.005", "Output"), )),
            "Group.022": ("GeometryNodeGroup", (3913.77, -727.09), None, (("CP Count", "Group.023", "Virtual CP Count"), ("Degree", "Separate Bundle.001", "Degree"), ("Knot", "Separate Bundle.001", "Knot"), ("Max Parameter", "Separate Bundle.001", "Max Parameter"), ("t", "Group.023", "t"), ("t Count", "Group.023", "t count"), )),
            "Group.023": ("GeometryNodeGroup", (3420.55, -731.65), None, (("Clamped", "Separate Bundle.001", "Clamped"), ("Control Geom", "Reroute.008", "Output"), ("Custom t", "Group.003", "t_k"), ("Cyclic", "Separate Bundle.001", "Cyclic"), ("Degree", "Separate Bundle.001", "Degree"), ("Max Parameter", "Separate Bundle.001", "Max Parameter"), ("Min Parameter", "Separate Bundle.001", "Min Parameter"), ("Resolution", "Integer Math.002", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (317.21, -455.83), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (274.9, -187.99), "Frame", (("Value", "Separate Bundle", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (3176.41, -549.94), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.04, -34.12), "Frame.001", (("Value", "Group.023", "Virtual CP Count"), ("Value#1", "Group.023", "t count"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (576.94, -597.63), None, (("Menu", "Group Input", "Parametrization"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (334.63, -492.91), None, (("Mesh", "Group Input", "Geometry"), )),
            "Points.001": ("GeometryNodePoints", (134.41, -112.7), "Frame.001", (("Count", "Integer Math.004", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (400.11, -544.16), "Frame", ()),
            "Position.001": ("GeometryNodeInputPosition", (397.16, -674.17), "Frame", ()),
            "Reroute": ("NodeReroute", (2512.82, -418.91), None, (("Input", "Group", "Segment Info"), )),
            "Reroute.001": ("NodeReroute", (883.29, -35.21), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.002": ("NodeReroute", (5036.65, -326.26), None, (("Input", "Group.008", "CP Index"), )),
            "Reroute.003": ("NodeReroute", (4893.68, -678.27), None, (("Input", "Group.008", "Basis"), )),
            "Reroute.004": ("NodeReroute", (4873.44, -422.63), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.005": ("NodeReroute", (5035.72, -347.53), None, (("Input", "Group.008", "t Index"), )),
            "Reroute.006": ("NodeReroute", (1410.58, -737.54), None, (("Input", "Menu Switch.001", "Output"), )),
            "Reroute.007": ("NodeReroute", (1896.7, -526.44), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.008": ("NodeReroute", (2783.71, -517.11), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.012": ("NodeReroute", (5656.6, -709.76), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.022": ("NodeReroute", (5536.05, -439.81), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.025": ("NodeReroute", (4260.7, -422.63), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.030": ("NodeReroute", (5514.49, -422.63), None, (("Input", "Reroute.004", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (30.13, -73.55), "Frame", (("Bundle", "Group", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (2873.63, -703.25), None, (("Bundle", "Reroute", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1119.51, -120.54), "Frame", (("False", "Reroute.001", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Extrude Mesh", "Mesh"), )),
            "Switch.001": ("GeometryNodeSwitch", (5431.46, -645.43), None, (("False", "Group.007", "Inverted Matrix"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group.006", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (6305.52, -402.44), None, (("False", "Reroute.022", "Output"), ("Switch", "Boolean Math.006", "Boolean"), ("True", "Group.010", "Evaluated Geom"), )),
            "Vector Math": ("ShaderNodeVectorMath", (752.15, -446.05), "Frame", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Evaluate at Index.001", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (1252.29, -755.47), None, (("Min Parameter", "Separate Bundle", "Min Parameter"), )),
            "Warning": ("GeometryNodeWarning", (1754.48, -1740.92), None, (("Show", "Boolean Math.003", "Boolean"), )),
        }