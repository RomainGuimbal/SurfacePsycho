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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (1857.32, -416.84), "Frame.010", (("X", "Group.002", "a"), ("Y", "Group.002", "b"), )),
            "Frame": ("NodeFrame", (662.89, -438.04), "Frame.010", ()),
            "Frame.001": ("NodeFrame", (413.26, -64.35), "Frame", ()),
            "Frame.002": ("NodeFrame", (1223.01, -388.59), "Frame.010", ()),
            "Frame.003": ("NodeFrame", (670.31, -30.18), "Frame.010", ()),
            "Frame.010": ("NodeFrame", (-923.89, 329.86), None, ()),
            "Group": ("GeometryNodeGroup", (133.01, -456.37), "Frame.010", (("Control Geom", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Mesh", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1230.13, -121.24), None, ()),
            "Group Output": ("NodeGroupOutput", (1219.52, -145.75), None, (("Normal", "Vector Math.030", "Vector"), ("Position", "Group.019", "Position"), ("Step", "Combine XYZ.001", "Vector"), )),
            "Group.002": ("GeometryNodeGroup", (271.7, -37.1), "Frame.002", (("a", "Group.004", "a"), ("b", "Group.004", "b"), ("c", "Group.004", "c"), ("d", "Group.004", "d"), ("x", "Math.005", "Value"), ("y", "Math.006", "Value"), )),
            "Group.004": ("GeometryNodeGroup", (30.35, -36.09), "Frame.002", (("a", "Reroute.005", "Output"), ("b", "Reroute.007", "Output"), ("c", "Reroute.008", "Output"), ("d", "Reroute.006", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (149.01, -198.3), "Frame.010", (("Control Grid", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Space Geometry", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Math.001": ("ShaderNodeMath", (218.86, -67.95), "Frame", (("Value", "Vector Math", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.002": ("ShaderNodeMath", (211.2, -208.26), "Frame", (("Value", "Vector Math.004", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (212.05, -138.22), "Frame", (("Value", "Vector Math.005", "Value"), ("Value#1", "Vector Math.006", "Value"), )),
            "Math.005": ("ShaderNodeMath", (208.56, -82.41), "Frame.003", (("Value#1", "Vector Math.007", "Value"), )),
            "Math.006": ("ShaderNodeMath", (205.15, -240.88), "Frame.003", (("Value#1", "Vector Math.008", "Value"), )),
            "Reroute.001": ("NodeReroute", (41.95, -393.35), "Frame.010", (("Input", "Group Input", "U Count"), )),
            "Reroute.002": ("NodeReroute", (45.84, -370.5), "Frame.010", (("Input", "Group Input", "Control Geom"), )),
            "Reroute.003": ("NodeReroute", (35.21, -455.38), "Frame.010", (("Input", "Group Input", "To Project"), )),
            "Reroute.004": ("NodeReroute", (37.75, -416.25), "Frame.010", (("Input", "Group Input", "V Count"), )),
            "Reroute.005": ("NodeReroute", (35.21, -35.21), "Frame.001", (("Input", "Math.001", "Value"), )),
            "Reroute.006": ("NodeReroute", (35.21, -136.88), "Frame.001", (("Input", "Math.002", "Value"), )),
            "Reroute.007": ("NodeReroute", (35.21, -69.1), "Frame.001", (("Input", "Math.003", "Value"), )),
            "Reroute.008": ("NodeReroute", (35.21, -102.99), "Frame.001", (("Input", "Math.003", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.19, -40.11), "Frame", (("Vector", "Group", "Su"), ("Vector#1", "Group", "Su"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.19, -76.34), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Suu"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (412.15, -312.23), "Frame.010", (("Vector", "Group.019", "Position"), ("Vector#1", "Group Input", "Target Position"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (30.19, -221.25), "Frame", (("Vector", "Group", "Sv"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (30.19, -185.02), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Svv"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (30.19, -112.57), "Frame", (("Vector", "Group", "Su"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (30.19, -148.8), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Suv"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (34.09, -36.15), "Frame.003", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Su"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (30.41, -185.26), "Frame.003", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group", "Sv"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (442.64, -668.29), "Frame.010", (("Vector", "Group", "Su"), ("Vector#1", "Group", "Sv"), )),
        }