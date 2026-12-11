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