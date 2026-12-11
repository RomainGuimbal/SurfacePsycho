import bpy
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPG0Graph(CustomGeometryGroup):
    _name = "SP - G0 Graph"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Plot the distance between two curves", "default_group_node_width": 130, "node_tool_idname": "geometry.sp_g0_graph", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh_1 = tree.inputs.geometry("Mesh 1")
        mesh_2 = tree.inputs.geometry("Mesh 2")
        target_distance = tree.inputs.float("Target Distance", 0.0, min_value=-10_000.0, max_value=10_000.0)
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0)
        color_per_sign = tree.inputs.boolean("Color per Sign", False)
        combs = tree.outputs.geometry("Combs")
        att_support = tree.outputs.geometry("Att Support")
        distance = tree.outputs.float("Distance")

        with g.Frame("Distance"):
            position = g.Position()
            reroute = g.Reroute(input=mesh_2).props(width=19.0)
            vector_math = g.SampleIndex.edge.vector(reroute, position, g.SampleNearest.edge(reroute, position)).o.value - g.Position()
            vector_math_1 = g.SampleIndex.point.vector(reroute, position, g.SampleNearest.point(reroute, position)).o.value - g.Position()
            switch = (vector_math.length() > vector_math_1.length()).switch.vector(vector_math, vector_math_1)
        math_1 = target_distance - switch.length()
        capture = g.CaptureAttribute.point(geometry=g.SeparateComponents(mesh_1).props(width=140.0).o.mesh)
        output = capture.items.vector(switch, "Output")
        value = capture.items.float((math_1 * scale).atan(), "Value")
        with g.Frame():
            align_rotation_to_vector = g.AlignRotationToVector(vector=output.output.normalize().props(hide=True)).props(hide=True)
            instance_on_points = g.InstanceOnPoints(points=capture.o.geometry, instance=g.CurveLine().props(hide=True), rotation=align_rotation_to_vector, scale=value.output)
        with g.Frame():
            with g.Frame():
                set_curve_radius = (
                    (g.GeometryToInstance(g.CurveLine().props(hide=True)) >> g.CurvesToGreasePencil()).props(width=160.0)
                    >> g.SetCurveRadius(radius=0.001)
                )
                set_material = g.SetMaterial(geometry=set_curve_radius, material=bpy.data.materials.get("SP - Distance Graph"))
                set_material_1 = g.SetMaterial(geometry=set_curve_radius, material=bpy.data.materials.get("SP - Negative Distance Graph"))
            reroute_1 = g.Reroute(input=value.output).props(width=19.0)
            compare = reroute_1 < 0.0
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            set_geometry_name = g.SetGeometryName(geometry=capture.o.geometry, name="Original")
            align_rotation_to_vector_1 = g.AlignRotationToVector(vector=output.output.normalize().props(hide=True)).props(hide=True)
            instance_on_points_1 = g.InstanceOnPoints(points=set_geometry_name, selection=(~compare).props(width=100.0, hide=True), instance=set_material, rotation=align_rotation_to_vector_1, scale=reroute_2)
            instance_on_points_2 = g.InstanceOnPoints(points=set_geometry_name, selection=compare, instance=set_material_1, rotation=align_rotation_to_vector_1, scale=reroute_2)
            set_geometry_name_1 = g.SetGeometryName(geometry=g.JoinGeometry((instance_on_points_2, instance_on_points_1)), name="Distance Graph")
        (
            g.Reroute(input=color_per_sign).props(width=19.0).o.output.switch.geometry(instance_on_points, set_geometry_name_1)
            >> combs
        )

        capture.o.geometry >> att_support
        math_1 >> distance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (217.12, -182.81), "Frame.002", (("Vector", "Vector Math.005", "Vector"), )),
            "Align Rotation to Vector.001": ("FunctionNodeAlignRotationToVector", (706.34, -528.76), "Frame.004", (("Vector", "Vector Math.006", "Vector"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (989.79, -704.99), "Frame.004", (("Boolean", "Compare.002", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (2544.7, 0.95), None, (("Geometry", "Separate Components", "Mesh"), ("Output", "Switch", "Output"), ("Value", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (1055.44, -214.65), "Frame.003", (("A", "Vector Math.001", "Value"), ("B", "Vector Math.003", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (811.48, -674.87), "Frame.004", (("A", "Reroute.004", "Output"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (221.4, -133.98), "Frame.002", ()),
            "Curve Line.001": ("GeometryNodeCurvePrimitiveLine", (30.18, -227.24), "Frame.001", ()),
            "Curves to Grease Pencil.001": ("GeometryNodeCurvesToGreasePencil", (391.32, -204.08), "Frame.001", (("Curves", "Geometry to Instance.001", "Instances"), )),
            "Frame.001": ("NodeFrame", (30.18, -30.18), "Frame.004", ()),
            "Frame.002": ("NodeFrame", (2976.88, 320.82), None, ()),
            "Frame.003": ("NodeFrame", (19.06, -321.44), None, ()),
            "Frame.004": ("NodeFrame", (2311.41, 1238.18), None, ()),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (206.08, -213.97), "Frame.001", (("Geometry", "Curve Line.001", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-485.67, 26.68), None, ()),
            "Group Output": ("NodeGroupOutput", (4824.41, 0.78), None, (("Att Support", "Capture Attribute", "Geometry"), ("Combs", "Switch.001", "Output"), ("Distance", "Math.002", "Value"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (398.83, -30.32), "Frame.002", (("Instance", "Curve Line", "Curve"), ("Points", "Capture Attribute", "Geometry"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Capture Attribute", "Value"), )),
            "Instance on Points.001": ("GeometryNodeInstanceOnPoints", (1215.57, -484.56), "Frame.004", (("Instance", "Set Material.004", "Geometry"), ("Points", "Set Geometry Name.007", "Geometry"), ("Rotation", "Align Rotation to Vector.001", "Rotation"), ("Scale", "Reroute.002", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
            "Instance on Points.002": ("GeometryNodeInstanceOnPoints", (1229.04, -228.69), "Frame.004", (("Instance", "Set Material.005", "Geometry"), ("Points", "Set Geometry Name.007", "Geometry"), ("Rotation", "Align Rotation to Vector.001", "Rotation"), ("Scale", "Reroute.002", "Output"), ("Selection", "Compare.002", "Result"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1455.83, -384.46), "Frame.004", (("Geometry", "Instance on Points.001", "Instances"), ("Geometry", "Instance on Points.002", "Instances"), )),
            "Math.001": ("ShaderNodeMath", (2113.65, 27.53), None, (("Value", "Math.003", "Value"), )),
            "Math.002": ("ShaderNodeMath", (1711.87, -126.67), None, (("Value", "Group Input", "Target Distance"), ("Value#1", "Vector Math.004", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1949.81, 34.54), None, (("Value", "Math.002", "Value"), ("Value#1", "Group Input", "Scale"), )),
            "Position": ("GeometryNodeInputPosition", (30.03, -363.22), "Frame.003", ()),
            "Position.001": ("GeometryNodeInputPosition", (515.14, -293.21), "Frame.003", ()),
            "Position.002": ("GeometryNodeInputPosition", (486.43, -652.4), "Frame.003", ()),
            "Reroute": ("NodeReroute", (1898.72, 347.12), None, (("Input", "Group Input", "Color per Sign"), )),
            "Reroute.001": ("NodeReroute", (115.98, -215.03), "Frame.003", (("Input", "Group Input", "Mesh 2"), )),
            "Reroute.002": ("NodeReroute", (933.46, -597.84), "Frame.004", (("Input", "Reroute.004", "Output"), )),
            "Reroute.004": ("NodeReroute", (601.01, -794.54), "Frame.004", (("Input", "Capture Attribute", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (479.01, -55.84), "Frame.003", (("Geometry", "Reroute.001", "Output"), ("Index", "Sample Nearest", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (461.23, -412.93), "Frame.003", (("Geometry", "Reroute.001", "Output"), ("Index", "Sample Nearest.001", "Index"), ("Value", "Position", "Position"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (219.27, -216.56), "Frame.003", (("Geometry", "Reroute.001", "Output"), ("Sample Position", "Position", "Position"), )),
            "Sample Nearest.001": ("GeometryNodeSampleNearest", (264.78, -523.85), "Frame.003", (("Geometry", "Reroute.001", "Output"), ("Sample Position", "Position", "Position"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (2063.49, 255.19), None, (("Geometry", "Group Input", "Mesh 1"), )),
            "Set Curve Radius.001": ("GeometryNodeSetCurveRadius", (575.92, -151.8), "Frame.001", (("Curve", "Curves to Grease Pencil.001", "Grease Pencil"), )),
            "Set Geometry Name": ("GeometryNodeSetGeometryName", (1665.05, -432.97), "Frame.004", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Set Geometry Name.007": ("GeometryNodeSetGeometryName", (987.81, -282.97), "Frame.004", (("Geometry", "Capture Attribute", "Geometry"), )),
            "Set Material.004": ("GeometryNodeSetMaterial", (755.83, -208.71), "Frame.001", (("Geometry", "Set Curve Radius.001", "Curve"), )),
            "Set Material.005": ("GeometryNodeSetMaterial", (757.95, -50.14), "Frame.001", (("Geometry", "Set Curve Radius.001", "Curve"), )),
            "Switch": ("GeometryNodeSwitch", (1280.39, -117.87), "Frame.003", (("False", "Vector Math", "Vector"), ("Switch", "Compare", "Result"), ("True", "Vector Math.002", "Vector"), )),
            "Switch.001": ("GeometryNodeSwitch", (4273.69, 438.07), None, (("False", "Instance on Points", "Instances"), ("Switch", "Reroute", "Output"), ("True", "Set Geometry Name", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (708.7, -101.17), "Frame.003", (("Vector", "Sample Index", "Value"), ("Vector#1", "Position.001", "Position"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (883.28, -199.52), "Frame.003", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (679.99, -460.36), "Frame.003", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Position.002", "Position"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (887.22, -321.68), "Frame.003", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1537.25, -251.05), None, (("Vector", "Switch", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (30.0, -180.4), "Frame.002", (("Vector", "Capture Attribute", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (519.22, -526.35), "Frame.004", (("Vector", "Capture Attribute", "Output"), )),
        }