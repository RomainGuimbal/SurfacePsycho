from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNURBSDerivativesBasisUpTo5th import SPNURBSDerivativesBasisUpTo5th
from nodebpy_lib.evaluate.SPEvaluateNURBSAW import SPEvaluateNURBSAW


class SPBSplineDerivatives(CustomGeometryGroup):
    _name = "SP - B-spline Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_b_spline_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        bezier_cp = tree.inputs.geometry("Bezier CP")
        degree = tree.inputs.integer("Degree", 0)
        knot = tree.inputs.float("Knot", 0.0)
        parameter = tree.inputs.float("Parameter", 0.0)
        point_count = tree.inputs.integer("Point Count", 0)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        min_parameter = tree.inputs.float("Min Parameter", 0.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0)
        position = tree.outputs.vector("Position")
        tangent = tree.outputs.vector("Tangent")
        acceleration = tree.outputs.vector("Acceleration")
        jerk = tree.outputs.vector("Jerk")
        snap = tree.outputs.vector("Snap")

        sp_nurbs_derivatives_basis_up_to_5th = SPNURBSDerivativesBasisUpTo5th(CP=bezier_cp, Degree=degree, Knot=knot, Resolution=(point_count - 1).props(hide=True), Clamped=clamped, Cyclic=cyclic, **{"Use Custom t": True, "Custom t": parameter, "Min Parameter": min_parameter, "Max Parameter": max_parameter}).props(width=240.56)
        with g.Frame():
            sp_evaluate_nurbs_a_w = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        with g.Frame("'"):
            sp_evaluate_nurbs_a_w_1 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        with g.Frame("''"):
            sp_evaluate_nurbs_a_w_2 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        with g.Frame("'''"):
            sp_evaluate_nurbs_a_w_3 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        with g.Frame("''''"):
            sp_evaluate_nurbs_a_w_4 = SPEvaluateNURBSAW(**{"Control Geom": sp_nurbs_derivatives_basis_up_to_5th.o.cp, "CP Count": sp_nurbs_derivatives_basis_up_to_5th.o.cp_count, "CP Index": sp_nurbs_derivatives_basis_up_to_5th.o.cp_index, "t Index": sp_nurbs_derivatives_basis_up_to_5th.o.t_index, "Parametric Space Geom": sp_nurbs_derivatives_basis_up_to_5th.o.parametric_space_support, "Basis support": sp_nurbs_derivatives_basis_up_to_5th.o.basis_support}, Basis=sp_nurbs_derivatives_basis_up_to_5th.o.n).props(width=255.14)
        reroute = g.Reroute(input=sp_evaluate_nurbs_a_w.o.w).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.w).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_evaluate_nurbs_a_w_2.o.w).props(width=19.0)
        reroute_6 = g.Reroute(input=sp_evaluate_nurbs_a_w_3.o.w).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=sp_evaluate_nurbs_a_w)
        vector = capture.items.vector((sp_evaluate_nurbs_a_w.o.a / sp_evaluate_nurbs_a_w.o.w).props(hide=True), "Vector")
        reroute_11 = g.Reroute(input=vector.output).props(width=19.0)
        reroute_12 = g.Reroute(input=capture.o.geometry).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute_12, reroute_11, g.Index())
        with g.Frame("First deriv"):
            vector_math = (sp_evaluate_nurbs_a_w_1.o.a - (reroute_13.o.output * sp_evaluate_nurbs_a_w_1.o.w).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            reroute_17 = g.Reroute(input=(vector_math / reroute).props(width=100.0, hide=True)).props(label="C'", width=19.0)
        capture_1 = g.CaptureAttribute.point(geometry=reroute_12)
        vector_1 = capture_1.items.vector(reroute_17, "Vector")
        reroute_18 = g.Reroute(input=capture_1.o.geometry).props(width=19.0)
        reroute_19 = g.Reroute(input=vector_1.output).props(width=19.0)
        with g.Frame("Second deriv"):
            vector_math_1 = (reroute_19.o.output * (reroute_2.o.output * 2.0).props(label="*2", hide=True)).props(hide=True)
            vector_math_2 = (vector_math_1 + (reroute_14.o.output * sp_evaluate_nurbs_a_w_2.o.w).props(hide=True)).props(hide=True)
            vector_math_3 = ((sp_evaluate_nurbs_a_w_2.o.a - vector_math_2).props(hide=True) / reroute_1).props(hide=True)
            reroute_20 = g.Reroute(input=vector_math_3).props(label="C''", width=19.0)
        sample_index_1 = g.SampleIndex.point.vector(reroute_18, vector_1.output, g.Index())
        capture_2 = g.CaptureAttribute.point(geometry=reroute_18)
        vector_2 = capture_2.items.vector(reroute_20, "Vector")
        reroute_21 = g.Reroute(input=capture_2.o.geometry).props(width=19.0)
        reroute_22 = g.Reroute(input=vector_2.output).props(width=19.0)
        with g.Frame("Third deriv"):
            vector_math_4 = (reroute_22.o.output * (reroute_3.o.output * 3.0).props(label="*3", hide=True)).props(hide=True)
            vector_math_5 = (reroute_19.o.output * (reroute_5.o.output * 3.0).props(label="*3", hide=True)).props(hide=True)
            vector_math_6 = ((vector_math_4 + vector_math_5).props(hide=True) + (reroute_15.o.output * reroute_6).props(hide=True)).props(hide=True)
            vector_math_7 = ((sp_evaluate_nurbs_a_w_3.o.a - vector_math_6).props(hide=True) / reroute_4).props(hide=True)
            reroute_23 = g.Reroute(input=vector_math_7).props(label="C'''", width=19.0)
        sample_index_2 = g.SampleIndex.point.vector(reroute_21, vector_2.output, g.Index())
        capture_3 = g.CaptureAttribute.point(geometry=reroute_21)
        vector_3 = capture_3.items.vector(reroute_23, "Vector")
        with g.Frame("Third deriv"):
            vector_math_8 = (reroute_19.o.output * (reroute_10.o.output * 4.0).props(label="*4", hide=True)).props(hide=True)
            vector_math_9 = (vector_3.output * (reroute_8.o.output * 3.0).props(label="*3", hide=True)).props(hide=True)
            vector_math_10 = (vector_math_8 + (reroute_16.o.output * sp_evaluate_nurbs_a_w_4.o.w).props(hide=True)).props(hide=True)
            vector_math_11 = (reroute_22.o.output * (reroute_7.o.output * 6.0).props(label="*6", hide=True)).props(hide=True)
            vector_math_12 = (sp_evaluate_nurbs_a_w_4.o.a - ((vector_math_9 + vector_math_11).props(hide=True) + vector_math_10).props(hide=True)).props(hide=True)
            vector_math_13 = (vector_math_12 / reroute_9).props(hide=True)
        reroute_24 = g.Reroute(input=capture_3.o.geometry).props(width=19.0)
        sample_index_3 = g.SampleIndex.point.vector(reroute_24, vector_3.output, g.Index())
        sample_index_4 = g.SampleIndex.point.vector(reroute_24, vector_math_13, g.Index())

        sample_index >> position
        sample_index_1 >> tangent
        sample_index_2 >> acceleration
        sample_index_3 >> jerk
        sample_index_4 >> snap

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1195.22, 688.54), None, (("Geometry", "Group.005", "Evaluated Geom"), ("Vector", "Vector Math.007", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1759.1, 259.64), None, (("Geometry", "Reroute.010", "Output"), ("Vector", "Reroute.002", "Output"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (2188.14, -98.81), None, (("Geometry", "Reroute.001", "Output"), ("Vector", "Reroute", "Output"), )),
            "Capture Attribute.003": ("GeometryNodeCaptureAttribute", (2529.83, -392.15), None, (("Geometry", "Reroute.005", "Output"), ("Vector", "Reroute.007", "Output"), )),
            "Frame": ("NodeFrame", (1164.71, 261.35), None, ()),
            "Frame.001": ("NodeFrame", (600.88, 321.92), None, ()),
            "Frame.002": ("NodeFrame", (595.59, 687.71), None, ()),
            "Frame.003": ("NodeFrame", (605.12, -44.44), None, ()),
            "Frame.004": ("NodeFrame", (1149.88, -87.0), None, ()),
            "Frame.006": ("NodeFrame", (1488.71, -417.35), None, ()),
            "Frame.012": ("NodeFrame", (604.59, -413.44), None, ()),
            "Frame.013": ("NodeFrame", (603.0, -780.85), None, ()),
            "Frame.014": ("NodeFrame", (1783.59, -786.35), None, ()),
            "Group Input": ("NodeGroupInput", (-468.65, 228.13), None, ()),
            "Group Output": ("NodeGroupOutput", (3585.71, 340.04), None, (("Acceleration", "Sample Index.007", "Value"), ("Jerk", "Sample Index.008", "Value"), ("Position", "Sample Index.006", "Value"), ("Snap", "Sample Index.012", "Value"), ("Tangent", "Sample Index.005", "Value"), )),
            "Group.005": ("GeometryNodeGroup", (30.19, -30.39), "Frame.002", (("Basis", "Group.011", "N"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Group.011": ("GeometryNodeGroup", (138.03, 479.53), None, (("CP", "Group Input", "Bezier CP"), ("Clamped", "Group Input", "Clamped"), ("Custom t", "Group Input", "Parameter"), ("Cyclic", "Group Input", "Cyclic"), ("Degree", "Group Input", "Degree"), ("Knot", "Group Input", "Knot"), ("Max Parameter", "Group Input", "Max Parameter"), ("Min Parameter", "Group Input", "Min Parameter"), ("Resolution", "Integer Math.001", "Value"), )),
            "Group.022": ("GeometryNodeGroup", (30.02, -36.12), "Frame.001", (("Basis", "Group.011", "N'"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Group.023": ("GeometryNodeGroup", (30.05, -35.91), "Frame.003", (("Basis", "Group.011", "N''"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Group.026": ("GeometryNodeGroup", (30.39, -36.05), "Frame.012", (("Basis", "Group.011", "N'''"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Group.027": ("GeometryNodeGroup", (30.08, -35.93), "Frame.013", (("Basis", "Group.011", "N''''"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (2000.43, 149.44), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (1406.58, 586.7), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (2346.07, -211.17), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (2701.92, -498.88), None, ()),
            "Index.009": ("GeometryNodeInputIndex", (2949.54, -846.64), None, ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-135.95, 102.87), None, (("Value", "Group Input", "Point Count"), )),
            "Math": ("ShaderNodeMath", (30.39, -75.11), "Frame.004", (("Value", "Reroute.015", "Output"), )),
            "Math.002": ("ShaderNodeMath", (30.22, -101.26), "Frame.006", (("Value", "Reroute.016", "Output"), )),
            "Math.003": ("ShaderNodeMath", (30.22, -137.1), "Frame.006", (("Value", "Reroute.020", "Output"), )),
            "Math.004": ("ShaderNodeMath", (30.2, -168.99), "Frame.014", (("Value", "Reroute.030", "Output"), )),
            "Math.005": ("ShaderNodeMath", (30.2, -104.3), "Frame.014", (("Value", "Reroute.028", "Output"), )),
            "Math.006": ("ShaderNodeMath", (30.2, -136.64), "Frame.014", (("Value", "Reroute.027", "Output"), )),
            "Reroute": ("NodeReroute", (922.28, -50.38), "Frame.004", (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.001": ("NodeReroute", (2015.21, 196.96), None, (("Input", "Capture Attribute.001", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (428.71, -85.05), "Frame", (("Input", "Vector Math.015", "Vector"), )),
            "Reroute.003": ("NodeReroute", (1088.52, 504.25), None, (("Input", "Capture Attribute", "Vector"), )),
            "Reroute.004": ("NodeReroute", (1596.18, 43.12), None, (("Input", "Capture Attribute.001", "Vector"), )),
            "Reroute.005": ("NodeReroute", (2426.57, -166.49), None, (("Input", "Capture Attribute.002", "Geometry"), )),
            "Reroute.006": ("NodeReroute", (2744.83, -453.59), None, (("Input", "Capture Attribute.003", "Geometry"), )),
            "Reroute.007": ("NodeReroute", (939.88, -50.72), "Frame.006", (("Input", "Vector Math.009", "Vector"), )),
            "Reroute.008": ("NodeReroute", (1984.42, -324.89), None, (("Input", "Capture Attribute.002", "Vector"), )),
            "Reroute.010": ("NodeReroute", (1492.72, 627.66), None, (("Input", "Capture Attribute", "Geometry"), )),
            "Reroute.011": ("NodeReroute", (1052.54, 367.63), None, (("Input", "Group.005", "w"), )),
            "Reroute.012": ("NodeReroute", (1052.54, -35.05), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.013": ("NodeReroute", (1081.23, -900.72), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.014": ("NodeReroute", (1081.23, -186.74), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.015": ("NodeReroute", (1020.76, -54.56), None, (("Input", "Group.022", "w"), )),
            "Reroute.016": ("NodeReroute", (1020.76, -380.06), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.019": ("NodeReroute", (1052.54, -366.84), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.020": ("NodeReroute", (988.63, -397.88), None, (("Input", "Group.023", "w"), )),
            "Reroute.022": ("NodeReroute", (1081.23, -559.25), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.025": ("NodeReroute", (1082.31, 212.8), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.026": ("NodeReroute", (959.52, -570.14), None, (("Input", "Group.026", "w"), )),
            "Reroute.027": ("NodeReroute", (988.73, -785.54), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.028": ("NodeReroute", (1020.76, -775.92), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.029": ("NodeReroute", (1052.54, -765.07), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.030": ("NodeReroute", (960.32, -798.0), None, (("Input", "Reroute.026", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (2165.31, 327.54), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Index.002", "Index"), ("Value", "Capture Attribute.001", "Vector"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1597.06, 760.95), None, (("Geometry", "Reroute.010", "Output"), ("Index", "Index.003", "Index"), ("Value", "Reroute.003", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (2538.53, -43.4), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.004", "Index"), ("Value", "Capture Attribute.002", "Vector"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (2894.38, -331.11), None, (("Geometry", "Reroute.006", "Output"), ("Index", "Index.005", "Index"), ("Value", "Capture Attribute.003", "Vector"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (3142.0, -678.87), None, (("Geometry", "Reroute.006", "Output"), ("Index", "Index.009", "Index"), ("Value", "Vector Math.024", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (603.69, -62.16), "Frame.006", (("Vector", "Group.026", "A"), ("Vector#1", "Vector Math.010", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (741.27, -39.82), "Frame.004", (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Reroute.012", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (213.21, -70.72), "Frame.004", (("Scale", "Math", "Value"), ("Vector", "Reroute.004", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (556.98, -46.7), "Frame.004", (("Vector", "Group.023", "A"), ("Vector#1", "Vector Math.016", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (942.11, 601.26), None, (("Vector", "Group.005", "A"), ("Vector#1", "Group.005", "w"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (768.47, -40.0), "Frame.006", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Reroute.019", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (416.91, -131.27), "Frame.006", (("Vector", "Vector Math.012", "Vector"), ("Vector#1", "Vector Math.011", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (229.67, -170.79), "Frame.006", (("Scale", "Reroute.026", "Output"), ("Vector", "Reroute.022", "Output"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (416.95, -94.24), "Frame.006", (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (30.33, -56.7), "Frame", (("Scale", "Group.022", "w"), ("Vector", "Reroute.025", "Output"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (161.35, -40.21), "Frame", (("Vector", "Group.022", "A"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (276.65, -73.6), "Frame", (("Vector", "Vector Math.014", "Vector"), ("Vector#1", "Reroute.011", "Output"), )),
            "Vector Math.016": ("ShaderNodeVectorMath", (386.0, -72.47), "Frame.004", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Vector Math.017", "Vector"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (213.07, -111.64), "Frame.004", (("Scale", "Group.023", "w"), ("Vector", "Reroute.014", "Output"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (229.67, -100.99), "Frame.006", (("Scale", "Math.002", "Value"), ("Vector", "Reroute.008", "Output"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (823.8, -40.17), "Frame.014", (("Vector", "Vector Math.026", "Vector"), ("Vector#1", "Reroute.029", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (229.67, -135.89), "Frame.006", (("Scale", "Math.003", "Value"), ("Vector", "Reroute.004", "Output"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (618.83, -66.39), "Frame.014", (("Vector", "Group.027", "A"), ("Vector#1", "Vector Math.027", "Vector"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (432.05, -135.5), "Frame.014", (("Vector", "Vector Math.030", "Vector"), ("Vector#1", "Vector Math.032", "Vector"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (223.05, -202.96), "Frame.014", (("Scale", "Group.027", "w"), ("Vector", "Reroute.013", "Output"), )),
            "Vector Math.029": ("ShaderNodeVectorMath", (223.05, -166.79), "Frame.014", (("Scale", "Math.004", "Value"), ("Vector", "Reroute.004", "Output"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (432.09, -98.47), "Frame.014", (("Vector", "Vector Math.031", "Vector"), ("Vector#1", "Vector Math.033", "Vector"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (223.05, -94.45), "Frame.014", (("Scale", "Math.005", "Value"), ("Vector", "Capture Attribute.003", "Vector"), )),
            "Vector Math.032": ("ShaderNodeVectorMath", (434.63, -172.2), "Frame.014", (("Vector", "Vector Math.029", "Vector"), ("Vector#1", "Vector Math.028", "Vector"), )),
            "Vector Math.033": ("ShaderNodeVectorMath", (223.05, -130.62), "Frame.014", (("Scale", "Math.006", "Value"), ("Vector", "Reroute.008", "Output"), )),
        }