from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurvatureCombsFromDerivatives import SPCurvatureCombsFromDerivatives
from nodebpy_lib.SPNURBSDerivativesBasis import SPNURBSDerivativesBasis
from nodebpy_lib.evaluate.SPEvaluateNURBSAW import SPEvaluateNURBSAW


class SPNURBSSegmentComb(CustomGeometryGroup):
    _name = "SP - NURBS Segment Comb"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_nurbs_segment_comb", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_segment = tree.inputs.geometry("Meshed Segment")
        cp = tree.inputs.geometry("CP")
        degree = tree.inputs.integer("Degree", 0, min_value=1)
        knot_support = tree.inputs.geometry("Knot Support")
        knot = tree.inputs.float("Knot", 0.5, min_value=-10_000.0, max_value=10_000.0)
        resolution = tree.inputs.integer("Resolution", 32, subtype="")
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        min_parameter = tree.inputs.float("Min Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_parameter = tree.inputs.float("Max Parameter", 1.0, min_value=-10_000.0, max_value=10_000.0)
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0)
        outer_curve = tree.inputs.boolean("Outer Curve", True)
        compress = tree.inputs.boolean("Compress", True)
        output = tree.outputs.geometry("Output")

        sp_nurbs_derivatives_basis = SPNURBSDerivativesBasis(CP=cp, Degree=degree, **{"Knot Support": knot_support}, Knot=knot, Resolution=resolution, Clamped=clamped, Cyclic=cyclic, **{"Min Parameter": min_parameter, "Max Parameter": max_parameter}).props(width=240.56)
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
            reroute = g.Reroute(input=(vector_math_2 / sp_evaluate_nurbs_a_w.o.w).props(width=100.0, hide=True)).props(label="C'", width=19.0)
            sample_index = g.SampleIndex.point.vector(sp_evaluate_nurbs_a_w, reroute, g.Index())
        with g.Frame("Second deriv"):
            math_1 = (g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.w).props(label="w'", width=19.0).o.output * 2.0).props(hide=True)
            vector_math_3 = (vector_math * g.Reroute(input=sp_evaluate_nurbs_a_w_2.o.w).props(label="w\"", width=19.0)).props(hide=True)
            vector_math_4 = (g.Reroute(input=sp_evaluate_nurbs_a_w_2.o.a).props(label="A''", width=19.0).o.output - ((reroute.o.output * math_1).props(hide=True) + vector_math_3).props(hide=True)).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(sp_evaluate_nurbs_a_w, (vector_math_4 / sp_evaluate_nurbs_a_w.o.w).props(hide=True), g.Index())
        _extrude_mesh = g.ExtrudeMesh.vertices(g.SetPosition(geometry=sp_evaluate_nurbs_a_w, position=vector_math), offset=sample_index)
        (
            SPCurvatureCombsFromDerivatives(**{"Meshed Segment": meshed_segment, "Evaluated First Derivative": sample_index, "Evaluated Second Derivative": sample_index_1}, Scale=scale, **{"Outer Curve": outer_curve}, Compress=compress).props(width=327.38)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (1618.39, 1567.6), None, (("Mesh", "Set Position.001", "Geometry"), ("Offset", "Sample Index.002", "Value"), )),
            "Frame": ("NodeFrame", (917.85, 1075.8), None, ()),
            "Frame.001": ("NodeFrame", (35.47, 1009.09), None, ()),
            "Frame.002": ("NodeFrame", (30.71, 1380.74), None, ()),
            "Frame.003": ("NodeFrame", (39.71, 643.27), None, ()),
            "Frame.004": ("NodeFrame", (764.53, 614.68), None, ()),
            "Group Input": ("NodeGroupInput", (-837.18, 212.93), None, ()),
            "Group Output": ("NodeGroupOutput", (2880.61, -3.75), None, (("Output", "Group.004", "Comb"), )),
            "Group.004": ("GeometryNodeGroup", (2281.83, 99.77), None, (("Compress", "Group Input", "Compress"), ("Evaluated First Derivative", "Sample Index.002", "Value"), ("Evaluated Second Derivative", "Sample Index.007", "Value"), ("Meshed Segment", "Group Input", "Meshed Segment"), ("Outer Curve", "Group Input", "Outer Curve"), ("Scale", "Group Input", "Scale"), )),
            "Group.005": ("GeometryNodeGroup", (29.99, -36.07), "Frame.002", (("Basis", "Group.011", "N"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Group.011": ("GeometryNodeGroup", (-408.84, 993.55), None, (("CP", "Group Input", "CP"), ("Clamped", "Group Input", "Clamped"), ("Cyclic", "Group Input", "Cyclic"), ("Degree", "Group Input", "Degree"), ("Knot", "Group Input", "Knot"), ("Knot Support", "Group Input", "Knot Support"), ("Max Parameter", "Group Input", "Max Parameter"), ("Min Parameter", "Group Input", "Min Parameter"), ("Resolution", "Group Input", "Resolution"), )),
            "Group.014": ("GeometryNodeGroup", (30.35, -35.94), "Frame.001", (("Basis", "Group.011", "N'"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Group.015": ("GeometryNodeGroup", (30.38, -36.25), "Frame.003", (("Basis", "Group.011", "N''"), ("Basis support", "Group.011", "Basis support"), ("CP Count", "Group.011", "CP Count"), ("CP Index", "Group.011", "CP Index"), ("Control Geom", "Group.011", "CP"), ("Parametric Space Geom", "Group.011", "Parametric space support"), ("t Index", "Group.011", "t Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (381.99, -214.24), "Frame", ()),
            "Index.004": ("GeometryNodeInputIndex", (845.21, -192.69), "Frame.004", ()),
            "Math": ("ShaderNodeMath", (108.2, -226.22), "Frame.004", (("Value", "Reroute.019", "Output"), )),
            "Reroute": ("NodeReroute", (372.3, -187.37), "Frame", (("Input", "Vector Math.015", "Vector"), )),
            "Reroute.006": ("NodeReroute", (38.59, -170.04), "Frame", (("Input", "Group.014", "w"), )),
            "Reroute.007": ("NodeReroute", (35.21, -140.32), "Frame", (("Input", "Group.014", "A"), )),
            "Reroute.019": ("NodeReroute", (35.38, -221.72), "Frame.004", (("Input", "Group.014", "w"), )),
            "Reroute.020": ("NodeReroute", (35.21, -250.23), "Frame.004", (("Input", "Group.015", "w"), )),
            "Reroute.022": ("NodeReroute", (44.61, -155.76), "Frame.004", (("Input", "Group.015", "A"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (546.87, -36.13), "Frame", (("Geometry", "Group.005", "Evaluated Geom"), ("Index", "Index.001", "Index"), ("Value", "Reroute", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (1036.93, -36.07), "Frame.004", (("Geometry", "Group.005", "Evaluated Geom"), ("Index", "Index.004", "Index"), ("Value", "Vector Math.001", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1030.59, 1756.25), None, (("Geometry", "Group.005", "Evaluated Geom"), ("Position", "Vector Math.007", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (839.66, -150.97), "Frame.004", (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Group.005", "w"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (304.17, -221.24), "Frame.004", (("Scale", "Math", "Value"), ("Vector", "Reroute", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (655.37, -157.85), "Frame.004", (("Vector", "Reroute.022", "Output"), ("Vector#1", "Vector Math.016", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (555.14, 1290.96), None, (("Vector", "Group.005", "A"), ("Vector#1", "Group.005", "w"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (89.58, -149.96), "Frame", (("Scale", "Reroute.006", "Output"), ("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (220.6, -133.48), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (220.24, -175.92), "Frame", (("Vector", "Vector Math.014", "Vector"), ("Vector#1", "Group.005", "w"), )),
            "Vector Math.016": ("ShaderNodeVectorMath", (476.96, -222.99), "Frame.004", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Vector Math.017", "Vector"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (297.56, -274.59), "Frame.004", (("Scale", "Reroute.020", "Output"), ("Vector", "Vector Math.007", "Vector"), )),
        }