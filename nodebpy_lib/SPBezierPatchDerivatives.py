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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.001": ("NodeFrame", (240.26, 675.56), None, ()),
            "Frame.004": ("NodeFrame", (222.01, 137.15), None, ()),
            "Group Input": ("NodeGroupInput", (-982.31, 64.66), None, ()),
            "Group Output": ("NodeGroupOutput", (931.21, 201.94), None, (("Su", "Group.019", "Position"), ("Suu", "Group.026", "Position"), ("Suv", "Group.027", "Position"), ("Sv", "Group.020", "Position"), ("Svv", "Group.029", "Position"), )),
            "Group.010": ("GeometryNodeGroup", (-496.2, -398.33), None, (("Control Geom", "Group Input", "Control Geom"), ("U Count", "Reroute.069", "Output"), ("V Count", "Reroute.070", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (-113.36, -189.44), None, (("Control Geom", "Group.010", "Geometry"), ("Position", "Group.010", "Partial Derivative U CP"), ("U Count", "Reroute.079", "Output"), ("V Count", "Reroute.078", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (-119.93, -462.99), None, (("Control Geom", "Group.010", "Geometry#1"), ("Position", "Group.010", "Partial Derivative V CP"), ("U Count", "Reroute.071", "Output"), ("V Count", "Reroute.072", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (139.77, -35.8), "Frame.001", (("CP", "Reroute.004", "Output"), ("Control Grid", "Reroute.056", "Output"), ("U Count", "Reroute.061", "Output"), ("UV Space Geometry", "Reroute.055", "Output"), ("V Count", "Reroute.058", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (134.72, -261.46), "Frame.001", (("CP", "Reroute.005", "Output"), ("Control Grid", "Reroute.056", "Output"), ("U Count", "Reroute.061", "Output"), ("UV Space Geometry", "Reroute.055", "Output"), ("V Count", "Reroute.058", "Output"), )),
            "Group.026": ("GeometryNodeGroup", (154.71, -36.08), "Frame.004", (("CP", "Group.013", "Partial Derivative U CP"), ("Control Grid", "Reroute.075", "Output"), ("U Count", "Reroute.076", "Output"), ("UV Space Geometry", "Reroute.074", "Output"), ("V Count", "Reroute.077", "Output"), )),
            "Group.027": ("GeometryNodeGroup", (154.71, -262.77), "Frame.004", (("CP", "Group.013", "Partial Derivative V CP"), ("Control Grid", "Reroute.075", "Output"), ("U Count", "Reroute.076", "Output"), ("UV Space Geometry", "Reroute.074", "Output"), ("V Count", "Reroute.077", "Output"), )),
            "Group.029": ("GeometryNodeGroup", (154.71, -489.47), "Frame.004", (("CP", "Group.016", "Partial Derivative V CP"), ("Control Grid", "Reroute.075", "Output"), ("U Count", "Reroute.076", "Output"), ("UV Space Geometry", "Reroute.074", "Output"), ("V Count", "Reroute.077", "Output"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (729.79, 635.14), None, (("Mesh", "Group.019", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (35.21, -361.83), "Frame.001", (("Input", "Group.010", "Partial Derivative U CP"), )),
            "Reroute.005": ("NodeReroute", (35.21, -383.25), "Frame.001", (("Input", "Group.010", "Partial Derivative V CP"), )),
            "Reroute.030": ("NodeReroute", (-14.94, -36.74), None, (("Input", "Group Input", "UV Mesh"), )),
            "Reroute.031": ("NodeReroute", (-17.25, -11.44), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.032": ("NodeReroute", (-19.73, 34.28), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.033": ("NodeReroute", (-18.36, 10.11), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.055": ("NodeReroute", (35.21, -340.42), "Frame.001", (("Input", "Reroute.030", "Output"), )),
            "Reroute.056": ("NodeReroute", (35.21, -276.16), "Frame.001", (("Input", "Reroute.032", "Output"), )),
            "Reroute.058": ("NodeReroute", (35.21, -319.0), "Frame.001", (("Input", "Reroute.031", "Output"), )),
            "Reroute.061": ("NodeReroute", (35.21, -297.58), "Frame.001", (("Input", "Reroute.033", "Output"), )),
            "Reroute.069": ("NodeReroute", (-628.82, -559.0), None, (("Input", "Reroute.079", "Output"), )),
            "Reroute.070": ("NodeReroute", (-642.78, -576.76), None, (("Input", "Reroute.078", "Output"), )),
            "Reroute.071": ("NodeReroute", (-599.22, -620.61), None, (("Input", "Reroute.069", "Output"), )),
            "Reroute.072": ("NodeReroute", (-618.16, -636.91), None, (("Input", "Reroute.070", "Output"), )),
            "Reroute.074": ("NodeReroute", (35.21, -379.05), "Frame.004", (("Input", "Reroute.030", "Output"), )),
            "Reroute.075": ("NodeReroute", (35.21, -319.85), "Frame.004", (("Input", "Reroute.032", "Output"), )),
            "Reroute.076": ("NodeReroute", (35.21, -339.58), "Frame.004", (("Input", "Reroute.033", "Output"), )),
            "Reroute.077": ("NodeReroute", (35.21, -359.32), "Frame.004", (("Input", "Reroute.031", "Output"), )),
            "Reroute.078": ("NodeReroute", (-730.6, -358.31), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.079": ("NodeReroute", (-712.95, -341.73), None, (("Input", "Group Input", "U Count"), )),
            "Viewer": ("GeometryNodeViewer", (930.04, 603.19), None, (("Geometry", "Mesh to Points", "Points"), )),
        }