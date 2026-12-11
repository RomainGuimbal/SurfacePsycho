import bpy
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPG1Graph(CustomGeometryGroup):
    _name = "SP - G1 Graph"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_g1_graph", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh_1 = tree.inputs.geometry("Mesh 1")
        mesh_2 = tree.inputs.geometry("Mesh 2")
        normal_deviation_angle = tree.inputs.float("Normal Deviation Angle", 0.5, min_value=-10_000.0, max_value=10_000.0)
        mean_normal = tree.inputs.vector("Mean Normal", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        normal_1 = tree.inputs.vector("Normal 1", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        normal_2 = tree.inputs.vector("Normal 2", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        normal_1_other_index = tree.inputs.vector("Normal 1 Other index", (0.0, 0.0, 1.0), hide_value=True, subtype="XYZ")
        normal_2_other_index = tree.inputs.vector("Normal 2 Other index", (0.0, 0.0, 1.0), hide_value=True, subtype="XYZ")
        angle_tolerance = tree.inputs.float("Angle Tolerance", 0.5, min_value=-10_000.0, max_value=10_000.0)
        normal_scale = tree.inputs.float("Normal Scale", 0.0)
        diamond_relative_scale = tree.inputs.float("Diamond relative scale", 0.015, min_value=-10_000.0, max_value=10_000.0)
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=mesh_2).props(width=19.0)
        reroute_1 = g.Reroute(input=mesh_1).props(width=19.0)
        with g.Frame("G1"):
            reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_3 = g.Reroute(input=normal_scale).props(width=19.0)
            with g.Frame("Diamonds : Angle difference direction"):
                instance_on_points = g.InstanceOnPoints(points=reroute_2, selection=(normal_deviation_angle > angle_tolerance).props(hide=True), instance=g.ObjectInfo(bpy.data.objects.get("Orientation Diamond")).props(width=182.98).o.geometry, rotation=g.AlignRotationToVector(vector=normal_1 - normal_2), scale=(diamond_relative_scale * reroute_3).props(hide=True))
            with g.Frame("Mid line"):
                set_position = g.SetPosition(geometry=reroute_2, offset=mean_normal * (angle_tolerance.sqrt().props(hide=True) * reroute_3).props(hide=True))
            with g.Frame():
                math_1 = (normal_deviation_angle.sqrt().props(hide=True) * reroute_3).props(hide=True)
                with g.Frame():
                    instance_on_points_1 = g.InstanceOnPoints(points=reroute_2, instance=g.MeshLine(2).props(hide=True), rotation=g.AlignRotationToVector(vector=normal_2_other_index), scale=math_1)
                with g.Frame():
                    instance_on_points_2 = (
                        reroute_1
                        >> g.InstanceOnPoints(instance=g.MeshLine(2).props(hide=True), rotation=g.AlignRotationToVector(vector=normal_1_other_index), scale=math_1)
                    )
                join_geometry = g.JoinGeometry((instance_on_points, instance_on_points_2, instance_on_points_1, set_position))

        join_geometry >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (30.86, -182.74), "Frame.008", (("Vector", "Group Input", "Normal 2 Other index"), )),
            "Align Rotation to Vector.001": ("FunctionNodeAlignRotationToVector", (30.73, -100.44), "Frame.007", (("Vector", "Group Input", "Normal 1 Other index"), )),
            "Align Rotation to Vector.002": ("FunctionNodeAlignRotationToVector", (206.76, -332.6), "Frame.002", (("Vector", "Vector Math", "Vector"), )),
            "Compare": ("FunctionNodeCompare", (75.43, -266.53), "Frame.002", (("A", "Group Input", "Normal Deviation Angle"), ("B", "Group Input", "Angle Tolerance"), )),
            "Frame": ("NodeFrame", (-58.7, 827.01), None, ()),
            "Frame.002": ("NodeFrame", (323.41, -36.04), "Frame", ()),
            "Frame.003": ("NodeFrame", (479.05, -1524.95), "Frame", ()),
            "Frame.007": ("NodeFrame", (211.24, -30.18), "Frame.009", ()),
            "Frame.008": ("NodeFrame", (214.94, -366.88), "Frame.009", ()),
            "Frame.009": ("NodeFrame", (354.11, -734.89), "Frame", ()),
            "Group Input": ("NodeGroupInput", (-728.68, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1662.22, -34.51), None, (("Output", "Join Geometry.002", "Geometry"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (281.16, -30.06), "Frame.008", (("Instance", "Mesh Line", "Mesh"), ("Points", "Reroute.001", "Output"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Math", "Value"), )),
            "Instance on Points.001": ("GeometryNodeInstanceOnPoints", (239.17, -29.91), "Frame.007", (("Instance", "Mesh Line.001", "Mesh"), ("Points", "Reroute.005", "Output"), ("Rotation", "Align Rotation to Vector.001", "Rotation"), ("Scale", "Math", "Value"), )),
            "Instance on Points.002": ("GeometryNodeInstanceOnPoints", (664.28, -212.14), "Frame.002", (("Instance", "Object Info.001", "Geometry"), ("Points", "Reroute.001", "Output"), ("Rotation", "Align Rotation to Vector.002", "Rotation"), ("Scale", "Math.002", "Value"), ("Selection", "Compare", "Result"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (710.7, -234.9), "Frame.009", (("Geometry", "Instance on Points", "Instances"), ("Geometry", "Instance on Points.001", "Instances"), ("Geometry", "Instance on Points.002", "Instances"), ("Geometry", "Set Position", "Geometry"), )),
            "Math": ("ShaderNodeMath", (30.13, -388.25), "Frame.009", (("Value", "Math.003", "Value"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.001": ("ShaderNodeMath", (34.69, -81.28), "Frame.003", (("Value", "Math.004", "Value"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.002": ("ShaderNodeMath", (509.05, -472.7), "Frame.002", (("Value", "Group Input", "Diamond relative scale"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.003": ("ShaderNodeMath", (32.87, -351.81), "Frame.009", (("Value", "Group Input", "Normal Deviation Angle"), )),
            "Math.004": ("ShaderNodeMath", (30.44, -40.13), "Frame.003", (("Value", "Group Input", "Angle Tolerance"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (30.34, -140.55), "Frame.008", ()),
            "Mesh Line.001": ("GeometryNodeMeshLine", (30.2, -58.25), "Frame.007", ()),
            "Object Info.001": ("GeometryNodeObjectInfo", (330.48, -36.24), "Frame.002", ()),
            "Reroute": ("NodeReroute", (-224.48, -64.99), None, (("Input", "Group Input", "Mesh 2"), )),
            "Reroute.001": ("NodeReroute", (35.21, -1111.98), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (231.88, -1177.13), "Frame", (("Input", "Group Input", "Normal Scale"), )),
            "Reroute.005": ("NodeReroute", (-215.9, -33.02), None, (("Input", "Group Input", "Mesh 1"), )),
            "Set Position": ("GeometryNodeSetPosition", (211.76, -74.08), "Frame.003", (("Geometry", "Reroute.001", "Output"), ("Offset", "Vector Math.005", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.41, -352.72), "Frame.002", (("Vector", "Group Input", "Normal 1"), ("Vector#1", "Group Input", "Normal 2"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (36.89, -124.82), "Frame.003", (("Scale", "Math.001", "Value"), ("Vector", "Group Input", "Mean Normal"), )),
        }