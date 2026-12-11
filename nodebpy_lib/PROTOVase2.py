import bpy
import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType


class PROTOVase2(CustomGeometryGroup):
    _name = "PROTO - vase 2"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.geometry_nodes_004", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        pattern = tree.inputs.object("Pattern")
        profile = tree.inputs.object("Profile")
        pattern_depth = tree.inputs.float("Pattern Depth", 0.3, min_value=-10_000.0, max_value=10_000.0)
        vertical_repeat = tree.inputs.integer("Vertical Repeat", 1, description="The number of points to create", min_value=0)
        facet_count = tree.inputs.integer("Facet Count", 7, min_value=1)
        deform = tree.inputs.float("Deform", 1.0, min_value=0.05, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(pattern)
        with g.Frame():
            transform_geometry = (((SPReorderGridIndex(Geometry=object_info.o.geometry).props(width=232.15) >> g.StoreNamedAttribute.point.integer(name="Degrees", value=2)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="IsClamped", value=g.IndexSwitch.boolean(g.Index(), (True, False)))).props(width=140.0) >> g.TransformGeometry(rotation=(0.0, math.pi / 2, 0.0))).props(width=140.0)
        reroute = g.Reroute(input=facet_count).props(width=19.0)
        with g.Frame():
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(vertical_repeat))
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            value = g.Value(0.5)
            combine_xyz = g.CombineXYZ(y=(reroute_1.o.output * (0.0 - value).props(hide=True)).props(hide=True), z=for_each.index * g.Value(1.777778))
            mesh_line = g.MeshLine(count=reroute_1.o.output * 2, start_location=combine_xyz, offset=g.CombineXYZ(y=value))
            mesh_line >> geometry_2.input
        with g.Frame():
            reroute_2 = g.Reroute(input=transform_geometry.o.geometry).props(width=19.0)
            reroute_3 = g.Reroute(input=geometry_2.output).props(width=19.0)
            transform_geometry_1 = g.TransformGeometry(geometry=g.InstanceOnPoints(points=reroute_3, instance=reroute_2, rotation=(math.pi, 0.0, 0.0)), translation=(0.0, 0.25, 0.0)).props(width=140.0)
            set_material = (
                g.JoinGeometry((transform_geometry_1, g.InstanceOnPoints(points=reroute_3, instance=reroute_2))).props(hide=True)
                >> g.RealizeInstances(realize_to_point_domain=True)
                >> g.SetMaterial(material=bpy.data.materials.get("Material"))
            )
        with g.Frame("Normalize z"):
            attribute_statistic = g.AttributeStatistic.point.float(set_material, attribute=g.Position().o.position.z)
            math_1 = (attribute_statistic.o.range / 9.0).props(mute=True)
            combine_xyz_1 = g.CombineXYZ(z=0.0 - (attribute_statistic.o.min + (math_1 / 2.0).props(width=144.13)).props(mute=True))
            transform_geometry_2 = (g.TransformGeometry(geometry=set_material, translation=combine_xyz_1).props(width=140.0) >> g.TransformGeometry(scale=g.CombineXYZ(z=1.0 / (math_1 * 8.0).props(mute=True), x=1.0, y=1.0))).props(width=140.0)
        with g.Frame("Snap to exact extremes"):
            position = g.Position().o.position
            reroute_4 = g.Reroute(input=position.z).props(width=19.0)
            switch = g.Compare.float.equal(reroute_4, 1.0, 0.02).o.result.switch.float(g.Compare.float.equal(reroute_4, 0.0, 0.02).o.result.switch.float(reroute_4), 1.0)
            set_position = (
                transform_geometry_2
                >> g.SetPosition(position=g.CombineXYZ(x=position.x, y=position.y, z=switch))
            )
        with g.Frame("Power"):
            position_1 = g.Position().o.position
            set_position_1 = (
                set_position
                >> g.SetPosition(position=g.CombineXYZ(x=position_1.x, y=position_1.y, z=position_1.z ** deform))
            )
        with g.Frame():
            reroute_5 = g.Reroute(input=set_position_1.o.geometry).props(width=19.0)
            domain_size = g.DomainSize(reroute_5).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            value_1 = g.SampleIndex.point.vector(reroute_5, g.Position(), g.Index()).props(hide=True).o.value
            with g.Frame("depth"):
                vector_math = g.VectorMath.scale((1.0, 0.0, 0.0), value_1.x * pattern_depth)
            sample_curve = (
                g.SeparateComponents(g.ObjectInfo(object=profile, transform_space="RELATIVE").o.geometry).props(width=140.0)
                >> g.MergeByDistance(distance=0.0001)
                >> g.MeshToCurve()
                >> g.ResampleCurve(count=domain_size.o.point_count)
                >> g.SampleCurve(factor=value_1.z)
            )
            vector_rotate = g.VectorRotate(vector=vector_math.o.vector + sample_curve.o.position, angle=value_1.y * (math.tau / reroute))
            set_position_2 = g.SetPosition(geometry=reroute_5, position=vector_rotate)
        with g.Frame():
            (
                (SPSetPatchInstanceType(Geometry=g.SplitToInstances.point(set_position_2, group_id=g.MeshIsland().o.island_index), Menu="Nurbs Surface").props(width=185.0) >> g.StoreNamedAttribute.instance.boolean(name="Flip_Normal")).props(width=140.0)
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (402.49, -355.81), "Frame.002", (("Attribute", "Separate XYZ.001", "Z"), ("Geometry", "Set Material", "Geometry"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1097.41, -658.93), "Frame.002", (("Z", "Math.001", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (1067.64, -405.52), "Frame.002", (("Z", "Math.011", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (553.07, -157.02), "Frame.004", (("X", "Separate XYZ.003", "X"), ("Y", "Separate XYZ.003", "Y"), ("Z", "Math.004", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (806.25, -243.29), "Frame.001", (("Y", "Math", "Value"), ("Z", "Math.010", "Value"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (806.35, -382.65), "Frame.001", (("Y", "Value", "Value"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (1356.75, -63.77), "Frame.005", (("X", "Separate XYZ.004", "X"), ("Y", "Separate XYZ.004", "Y"), ("Z", "Switch.001", "Output"), )),
            "Compare": ("FunctionNodeCompare", (494.92, -215.21), "Frame.005", (("A", "Reroute.005", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (928.81, -184.65), "Frame.005", (("A", "Reroute.005", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (550.56, -538.15), "Frame.008", (("Geometry", "Reroute.004", "Output"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (246.9, -50.3), "Frame.001", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1207.77, -100.83), "Frame.001", (("Geometry", "Mesh Line.001", "Mesh"), )),
            "Frame": ("NodeFrame", (800.47, -50.41), None, ()),
            "Frame.001": ("NodeFrame", (685.59, 578.65), None, ()),
            "Frame.002": ("NodeFrame", (3600.53, 473.86), None, ()),
            "Frame.003": ("NodeFrame", (1105.94, -157.08), "Frame.008", ()),
            "Frame.004": ("NodeFrame", (5600.12, 16.33), None, ()),
            "Frame.005": ("NodeFrame", (4138.94, -447.96), None, ()),
            "Frame.006": ("NodeFrame", (2243.3, 522.41), None, ()),
            "Frame.007": ("NodeFrame", (9096.35, 4.12), None, ()),
            "Frame.008": ("NodeFrame", (6693.35, -85.35), None, ()),
            "Group": ("GeometryNodeGroup", (30.12, -94.39), "Frame", (("Geometry", "Object Info", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-250.64, -271.08), None, ()),
            "Group Output": ("NodeGroupOutput", (10041.24, -124.23), None, (("Geometry", "Store Named Attribute.003", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (119.65, -331.08), "Frame", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (293.85, -272.42), "Frame", (("Index", "Index", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (365.54, -504.21), "Frame.008", ()),
            "Instance on Points.001": ("GeometryNodeInstanceOnPoints", (195.64, -422.96), "Frame.006", (("Instance", "Reroute", "Output"), ("Points", "Reroute.002", "Output"), )),
            "Instance on Points.002": ("GeometryNodeInstanceOnPoints", (196.71, -50.05), "Frame.006", (("Instance", "Reroute", "Output"), ("Points", "Reroute.002", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (798.85, -95.61), "Frame.001", (("Value", "Reroute.003", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (582.08, -439.92), "Frame.006", (("Geometry", "Instance on Points.001", "Instances"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (478.01, -386.9), "Frame.001", (("Value", "Reroute.003", "Output"), ("Value#1", "Math.003", "Value"), )),
            "Math.001": ("ShaderNodeMath", (813.96, -614.71), "Frame.002", (("Value#1", "Math.007", "Value"), )),
            "Math.002": ("ShaderNodeMath", (631.17, -55.1), "Frame.002", (("Value", "Attribute Statistic", "Range"), )),
            "Math.003": ("ShaderNodeMath", (294.08, -445.99), "Frame.001", (("Value#1", "Value", "Value"), )),
            "Math.004": ("ShaderNodeMath", (375.77, -235.08), "Frame.004", (("Value", "Separate XYZ.003", "Z"), ("Value#1", "Group Input", "Deform"), )),
            "Math.005": ("ShaderNodeMath", (1065.71, -827.77), "Frame.008", (("Value", "Separate XYZ.002", "Y"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (841.32, -914.12), "Frame.008", (("Value#1", "Reroute.001", "Output"), )),
            "Math.007": ("ShaderNodeMath", (814.88, -58.14), "Frame.002", (("Value", "Math.002", "Value"), )),
            "Math.008": ("ShaderNodeMath", (383.51, -35.82), "Frame.002", (("Value", "Math.002", "Value"), )),
            "Math.010": ("ShaderNodeMath", (522.18, -78.84), "Frame.001", (("Value", "For Each Geometry Element Input", "Index"), ("Value#1", "Value.001", "Value"), )),
            "Math.011": ("ShaderNodeMath", (841.77, -419.51), "Frame.002", (("Value#1", "Math.013", "Value"), )),
            "Math.012": ("ShaderNodeMath", (30.29, -45.1), "Frame.003", (("Value", "Separate XYZ.002", "X"), ("Value#1", "Group Input", "Pattern Depth"), )),
            "Math.013": ("ShaderNodeMath", (662.88, -289.96), "Frame.002", (("Value", "Attribute Statistic", "Min"), ("Value#1", "Math.008", "Value"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (386.53, -671.09), "Frame.008", (("Geometry", "Separate Components", "Mesh"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (30.21, -170.28), "Frame.007", ()),
            "Mesh Line.001": ("GeometryNodeMeshLine", (983.94, -145.47), "Frame.001", (("Count", "Integer Math.001", "Value"), ("Offset", "Combine XYZ.004", "Vector"), ("Start Location", "Combine XYZ.003", "Vector"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (542.92, -680.34), "Frame.008", (("Mesh", "Merge by Distance", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (438.98, -31.06), None, (("Object", "Group Input", "Pattern"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (30.28, -639.07), "Frame.008", (("Object", "Group Input", "Profile"), )),
            "Points": ("GeometryNodePoints", (30.35, -99.41), "Frame.001", (("Count", "Group Input", "Vertical Repeat"), )),
            "Position.001": ("GeometryNodeInputPosition", (30.32, -550.32), "Frame.002", ()),
            "Position.002": ("GeometryNodeInputPosition", (363.47, -433.55), "Frame.008", ()),
            "Position.003": ("GeometryNodeInputPosition", (30.4, -217.64), "Frame.004", ()),
            "Position.004": ("GeometryNodeInputPosition", (30.39, -114.56), "Frame.005", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (762.17, -439.94), "Frame.006", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (90.89, -459.31), "Frame.006", (("Input", "Transform Geometry", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (293.74, -697.94), None, (("Input", "Group Input", "Facet Count"), )),
            "Reroute.002": ("NodeReroute", (35.21, -293.71), "Frame.006", (("Input", "For Each Geometry Element Output", "Geometry#1"), )),
            "Reroute.003": ("NodeReroute", (225.76, -366.93), "Frame.001", (("Input", "Reroute.001", "Output"), )),
            "Reroute.004": ("NodeReroute", (523.41, -71.38), "Frame.008", (("Input", "Set Position.001", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (486.04, -194.96), "Frame.005", (("Input", "Separate XYZ.004", "Z"), )),
            "Resample Curve": ("GeometryNodeResampleCurve", (732.49, -665.31), "Frame.008", (("Count", "Domain Size", "Point Count"), ("Curve", "Mesh to Curve", "Curve"), )),
            "SP - Set Patch Intance Type.001": ("GeometryNodeGroup", (427.2, -80.33), "Frame.007", (("Geometry", "Split to Instances", "Instances"), )),
            "Sample Curve": ("GeometryNodeSampleCurve", (1119.85, -504.26), "Frame.008", (("Curves", "Resample Curve", "Curve"), ("Factor", "Separate XYZ.002", "Z"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (560.17, -468.82), "Frame.008", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.001", "Index"), ("Value", "Position.002", "Position"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (210.31, -653.06), "Frame.008", (("Geometry", "Object Info.001", "Geometry"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (188.39, -514.44), "Frame.002", (("Vector", "Position.001", "Position"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (759.52, -409.15), "Frame.008", (("Vector", "Sample Index", "Value"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (184.45, -169.24), "Frame.004", (("Vector", "Position.003", "Position"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (184.44, -66.16), "Frame.005", (("Vector", "Position.004", "Position"), )),
            "Set Material": ("GeometryNodeSetMaterial", (946.45, -500.33), "Frame.006", (("Geometry", "Realize Instances", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (2210.97, -50.17), "Frame.008", (("Geometry", "Reroute.004", "Output"), ("Position", "Vector Rotate", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (746.39, -55.95), "Frame.004", (("Geometry", "Set Position.002", "Geometry"), ("Position", "Combine XYZ.002", "Vector"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1567.51, -56.13), "Frame.005", (("Geometry", "Transform Geometry.003", "Geometry"), ("Position", "Combine XYZ.005", "Vector"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (245.44, -50.0), "Frame.007", (("Geometry", "Set Position", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (337.33, -60.85), "Frame", (("Geometry", "Group", "Geometry"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (520.78, -77.67), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Index Switch", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (650.6, -84.74), "Frame.007", (("Geometry", "SP - Set Patch Intance Type.001", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (726.18, -205.67), "Frame.005", (("False", "Reroute.005", "Output"), ("Switch", "Compare", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (1160.07, -175.1), "Frame.005", (("False", "Switch", "Output"), ("Switch", "Compare.001", "Result"), )),
            "Transform Geometry": ("GeometryNodeTransform", (691.44, -50.34), "Frame", (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (395.6, -67.34), "Frame.006", (("Geometry", "Instance on Points.002", "Instances"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (1286.75, -389.29), "Frame.002", (("Geometry", "Set Material", "Geometry"), ("Translation", "Combine XYZ.001", "Vector"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (1489.88, -489.01), "Frame.002", (("Geometry", "Transform Geometry.002", "Geometry"), ("Scale", "Combine XYZ", "Vector"), )),
            "Value": ("ShaderNodeValue", (108.7, -467.04), "Frame.001", ()),
            "Value.001": ("ShaderNodeValue", (279.46, -232.89), "Frame.001", ()),
            "Vector Math": ("ShaderNodeVectorMath", (199.22, -35.88), "Frame.003", (("Scale", "Math.012", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1536.95, -431.73), "Frame.008", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Sample Curve", "Position"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (1965.41, -201.45), "Frame.008", (("Angle", "Math.005", "Value"), ("Vector", "Vector Math.001", "Vector"), )),
        }