from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPTrefoilsAtPoints import SPTrefoilsAtPoints


class SPG2Graph(CustomGeometryGroup):
    _name = "SP - G2 Graph"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_g2_graph", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh_1 = tree.inputs.geometry("Mesh 1")
        mesh_2 = tree.inputs.geometry("Mesh 2")
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        principal_direction_deviation_angle = tree.inputs.float("Principal Direction Deviation Angle", 0.5, min_value=-10_000.0, max_value=10_000.0)
        principal_direction_diff_a = tree.inputs.vector("Principal Direction Diff a", (0.0, 0.0, 0.0), hide_value=True)
        principal_direction_diff_b = tree.inputs.vector("Principal Direction Diff b", (0.0, 0.0, 0.0), hide_value=True)
        max_curvature = tree.inputs.float("Max Curvature", 0.0)
        min_curvature = tree.inputs.float("Min Curvature", 0.0)
        normal_1 = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        normal_scale = tree.inputs.float("Normal Scale", 10.0, min_value=-10_000.0, max_value=10_000.0)
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=mesh_1).props(width=19.0)
        reroute_1 = g.Reroute(input=mesh_2).props(width=19.0)
        with g.Frame("G2"):
            math_1 = (principal_direction_deviation_angle.sqrt().props(hide=True) * normal_scale).props(hide=True)
            with g.Frame("Normal Offset"):
                set_position = reroute >> g.SetPosition(offset=normal_1 * 0.01)
            sp_trefoils_at_points = SPTrefoilsAtPoints(Points=set_position, Normal=normal, **{"Max Principal Direction": principal_direction_diff_a, "Min Principal Direction": principal_direction_diff_b, "Max Curvature": max_curvature, "Min Curvature": min_curvature}, Scale=0.1).props(width=226.91)
            join_geometry = g.JoinGeometry((reroute_1 >> g.SetPosition(offset=normal * math_1), sp_trefoils_at_points))

        join_geometry >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.004": ("NodeFrame", (30.18, -308.12), "Frame.006", ()),
            "Frame.006": ("NodeFrame", (-488.65, -34.91), None, ()),
            "Group Input": ("NodeGroupInput", (-797.21, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (628.52, -163.86), None, (("Output", "Join Geometry.003", "Geometry"), )),
            "Group.004": ("GeometryNodeGroup", (557.94, -279.28), "Frame.006", (("Max Curvature", "Group Input", "Max Curvature"), ("Max Principal Direction", "Group Input", "Principal Direction Diff a"), ("Min Curvature", "Group Input", "Min Curvature"), ("Min Principal Direction", "Group Input", "Principal Direction Diff b"), ("Normal", "Group Input", "Normal"), ("Points", "Set Position.001", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (887.39, -125.26), "Frame.006", (("Geometry", "Group.004", "Geometry"), ("Geometry", "Set Position.002", "Geometry"), )),
            "Math.005": ("ShaderNodeMath", (339.53, -131.04), "Frame.006", (("Value", "Group Input", "Principal Direction Deviation Angle"), )),
            "Math.006": ("ShaderNodeMath", (337.43, -169.2), "Frame.006", (("Value", "Math.005", "Value"), ("Value#1", "Group Input", "Normal Scale"), )),
            "Reroute": ("NodeReroute", (-553.38, -67.4), None, (("Input", "Group Input", "Mesh 1"), )),
            "Reroute.001": ("NodeReroute", (-547.85, -58.71), None, (("Input", "Group Input", "Mesh 2"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (219.41, -36.16), "Frame.004", (("Geometry", "Reroute", "Output"), ("Offset", "Vector Math.001", "Vector"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (724.13, -36.16), "Frame.006", (("Geometry", "Reroute.001", "Output"), ("Offset", "Vector Math.006", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.3, -112.64), "Frame.004", (("Vector", "Group Input", "Normal#1"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (543.8, -36.41), "Frame.006", (("Scale", "Math.006", "Value"), ("Vector", "Group Input", "Normal"), )),
        }