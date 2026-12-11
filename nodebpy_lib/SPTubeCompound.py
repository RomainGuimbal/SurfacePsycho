from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.shapes.SPDiscCP import SPDiscCP
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough


class SPTubeCompound(CustomGeometryGroup):
    _name = "SP - Tube Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_tube_compound", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 0.5, hide_value=True, subtype="DISTANCE")
        thickness = tree.inputs.float("Thickness", 0.1, min_value=0.0, hide_value=True, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            reroute = g.Reroute(input=radius).props(width=19.0)
            math_1 = (reroute.o.output - radius.min(thickness).props(hide=True)).props(width=144.77, hide=True)
        with g.Frame():
            position = g.Position()
            reroute_1 = g.Reroute(input=geometry).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_1, position)
            reroute_2 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.vector(reroute_1, position, 1)
            mix = g.Mix.vector(0.5, sample_index, sample_index_1).props(hide=True)
            align_rotation_to_vector = g.AlignRotationToVector(vector=(sample_index_1.o.value - sample_index).props(hide=True)).props(hide=True)
            vector_math = sample_index.o.value.distance(sample_index_1).props(hide=True)
        with g.Frame():
            reroute_3 = g.Reroute(input=radius).props(width=19.0)
            reroute_4 = g.Reroute(input=mix.o.result_vector).props(width=19.0)
            reroute_5 = g.Reroute(input=align_rotation_to_vector.o.rotation).props(width=19.0)
            rotate_vector = g.CombineXYZ(reroute_3).props(hide=True).o.vector.rotate(reroute_5)
            rotate_vector_1 = g.CombineXYZ(y=g.Reroute(input=radius).props(width=19.0)).props(hide=True).o.vector.rotate(reroute_5)
            rotate_vector_2 = g.CombineXYZ(g.Reroute(input=math_1).props(width=19.0)).props(hide=True).o.vector.rotate(reroute_5)
            _linear_gizmo = g.LinearGizmo(value=(reroute_3,), position=(reroute_4.o.output + rotate_vector).props(hide=True), direction=rotate_vector, draw_style="BOX").props(pin_gizmo=True)
            _linear_gizmo_1 = g.LinearGizmo(value=(g.Reroute(input=thickness).props(width=19.0),), position=(reroute_4.o.output + rotate_vector_1).props(hide=True), direction=rotate_vector_1, color_id="SECONDARY", draw_style="BOX").props(pin_gizmo=True)
            vector_math_1 = (rotate_vector + g.Reroute(input=sample_index.o.value).props(width=19.0)).props(hide=True)
            vector_math_2 = (reroute_4.o.output + rotate_vector_2).props(hide=True)
        reroute_6 = g.Reroute(input=geometry).props(width=19.0)
        with g.Frame():
            reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            material_pass_through = MaterialPassThrough(**{"Geom To paint": SPDiscCP(Radius=reroute).props(width=167.5), "Painted Geom": reroute_7}).props(width=236.83)
            material_pass_through_1 = MaterialPassThrough(**{"Geom To paint": SPDiscCP(Radius=math_1).props(width=167.5), "Painted Geom": reroute_7}).props(width=236.83)
            reroute_8 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=align_rotation_to_vector.o.rotation).props(width=19.0)
            transform_geometry = g.TransformGeometry(geometry=g.JoinGeometry((material_pass_through, material_pass_through_1)), translation=reroute_8, rotation=reroute_9).props(width=140.0)
            sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(transform_geometry)).props(width=185.0)
            transform_geometry_1 = ((g.JoinGeometry((material_pass_through, material_pass_through_1)) >> g.TransformGeometry(translation=g.CombineXYZ(z=vector_math))).props(width=140.0) >> g.TransformGeometry(translation=reroute_8, rotation=reroute_9)).props(width=140.0)
            store_named_attribute = (g.GeometryToInstance(transform_geometry_1) >> g.StoreNamedAttribute.instance.boolean(name="Flip_Normal", value=True)).props(width=140.0)
            sp_set_patch_instance_type_1 = SPSetPatchInstanceType(Geometry=store_named_attribute).props(width=185.0)
        with g.Frame():
            reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            geometry_to_instance = g.GeometryToInstance(g.JoinGeometry((reroute_10, g.PointsToVertices(g.Points(position=vector_math_1)))))
            sp_set_patch_instance_type_2 = SPSetPatchInstanceType(Geometry=geometry_to_instance, Menu="Cylinder").props(width=185.0)
            store_named_attribute_1 = (g.GeometryToInstance(g.JoinGeometry((reroute_10, g.PointsToVertices(g.Points(position=vector_math_2))))) >> g.StoreNamedAttribute.instance.boolean(name="Flip_Normal", value=True)).props(width=140.0)
            sp_set_patch_instance_type_3 = SPSetPatchInstanceType(Geometry=store_named_attribute_1, Menu="Cylinder").props(width=185.0)
        join_geometry = g.JoinGeometry((sp_set_patch_instance_type_1, sp_set_patch_instance_type, sp_set_patch_instance_type_2, sp_set_patch_instance_type_3))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector.002": ("FunctionNodeAlignRotationToVector", (658.67, -116.65), "Frame.002", (("Vector", "Vector Math.001", "Vector"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (825.04, -150.92), "Frame.001", (("Z", "Vector Math.004", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (164.19, -135.88), "Frame", (("X", "Reroute.010", "Output"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (128.86, -439.32), "Frame", (("Y", "Reroute.003", "Output"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (126.49, -490.81), "Frame", (("X", "Reroute.004", "Output"), )),
            "Frame": ("NodeFrame", (84.13, -304.33), None, ()),
            "Frame.001": ("NodeFrame", (87.88, 509.82), None, ()),
            "Frame.002": ("NodeFrame", (-1030.76, -328.76), None, ()),
            "Frame.003": ("NodeFrame", (1075.24, -283.24), None, ()),
            "Frame.004": ("NodeFrame", (-509.29, 148.72), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (654.4, -63.27), "Frame.003", (("Geometry", "Join Geometry", "Geometry"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (1433.55, -283.09), "Frame.001", (("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (1430.03, -132.77), "Frame.001", (("Geometry", "Transform Geometry", "Geometry"), )),
            "Geometry to Instance.003": ("GeometryNodeGeometryToInstance", (661.18, -180.52), "Frame.003", (("Geometry", "Join Geometry.004", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (31.72, -130.01), "Frame.001", (("Radius", "Reroute.009", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1402.66, 60.42), None, ()),
            "Group Output": ("NodeGroupOutput", (3097.8, -252.7), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (30.23, -278.89), "Frame.001", (("Radius", "Math", "Value"), )),
            "Group.028": ("GeometryNodeGroup", (266.17, -70.5), "Frame.001", (("Geom To paint", "Group", "Geometry"), ("Painted Geom", "Reroute.015", "Output"), )),
            "Group.029": ("GeometryNodeGroup", (257.92, -252.15), "Frame.001", (("Geom To paint", "Group.001", "Geometry"), ("Painted Geom", "Reroute.015", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (482.84, -86.42), "Frame.003", (("Geometry", "Points to Vertices", "Mesh"), ("Geometry", "Reroute.006", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2808.38, -299.16), None, (("Geometry", "SP - Set Patch Intance Type", "Geometry"), ("Geometry", "SP - Set Patch Intance Type.001", "Geometry"), ("Geometry", "SP - Set Patch Intance Type.002", "Geometry"), ("Geometry", "SP - Set Patch Intance Type.003", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (683.66, -30.21), "Frame.001", (("Geometry", "Group.028", "Output"), ("Geometry", "Group.029", "Output"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (642.1, -288.18), "Frame.001", (("Geometry", "Group.028", "Output"), ("Geometry", "Group.029", "Output"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (489.61, -203.67), "Frame.003", (("Geometry", "Points to Vertices.001", "Mesh"), ("Geometry", "Reroute.006", "Output"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (748.25, -35.06), "Frame", (("Direction", "Rotate Vector.001", "Vector"), ("Position", "Vector Math.003", "Vector"), ("Value", "Reroute.010", "Output"), )),
            "Linear Gizmo.001": ("GeometryNodeGizmoLinear", (720.51, -289.64), "Frame", (("Direction", "Rotate Vector.002", "Vector"), ("Position", "Vector Math.005", "Vector"), ("Value", "Reroute.011", "Output"), )),
            "Math": ("ShaderNodeMath", (244.88, -122.97), "Frame.004", (("Value", "Reroute.009", "Output"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (30.35, -115.79), "Frame.004", (("Value", "Group Input", "Radius"), ("Value#1", "Group Input", "Thickness"), )),
            "Mix": ("ShaderNodeMix", (457.8, -240.19), "Frame.002", (("A#1", "Sample Index", "Value"), ("B#1", "Sample Index.001", "Value"), )),
            "Points": ("GeometryNodePoints", (30.0, -212.95), "Frame.003", (("Position", "Vector Math.006", "Vector"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (200.88, -217.59), "Frame.003", (("Points", "Points", "Points"), )),
            "Points to Vertices.001": ("GeometryNodePointsToVertices", (201.14, -381.81), "Frame.003", (("Points", "Points.001", "Points"), )),
            "Points.001": ("GeometryNodePoints", (30.26, -377.18), "Frame.003", (("Position", "Vector Math.007", "Vector"), )),
            "Position": ("GeometryNodeInputPosition", (30.24, -261.99), "Frame.002", ()),
            "Reroute": ("NodeReroute", (157.5, -255.31), "Frame", (("Input", "Align Rotation to Vector.002", "Rotation"), )),
            "Reroute.001": ("NodeReroute", (765.44, -395.71), "Frame.001", (("Input", "Align Rotation to Vector.002", "Rotation"), )),
            "Reroute.002": ("NodeReroute", (754.07, -375.99), "Frame.001", (("Input", "Reroute.013", "Output"), )),
            "Reroute.003": ("NodeReroute", (96.83, -35.21), "Frame", (("Input", "Group Input", "Radius"), )),
            "Reroute.004": ("NodeReroute", (76.93, -48.27), "Frame", (("Input", "Math", "Value"), )),
            "Reroute.005": ("NodeReroute", (178.59, -156.94), "Frame.002", (("Input", "Group Input", "Geometry"), )),
            "Reroute.006": ("NodeReroute", (422.57, -73.96), "Frame.003", (("Input", "Reroute.012", "Output"), )),
            "Reroute.007": ("NodeReroute", (171.25, -223.42), "Frame", (("Input", "Mix", "Result#1"), )),
            "Reroute.008": ("NodeReroute", (156.78, -278.36), "Frame", (("Input", "Sample Index", "Value"), )),
            "Reroute.009": ("NodeReroute", (93.61, -35.21), "Frame.004", (("Input", "Group Input", "Radius"), )),
            "Reroute.010": ("NodeReroute", (45.75, -79.0), "Frame", (("Input", "Group Input", "Radius"), )),
            "Reroute.011": ("NodeReroute", (35.21, -146.42), "Frame", (("Input", "Group Input", "Thickness"), )),
            "Reroute.012": ("NodeReroute", (117.73, -141.51), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.013": ("NodeReroute", (803.07, -92.67), "Frame.002", (("Input", "Sample Index", "Value"), )),
            "Reroute.015": ("NodeReroute", (212.15, -416.25), "Frame.001", (("Input", "Reroute.012", "Output"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (331.83, -159.25), "Frame", (("Rotation", "Reroute", "Output"), ("Vector", "Combine XYZ.003", "Vector"), )),
            "Rotate Vector.002": ("FunctionNodeRotateVector", (345.14, -405.46), "Frame", (("Rotation", "Reroute", "Output"), ("Vector", "Combine XYZ.004", "Vector"), )),
            "Rotate Vector.003": ("FunctionNodeRotateVector", (344.28, -484.08), "Frame", (("Rotation", "Reroute", "Output"), ("Vector", "Combine XYZ.005", "Vector"), )),
            "SP - Set Patch Intance Type": ("GeometryNodeGroup", (1046.14, -30.19), "Frame.003", (("Geometry", "Geometry to Instance", "Instances"), )),
            "SP - Set Patch Intance Type.001": ("GeometryNodeGroup", (1852.77, -324.12), "Frame.001", (("Geometry", "Geometry to Instance.001", "Instances"), )),
            "SP - Set Patch Intance Type.002": ("GeometryNodeGroup", (1869.35, -107.21), "Frame.001", (("Geometry", "Store Named Attribute.003", "Geometry"), )),
            "SP - Set Patch Intance Type.003": ("GeometryNodeGroup", (1042.85, -185.39), "Frame.003", (("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (266.1, -30.27), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (260.29, -243.74), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Value", "Position", "Position"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1690.3, -102.24), "Frame.001", (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (872.73, -184.42), "Frame.003", (("Geometry", "Geometry to Instance.003", "Instances"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1178.27, -106.76), "Frame.001", (("Geometry", "Transform Geometry.002", "Geometry"), ("Rotation", "Reroute.001", "Output"), ("Translation", "Reroute.002", "Output"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (1188.79, -347.69), "Frame.001", (("Geometry", "Join Geometry.003", "Geometry"), ("Rotation", "Reroute.001", "Output"), ("Translation", "Reroute.002", "Output"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (1009.11, -87.23), "Frame.001", (("Geometry", "Join Geometry.002", "Geometry"), ("Translation", "Combine XYZ", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (459.28, -192.65), "Frame.002", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (533.53, -160.3), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Rotate Vector.001", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (459.1, -143.7), "Frame.002", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (537.56, -482.77), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Rotate Vector.002", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (534.82, -199.6), "Frame", (("Vector", "Rotate Vector.001", "Vector"), ("Vector#1", "Reroute.008", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (536.71, -525.7), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Rotate Vector.003", "Vector"), )),
        }