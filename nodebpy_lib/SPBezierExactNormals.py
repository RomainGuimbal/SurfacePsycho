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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-680.05, 39.73), None, ()),
            "Group Output": ("NodeGroupOutput", (845.28, 20.68), None, (("Normal", "Vector Math.006", "Vector"), )),
            "Group.010": ("GeometryNodeGroup", (-317.87, -152.23), None, (("Control Geom", "Group Input", "Control Grid"), ("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Group.019": ("GeometryNodeGroup", (43.25, 25.04), None, (("CP", "Group.010", "Partial Derivative U CP"), ("Control Grid", "Group.010", "Geometry"), ("U Count", "Reroute.049", "Output"), ("UV Space Geometry", "Reroute.051", "Output"), ("V Count", "Reroute.048", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (38.21, -200.63), None, (("CP", "Group.010", "Partial Derivative V CP"), ("Control Grid", "Group.010", "Geometry#1"), ("U Count", "Reroute.049", "Output"), ("UV Space Geometry", "Reroute.051", "Output"), ("V Count", "Reroute.048", "Output"), )),
            "Reroute.048": ("NodeReroute", (-41.21, -36.88), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.049": ("NodeReroute", (-39.71, -9.77), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.051": ("NodeReroute", (-44.2, -62.72), None, (("Input", "Group Input", "UV Mesh"), )),
            "Switch": ("GeometryNodeSwitch", (306.02, 133.25), None, (("False", "Group.019", "Position"), ("Switch", "Group Input", "Flip Normal"), ("True", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (300.67, 89.11), None, (("Vector#1", "Group.019", "Position"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (527.82, -130.4), None, (("Vector", "Switch", "Output"), ("Vector#1", "Group.020", "Position"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (529.52, 4.32), None, (("Vector", "Vector Math.005", "Vector"), )),
        }