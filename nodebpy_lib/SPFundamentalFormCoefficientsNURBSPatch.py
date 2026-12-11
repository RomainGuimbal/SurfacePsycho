from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateNURBSPatchPartialDerivatives import SPEvaluateNURBSPatchPartialDerivatives
from nodebpy_lib.evaluate.SPEvaluateNURBSAW import SPEvaluateNURBSAW


class SPFundamentalFormCoefficientsNURBSPatch(CustomGeometryGroup):
    _name = "SP - Fundamental Form Coefficients NURBS Patch"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_fundamental_form_coefficients_nurbs_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        uv_evaluation_points = tree.inputs.geometry("UV Evaluation Points")
        flipped_normal = tree.inputs.boolean("Flipped Normal", False, structure_type="SINGLE", force_non_field=True)
        max_u = tree.inputs.float("Max U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        su = tree.outputs.vector("Su")
        suu = tree.outputs.vector("Suu")
        suv = tree.outputs.vector("Suv")
        svv = tree.outputs.vector("Svv")
        sv = tree.outputs.vector("Sv")

        sp_evaluate_nurbs_patch_partial_derivatives = SPEvaluateNURBSPatchPartialDerivatives(**{"Geom Info": geom_info, "Knot U": knot_u, "Knot V": knot_v, "UV Mesh": uv_evaluation_points, "Max U": max_u, "Max V": max_v}).props(width=330.72)
        sp_evaluate_nurbs_a_w = SPEvaluateNURBSAW(**{"Control Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.control_geom, "CP Count": sp_evaluate_nurbs_patch_partial_derivatives.o.virtual_total_cp_count, "CP Index": sp_evaluate_nurbs_patch_partial_derivatives.o.cp_index, "t Index": sp_evaluate_nurbs_patch_partial_derivatives.o.sample_index, "Parametric Space Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.uv_mesh, "Basis support": sp_evaluate_nurbs_patch_partial_derivatives.o[7]}, Basis=sp_evaluate_nurbs_patch_partial_derivatives.o.dn_du).props(width=300.27)
        sp_evaluate_nurbs_a_w_1 = SPEvaluateNURBSAW(**{"Control Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.control_geom, "CP Count": sp_evaluate_nurbs_patch_partial_derivatives.o.virtual_total_cp_count, "CP Index": sp_evaluate_nurbs_patch_partial_derivatives.o.cp_index, "t Index": sp_evaluate_nurbs_patch_partial_derivatives.o.sample_index, "Parametric Space Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.uv_mesh, "Basis support": sp_evaluate_nurbs_patch_partial_derivatives.o[9]}, Basis=sp_evaluate_nurbs_patch_partial_derivatives.o.dn_dv).props(width=300.27)
        sp_evaluate_nurbs_a_w_2 = SPEvaluateNURBSAW(**{"Control Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.control_geom, "CP Count": sp_evaluate_nurbs_patch_partial_derivatives.o.virtual_total_cp_count, "CP Index": sp_evaluate_nurbs_patch_partial_derivatives.o.cp_index, "t Index": sp_evaluate_nurbs_patch_partial_derivatives.o.sample_index, "Parametric Space Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.uv_mesh, "Basis support": sp_evaluate_nurbs_patch_partial_derivatives.o[11]}, Basis=sp_evaluate_nurbs_patch_partial_derivatives.o.dn_du2).props(width=300.27)
        sp_evaluate_nurbs_a_w_3 = SPEvaluateNURBSAW(**{"Control Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.control_geom, "CP Count": sp_evaluate_nurbs_patch_partial_derivatives.o.virtual_total_cp_count, "CP Index": sp_evaluate_nurbs_patch_partial_derivatives.o.cp_index, "t Index": sp_evaluate_nurbs_patch_partial_derivatives.o.sample_index, "Parametric Space Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.uv_mesh, "Basis support": sp_evaluate_nurbs_patch_partial_derivatives.o[15]}, Basis=sp_evaluate_nurbs_patch_partial_derivatives.o.dn_dv2).props(width=300.27)
        sp_evaluate_nurbs_a_w_4 = SPEvaluateNURBSAW(**{"Control Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.control_geom, "CP Count": sp_evaluate_nurbs_patch_partial_derivatives.o.virtual_total_cp_count, "CP Index": sp_evaluate_nurbs_patch_partial_derivatives.o.cp_index, "t Index": sp_evaluate_nurbs_patch_partial_derivatives.o.sample_index, "Parametric Space Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.uv_mesh, "Basis support": sp_evaluate_nurbs_patch_partial_derivatives.o[13]}, Basis=sp_evaluate_nurbs_patch_partial_derivatives.o.dn_du_dv).props(width=300.27)
        sp_evaluate_nurbs_a_w_5 = SPEvaluateNURBSAW(**{"Control Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.control_geom, "CP Count": sp_evaluate_nurbs_patch_partial_derivatives.o.virtual_total_cp_count, "CP Index": sp_evaluate_nurbs_patch_partial_derivatives.o.cp_index, "t Index": sp_evaluate_nurbs_patch_partial_derivatives.o.sample_index, "Parametric Space Geom": sp_evaluate_nurbs_patch_partial_derivatives.o.uv_mesh, "Basis support": sp_evaluate_nurbs_patch_partial_derivatives.o[5]}, Basis=sp_evaluate_nurbs_patch_partial_derivatives.o.n).props(width=300.27)
        index = g.Index()
        reroute = g.Reroute(input=sp_evaluate_nurbs_a_w_5.o.w).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=flipped_normal).props(width=19.0).o.output).props(width=19.0)
        vector_math = (sp_evaluate_nurbs_a_w_5.o.a / sp_evaluate_nurbs_a_w_5.o.w).props(hide=True)
        with g.Frame("dS/du"):
            vector_math_1 = (vector_math * g.Reroute(input=sp_evaluate_nurbs_a_w.o.w).props(label="w'", width=19.0)).props(width=100.0, hide=True)
            vector_math_2 = (g.Reroute(input=sp_evaluate_nurbs_a_w.o.a).props(label="A'", width=19.0).o.output - vector_math_1).props(width=100.0, hide=True)
            vector_math_3 = (vector_math_2 / sp_evaluate_nurbs_a_w_5.o.w).props(width=100.0, hide=True)
        capture = g.CaptureAttribute.point(geometry=sp_evaluate_nurbs_a_w_5)
        vector = capture.items.vector(vector_math, "Vector")
        reroute_2 = g.Reroute(input=vector.output).props(width=19.0)
        with g.Frame("dS/dv"):
            vector_math_4 = (reroute_2.o.output * g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.w).props(label="w'", width=19.0)).props(width=100.0, hide=True)
            vector_math_5 = (g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.a).props(label="A'", width=19.0).o.output - vector_math_4).props(width=100.0, hide=True)
            vector_math_6 = (vector_math_5 / sp_evaluate_nurbs_a_w_5.o.w).props(width=100.0, hide=True)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        set_position = g.SetPosition(geometry=capture.o.geometry, position=vector.output)
        with g.Frame():
            reroute_6 = g.Reroute(input=vector_math_3).props(width=19.0)
            switch = reroute_1.o.output.switch.vector(reroute_6, ((0.0, 0.0, 0.0) - reroute_6).props(hide=True)).props(hide=True)
        reroute_7 = g.Reroute(input=vector_math_6).props(label="dS/dv", width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        with g.Frame("dS/dv²"):
            math_1 = (g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.w).props(label="w'", width=19.0).o.output * 2.0).props(label="*2", hide=True)
            vector_math_7 = (reroute_5.o.output * g.Reroute(input=sp_evaluate_nurbs_a_w_3.o.w).props(label="w\"", width=19.0)).props(hide=True)
            vector_math_8 = (g.Reroute(input=sp_evaluate_nurbs_a_w_3.o.a).props(label="A''", width=19.0).o.output - ((reroute_8.o.output * math_1).props(hide=True) + vector_math_7).props(hide=True)).props(hide=True)
            vector_math_9 = (vector_math_8 / reroute).props(hide=True)
        reroute_9 = g.Reroute(input=switch).props(label="dS/du", width=19.0)
        capture_1 = g.CaptureAttribute.point(geometry=capture.o.geometry)
        output_001 = capture_1.items.vector(reroute_9, "Output.001")
        output = capture_1.items.vector(reroute_7, "Output")
        extrude_mesh = g.ExtrudeMesh.vertices(set_position, offset=capture_1.o["Output.001"], offset_scale=0.17)
        join_geometry = g.JoinGeometry((extrude_mesh, g.ExtrudeMesh.vertices(set_position, offset=output.output, offset_scale=0.17)))
        reroute_10 = g.Reroute(input=capture_1.o.geometry).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        with g.Frame("dS/du²"):
            math_2 = (g.Reroute(input=sp_evaluate_nurbs_a_w.o.w).props(label="w'", width=19.0).o.output * 2.0).props(label="*2", hide=True)
            vector_math_10 = (reroute_3.o.output * g.Reroute(input=sp_evaluate_nurbs_a_w_2.o.w).props(label="w\"", width=19.0)).props(hide=True)
            vector_math_11 = (g.Reroute(input=sp_evaluate_nurbs_a_w_2.o.a).props(label="A''", width=19.0).o.output - ((reroute_11.o.output * math_2).props(hide=True) + vector_math_10).props(hide=True)).props(hide=True)
            vector_math_12 = (vector_math_11 / reroute).props(hide=True)
        with g.Frame("dS/duv"):
            vector_math_13 = (reroute_8.o.output * g.Reroute(input=sp_evaluate_nurbs_a_w.o.w).props(label="wu", width=19.0)).props(hide=True)
            vector_math_14 = (reroute_4.o.output * g.Reroute(input=sp_evaluate_nurbs_a_w_4.o.w).props(label="w\"", width=19.0)).props(hide=True)
            vector_math_15 = (reroute_11.o.output * g.Reroute(input=sp_evaluate_nurbs_a_w_1.o.w).props(label="wv", width=19.0)).props(hide=True)
            vector_math_16 = (g.Reroute(input=sp_evaluate_nurbs_a_w_4.o.a).props(label="Auv", width=19.0).o.output - ((vector_math_13 + vector_math_15).props(hide=True) + vector_math_14).props(hide=True)).props(hide=True)
            vector_math_17 = (vector_math_16 / reroute).props(hide=True)
        sample_index = g.SampleIndex.point.vector(reroute_10, capture_1.o["Output.001"], index).props(hide=True)
        sample_index_1 = g.SampleIndex.point.vector(reroute_10, output.output, index).props(hide=True)
        with g.Frame():
            reroute_12 = g.Reroute(input=vector_math_17).props(width=19.0, mute=True)
            switch_1 = reroute_1.o.output.switch.vector(reroute_12, ((0.0, 0.0, 0.0) - reroute_12).props(hide=True)).props(hide=True)
        with g.Frame("Metric tensor"):
            reroute_13 = g.Reroute(input=vector_math_9).props(label="x_vv", width=19.0)
            reroute_14 = g.Reroute(input=vector_math_12).props(label="x_uu", width=19.0)
            reroute_15 = g.Reroute(input=switch_1).props(label="x_uv", width=19.0)
        sample_index_2 = g.SampleIndex.point.vector(reroute_10, reroute_13, index).props(hide=True)
        sample_index_3 = g.SampleIndex.point.vector(reroute_10, reroute_14, index).props(hide=True)
        sample_index_4 = g.SampleIndex.point.vector(reroute_10, reroute_15, index).props(hide=True)
        viewer = g.Viewer()
        viewer.items.geometry(join_geometry, "Geometry")

        sample_index >> su
        sample_index_3 >> suu
        sample_index_4 >> suv
        sample_index_2 >> svv
        sample_index_1 >> sv

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-633.24, 845.89), None, (("Geometry", "Group.026", "Evaluated Geom"), ("Vector", "Vector Math.007", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1136.06, 469.27), None, (("Geometry", "Capture Attribute", "Geometry"), ("Output", "Reroute.060", "Output"), ("Output.001", "Reroute.056", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (1822.11, 948.03), None, (("Mesh", "Set Position.001", "Geometry"), ("Offset", "Capture Attribute.001", "Output.001"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (1827.56, 721.63), None, (("Mesh", "Set Position.001", "Geometry"), ("Offset", "Capture Attribute.001", "Output"), )),
            "Frame": ("NodeFrame", (1539.6, -49.1), None, ()),
            "Frame.001": ("NodeFrame", (-182.83, 1130.88), None, ()),
            "Frame.004": ("NodeFrame", (-450.47, 634.06), None, ()),
            "Frame.005": ("NodeFrame", (-441.19, 447.18), None, ()),
            "Frame.006": ("NodeFrame", (25.58, 109.49), None, ()),
            "Frame.007": ("NodeFrame", (31.13, -365.86), None, ()),
            "Frame.008": ("NodeFrame", (27.82, -103.35), None, ()),
            "Frame.009": ("NodeFrame", (1014.93, 1181.7), None, ()),
            "Group Input": ("NodeGroupInput", (-2045.57, -18.36), None, ()),
            "Group Output": ("NodeGroupOutput", (2327.89, 205.32), None, (("Su", "Sample Index.012", "Value"), ("Suu", "Sample Index.023", "Value"), ("Suv", "Sample Index.024", "Value"), ("Sv", "Sample Index.016", "Value"), ("Svv", "Sample Index.025", "Value"), )),
            "Group.009": ("GeometryNodeGroup", (-1189.28, 538.7), None, (("Basis", "Group.025", "dN/du"), ("Basis support", "Group.025", "Basis Support#1"), ("CP Count", "Group.025", "Virtual Total CP Count"), ("CP Index", "Group.025", "CP Index"), ("Control Geom", "Group.025", "Control Geom"), ("Parametric Space Geom", "Group.025", "UV Mesh"), ("t Index", "Group.025", "Sample Index"), )),
            "Group.011": ("GeometryNodeGroup", (-1189.28, 253.58), None, (("Basis", "Group.025", "dN/dv"), ("Basis support", "Group.025", "Basis Support#2"), ("CP Count", "Group.025", "Virtual Total CP Count"), ("CP Index", "Group.025", "CP Index"), ("Control Geom", "Group.025", "Control Geom"), ("Parametric Space Geom", "Group.025", "UV Mesh"), ("t Index", "Group.025", "Sample Index"), )),
            "Group.012": ("GeometryNodeGroup", (-1189.28, -31.54), None, (("Basis", "Group.025", "dN/du²"), ("Basis support", "Group.025", "Basis Support#3"), ("CP Count", "Group.025", "Virtual Total CP Count"), ("CP Index", "Group.025", "CP Index"), ("Control Geom", "Group.025", "Control Geom"), ("Parametric Space Geom", "Group.025", "UV Mesh"), ("t Index", "Group.025", "Sample Index"), )),
            "Group.023": ("GeometryNodeGroup", (-1189.28, -588.4), None, (("Basis", "Group.025", "dN/dv²"), ("Basis support", "Group.025", "Basis Support#5"), ("CP Count", "Group.025", "Virtual Total CP Count"), ("CP Index", "Group.025", "CP Index"), ("Control Geom", "Group.025", "Control Geom"), ("Parametric Space Geom", "Group.025", "UV Mesh"), ("t Index", "Group.025", "Sample Index"), )),
            "Group.024": ("GeometryNodeGroup", (-1189.28, -309.97), None, (("Basis", "Group.025", "dN/(du*dv)"), ("Basis support", "Group.025", "Basis Support#4"), ("CP Count", "Group.025", "Virtual Total CP Count"), ("CP Index", "Group.025", "CP Index"), ("Control Geom", "Group.025", "Control Geom"), ("Parametric Space Geom", "Group.025", "UV Mesh"), ("t Index", "Group.025", "Sample Index"), )),
            "Group.025": ("GeometryNodeGroup", (-1814.41, 391.65), None, (("Geom Info", "Group Input", "Geom Info"), ("Knot U", "Group Input", "Knot U"), ("Knot V", "Group Input", "Knot V"), ("Max U", "Group Input", "Max U"), ("Max V", "Group Input", "Max V"), ("UV Mesh", "Group Input", "UV Evaluation Points"), )),
            "Group.026": ("GeometryNodeGroup", (-1189.28, 823.83), None, (("Basis", "Group.025", "N"), ("Basis support", "Group.025", "Basis Support"), ("CP Count", "Group.025", "Virtual Total CP Count"), ("CP Index", "Group.025", "CP Index"), ("Control Geom", "Group.025", "Control Geom"), ("Parametric Space Geom", "Group.025", "UV Mesh"), ("t Index", "Group.025", "Sample Index"), )),
            "Index.009": ("GeometryNodeInputIndex", (1862.68, 224.93), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2029.18, 860.09), None, (("Geometry", "Extrude Mesh", "Mesh"), ("Geometry", "Extrude Mesh.001", "Mesh"), )),
            "Math.006": ("ShaderNodeMath", (108.2, -83.1), "Frame.006", (("Value", "Reroute.033", "Output"), )),
            "Math.007": ("ShaderNodeMath", (110.26, -91.71), "Frame.007", (("Value", "Reroute.034", "Output"), )),
            "Reroute": ("NodeReroute", (-949.23, 1160.66), None, (("Input", "Group Input", "Flipped Normal"), )),
            "Reroute.001": ("NodeReroute", (35.21, -51.67), "Frame.001", (("Input", "Vector Math.015", "Vector"), )),
            "Reroute.002": ("NodeReroute", (41.7, -41.06), "Frame", (("Input", "Vector Math.005", "Vector"), )),
            "Reroute.003": ("NodeReroute", (2063.96, 268.32), None, (("Input", "Capture Attribute.001", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (39.54, -214.29), "Frame", (("Input", "Switch.016", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -377.4), "Frame", (("Input", "Vector Math.006", "Vector"), )),
            "Reroute.009": ("NodeReroute", (-497.82, 378.49), None, (("Input", "Capture Attribute", "Vector"), )),
            "Reroute.010": ("NodeReroute", (35.21, -51.84), "Frame.009", (("Input", "Vector Math.025", "Vector"), )),
            "Reroute.011": ("NodeReroute", (-500.22, -91.85), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.012": ("NodeReroute", (-500.22, -228.51), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.013": ("NodeReroute", (-500.22, -452.74), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.014": ("NodeReroute", (230.92, 195.36), None, (("Input", "Reroute.056", "Output"), )),
            "Reroute.015": ("NodeReroute", (824.18, 156.9), None, (("Input", "Group.026", "w"), )),
            "Reroute.016": ("NodeReroute", (154.03, 187.78), None, (("Input", "Reroute.060", "Output"), )),
            "Reroute.017": ("NodeReroute", (-14.05, 1160.05), None, (("Input", "Reroute", "Output"), )),
            "Reroute.033": ("NodeReroute", (35.38, -78.6), "Frame.006", (("Input", "Group.009", "w"), )),
            "Reroute.034": ("NodeReroute", (37.44, -87.2), "Frame.007", (("Input", "Group.011", "w"), )),
            "Reroute.035": ("NodeReroute", (35.21, -107.11), "Frame.006", (("Input", "Group.012", "w"), )),
            "Reroute.036": ("NodeReroute", (35.35, -41.06), "Frame.006", (("Input", "Group.012", "A"), )),
            "Reroute.037": ("NodeReroute", (37.27, -115.72), "Frame.007", (("Input", "Group.023", "w"), )),
            "Reroute.038": ("NodeReroute", (35.21, -41.06), "Frame.007", (("Input", "Group.023", "A"), )),
            "Reroute.039": ("NodeReroute", (39.72, -83.43), "Frame.008", (("Input", "Group.009", "w"), )),
            "Reroute.040": ("NodeReroute", (35.21, -151.68), "Frame.008", (("Input", "Group.024", "w"), )),
            "Reroute.041": ("NodeReroute", (36.87, -41.06), "Frame.008", (("Input", "Group.024", "A"), )),
            "Reroute.042": ("NodeReroute", (35.38, -107.64), "Frame.008", (("Input", "Group.011", "w"), )),
            "Reroute.054": ("NodeReroute", (38.59, -76.53), "Frame.004", (("Input", "Group.009", "w"), )),
            "Reroute.055": ("NodeReroute", (35.21, -46.81), "Frame.004", (("Input", "Group.009", "A"), )),
            "Reroute.056": ("NodeReroute", (192.97, 593.11), None, (("Input", "Switch.014", "Output"), )),
            "Reroute.058": ("NodeReroute", (38.59, -76.57), "Frame.005", (("Input", "Group.011", "w"), )),
            "Reroute.059": ("NodeReroute", (35.21, -46.85), "Frame.005", (("Input", "Group.011", "A"), )),
            "Reroute.060": ("NodeReroute", (127.58, 346.7), None, (("Input", "Vector Math.020", "Vector"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (2105.17, 238.91), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.009", "Index"), ("Value", "Capture Attribute.001", "Output.001"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (2105.17, 31.57), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.009", "Index"), ("Value", "Capture Attribute.001", "Output"), )),
            "Sample Index.023": ("GeometryNodeSampleIndex", (2105.17, 187.07), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.009", "Index"), ("Value", "Reroute.002", "Output"), )),
            "Sample Index.024": ("GeometryNodeSampleIndex", (2105.17, 135.24), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.009", "Index"), ("Value", "Reroute.005", "Output"), )),
            "Sample Index.025": ("GeometryNodeSampleIndex", (2105.17, 83.4), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.009", "Index"), ("Value", "Reroute.006", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1588.95, 820.9), None, (("Geometry", "Capture Attribute", "Geometry"), ("Position", "Capture Attribute", "Vector"), )),
            "Switch.014": ("GeometryNodeSwitch", (204.8, -39.16), "Frame.001", (("False", "Reroute.001", "Output"), ("Switch", "Reroute.017", "Output"), ("True", "Vector Math.034", "Vector"), )),
            "Switch.016": ("GeometryNodeSwitch", (204.8, -39.32), "Frame.009", (("False", "Reroute.010", "Output"), ("Switch", "Reroute.017", "Output"), ("True", "Vector Math.036", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (838.15, -52.41), "Frame.006", (("Vector", "Vector Math.008", "Vector"), ("Vector#1", "Reroute.015", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (838.0, -52.41), "Frame.007", (("Vector", "Vector Math.021", "Vector"), ("Vector#1", "Reroute.015", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (-801.47, 738.56), None, (("Vector", "Group.026", "A"), ("Vector#1", "Group.026", "w"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (653.86, -59.29), "Frame.006", (("Vector", "Reroute.036", "Output"), ("Vector#1", "Vector Math.016", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (304.17, -78.12), "Frame.006", (("Scale", "Math.006", "Value"), ("Vector", "Reroute.014", "Output"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (89.58, -56.45), "Frame.004", (("Scale", "Reroute.054", "Output"), ("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (220.6, -39.96), "Frame.004", (("Vector", "Reroute.055", "Output"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (218.18, -78.27), "Frame.004", (("Vector", "Vector Math.014", "Vector"), ("Vector#1", "Group.026", "w"), )),
            "Vector Math.016": ("ShaderNodeVectorMath", (476.96, -79.87), "Frame.006", (("Vector", "Vector Math.009", "Vector"), ("Vector#1", "Vector Math.017", "Vector"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (305.11, -114.86), "Frame.006", (("Scale", "Reroute.035", "Output"), ("Vector", "Reroute.011", "Output"), )),
            "Vector Math.018": ("ShaderNodeVectorMath", (89.58, -56.49), "Frame.005", (("Scale", "Reroute.058", "Output"), ("Vector", "Reroute.009", "Output"), )),
            "Vector Math.019": ("ShaderNodeVectorMath", (220.6, -40.0), "Frame.005", (("Vector", "Reroute.059", "Output"), ("Vector#1", "Vector Math.018", "Vector"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (220.24, -82.44), "Frame.005", (("Vector", "Vector Math.019", "Vector"), ("Vector#1", "Group.026", "w"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (653.71, -59.29), "Frame.007", (("Vector", "Reroute.038", "Output"), ("Vector#1", "Vector Math.022", "Vector"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (479.02, -88.47), "Frame.007", (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Vector Math.024", "Vector"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (306.23, -86.72), "Frame.007", (("Scale", "Math.007", "Value"), ("Vector", "Reroute.016", "Output"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (304.08, -125.58), "Frame.007", (("Scale", "Reroute.037", "Output"), ("Vector", "Reroute.013", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (839.66, -52.41), "Frame.008", (("Vector", "Vector Math.026", "Vector"), ("Vector#1", "Reroute.015", "Output"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (655.37, -59.29), "Frame.008", (("Vector", "Reroute.041", "Output"), ("Vector#1", "Vector Math.027", "Vector"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (499.1, -160.68), "Frame.008", (("Vector", "Vector Math.030", "Vector"), ("Vector#1", "Vector Math.029", "Vector"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (295.9, -74.82), "Frame.008", (("Scale", "Reroute.039", "Output"), ("Vector", "Reroute.016", "Output"), )),
            "Vector Math.029": ("ShaderNodeVectorMath", (291.44, -151.29), "Frame.008", (("Scale", "Reroute.040", "Output"), ("Vector", "Reroute.012", "Output"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (470.25, -115.71), "Frame.008", (("Vector", "Vector Math.028", "Vector"), ("Vector#1", "Vector Math.031", "Vector"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (290.77, -113.72), "Frame.008", (("Scale", "Reroute.042", "Output"), ("Vector", "Reroute.014", "Output"), )),
            "Vector Math.034": ("ShaderNodeVectorMath", (48.4, -67.73), "Frame.001", (("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.036": ("ShaderNodeVectorMath", (48.4, -67.9), "Frame.009", (("Vector#1", "Reroute.010", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (2190.1, 942.47), None, (("Geometry", "Join Geometry", "Geometry"), )),
        }