from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchPartialDerivativeCP import SPBezierPatchPartialDerivativeCP
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop


class SPBezierPatchDerivatives(CustomGeometryGroup):
    _name = "SP - Bezier Patch Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_bezier_patch_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        su = tree.outputs.vector("Su")
        suu = tree.outputs.vector("Suu")
        suv = tree.outputs.vector("Suv")
        svv = tree.outputs.vector("Svv")
        sv = tree.outputs.vector("Sv")

        reroute = g.Reroute(input=uv_mesh).props(width=19.0)
        reroute_1 = g.Reroute(input=v_count).props(width=19.0)
        reroute_2 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_3 = g.Reroute(input=u_count).props(width=19.0)
        reroute_4 = g.Reroute(input=v_count).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=u_count).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        sp_bezier_patch_partial_derivative_cp = SPBezierPatchPartialDerivativeCP(**{"Control Geom": control_geom, "U Count": reroute_7, "V Count": reroute_5}).props(width=226.92)
        with g.Frame("First derivatives"):
            reroute_8 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=sp_bezier_patch_partial_derivative_cp.o.partial_derivative_u_cp).props(width=19.0)
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_9, "U Count": reroute_11, "V Count": reroute_10}, CP=reroute_12, **{"UV Space Geometry": reroute_8}).props(width=224.88)
            reroute_13 = g.Reroute(input=sp_bezier_patch_partial_derivative_cp.o.partial_derivative_v_cp).props(width=19.0)
            (
                SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_9, "U Count": reroute_11, "V Count": reroute_10}, CP=reroute_13, **{"UV Space Geometry": reroute_8}).props(width=224.88).o.position
                >> sv
            )
        sp_bezier_patch_partial_derivative_cp_1 = SPBezierPatchPartialDerivativeCP(**{"Control Geom": sp_bezier_patch_partial_derivative_cp.o[0], "U Count": reroute_6, "V Count": reroute_4}, Position=sp_bezier_patch_partial_derivative_cp.o.partial_derivative_u_cp).props(width=240.0)
        sp_bezier_patch_partial_derivative_cp_2 = SPBezierPatchPartialDerivativeCP(**{"Control Geom": sp_bezier_patch_partial_derivative_cp.o[2], "U Count": g.Reroute(input=reroute_7.o.output).props(width=19.0), "V Count": g.Reroute(input=reroute_5.o.output).props(width=19.0)}, Position=sp_bezier_patch_partial_derivative_cp.o.partial_derivative_v_cp).props(width=240.0)
        with g.Frame("Second derivatives"):
            reroute_14 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_17 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            (
                SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_15, "U Count": reroute_16, "V Count": reroute_17}, CP=sp_bezier_patch_partial_derivative_cp_1.o.partial_derivative_u_cp, **{"UV Space Geometry": reroute_14}).props(width=224.88).o.position
                >> suu
            )
            (
                SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_15, "U Count": reroute_16, "V Count": reroute_17}, CP=sp_bezier_patch_partial_derivative_cp_1.o.partial_derivative_v_cp, **{"UV Space Geometry": reroute_14}).props(width=224.88).o.position
                >> suv
            )
            (
                SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_15, "U Count": reroute_16, "V Count": reroute_17}, CP=sp_bezier_patch_partial_derivative_cp_2.o.partial_derivative_v_cp, **{"UV Space Geometry": reroute_14}).props(width=224.88).o.position
                >> svv
            )
        viewer = g.Viewer()
        viewer.items.geometry(sp_evaluate_bezier_patch_loop >> g.MeshToPoints(radius=0.4699999), "Geometry")
        viewer.items.float(name="Value")

        sp_evaluate_bezier_patch_loop.o.position >> su