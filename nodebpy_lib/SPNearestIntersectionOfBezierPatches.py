from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNearestPointOnBezierPatchIteration import SPNearestPointOnBezierPatchIteration
from nodebpy_lib.SPPlanePlaneIntersectionForNonNormalized import SPPlanePlaneIntersectionForNonNormalized
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine


class SPNearestIntersectionOfBezierPatches(CustomGeometryGroup):
    _name = "SP - Nearest Intersection of Bezier Patches"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 270, "node_tool_idname": "geometry.sp_nearest_intersection_of_bezier_patches", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        control_geom_1 = tree.inputs.geometry("Control Geom")
        u_count_1 = tree.inputs.integer("U Count", 4, min_value=0)
        v_count_1 = tree.inputs.integer("V Count", 4, min_value=0)
        to_project = tree.inputs.geometry("To Project")
        tolerence = tree.inputs.integer("Tolerence", 0, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        initial_guess_1 = tree.inputs.vector("Initial Guess 1", (0.5, 0.5, 0.0), hide_value=True)
        initial_guess_2 = tree.inputs.vector("Initial Guess 2", (0.0, 0.0, 0.0), hide_value=True)
        uv_position = tree.outputs.vector("UV Position")
        uv_position_1 = tree.outputs.vector("UV Position")
        n_3d_position = tree.outputs.vector("3D Position")
        achieved_tolerence_uv_tol = tree.outputs.boolean("Achieved Tolerence (UV tol)")

        index = g.Index()
        with g.Frame():
            evaluate_on_domain = g.Index().o.index.spline.evaluate()
            math_1 = g.SplineParameter().o.index / (g.PointsOfCurve(g.Index()).o.total.spline.evaluate() - 1)
        capture = g.CaptureAttribute.point(geometry=to_project)
        initial_guess = capture.items.vector(initial_guess_1, "Initial Guess")
        initial_guess_001 = capture.items.vector(initial_guess_2, "Initial Guess.001")
        position = capture.items.vector(g.Position(), "Position")
        repeat_zone = g.RepeatZone(iterations)
        to_project_1 = repeat_zone.items.geometry(capture.o.geometry, "To Project")
        guess_surf_1 = repeat_zone.items.vector(initial_guess.output, "Guess Surf 1")
        guess_surf_2 = repeat_zone.items.vector(initial_guess_001.output, "Guess Surf 2")
        n_3d_guess = repeat_zone.items.vector(position.output, "3D Guess")
        step = repeat_zone.items.vector(name="Step")
        set_position = g.SetPosition(geometry=to_project_1.current, position=guess_surf_1.current).props(hide_inputs=["Selection", "Offset"])
        set_position_1 = g.SetPosition(geometry=to_project_1.current, position=guess_surf_2.current).props(hide_inputs=["Selection", "Offset"])
        sample_curve = g.SampleCurve.factor.vector(g.SetPosition(geometry=to_project_1.current, position=n_3d_guess.current), n_3d_guess.current, math_1, evaluate_on_domain).props(mute=True)
        sp_nearest_point_on_bezier_patch_iteration = SPNearestPointOnBezierPatchIteration(**{"Control Geom": control_geom, "U Count": u_count, "V Count": v_count, "To Project": set_position, "Target Position": sample_curve.o.value}).props(width=340.38)
        sp_nearest_point_on_bezier_patch_iteration_1 = SPNearestPointOnBezierPatchIteration(**{"Control Geom": g.Reroute(input=control_geom_1).props(width=19.0), "U Count": g.Reroute(input=u_count_1).props(width=19.0), "V Count": g.Reroute(input=v_count_1).props(width=19.0), "To Project": set_position_1, "Target Position": sample_curve.o.value}).props(width=340.38)
        sp_plane_plane_intersection_for_non_normalized = SPPlanePlaneIntersectionForNonNormalized(_named_links=[("Point", sp_nearest_point_on_bezier_patch_iteration.o.position), ("Normal", sp_nearest_point_on_bezier_patch_iteration.o.normal), ("Point", sp_nearest_point_on_bezier_patch_iteration_1.o.position), ("Normal", sp_nearest_point_on_bezier_patch_iteration_1.o.normal)]).props(width=300.0)
        sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": sample_curve.o.value}, Point=sp_plane_plane_intersection_for_non_normalized.o.line_point, Direction=sp_plane_plane_intersection_for_non_normalized.o.line_direction).props(width=224.88)
        reroute = g.Reroute(input=sp_nearest_point_on_line.o.projected_position).props(width=19.0)
        vector_math = (sp_nearest_point_on_bezier_patch_iteration.o.step + g.Reroute(input=guess_surf_1.current).props(width=19.0)).props(hide=True)
        vector_math_1 = (sp_nearest_point_on_bezier_patch_iteration_1.o.step + guess_surf_2.current).props(hide=True)
        capture_1 = g.CaptureAttribute.point(geometry=g.Reroute(input=to_project_1.current).props(width=19.0))
        guess = capture_1.items.vector(vector_math, "Guess")
        vector = capture_1.items.vector(vector_math_1, "Vector")
        result = capture_1.items.vector(reroute, "Result")
        capture_1.o.geometry >> to_project_1.next
        guess.output >> guess_surf_1.next
        vector.output >> guess_surf_2.next
        result.output >> n_3d_guess.next
        reroute.o.output - n_3d_guess.current >> step.next
        sample_index = g.SampleIndex.point.vector(to_project_1.result, guess_surf_1.result, index).props(hide=True)
        sample_index_1 = g.SampleIndex.point.vector(to_project_1.result, guess_surf_2.result, index).props(hide=True)
        sample_index_2 = g.SampleIndex.point.vector(to_project_1.result, n_3d_guess.result, index).props(hide=True)
        sample_index_3 = g.SampleIndex.point.boolean(to_project_1.result, step.result.length() < 10.0 ** g.Reroute(input=tolerence).props(width=19.0), index).props(hide=True)

        sample_index >> uv_position
        sample_index_1 >> uv_position_1
        sample_index_2 >> n_3d_position
        sample_index_3 >> achieved_tolerence_uv_tol