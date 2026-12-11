from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurvatureCombsFromDerivatives import SPCurvatureCombsFromDerivatives
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.SPNURBSDerivativesBasis import SPNURBSDerivativesBasis
from nodebpy_lib.evaluate.SPEvaluateNURBSAW import SPEvaluateNURBSAW
from nodebpy_lib.utils.SPBezierSegmentDerivative import SPBezierSegmentDerivative


class SPBezierSegmentComb(CustomGeometryGroup):
    _name = "SP - Bezier Segment Comb"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_bezier_segment_comb", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_bezier_segment = tree.inputs.geometry("Meshed Bezier Segment")
        segment_cp = tree.inputs.geometry("Segment CP")
        segment_info = tree.inputs.bundle("Segment Info")
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0)
        outer_curve = tree.inputs.boolean("Outer Curve", False, structure_type="SINGLE", force_non_field=True)
        compress = tree.inputs.boolean("Compress", True, structure_type="SINGLE", force_non_field=True)
        combs_curves = tree.outputs.geometry("Combs Curves")

        reroute = g.Reroute(input=meshed_bezier_segment).props(width=19.0)
        reroute_1 = g.Reroute(input=segment_cp).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        with g.Frame("Non rational"):
            reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            domain_size = g.DomainSize(reroute_2).props(width=100.0, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = (domain_size.o.point_count - 1).props(hide=True)
            sample_index = g.SampleIndex.point.vector(reroute, g.SampleIndex.point.vector(reroute_1, g.Position(), g.Index()), g.Index())
            sp_bezier_segment_derivative = SPBezierSegmentDerivative(Position=sample_index, **{"CP count": point_count.output}).props(width=277.14)
            capture = g.CaptureAttribute.point(geometry=reroute_3)
            output = capture.items.vector(sp_bezier_segment_derivative.o.vector, "Output")
            sp_bezier_segment_derivative_1 = SPBezierSegmentDerivative(Position=sp_bezier_segment_derivative.o.vector, **{"CP count": sp_bezier_segment_derivative.o.cp_count_1}).props(width=277.14)
            capture_1 = g.CaptureAttribute.point(geometry=reroute_3)
            output_1 = capture_1.items.vector(sp_bezier_segment_derivative_1.o.vector, "Output")
            sp_evaluate_bezier_segment = SPEvaluateBezierSegment(**{"Control Geometry": capture_1.o.geometry, "CP Count": sp_bezier_segment_derivative_1.o.cp_count_1}, Resolution=integer_math, Position=output_1.output).props(width=273.25)
            sp_evaluate_bezier_segment_1 = SPEvaluateBezierSegment(**{"Control Geometry": capture.o.geometry, "CP Count": sp_bezier_segment_derivative.o.cp_count_1}, Resolution=integer_math, Position=output.output).props(width=273.25)
            reroute_4 = g.Reroute(input=rational.output).props(width=19.0)
        with g.Frame("Rational"):
            sp_nurbs_derivatives_basis = SPNURBSDerivativesBasis(CP=g.Reroute(input=reroute_1.o.output).props(width=19.0), Degree=degree.output, Knot=(g.Index() > point_count.output - 1).switch.float(true=1.0), Resolution=integer_math, Clamped=True).props(width=240.56)
            with g.Frame("C"):
                sp_evaluate_nurbs_a_w = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis.o.cp, "CP Count": sp_nurbs_derivatives_basis.o.cp_count, "CP Index": sp_nurbs_derivatives_basis.o.cp_index, "t Index": sp_nurbs_derivatives_basis.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis.o.basis_support}, Basis=sp_nurbs_derivatives_basis.o.n).props(width=255.14)
            with g.Frame("C'"):
                sp_evaluate_nurbs_a_w_1 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis.o.cp, "CP Count": sp_nurbs_derivatives_basis.o.cp_count, "CP Index": sp_nurbs_derivatives_basis.o.cp_index, "t Index": sp_nurbs_derivatives_basis.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis.o.basis_support}, Basis=sp_nurbs_derivatives_basis.o.n).props(width=255.14)
            with g.Frame("C''"):
                sp_evaluate_nurbs_a_w_2 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis.o.cp, "CP Count": sp_nurbs_derivatives_basis.o.cp_count, "CP Index": sp_nurbs_derivatives_basis.o.cp_index, "t Index": sp_nurbs_derivatives_basis.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis.o.basis_support}, Basis=sp_nurbs_derivatives_basis.o.n).props(width=255.14)
            vector_math = (sp_evaluate_nurbs_a_w.o.a / sp_evaluate_nurbs_a_w.o.w).props(hide=True)
            with g.Frame("First deriv"):
                vector_math_1 = (vector_math * g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.w).props(label="w'", width=19.0)).props(width=100.0, hide=True)
                vector_math_2 = (g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.a).props(label="A'", width=19.0).o.output - vector_math_1).props(width=100.0, hide=True)
                reroute_5 = g.Reroute(input=(vector_math_2 / sp_evaluate_nurbs_a_w.o.w).props(width=100.0, hide=True)).props(label="C'", width=19.0)
                sample_index_1 = g.SampleIndex.point.vector(sp_evaluate_nurbs_a_w, reroute_5, g.Index())
            with g.Frame("Second deriv"):
                math_1 = (g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.w).props(label="w'", width=19.0).o.output * 2.0).props(hide=True)
                vector_math_3 = (vector_math * g.Reroute(input=sp_evaluate_nurbs_a_w_2.o.w).props(label="w\"", width=19.0)).props(hide=True)
                vector_math_4 = (g.Reroute(input=sp_evaluate_nurbs_a_w_2.o.a).props(label="A''", width=19.0).o.output - ((reroute_5.o.output * math_1).props(hide=True) + vector_math_3).props(hide=True)).props(hide=True)
                sample_index_2 = g.SampleIndex.point.vector(sp_evaluate_nurbs_a_w, (vector_math_4 / sp_evaluate_nurbs_a_w.o.w).props(hide=True), g.Index())
        (
            SPCurvatureCombsFromDerivatives(**{"Meshed Segment": reroute_2, "Evaluated First Derivative": reroute_4.o.output.switch.vector(sp_evaluate_bezier_segment_1.o.value, sample_index_1), "Evaluated Second Derivative": reroute_4.o.output.switch.vector(sp_evaluate_bezier_segment.o.value, sample_index_2)}, Scale=scale, **{"Outer Curve": outer_curve}, Compress=compress).props(width=327.38)
            >> combs_curves
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1554.29, -55.92), "Frame.006", (("Geometry", "Reroute", "Output"), ("Output", "Group", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1521.58, -555.41), "Frame.006", (("Geometry", "Reroute", "Output"), ("Output", "Group.001", "Vector"), )),
            "Compare": ("FunctionNodeCompare", (221.54, -320.61), "Frame.005", (("A", "Index.005", "Index"), ("B", "Integer Math.002", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1416.07, -260.09), "Frame.006", (("Geometry", "Reroute.007", "Output"), )),
            "Frame": ("NodeFrame", (2122.3, -53.88), "Frame.005", ()),
            "Frame.001": ("NodeFrame", (1213.41, -470.53), "Frame.005", ()),
            "Frame.002": ("NodeFrame", (1208.65, -98.88), "Frame.005", ()),
            "Frame.003": ("NodeFrame", (1217.65, -836.35), "Frame.005", ()),
            "Frame.004": ("NodeFrame", (1968.97, -514.47), "Frame.005", ()),
            "Frame.005": ("NodeFrame", (-2533.76, -970.61), None, ()),
            "Frame.006": ("NodeFrame", (-1941.35, -173.61), None, ()),
            "Group": ("GeometryNodeGroup", (828.76, -36.05), "Frame.006", (("CP count", "Separate Bundle", "Point Count"), ("Position", "Sample Index", "Value"), )),
            "Group Input": ("NodeGroupInput", (-3269.91, 76.9), None, ()),
            "Group Output": ("NodeGroupOutput", (1371.89, 182.96), None, (("Combs Curves", "Group.004", "Comb"), )),
            "Group.001": ("GeometryNodeGroup", (826.8, -219.63), "Frame.006", (("CP count", "Group", "CP count -1"), ("Position", "Group", "Vector"), )),
            "Group.004": ("GeometryNodeGroup", (990.79, 176.23), None, (("Compress", "Group Input", "Compress"), ("Evaluated First Derivative", "Switch", "Output"), ("Evaluated Second Derivative", "Switch.001", "Output"), ("Meshed Segment", "Reroute.007", "Output"), ("Outer Curve", "Group Input", "Outer Curve"), ("Scale", "Group Input", "Scale"), )),
            "Group.005": ("GeometryNodeGroup", (1773.61, -386.45), "Frame.006", (("CP Count", "Group.001", "CP count -1"), ("Control Geometry", "Capture Attribute.001", "Geometry"), ("Position", "Capture Attribute.001", "Output"), ("Resolution", "Integer Math", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (1775.07, -118.42), "Frame.006", (("CP Count", "Group", "CP count -1"), ("Control Geometry", "Capture Attribute", "Geometry"), ("Position", "Capture Attribute", "Output"), ("Resolution", "Integer Math", "Value"), )),
            "Group.008": ("GeometryNodeGroup", (29.94, -56.03), "Frame.002", (("Basis", "Group.011", "N"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Group.011": ("GeometryNodeGroup", (668.87, -75.88), "Frame.005", (("CP", "Reroute.006", "Output"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Switch.003", "Output"), ("Resolution", "Integer Math", "Value"), )),
            "Group.014": ("GeometryNodeGroup", (30.29, -55.91), "Frame.001", (("Basis", "Group.011", "N'"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Group.015": ("GeometryNodeGroup", (30.33, -56.22), "Frame.003", (("Basis", "Group.011", "N''"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Index": ("GeometryNodeInputIndex", (410.9, -313.91), "Frame.006", ()),
            "Index.001": ("GeometryNodeInputIndex", (33.45, -456.1), "Frame.006", ()),
            "Index.002": ("GeometryNodeInputIndex", (381.99, -233.91), "Frame", ()),
            "Index.004": ("GeometryNodeInputIndex", (845.21, -212.9), "Frame.004", ()),
            "Index.005": ("GeometryNodeInputIndex", (41.15, -419.71), "Frame.005", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1537.06, -264.14), "Frame.006", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (30.2, -232.41), "Frame.005", (("Value", "Separate Bundle", "Point Count"), )),
            "Math": ("ShaderNodeMath", (108.2, -246.43), "Frame.004", (("Value", "Reroute.019", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (30.39, -382.85), "Frame.006", ()),
            "Reroute": ("NodeReroute", (1177.57, -292.33), "Frame.006", (("Input", "Reroute.003", "Output"), )),
            "Reroute.001": ("NodeReroute", (2281.86, -218.8), "Frame.006", (("Input", "Separate Bundle", "Rational"), )),
            "Reroute.002": ("NodeReroute", (-1407.0, 46.69), None, (("Input", "Group Input", "Meshed Bezier Segment"), )),
            "Reroute.003": ("NodeReroute", (-2076.86, -307.3), None, (("Input", "Group Input", "Segment CP"), )),
            "Reroute.004": ("NodeReroute", (372.3, -207.05), "Frame", (("Input", "Vector Math.015", "Vector"), )),
            "Reroute.006": ("NodeReroute", (614.17, -74.23), "Frame.005", (("Input", "Reroute.003", "Output"), )),
            "Reroute.007": ("NodeReroute", (-782.61, 60.03), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.008": ("NodeReroute", (38.59, -189.72), "Frame", (("Input", "Group.014", "w"), )),
            "Reroute.009": ("NodeReroute", (35.21, -160.0), "Frame", (("Input", "Group.014", "A"), )),
            "Reroute.019": ("NodeReroute", (35.38, -241.92), "Frame.004", (("Input", "Group.014", "w"), )),
            "Reroute.020": ("NodeReroute", (35.21, -270.44), "Frame.004", (("Input", "Group.015", "w"), )),
            "Reroute.022": ("NodeReroute", (44.61, -175.96), "Frame.004", (("Input", "Group.015", "A"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (604.96, -113.15), "Frame.006", (("Geometry", "Reroute.002", "Output"), ("Index", "Index", "Index"), ("Value", "Sample Index.005", "Value"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (546.87, -55.81), "Frame", (("Geometry", "Group.008", "Evaluated Geom"), ("Index", "Index.002", "Index"), ("Value", "Reroute.004", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (215.57, -233.49), "Frame.006", (("Geometry", "Reroute.003", "Output"), ("Index", "Index.001", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (1036.93, -56.27), "Frame.004", (("Geometry", "Group.008", "Evaluated Geom"), ("Index", "Index.004", "Index"), ("Value", "Vector Math.001", "Vector"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-3053.51, -518.03), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (646.2, -81.89), None, (("False", "Group.006", "Value"), ("Switch", "Reroute.001", "Output"), ("True", "Sample Index.002", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (653.43, -247.99), None, (("False", "Group.005", "Value"), ("Switch", "Reroute.001", "Output"), ("True", "Sample Index.007", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (387.58, -319.16), "Frame.005", (("Switch", "Compare", "Result"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (839.66, -171.17), "Frame.004", (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Group.008", "w"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (304.17, -241.44), "Frame.004", (("Scale", "Math", "Value"), ("Vector", "Reroute.004", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (655.37, -178.05), "Frame.004", (("Vector", "Reroute.022", "Output"), ("Vector#1", "Vector Math.016", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1733.03, -208.63), "Frame.005", (("Vector", "Group.008", "A"), ("Vector#1", "Group.008", "w"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (89.58, -169.64), "Frame", (("Scale", "Reroute.008", "Output"), ("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (220.6, -153.15), "Frame", (("Vector", "Reroute.009", "Output"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (220.24, -195.59), "Frame", (("Vector", "Vector Math.014", "Vector"), ("Vector#1", "Group.008", "w"), )),
            "Vector Math.016": ("ShaderNodeVectorMath", (476.96, -243.2), "Frame.004", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Vector Math.017", "Vector"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (297.56, -294.8), "Frame.004", (("Scale", "Reroute.020", "Output"), ("Vector", "Vector Math.007", "Vector"), )),
        }