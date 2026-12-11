import bpy
import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType


class PROTOVase(CustomGeometryGroup):
    _name = "PROTO - vase"
    _tree_properties = {"default_group_node_width": 120, "node_tool_idname": "geometry.geometry_nodes", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 0.5)
        depth = tree.inputs.float("Depth", 0.3, min_value=-10_000.0, max_value=10_000.0)
        length = tree.inputs.float("Length", 0.53, min_value=-10_000.0, max_value=10_000.0)
        input = tree.inputs.integer("Input", 7, min_value=1)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=input).props(width=19.0)
        integer_math = reroute.o.output * 2
        position = g.Position().o.position
        float_curve = g.FloatCurve(value=position.z.map_range(-1.02, 4.490001), items=((0.0, 0.0), (0.2284262, 0.5034727), (0.6928934, 0.534722), (1.0, 0.21180555)))
        float_curve.node.mapping.update()
        float_curve.node.mapping.curves[0].points[3].select = True
        math_1 = position.y * (math.tau / reroute)
        math_2 = position.x * depth + radius + float_curve.o.value.map_range(to_max=1.4599997)
        combine_xyz = g.CombineXYZ(x=math_1.cos().props(hide=True) * math_2, y=math_1.sin().props(hide=True) * math_2, z=position.z * length)
        transform_geometry = (((SPReorderGridIndex(Geometry=geometry).props(width=232.15) >> g.StoreNamedAttribute.point.integer(name="Degrees", value=2)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="IsClamped", value=g.IndexSwitch.boolean(g.Index(), (True, False)))).props(width=140.0) >> g.TransformGeometry(rotation=(0.0, math.pi / 2, 0.0))).props(width=140.0)
        reroute_1 = g.Reroute(input=transform_geometry.o.geometry).props(width=19.0)
        value = g.Value(0.5)
        math_3 = reroute.o.output * (0.0 - value).props(hide=True)
        mesh_line = g.MeshLine(count=integer_math, start_location=g.CombineXYZ(y=math_3), offset=g.CombineXYZ(y=value))
        mesh_line_1 = g.MeshLine(count=integer_math, start_location=g.CombineXYZ(y=math_3, z=1.777778), offset=g.CombineXYZ(y=value))
        mesh_line_2 = g.MeshLine(count=integer_math, start_location=g.CombineXYZ(y=math_3, z=3.55556), offset=g.CombineXYZ(y=value))
        join_geometry = g.JoinGeometry((mesh_line_2, mesh_line_1, mesh_line))
        instance_on_points = g.InstanceOnPoints(points=join_geometry, instance=reroute_1, rotation=(math.pi, 0.0, 0.0))
        transform_geometry_1 = g.TransformGeometry(geometry=instance_on_points, translation=(0.0, 0.25, 0.0)).props(width=140.0)
        split_to_instances = (
            g.JoinGeometry((transform_geometry_1, g.InstanceOnPoints(points=join_geometry, instance=reroute_1))).props(hide=True)
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.SetMaterial(material=bpy.data.materials.get("Material"))
            >> g.SetPosition(position=combine_xyz)
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        (
            (SPSetPatchInstanceType(Geometry=split_to_instances, Menu="Nurbs Surface").props(width=185.0) >> g.StoreNamedAttribute.instance.boolean(name="Flip_Normal")).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (605.34, 253.58), None, (("Y", "Math", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (605.44, 114.21), None, (("Y", "Value", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (2554.97, -415.42), None, (("X", "Math.007", "Value"), ("Y", "Math.009", "Value"), ("Z", "Math.013", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (609.93, 551.07), None, (("Y", "Math", "Value"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (610.03, 411.71), None, (("Y", "Value", "Value"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (602.47, 856.01), None, (("Y", "Math", "Value"), )),
            "Combine XYZ.006": ("ShaderNodeCombineXYZ", (602.57, 716.65), None, (("Y", "Value", "Value"), )),
            "Float Curve": ("ShaderNodeFloatCurve", (1539.66, -401.07), None, (("Value", "Map Range.001", "Result"), )),
            "Group": ("GeometryNodeGroup", (-452.19, -410.3), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-624.57, -417.37), None, ()),
            "Group Output": ("NodeGroupOutput", (3942.26, -37.3), None, (("Geometry", "Store Named Attribute.003", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-399.2, -605.86), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-225.0, -547.21), None, (("Index", "Index", "Index"), )),
            "Instance on Points.001": ("GeometryNodeInstanceOnPoints", (1412.76, 196.61), None, (("Instance", "Reroute", "Output"), ("Points", "Join Geometry", "Geometry"), )),
            "Instance on Points.002": ("GeometryNodeInstanceOnPoints", (1413.82, 569.52), None, (("Instance", "Reroute", "Output"), ("Points", "Join Geometry", "Geometry"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-117.38, 351.49), None, (("Value", "Reroute.001", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1034.78, 370.22), None, (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Mesh Line.001", "Mesh"), ("Geometry", "Mesh Line.002", "Mesh"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1799.19, 179.64), None, (("Geometry", "Instance on Points.001", "Instances"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Map Range": ("ShaderNodeMapRange", (1824.1, -382.51), None, (("Value", "Float Curve", "Value"), )),
            "Map Range.001": ("ShaderNodeMapRange", (1357.57, -443.94), None, (("Value", "Separate XYZ", "Z"), )),
            "Math": ("ShaderNodeMath", (185.21, 255.93), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Math.003", "Value"), )),
            "Math.001": ("ShaderNodeMath", (1847.05, -176.91), None, (("Value", "Math.012", "Value"), ("Value#1", "Group Input", "Radius"), )),
            "Math.002": ("ShaderNodeMath", (1779.07, -942.79), None, (("Value", "Math.005", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-6.05, 85.43), None, (("Value#1", "Value", "Value"), )),
            "Math.004": ("ShaderNodeMath", (1775.17, -977.82), None, (("Value", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (1532.04, -917.81), None, (("Value", "Separate XYZ", "Y"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (1287.52, -908.64), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.007": ("ShaderNodeMath", (2281.43, -153.42), None, (("Value", "Math.002", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.008": ("ShaderNodeMath", (2038.2, -264.32), None, (("Value", "Math.001", "Value"), ("Value#1", "Map Range", "Result"), )),
            "Math.009": ("ShaderNodeMath", (2265.54, -317.59), None, (("Value", "Math.004", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.012": ("ShaderNodeMath", (1621.89, -249.14), None, (("Value", "Separate XYZ", "X"), ("Value#1", "Group Input", "Depth"), )),
            "Math.013": ("ShaderNodeMath", (1737.0, -748.27), None, (("Value", "Separate XYZ", "Z"), ("Value#1", "Group Input", "Length"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (2974.74, -79.23), None, ()),
            "Mesh Line": ("GeometryNodeMeshLine", (783.04, 351.4), None, (("Count", "Integer Math.001", "Value"), ("Offset", "Combine XYZ.001", "Vector"), ("Start Location", "Combine XYZ", "Vector"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (787.62, 648.89), None, (("Count", "Integer Math.001", "Value"), ("Offset", "Combine XYZ.004", "Vector"), ("Start Location", "Combine XYZ.003", "Vector"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (780.17, 953.83), None, (("Count", "Integer Math.001", "Value"), ("Offset", "Combine XYZ.006", "Vector"), ("Start Location", "Combine XYZ.005", "Vector"), )),
            "Position": ("GeometryNodeInputPosition", (788.18, -454.5), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (2193.57, 132.06), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (1229.17, 142.34), None, (("Input", "Transform Geometry", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (-150.37, 194.07), None, (("Input", "Group Input", "Input"), )),
            "SP - Set Patch Intance Type.001": ("GeometryNodeGroup", (3366.72, -4.32), None, (("Geometry", "Split to Instances", "Instances"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (1018.42, -396.8), None, (("Vector", "Position", "Position"), )),
            "Set Material": ("GeometryNodeSetMaterial", (2377.85, 71.67), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (2752.5, -48.59), None, (("Geometry", "Set Material", "Geometry"), ("Position", "Combine XYZ.002", "Vector"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (3189.97, 41.05), None, (("Geometry", "Set Position", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (-181.51, -335.64), None, (("Geometry", "Group", "Geometry"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1.93, -352.46), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Index Switch", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (3648.79, 28.57), None, (("Geometry", "SP - Set Patch Intance Type.001", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (172.59, -325.12), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (1612.72, 552.23), None, (("Geometry", "Instance on Points.002", "Instances"), )),
            "Value": ("ShaderNodeValue", (-178.2, 48.3), None, ()),
        }