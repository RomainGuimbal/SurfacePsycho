from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.utils.math_utils.SPInvert2x2Matrix import SPInvert2x2Matrix
from nodebpy_lib.utils.math_utils.SPMultiplyMatrix2x21x2 import SPMultiplyMatrix2x21x2


class SPNearestPointOnBezierPatch(CustomGeometryGroup):
    _name = "SP - Nearest Point on Bezier Patch"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_nearest_point_on_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_grid = tree.inputs.geometry("Control Grid")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        to_project = tree.inputs.geometry("To Project")
        tolerence = tree.inputs.integer("Tolerence", 0, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        initial_guess = tree.inputs.vector("Initial Guess", (0.5, 0.5, 0.0), hide_value=True)
        uv_position = tree.outputs.vector("UV Position")
        achieved_tolerence_uv_tol = tree.outputs.boolean("Achieved Tolerence (UV tol)")

        capture = g.CaptureAttribute.point(geometry=to_project)
        initial_guess_1 = capture.items.vector(initial_guess, "Initial Guess")
        index = g.Index()
        repeat_zone = g.RepeatZone(iterations)
        to_project_1 = repeat_zone.items.geometry(capture.o.geometry, "To Project")
        guess = repeat_zone.items.vector(initial_guess_1.output, "Guess")
        offset = repeat_zone.items.vector(name="Offset")
        reroute = g.Reroute(input=u_count).props(width=19.0)
        reroute_1 = g.Reroute(input=control_grid).props(width=19.0)
        reroute_2 = g.Reroute(input=v_count).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(to_project, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
        set_position = g.SetPosition(geometry=to_project_1.current, position=guess.current).props(hide_inputs=["Selection", "Offset"])
        reroute_3 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
        sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": reroute_1, "U Count": reroute, "V Count": reroute_2, "UV Mesh": reroute_3}).props(width=250.83)
        sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_1, "U Count": reroute, "V Count": reroute_2, "UV Space Geometry": reroute_3}).props(width=224.88)
        vector_math = (sp_evaluate_bezier_patch_loop.o.position - sample_index).props(label="r")
        with g.Frame("Jacobian"):
            math_1 = (sp_bezier_patch_derivatives.o.su.dot(sp_bezier_patch_derivatives.o.su).props(hide=True) + vector_math.dot(sp_bezier_patch_derivatives.o.suu).props(hide=True)).props(hide=True)
            math_2 = (vector_math.dot(sp_bezier_patch_derivatives.o.svv).props(hide=True) + sp_bezier_patch_derivatives.o.sv.dot(sp_bezier_patch_derivatives.o.sv).props(hide=True)).props(hide=True)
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
        guess_1 = capture_1.items.vector(combine_xyz.o.vector + guess.current, "Guess")
        capture_1.o.geometry >> to_project_1.next
        guess_1.output >> guess.next
        combine_xyz >> offset.next
        sample_index_1 = g.SampleIndex.point.vector(to_project_1.result, guess.result, index)
        sample_index_2 = g.SampleIndex.point.boolean(to_project_1.result, offset.result.length() < 10.0 ** g.Reroute(input=tolerence).props(width=19.0), index)

        sample_index_1 >> uv_position
        sample_index_2 >> achieved_tolerence_uv_tol

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1367.65, -110.31), None, (("Geometry", "Set Position", "Geometry"), ("Guess", "Vector Math.009", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (-1920.28, -161.59), None, (("Geometry", "Group Input", "To Project"), ("Initial Guess", "Group Input", "Initial Guess"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (858.66, 165.66), None, (("X", "Group.002", "a"), ("Y", "Group.002", "b"), )),
            "Compare": ("FunctionNodeCompare", (2177.76, -379.11), None, (("A", "Vector Math.010", "Value"), ("B", "Math", "Value"), )),
            "Frame": ("NodeFrame", (-336.18, 148.06), None, ()),
            "Frame.001": ("NodeFrame", (413.14, -64.1), "Frame", ()),
            "Frame.002": ("NodeFrame", (215.47, 212.33), None, ()),
            "Frame.003": ("NodeFrame", (-328.76, 555.92), None, ()),
            "Group": ("GeometryNodeGroup", (-866.18, 129.97), None, (("Control Geom", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Mesh", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2386.26, 8.04), None, ()),
            "Group Output": ("NodeGroupOutput", (2596.15, -162.46), None, (("Achieved Tolerence (UV tol)", "Sample Index.002", "Value"), ("UV Position", "Sample Index", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (280.05, -51.67), "Frame.002", (("a", "Group.003", "a"), ("b", "Group.003", "b"), ("c", "Group.003", "c"), ("d", "Group.003", "d"), ("x", "Math.005", "Value"), ("y", "Math.006", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (29.99, -35.84), "Frame.002", (("a", "Reroute.005", "Output"), ("b", "Reroute.007", "Output"), ("c", "Reroute.008", "Output"), ("d", "Reroute.006", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (-850.19, 388.05), None, (("Control Grid", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Space Geometry", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (2163.1, -212.08), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (-1317.0, 71.47), None, ()),
            "Math": ("ShaderNodeMath", (1978.87, -505.48), None, (("Value#1", "Reroute", "Output"), )),
            "Math.001": ("ShaderNodeMath", (218.74, -67.7), "Frame", (("Value", "Vector Math", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.002": ("ShaderNodeMath", (211.08, -208.01), "Frame", (("Value", "Vector Math.004", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (211.93, -137.97), "Frame", (("Value", "Vector Math.005", "Value"), ("Value#1", "Vector Math.006", "Value"), )),
            "Math.005": ("ShaderNodeMath", (208.44, -82.16), "Frame.003", (("Value#1", "Vector Math.007", "Value"), )),
            "Math.006": ("ShaderNodeMath", (205.03, -240.63), "Frame.003", (("Value#1", "Vector Math.008", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (-1317.0, 109.95), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1608.46, -104.64), None, (("Guess", "Capture Attribute.001", "Initial Guess"), ("Iterations", "Group Input", "Iterations"), ("To Project", "Capture Attribute.001", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1627.86, -138.73), None, (("Guess", "Capture Attribute", "Guess"), ("Offset", "Combine XYZ.001", "Vector"), ("To Project", "Capture Attribute", "Geometry"), )),
            "Reroute": ("NodeReroute", (-2103.96, -525.68), None, (("Input", "Group Input", "Tolerence"), )),
            "Reroute.001": ("NodeReroute", (-1084.98, 257.29), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.002": ("NodeReroute", (-1081.08, 280.15), None, (("Input", "Group Input", "Control Grid"), )),
            "Reroute.003": ("NodeReroute", (-953.68, 16.08), None, (("Input", "Set Position", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (-1089.18, 234.4), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.005": ("NodeReroute", (35.21, -35.21), "Frame.001", (("Input", "Math.001", "Value"), )),
            "Reroute.006": ("NodeReroute", (35.21, -136.88), "Frame.001", (("Input", "Math.002", "Value"), )),
            "Reroute.007": ("NodeReroute", (35.21, -69.1), "Frame.001", (("Input", "Math.003", "Value"), )),
            "Reroute.008": ("NodeReroute", (35.21, -102.99), "Frame.001", (("Input", "Math.003", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2361.94, -7.83), None, (("Geometry", "Repeat Output", "To Project"), ("Index", "Index", "Index"), ("Value", "Repeat Output", "Guess"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-1306.28, 155.95), None, (("Geometry", "Group Input", "To Project"), ("Index", "Index.001", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (2378.0, -222.6), None, (("Geometry", "Repeat Output", "To Project"), ("Index", "Index", "Index"), ("Value", "Compare", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (-1292.45, -115.0), None, (("Geometry", "Repeat Input", "To Project"), ("Position", "Repeat Input", "Guess"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.07, -39.86), "Frame", (("Vector", "Group", "Su"), ("Vector#1", "Group", "Su"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.07, -76.09), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Suu"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-587.04, 274.12), None, (("Vector", "Group.019", "Position"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (30.07, -221.0), "Frame", (("Vector", "Group", "Sv"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (30.07, -184.77), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Svv"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (30.07, -112.32), "Frame", (("Vector", "Group", "Su"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (30.07, -148.55), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Suv"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (33.97, -35.9), "Frame.003", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Su"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (30.29, -185.01), "Frame.003", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (1145.28, -162.09), None, (("Vector", "Combine XYZ.001", "Vector"), ("Vector#1", "Repeat Input", "Guess"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (1987.74, -371.81), None, (("Vector", "Repeat Output", "Offset"), )),
        }