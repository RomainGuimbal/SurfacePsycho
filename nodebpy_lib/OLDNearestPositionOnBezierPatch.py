from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDMeshBezierPatchLoopSpeed import OLDMeshBezierPatchLoopSpeed
from nodebpy_lib.OLDNOTPatchNormalCPNormals import OLDNOTPatchNormalCPNormals


class OLDNearestPositionOnBezierPatch(CustomGeometryGroup):
    _name = "OLD Nearest Position on Bezier Patch "
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_nearest_position_on_bezier_patch_old", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        to_project = tree.inputs.geometry("To Project")
        tolerence = tree.inputs.integer("Tolerence", 0)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        initial_guess = tree.inputs.vector("Initial Guess", (0.5, 0.5, 0.0))
        damping = tree.inputs.float("Damping", 0.2, min_value=-10_000.0, max_value=10_000.0)
        uv_position = tree.outputs.vector("UV Position")
        achieved_tolerence_uv_tol = tree.outputs.boolean("Achieved Tolerence (UV tol)")

        old_not_patch_normal_cp_normals = OLDNOTPatchNormalCPNormals(**{"Control Geom": control_geom, "U Count": u_count, "V Count": v_count}).props(width=226.92)
        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 5
        integral = repeat_zone.items.vector(initial_guess, "Integral")
        offset = repeat_zone.items.vector(name="Offset")
        reroute = g.Reroute(input=to_project).props(width=19.0)
        with g.Frame("Support geom"):
            domain_size = g.DomainSize(reroute).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            math_1 = (g.Math.multiply(u_count, v_count).props(label="CP Count").o.value * domain_size.o.point_count).props(hide=True)
            points = g.Points(math_1)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=v_count).props(width=19.0)
        reroute_3 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_4 = g.Reroute(input=u_count).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=points.o.points).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=integral.current).props(width=19.0)
        old_mesh_bezier_patch_loop_speed = OLDMeshBezierPatchLoopSpeed(**{"Control Geometry": reroute_3, "U Count": reroute_4, "V Count": reroute_2, "UV Space Geometry": reroute_1, "UV Space Position": reroute_10, "Custom CP Vector": True, "CP Vector": old_not_patch_normal_cp_normals.o.tangent_u, "Support Geom": reroute_8}).props(width=224.88)
        old_mesh_bezier_patch_loop_speed_1 = OLDMeshBezierPatchLoopSpeed(**{"Control Geometry": reroute_5, "U Count": reroute_7, "V Count": reroute_6, "UV Space Geometry": reroute_1, "UV Space Position": reroute_10, "Custom CP Vector": True, "CP Vector": old_not_patch_normal_cp_normals.o.tangent_v, "Support Geom": reroute_9}).props(width=224.88)
        old_mesh_bezier_patch_loop_speed_2 = OLDMeshBezierPatchLoopSpeed(**{"Control Geometry": reroute_5, "U Count": reroute_7, "V Count": reroute_6, "UV Space Geometry": reroute_1, "UV Space Position": reroute_10, "Support Geom": reroute_9}).props(width=224.88)
        vector_math = g.SampleIndex.point.vector(reroute, g.Position(), g.Index()).o.value - old_mesh_bezier_patch_loop_speed_2
        combine_xyz = g.CombineXYZ(x=old_mesh_bezier_patch_loop_speed_1.o._3d_position.dot(vector_math), y=old_mesh_bezier_patch_loop_speed.o._3d_position.dot(vector_math))
        vector_math_1 = combine_xyz.o.vector * damping
        (reroute_10.o.output + vector_math_1).props(hide=True) >> integral.next
        vector_math_1 >> offset.next
        (
            g.Compare(a=offset.result, b=10.0 ** tolerence, operation="LESS_THAN", data_type="VECTOR", mode="ELEMENT")
            >> achieved_tolerence_uv_tol
        )

        integral.result >> uv_position

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (152.82, -303.12), None, (("X", "Vector Math.004", "Value"), ("Y", "Vector Math.002", "Value"), )),
            "Compare": ("FunctionNodeCompare", (1078.91, -251.08), None, (("A", "Repeat Output", "Offset"), ("B", "Math", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (218.54, -129.86), "Frame.006", (("Geometry", "Reroute.001", "Output"), )),
            "Frame.006": ("NodeFrame", (-1548.53, 500.33), None, ()),
            "Group Input": ("NodeGroupInput", (-1900.92, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1504.35, -9.27), None, (("Achieved Tolerence (UV tol)", "Compare", "Result"), ("UV Position", "Repeat Output", "Integral"), )),
            "Group.010": ("GeometryNodeGroup", (-1079.11, 70.57), None, (("Control Geom", "Group Input", "Control Geom"), ("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Group.016": ("GeometryNodeGroup", (-549.55, 297.4), None, (("CP Vector", "Group.010", "Tangent U"), ("Control Geometry", "Reroute.007", "Output"), ("Support Geom", "Reroute.012", "Output"), ("U Count", "Reroute.008", "Output"), ("UV Space Geometry", "Reroute.005", "Output"), ("UV Space Position", "Reroute.014", "Output"), ("V Count", "Reroute.006", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (-556.71, 39.42), None, (("CP Vector", "Group.010", "Tangent V"), ("Control Geometry", "Reroute.009", "Output"), ("Support Geom", "Reroute.013", "Output"), ("U Count", "Reroute.011", "Output"), ("UV Space Geometry", "Reroute.005", "Output"), ("UV Space Position", "Reroute.014", "Output"), ("V Count", "Reroute.010", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (-562.09, -251.2), None, (("Control Geometry", "Reroute.009", "Output"), ("Support Geom", "Reroute.013", "Output"), ("U Count", "Reroute.011", "Output"), ("UV Space Geometry", "Reroute.005", "Output"), ("UV Space Position", "Reroute.014", "Output"), ("V Count", "Reroute.010", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-738.17, -808.05), None, ()),
            "Math": ("ShaderNodeMath", (808.52, -389.18), None, (("Value#1", "Group Input", "Tolerence"), )),
            "Math.004": ("ShaderNodeMath", (400.41, -81.4), "Frame.006", (("Value", "Math.019", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Math.019": ("ShaderNodeMath", (30.44, -59.73), "Frame.006", (("Value", "Group Input", "U Count"), ("Value#1", "Group Input", "V Count"), )),
            "Points": ("GeometryNodePoints", (564.2, -36.09), "Frame.006", (("Count", "Math.004", "Value"), )),
            "Position.002": ("GeometryNodeInputPosition", (-745.43, -741.0), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1019.56, -170.79), None, (("Integral", "Group Input", "Initial Guess"), ("Iterations", "Group Input", "Iterations"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (711.41, -219.8), None, (("Integral", "Vector Math.005", "Vector"), ("Offset", "Vector Math.003", "Vector"), )),
            "Reroute.001": ("NodeReroute", (-1538.46, -161.95), None, (("Input", "Group Input", "To Project"), )),
            "Reroute.005": ("NodeReroute", (-792.47, -146.9), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.006": ("NodeReroute", (-727.03, 169.06), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.007": ("NodeReroute", (-703.2, 200.67), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.008": ("NodeReroute", (-716.16, 183.03), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.009": ("NodeReroute", (-650.44, -85.68), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.010": ("NodeReroute", (-672.08, -132.74), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.011": ("NodeReroute", (-662.2, -111.19), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.012": ("NodeReroute", (-731.37, 55.22), None, (("Input", "Points", "Points"), )),
            "Reroute.013": ("NodeReroute", (-672.5, -237.07), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.014": ("NodeReroute", (-799.83, -218.42), None, (("Input", "Repeat Input", "Integral"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-539.33, -603.8), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Index", "Index"), ("Value", "Position.002", "Position"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-251.22, -355.56), None, (("Vector", "Sample Index", "Value"), ("Vector#1", "Group.018", "3D Position"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-30.94, -252.51), None, (("Vector", "Group.016", "3D Position"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (326.85, -298.48), None, (("Scale", "Group Input", "Damping"), ("Vector", "Combine XYZ", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-32.78, -395.82), None, (("Vector", "Group.017", "3D Position"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (507.86, -244.66), None, (("Vector", "Reroute.014", "Output"), ("Vector#1", "Vector Math.003", "Vector"), )),
        }