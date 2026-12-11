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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1320.09, -83.06), None, (("Geometry", "Set Position", "Geometry"), ("Guess", "Vector Math.013", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (-1975.5, -162.89), None, (("Geometry", "Group Input", "To Project"), ("Initial Guess", "Group Input", "Initial Guess"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (928.14, 62.66), None, (("X", "Group.002", "a"), ("Y", "Group.002", "b"), )),
            "Compare.001": ("FunctionNodeCompare", (2118.7, -272.05), None, (("A", "Vector Math.010", "Value"), ("B", "Math.004", "Value"), )),
            "Frame": ("NodeFrame", (-265.24, 147.53), None, ()),
            "Frame.001": ("NodeFrame", (413.22, -64.22), "Frame", ()),
            "Frame.002": ("NodeFrame", (295.41, 212.33), None, ()),
            "Frame.003": ("NodeFrame", (-248.82, 555.92), None, ()),
            "Group": ("GeometryNodeGroup", (-1085.08, 129.97), None, (("Control Geom", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Mesh", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2305.39, 8.04), None, ()),
            "Group Output": ("NodeGroupOutput", (2688.57, -53.86), None, (("Achieved Tolerence (UV tol)", "Sample Index.003", "Value"), ("UV Position", "Sample Index", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (280.18, -51.67), "Frame.002", (("a", "Group.003", "a"), ("b", "Group.003", "b"), ("c", "Group.003", "c"), ("d", "Group.003", "d"), ("x", "Math.005", "Value"), ("y", "Math.006", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (30.11, -35.84), "Frame.002", (("a", "Reroute.005", "Output"), ("b", "Reroute.007", "Output"), ("c", "Reroute.008", "Output"), ("d", "Reroute.006", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-717.64, 380.0), None, (("Direction", "Group Input", "Project Direction"), ("Point", "Sample Index.001", "Value"), ("Position to Project", "Group.019", "Position"), )),
            "Group.019": ("GeometryNodeGroup", (-1069.09, 388.05), None, (("Control Grid", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Space Geometry", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (2189.97, -192.66), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (-2045.19, 244.3), None, ()),
            "Math.001": ("ShaderNodeMath", (218.81, -67.82), "Frame", (("Value", "Vector Math", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.002": ("ShaderNodeMath", (211.15, -208.13), "Frame", (("Value", "Vector Math.003", "Value"), ("Value#1", "Vector Math.004", "Value"), )),
            "Math.003": ("ShaderNodeMath", (212.0, -138.09), "Frame", (("Value", "Vector Math.005", "Value"), ("Value#1", "Vector Math.006", "Value"), )),
            "Math.004": ("ShaderNodeMath", (1919.82, -398.41), None, (("Value#1", "Reroute", "Output"), )),
            "Math.005": ("ShaderNodeMath", (293.31, -53.7), "Frame.003", (("Value#1", "Vector Math.007", "Value"), )),
            "Math.006": ("ShaderNodeMath", (288.55, -205.42), "Frame.003", (("Value#1", "Vector Math.008", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (-2045.19, 300.76), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1723.97, -90.66), None, (("Guess", "Capture Attribute.001", "Initial Guess"), ("Iterations", "Group Input", "Iterations"), ("To Project", "Capture Attribute.001", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1531.15, 17.32), None, (("Guess", "Capture Attribute", "Guess"), ("Step", "Combine XYZ.002", "Vector"), ("To Project", "Capture Attribute", "Geometry"), )),
            "Reroute": ("NodeReroute", (-1963.31, -363.65), None, (("Input", "Group Input", "Tolerence"), )),
            "Reroute.001": ("NodeReroute", (-1214.48, 179.75), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.002": ("NodeReroute", (-1215.22, 202.92), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.003": ("NodeReroute", (-1213.46, 135.71), None, (("Input", "Set Position", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (-1214.03, 156.47), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.005": ("NodeReroute", (35.21, -35.21), "Frame.001", (("Input", "Math.001", "Value"), )),
            "Reroute.006": ("NodeReroute", (35.21, -136.88), "Frame.001", (("Input", "Math.002", "Value"), )),
            "Reroute.007": ("NodeReroute", (35.21, -69.1), "Frame.001", (("Input", "Math.003", "Value"), )),
            "Reroute.008": ("NodeReroute", (35.21, -102.99), "Frame.001", (("Input", "Math.003", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2388.8, 11.59), None, (("Geometry", "Repeat Output", "To Project"), ("Index", "Index", "Index"), ("Value", "Repeat Output", "Guess"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-1813.44, 392.21), None, (("Geometry", "Group Input", "To Project"), ("Index", "Index.001", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (2392.29, -198.63), None, (("Geometry", "Repeat Output", "To Project"), ("Index", "Index", "Index"), ("Value", "Compare.001", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (-1505.71, -106.54), None, (("Geometry", "Repeat Input", "To Project"), ("Position", "Repeat Input", "Guess"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.14, -39.98), "Frame", (("Vector", "Group", "Su"), ("Vector#1", "Group", "Su"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.14, -76.21), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Suu"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-457.65, 215.83), None, (("Vector", "Group.019", "Position"), ("Vector#1", "Group.004", "Projected Position"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (30.14, -184.89), "Frame", (("Vector", "Group", "Sv"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (30.14, -221.12), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Svv"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (30.14, -112.43), "Frame", (("Vector", "Group", "Su"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (30.14, -148.66), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Suv"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (34.1, -35.9), "Frame.003", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Su"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (30.42, -185.01), "Frame.003", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (1928.69, -264.75), None, (("Vector", "Repeat Output", "Step"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (1134.9, -166.61), None, (("Vector", "Combine XYZ.002", "Vector"), ("Vector#1", "Repeat Input", "Guess"), )),
        }