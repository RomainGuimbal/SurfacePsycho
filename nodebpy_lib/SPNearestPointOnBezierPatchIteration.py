from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.utils.math_utils.SPInvert2x2Matrix import SPInvert2x2Matrix
from nodebpy_lib.utils.math_utils.SPMultiplyMatrix2x21x2 import SPMultiplyMatrix2x21x2


class SPNearestPointOnBezierPatchIteration(CustomGeometryGroup):
    _name = "SP - Nearest Point on Bezier Patch [Iteration]"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_nearest_point_on_bezier_patch_iteration_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        to_project = tree.inputs.geometry("To Project")
        target_position = tree.inputs.vector("Target Position", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        step = tree.outputs.vector("Step")
        position = tree.outputs.vector("Position")
        normal = tree.outputs.vector("Normal")

        with g.Frame():
            reroute = g.Reroute(input=u_count).props(width=19.0)
            reroute_1 = g.Reroute(input=control_geom).props(width=19.0)
            reroute_2 = g.Reroute(input=to_project).props(width=19.0)
            reroute_3 = g.Reroute(input=v_count).props(width=19.0)
            sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": reroute_1, "U Count": reroute, "V Count": reroute_3, "UV Mesh": reroute_2}).props(width=250.83)
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_1, "U Count": reroute, "V Count": reroute_3, "UV Space Geometry": reroute_2}).props(width=224.88)
            vector_math = (sp_evaluate_bezier_patch_loop.o.position - target_position).props(label="r")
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
            (
                sp_bezier_patch_derivatives.o.su.cross(sp_bezier_patch_derivatives.o.sv)
                >> normal
            )

        combine_xyz >> step
        sp_evaluate_bezier_patch_loop.o.position >> position