from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchPartialDerivativeCP import SPBezierPatchPartialDerivativeCP
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop


class SPBezierExactNormals(CustomGeometryGroup):
    _name = "SP - Bezier Exact Normals"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_bezier_exact_normals", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_grid = tree.inputs.geometry("Control Grid")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        flip_normal = tree.inputs.boolean("Flip Normal", False, structure_type="SINGLE", force_non_field=True)
        normal = tree.outputs.vector("Normal")

        sp_bezier_patch_partial_derivative_cp = SPBezierPatchPartialDerivativeCP(**{"Control Geom": control_grid, "U Count": u_count, "V Count": v_count}).props(width=226.92)
        reroute = g.Reroute(input=v_count).props(width=19.0)
        reroute_1 = g.Reroute(input=u_count).props(width=19.0)
        reroute_2 = g.Reroute(input=uv_mesh).props(width=19.0)
        sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": sp_bezier_patch_partial_derivative_cp.o[0], "U Count": reroute_1, "V Count": reroute}, CP=sp_bezier_patch_partial_derivative_cp.o.partial_derivative_u_cp, **{"UV Space Geometry": reroute_2}).props(width=224.88)
        sp_evaluate_bezier_patch_loop_1 = SPEvaluateBezierPatchLoop(**{"Control Grid": sp_bezier_patch_partial_derivative_cp.o[2], "U Count": reroute_1, "V Count": reroute}, CP=sp_bezier_patch_partial_derivative_cp.o.partial_derivative_v_cp, **{"UV Space Geometry": reroute_2}).props(width=224.88)
        switch = flip_normal.switch.vector(sp_evaluate_bezier_patch_loop.o.position, ((0.0, 0.0, 0.0) - sp_evaluate_bezier_patch_loop.o.position).props(hide=True)).props(hide=True)
        switch.cross(sp_evaluate_bezier_patch_loop_1.o.position).normalize() >> normal