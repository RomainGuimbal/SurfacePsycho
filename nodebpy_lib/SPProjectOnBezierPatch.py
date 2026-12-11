from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.utils.math_utils.SPInvert2x2Matrix import SPInvert2x2Matrix
from nodebpy_lib.utils.math_utils.SPMultiplyMatrix2x21x2 import SPMultiplyMatrix2x21x2
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine


class SPProjectOnBezierPatch(CustomGeometryGroup):
    _name = "SP - Project on Bezier Patch"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_project_on_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        to_project = tree.inputs.geometry("To Project")
        tolerence = tree.inputs.integer("Tolerence", 0, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0, structure_type="SINGLE", force_non_field=True)
        initial_guess = tree.inputs.vector("Initial Guess", (0.5, 0.5, 0.0), hide_value=True)
        project_direction = tree.inputs.vector("Project Direction", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        uv_position = tree.outputs.vector("UV Position")
        achieved_tolerence_uv_tol = tree.outputs.boolean("Achieved Tolerence (UV tol)")

        capture = g.CaptureAttribute.point(geometry=to_project)
        initial_guess_1 = capture.items.vector(initial_guess, "Initial Guess")
        index = g.Index()
        repeat_zone = g.RepeatZone(iterations)
        to_project_1 = repeat_zone.items.geometry(capture.o.geometry, "To Project")
        guess = repeat_zone.items.vector(initial_guess_1.output, "Guess")
        step = repeat_zone.items.vector(name="Step")
        reroute = g.Reroute(input=u_count).props(width=19.0)
        reroute_1 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_2 = g.Reroute(input=v_count).props(width=19.0)
        set_position = g.SetPosition(geometry=to_project_1.current, position=guess.current).props(hide_inputs=["Selection", "Offset"])
        reroute_3 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
        sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": reroute_1, "U Count": reroute, "V Count": reroute_2, "UV Mesh": reroute_3}).props(width=250.83)
        sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_1, "U Count": reroute, "V Count": reroute_2, "UV Space Geometry": reroute_3}).props(width=224.88)
        sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": sp_evaluate_bezier_patch_loop.o.position}, Point=g.SampleIndex.point.vector(to_project, g.Position(), g.Index()), Direction=project_direction).props(width=179.5)
        vector_math = (sp_evaluate_bezier_patch_loop.o.position - sp_nearest_point_on_line.o.projected_position).props(label="r", width=100.0, hide=True)
        with g.Frame("Jacobian"):
            math_1 = (sp_bezier_patch_derivatives.o.su.dot(sp_bezier_patch_derivatives.o.su).props(hide=True) + vector_math.dot(sp_bezier_patch_derivatives.o.suu).props(hide=True)).props(hide=True)
            math_2 = (sp_bezier_patch_derivatives.o.sv.dot(sp_bezier_patch_derivatives.o.sv).props(hide=True) + vector_math.dot(sp_bezier_patch_derivatives.o.svv).props(hide=True)).props(hide=True)
            math_3 = (sp_bezier_patch_derivatives.o.su.dot(sp_bezier_patch_derivatives.o.sv).props(hide=True) + vector_math.dot(sp_bezier_patch_derivatives.o.suv).props(hide=True)).props(hide=True)
            with g.Frame():
                reroute_4 = g.Reroute(input=math_1).props(label="fu", width=19.0)
                reroute_5 = g.Reroute(input=math_2).props(label="gv", width=19.0)
                reroute_6 = g.Reroute(input=math_3).props(label="fv", width=19.0)
                reroute_7 = g.Reroute(input=math_3).props(label="gu", width=19.0)
        with g.Frame("ki"):
            math_4 = (0.0 - vector_math.dot(sp_bezier_patch_derivatives.o.su)).props(hide=True)
            math_5 = (0.0 - vector_math.dot(sp_bezier_patch_derivatives.o.sv)).props(hide=True)
        with g.Frame("Compute delta"):
            sp_invert_2x2_matrix = SPInvert2x2Matrix(a=reroute_4, b=reroute_6, c=reroute_7, d=reroute_5).props(width=209.18)
            sp_multiply_matrix_2x2_1x2 = SPMultiplyMatrix2x21x2(a=sp_invert_2x2_matrix.o.a, b=sp_invert_2x2_matrix.o.b, c=sp_invert_2x2_matrix.o.c, d=sp_invert_2x2_matrix.o.d, x=math_4, y=math_5).props(width=268.17)
        combine_xyz = g.CombineXYZ(x=sp_multiply_matrix_2x2_1x2.o.a, y=sp_multiply_matrix_2x2_1x2.o.b)
        capture_1 = g.CaptureAttribute.point(geometry=set_position)
        guess_1 = capture_1.items.vector((combine_xyz.o.vector + guess.current).props(hide=True), "Guess")
        capture_1.o.geometry >> to_project_1.next
        guess_1.output >> guess.next
        combine_xyz >> step.next
        sample_index = g.SampleIndex.point.vector(to_project_1.result, guess.result, index)
        sample_index_1 = g.SampleIndex.point.boolean(to_project_1.result, step.result.length() < 10.0 ** g.Reroute(input=tolerence).props(width=19.0), index)

        sample_index >> uv_position
        sample_index_1 >> achieved_tolerence_uv_tol