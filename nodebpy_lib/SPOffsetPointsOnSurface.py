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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (873.79, -162.38), None, (("Geometry", "Set Position", "Geometry"), ("Guess", "Vector Math.009", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (771.95, -36.02), "Frame.010", (("Distance Constraint", "Group Input", "Sample Distance Constraint"), ("Geometry", "Group Input", "To Project"), ("Initial Guess", "Group Input", "Initial Guess UV"), ("Initial position", "Group.006", "Position"), ("plane normal", "Group.005", "Vector"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (1620.9, -56.18), "Frame.010", (("Geometry", "Capture Attribute.001", "Geometry"), ("Vector", "Vector Math.015", "Vector"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1528.06, -452.1), "Frame.010", (("X", "Math.010", "Value"), ("Y", "Math.003", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (444.71, 99.26), None, (("X", "Group.002", "a"), ("Y", "Group.002", "b"), )),
            "Compare": ("FunctionNodeCompare", (1632.26, -436.6), None, (("A", "Vector Math.010", "Value"), ("B", "Math", "Value"), )),
            "Frame": ("NodeFrame", (-843.84, 88.25), None, ()),
            "Frame.001": ("NodeFrame", (511.61, -36.04), "Frame", ()),
            "Frame.002": ("NodeFrame", (-174.71, 140.33), None, ()),
            "Frame.003": ("NodeFrame", (-1013.29, 556.8), None, ()),
            "Frame.004": ("NodeFrame", (423.87, -420.56), "Frame.010", ()),
            "Frame.010": ("NodeFrame", (-3952.4, -6.85), None, ()),
            "Frame.011": ("NodeFrame", (30.18, -181.94), "Frame.003", ()),
            "Frame.012": ("NodeFrame", (207.0, -36.04), "Frame.003", ()),
            "Group": ("GeometryNodeGroup", (-1535.25, 125.22), None, (("Control Geom", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Mesh", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-4346.08, 174.48), None, ()),
            "Group Output": ("NodeGroupOutput", (2165.11, -217.51), None, (("Achieved Tolerence (UV tol)", "Sample Index.002", "Value"), ("UV Position", "Sample Index", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (280.47, -51.95), "Frame.002", (("a", "Group.003", "a"), ("b", "Group.003", "b"), ("c", "Group.003", "c"), ("d", "Group.003", "d"), ("x", "Math.005", "Value"), ("y", "Math.006", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (30.41, -36.12), "Frame.002", (("a", "Reroute.005", "Output"), ("b", "Reroute.007", "Output"), ("c", "Reroute.008", "Output"), ("d", "Reroute.006", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (126.48, -166.82), "Frame.010", (("Control Geom", "Reroute.019", "Output"), ("U Count", "Reroute.018", "Output"), ("UV Mesh", "Reroute.020", "Output"), ("V Count", "Reroute.017", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (435.92, -151.75), "Frame.010", (("Su", "Group.004", "Su"), ("Sv", "Group.004", "Sv"), ("UV Vector", "Group Input", "Sample UV Tangent"), )),
            "Group.006": ("GeometryNodeGroup", (130.44, -391.87), "Frame.010", (("Control Grid", "Reroute.019", "Output"), ("U Count", "Reroute.018", "Output"), ("UV Space Geometry", "Reroute.020", "Output"), ("V Count", "Reroute.017", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (-1520.62, 388.05), None, (("Control Grid", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Space Geometry", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1632.87, -278.29), None, ()),
            "Math": ("ShaderNodeMath", (1457.36, -453.91), None, (("Value#1", "Reroute", "Output"), )),
            "Math.001": ("ShaderNodeMath", (1013.92, -365.08), "Frame.010", (("Value", "Capture Attribute.001", "Distance Constraint"), ("Value#1", "Vector Math.014", "Value"), )),
            "Math.002": ("ShaderNodeMath", (378.61, -36.16), "Frame.011", (("Value", "Vector Math.021", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1179.98, -455.45), "Frame.010", (("Value", "Math.001", "Value"), ("Value#1", "Vector Math.002", "Value"), )),
            "Math.004": ("ShaderNodeMath", (1183.27, -414.77), "Frame.010", (("Value", "Math.001", "Value"), ("Value#1", "Vector Math.008", "Value"), )),
            "Math.005": ("ShaderNodeMath", (594.05, -111.14), "Frame.003", (("Value#1", "Math.024", "Value"), )),
            "Math.006": ("ShaderNodeMath", (596.19, -237.81), "Frame.003", (("Value#1", "Math.002", "Value"), )),
            "Math.007": ("ShaderNodeMath", (328.16, -160.17), "Frame", (("Value", "Vector Math.003", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.008": ("ShaderNodeMath", (328.16, -197.74), "Frame", (("Value", "Vector Math.005", "Value"), ("Value#1", "Vector Math.005", "Value"), )),
            "Math.009": ("ShaderNodeMath", (206.0, -145.47), "Frame.011", (("Value", "Reroute.031", "Output"), ("Value#1", "Reroute.031", "Output"), )),
            "Math.010": ("ShaderNodeMath", (1366.92, -423.41), "Frame.010", (("Value#1", "Math.004", "Value"), )),
            "Math.024": ("ShaderNodeMath", (195.29, -43.95), "Frame.012", (("Value", "Vector Math.006", "Value"), ("Value#1", "Vector Math.007", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (1280.8, -148.43), "Frame.010", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-2116.76, -104.64), None, (("Guess UV", "Capture Attribute.002", "Vector"), ("Iterations", "Group Input", "Iterations"), ("UV Samples", "Capture Attribute.002", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1097.63, -204.94), None, (("Guess UV", "Capture Attribute", "Guess"), ("Offset", "Combine XYZ.001", "Vector"), ("UV Samples", "Capture Attribute", "Geometry"), )),
            "Reroute": ("NodeReroute", (-2053.84, -403.11), None, (("Input", "Group Input", "Tolerence"), )),
            "Reroute.001": ("NodeReroute", (-1657.21, 116.43), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.002": ("NodeReroute", (-1657.46, 139.61), None, (("Input", "Group Input", "Control Grid"), )),
            "Reroute.003": ("NodeReroute", (-1639.67, 46.69), None, (("Input", "Set Position", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (-1657.24, 93.15), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.005": ("NodeReroute", (35.21, -35.21), "Frame.001", (("Input", "Vector Math", "Value"), )),
            "Reroute.006": ("NodeReroute", (35.21, -136.88), "Frame.001", (("Input", "Math.008", "Value"), )),
            "Reroute.007": ("NodeReroute", (35.21, -69.1), "Frame.001", (("Input", "Vector Math.001", "Value"), )),
            "Reroute.008": ("NodeReroute", (35.21, -102.99), "Frame.001", (("Input", "Math.007", "Value"), )),
            "Reroute.009": ("NodeReroute", (-1137.65, 441.08), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.011": ("NodeReroute", (35.21, -216.34), "Frame", (("Input", "Group", "Sv"), )),
            "Reroute.012": ("NodeReroute", (51.35, -76.21), "Frame", (("Input", "Reroute.015", "Output"), )),
            "Reroute.014": ("NodeReroute", (44.56, -154.44), "Frame", (("Input", "Group", "Su"), )),
            "Reroute.015": ("NodeReroute", (-1133.58, 467.12), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.016": ("NodeReroute", (-1086.31, 335.27), None, (("Input", "Group.019", "Position"), )),
            "Reroute.017": ("NodeReroute", (38.36, -385.68), "Frame.010", (("Input", "Group Input", "V Count"), )),
            "Reroute.018": ("NodeReroute", (41.91, -371.04), "Frame.010", (("Input", "Group Input", "U Count"), )),
            "Reroute.019": ("NodeReroute", (48.61, -355.09), "Frame.010", (("Input", "Group Input", "Control Grid"), )),
            "Reroute.020": ("NodeReroute", (35.21, -400.17), "Frame.010", (("Input", "Group Input", "To Project"), )),
            "Reroute.025": ("NodeReroute", (-1543.81, 423.21), None, (("Input", "Capture Attribute.001", "Distance Constraint"), )),
            "Reroute.026": ("NodeReroute", (-1545.54, 466.11), None, (("Input", "Capture Attribute.001", "plane normal"), )),
            "Reroute.027": ("NodeReroute", (-1545.06, 446.48), None, (("Input", "Capture Attribute.001", "Initial position"), )),
            "Reroute.031": ("NodeReroute", (154.27, -150.68), "Frame.011", (("Input", "Reroute.025", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1831.71, -74.04), None, (("Geometry", "Repeat Output", "UV Samples"), ("Index", "Index", "Index"), ("Value", "Repeat Output", "Guess UV"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1847.77, -288.81), None, (("Geometry", "Repeat Output", "UV Samples"), ("Index", "Index", "Index"), ("Value", "Compare", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (-1863.15, -115.0), None, (("Geometry", "Repeat Input", "UV Samples"), ("Position", "Repeat Input", "Guess UV"), )),
            "Vector Math": ("ShaderNodeVectorMath", (263.79, -48.92), "Frame", (("Vector", "Reroute.012", "Output"), ("Vector#1", "Reroute.014", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (263.79, -85.15), "Frame", (("Vector", "Reroute.012", "Output"), ("Vector#1", "Reroute.011", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (30.47, -40.24), "Frame.004", (("Vector", "Group.005", "Vector"), ("Vector#1", "Group.004", "Su"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (124.98, -151.09), "Frame", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Reroute.014", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (30.02, -95.27), "Frame.011", (("Vector", "Reroute.016", "Output"), ("Vector#1", "Reroute.009", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (129.18, -200.77), "Frame", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Reroute.011", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (31.19, -40.13), "Frame.012", (("Vector", "Reroute.015", "Output"), ("Vector#1", "Reroute.016", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (29.92, -78.69), "Frame.012", (("Vector", "Reroute.015", "Output"), ("Vector#1", "Reroute.009", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (30.29, -83.08), "Frame.004", (("Vector", "Group.005", "Vector"), ("Vector#1", "Group.004", "Sv"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (689.8, -232.34), None, (("Vector", "Combine XYZ.001", "Vector"), ("Vector#1", "Repeat Input", "Guess UV"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (1460.78, -412.94), None, (("Vector", "Repeat Output", "Offset"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (207.74, -45.3), "Frame.004", (("Scale", "Vector Math.002", "Value"), ("Vector", "Group.004", "Su"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (207.74, -81.32), "Frame.004", (("Scale", "Vector Math.008", "Value"), ("Vector", "Group.004", "Sv"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (385.24, -62.92), "Frame.004", (("Vector", "Vector Math.012", "Vector"), ("Vector#1", "Vector Math.011", "Vector"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (1006.43, -405.39), "Frame.010", (("Vector", "Vector Math.013", "Vector"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (1455.65, -153.98), "Frame.010", (("Vector", "Position", "Position"), ("Vector#1", "Combine XYZ", "Vector"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (197.72, -88.75), "Frame.011", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.004", "Vector"), )),
        }