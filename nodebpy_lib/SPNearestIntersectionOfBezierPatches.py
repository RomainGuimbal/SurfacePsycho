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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (600.43, -85.79), None, (("Geometry", "Reroute.005", "Output"), ("Guess", "Vector Math.009", "Vector"), ("Result", "Reroute.006", "Output"), ("Vector", "Vector Math.020", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (-1914.6, -163.48), None, (("Geometry", "Group Input", "To Project"), ("Initial Guess", "Group Input", "Initial Guess 1"), ("Initial Guess.001", "Group Input", "Initial Guess 2"), ("Position", "Position.001", "Position"), )),
            "Compare": ("FunctionNodeCompare", (1200.55, -409.93), None, (("A", "Vector Math.010", "Value"), ("B", "Math", "Value"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (356.99, -209.3), "Frame.008", (("Value", "Points of Curve", "Total"), )),
            "Evaluate on Domain.002": ("GeometryNodeFieldOnDomain", (717.94, -207.92), "Frame.008", (("Value", "Index.003", "Index"), )),
            "Frame.008": ("NodeFrame", (-2310.88, -734.82), None, ()),
            "Group Input": ("NodeGroupInput", (-2386.26, 8.04), None, ()),
            "Group Output": ("NodeGroupOutput", (1744.12, -100.79), None, (("3D Position", "Sample Index.004", "Value"), ("Achieved Tolerence (UV tol)", "Sample Index.002", "Value"), ("UV Position", "Sample Index", "Value"), ("UV Position#1", "Sample Index.001", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (-658.56, 331.48), None, (("Control Geom", "Group Input", "Control Geom"), ("Target Position", "Sample Curve", "Value"), ("To Project", "Set Position", "Geometry"), ("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Group.007": ("GeometryNodeGroup", (-660.69, 71.6), None, (("Control Geom", "Reroute.001", "Output"), ("Target Position", "Sample Curve", "Value"), ("To Project", "Set Position.001", "Geometry"), ("U Count", "Reroute.002", "Output"), ("V Count", "Reroute.003", "Output"), )),
            "Group.022": ("GeometryNodeGroup", (157.85, -269.12), None, (("Direction", "Group.023", "Line Direction"), ("Point", "Group.023", "Line Point"), ("Position to Project", "Sample Curve", "Value"), )),
            "Group.023": ("GeometryNodeGroup", (-177.26, -261.03), None, (("Normal", "Group.006", "Normal"), ("Normal#1", "Group.007", "Normal"), ("Point", "Group.006", "Position"), ("Point#1", "Group.007", "Position"), )),
            "Index": ("GeometryNodeInputIndex", (1270.17, -304.63), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (30.26, -249.61), "Frame.008", ()),
            "Index.003": ("GeometryNodeInputIndex", (726.67, -318.83), "Frame.008", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (523.66, -188.18), "Frame.008", (("Value", "Evaluate on Domain.001", "Value"), )),
            "Math": ("ShaderNodeMath", (1010.26, -516.06), None, (("Value#1", "Reroute", "Output"), )),
            "Math.011": ("ShaderNodeMath", (708.56, -30.31), "Frame.008", (("Value", "Spline Parameter", "Index"), ("Value#1", "Integer Math", "Value"), )),
            "Points of Curve": ("GeometryNodePointsOfCurve", (197.32, -212.33), "Frame.008", (("Curve Index", "Index.002", "Index"), )),
            "Position.001": ("GeometryNodeInputPosition", (-2106.27, -276.67), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1608.46, -104.64), None, (("3D Guess", "Capture Attribute.001", "Position"), ("Guess Surf 1", "Capture Attribute.001", "Initial Guess"), ("Guess Surf 2", "Capture Attribute.001", "Initial Guess.001"), ("Iterations", "Group Input", "Iterations"), ("To Project", "Capture Attribute.001", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (783.99, -109.7), None, (("3D Guess", "Capture Attribute", "Result"), ("Guess Surf 1", "Capture Attribute", "Guess"), ("Guess Surf 2", "Capture Attribute", "Vector"), ("Step", "Vector Math.031", "Vector"), ("To Project", "Capture Attribute", "Geometry"), )),
            "Reroute": ("NodeReroute", (-1831.73, -679.36), None, (("Input", "Group Input", "Tolerence"), )),
            "Reroute.001": ("NodeReroute", (-1190.33, 65.36), None, (("Input", "Group Input", "Control Geom#1"), )),
            "Reroute.002": ("NodeReroute", (-1191.53, 43.1), None, (("Input", "Group Input", "U Count#1"), )),
            "Reroute.003": ("NodeReroute", (-1196.32, 20.14), None, (("Input", "Group Input", "V Count#1"), )),
            "Reroute.004": ("NodeReroute", (-120.59, -158.43), None, (("Input", "Repeat Input", "Guess Surf 1"), )),
            "Reroute.005": ("NodeReroute", (-120.6, -158.32), None, (("Input", "Repeat Input", "To Project"), )),
            "Reroute.006": ("NodeReroute", (416.81, -325.85), None, (("Input", "Group.022", "Projected Position"), )),
            "Sample Curve": ("GeometryNodeSampleCurve", (-1053.86, -355.73), None, (("Curve Index", "Evaluate on Domain.002", "Value"), ("Curves", "Set Position.002", "Geometry"), ("Factor", "Math.011", "Value"), ("Value", "Repeat Input", "3D Guess"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1538.64, -102.26), None, (("Geometry", "Repeat Output", "To Project"), ("Index", "Index", "Index"), ("Value", "Repeat Output", "Guess Surf 1"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1536.6, -151.75), None, (("Geometry", "Repeat Output", "To Project"), ("Index", "Index", "Index"), ("Value", "Repeat Output", "Guess Surf 2"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1548.53, -279.99), None, (("Geometry", "Repeat Output", "To Project"), ("Index", "Index", "Index"), ("Value", "Compare", "Result"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1535.43, -201.88), None, (("Geometry", "Repeat Output", "To Project"), ("Index", "Index", "Index"), ("Value", "Repeat Output", "3D Guess"), )),
            "Set Position": ("GeometryNodeSetPosition", (-1218.04, -79.07), None, (("Geometry", "Repeat Input", "To Project"), ("Position", "Repeat Input", "Guess Surf 1"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (-1220.48, -173.63), None, (("Geometry", "Repeat Input", "To Project"), ("Position", "Repeat Input", "Guess Surf 2"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (-1273.76, -454.05), None, (("Geometry", "Repeat Input", "To Project"), ("Position", "Repeat Input", "3D Guess"), )),
            "Spline Parameter": ("GeometryNodeSplineParameter", (529.47, -51.24), "Frame.008", ()),
            "Vector Math.009": ("ShaderNodeVectorMath", (-14.17, -139.96), None, (("Vector", "Group.006", "Step"), ("Vector#1", "Reroute.004", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (1008.65, -402.62), None, (("Vector", "Repeat Output", "Step"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (-18.35, -179.22), None, (("Vector", "Group.007", "Step"), ("Vector#1", "Repeat Input", "Guess Surf 2"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (527.24, -341.78), None, (("Vector", "Reroute.006", "Output"), ("Vector#1", "Repeat Input", "3D Guess"), )),
        }