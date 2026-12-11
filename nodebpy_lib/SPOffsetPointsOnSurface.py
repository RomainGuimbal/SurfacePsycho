from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.utils.math_utils.SPInvert2x2Matrix import SPInvert2x2Matrix
from nodebpy_lib.utils.math_utils.SPMultiplyMatrix2x21x2 import SPMultiplyMatrix2x21x2
from nodebpy_lib.utils.math_utils.SPUVVectorToSurfaceVector import SPUVVectorToSurfaceVector


class SPOffsetPointsOnSurface(CustomGeometryGroup):
    _name = "SP - Offset Points on Surface"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_nearest_point_on_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tolerence = tree.inputs.integer("Tolerence", 0, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        with tree.inputs.panel("Surface"):
            control_grid = tree.inputs.geometry("Control Grid")
            u_count = tree.inputs.integer("U Count", 4, min_value=0)
            v_count = tree.inputs.integer("V Count", 4, min_value=0)
        with tree.inputs.panel("Samples"):
            to_project = tree.inputs.geometry("To Project")
            initial_guess_uv = tree.inputs.vector("Initial Guess UV", (0.5, 0.5, 0.0), hide_value=True)
            sample_uv_tangent = tree.inputs.vector("Sample UV Tangent", (0.0, 0.0, 0.0), hide_value=True)
            sample_distance_constraint = tree.inputs.float("Sample Distance Constraint", 0.0)
        uv_position = tree.outputs.vector("UV Position")
        achieved_tolerence_uv_tol = tree.outputs.boolean("Achieved Tolerence (UV tol)")

        index = g.Index()
        with g.Frame("Initial state"):
            reroute = g.Reroute(input=v_count).props(width=19.0)
            reroute_1 = g.Reroute(input=u_count).props(width=19.0)
            reroute_2 = g.Reroute(input=control_grid).props(width=19.0)
            reroute_3 = g.Reroute(input=to_project).props(width=19.0)
            sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": reroute_2, "U Count": reroute_1, "V Count": reroute, "UV Mesh": reroute_3}).props(width=250.83)
            sp_uv_vector_to_surface_vector = SPUVVectorToSurfaceVector(**{"UV Vector": sample_uv_tangent}, Su=sp_bezier_patch_derivatives.o.su, Sv=sp_bezier_patch_derivatives.o.sv).props(width=220.0, hide=True)
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_2, "U Count": reroute_1, "V Count": reroute, "UV Space Geometry": reroute_3}).props(width=240.0, hide=True)
            capture = g.CaptureAttribute.point(geometry=to_project)
            capture.items.vector(initial_guess_uv, "Initial Guess")
            plane_normal = capture.items.vector(sp_uv_vector_to_surface_vector, "plane normal")
            initial_position = capture.items.vector(sp_evaluate_bezier_patch_loop.o.position, "Initial position")
            distance_constraint = capture.items.float(sample_distance_constraint, "Distance Constraint")
            with g.Frame("3D Tangent to interesection curve"):
                vector_math = sp_uv_vector_to_surface_vector.o.vector.dot(sp_bezier_patch_derivatives.o.su).props(label="a", hide=True)
                vector_math_1 = sp_uv_vector_to_surface_vector.o.vector.dot(sp_bezier_patch_derivatives.o.sv).props(label="b", hide=True)
                vector_math_2 = ((sp_bezier_patch_derivatives.o.sv * vector_math_1).props(hide=True) - (sp_bezier_patch_derivatives.o.su * vector_math).props(hide=True)).props(hide=True)
            math_1 = (distance_constraint.output / vector_math_2.length().props(hide=True)).props(hide=True)
            combine_xyz = g.CombineXYZ(x=(0.0 - (math_1 * vector_math_1).props(hide=True)).props(hide=True), y=(math_1 * vector_math).props(hide=True)).props(hide=True, hide_inputs=["Z"])
            capture_1 = g.CaptureAttribute.point(geometry=capture.o.geometry)
            vector = capture_1.items.vector((g.Position().props(hide=True).o.position + combine_xyz).props(hide=True), "Vector")
        reroute_4 = g.Reroute(input=u_count).props(width=19.0)
        reroute_5 = g.Reroute(input=control_grid).props(width=19.0)
        reroute_6 = g.Reroute(input=v_count).props(width=19.0)
        reroute_7 = g.Reroute(input=distance_constraint.output).props(width=19.0)
        reroute_8 = g.Reroute(input=g.Reroute(input=plane_normal.output).props(width=19.0).o.output).props(label="n", width=19.0)
        reroute_9 = g.Reroute(input=g.Reroute(input=initial_position.output).props(width=19.0).o.output).props(label="P0", width=19.0)
        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 1
        uv_samples = repeat_zone.items.geometry(capture_1.o.geometry, "UV Samples")
        guess_uv = repeat_zone.items.vector(vector.output, "Guess UV")
        offset = repeat_zone.items.vector(name="Offset")
        set_position = g.SetPosition(geometry=uv_samples.current, position=guess_uv.current).props(hide_inputs=["Selection", "Offset"])
        reroute_10 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
        sp_bezier_patch_derivatives_1 = SPBezierPatchDerivatives(**{"Control Geom": reroute_5, "U Count": reroute_4, "V Count": reroute_6, "UV Mesh": reroute_10}).props(width=250.83)
        sp_evaluate_bezier_patch_loop_1 = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_5, "U Count": reroute_4, "V Count": reroute_6, "UV Space Geometry": reroute_10}).props(width=224.88)
        reroute_11 = g.Reroute(input=sp_evaluate_bezier_patch_loop_1.o.position).props(width=19.0)
        with g.Frame("ki = -[f, g]"):
            with g.Frame("g (distance constraint)"):
                reroute_12 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
                vector_math_3 = (reroute_11.o.output - reroute_9).props(hide=True)
                math_2 = vector_math_3.dot(vector_math_3).props(hide=True) - (reroute_12.o.output * reroute_12).props(hide=True)
            with g.Frame("f (intersection constraint)"):
                math_3 = (reroute_8.o.output.dot(reroute_11).props(hide=True) - reroute_8.o.output.dot(reroute_9).props(label="d", hide=True)).props(hide=True)
            math_4 = (0.0 - math_3).props(width=100.0, hide=True)
            math_5 = (0.0 - math_2).props(width=100.0, hide=True)
        with g.Frame("Jacobian"):
            reroute_13 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            reroute_14 = g.Reroute(input=sp_bezier_patch_derivatives_1.o.sv).props(width=19.0)
            reroute_15 = g.Reroute(input=sp_bezier_patch_derivatives_1.o.su).props(width=19.0)
            vector_math_4 = reroute_13.o.output.dot(reroute_15).props(hide=True)
            vector_math_5 = reroute_13.o.output.dot(reroute_14).props(hide=True)
            vector_math_6 = vector_math_3.dot(reroute_15).props(hide=True)
            math_6 = (vector_math_6 + vector_math_6).props(hide=True)
            vector_math_7 = vector_math_3.dot(reroute_14).props(hide=True)
            math_7 = (vector_math_7 + vector_math_7).props(hide=True)
            with g.Frame():
                reroute_16 = g.Reroute(input=vector_math_4).props(label="fu", width=19.0)
                reroute_17 = g.Reroute(input=vector_math_5).props(label="fv", width=19.0)
                reroute_18 = g.Reroute(input=math_6).props(label="gu", width=19.0)
                reroute_19 = g.Reroute(input=math_7).props(label="gv", width=19.0)
        with g.Frame("Compute delta"):
            sp_invert_2x2_matrix = SPInvert2x2Matrix(a=reroute_16, b=reroute_17, c=reroute_18, d=reroute_19).props(width=209.18)
            sp_multiply_matrix_2x2_1x2 = SPMultiplyMatrix2x21x2(a=sp_invert_2x2_matrix.o.a, b=sp_invert_2x2_matrix.o.b, c=sp_invert_2x2_matrix.o.c, d=sp_invert_2x2_matrix.o.d, x=math_4, y=math_5).props(width=268.17)
        combine_xyz_1 = g.CombineXYZ(x=sp_multiply_matrix_2x2_1x2.o.a, y=sp_multiply_matrix_2x2_1x2.o.b).props(hide_inputs=["Z"])
        capture_2 = g.CaptureAttribute.point(geometry=set_position)
        guess = capture_2.items.vector(combine_xyz_1.o.vector + guess_uv.current, "Guess")
        capture_2.o.geometry >> uv_samples.next
        guess.output >> guess_uv.next
        combine_xyz_1 >> offset.next
        sample_index = g.SampleIndex.point.vector(uv_samples.result, guess_uv.result, index)
        compare = (offset.result.length().props(hide=True) < (10.0 ** g.Reroute(input=tolerence).props(width=19.0)).props(hide=True)).props(hide=True)
        sample_index_1 = g.SampleIndex.point.boolean(uv_samples.result, compare, index)

        sample_index >> uv_position
        sample_index_1 >> achieved_tolerence_uv_tol