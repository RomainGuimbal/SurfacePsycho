from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.shapes.SPDiscCP import SPDiscCP
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough


class SPCylinderCompound(CustomGeometryGroup):
    _name = "SP - Cylinder Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_cylinder_compound", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 0.5, hide_value=True, subtype="DISTANCE")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            position = g.Position()
            sample_index = g.SampleIndex.point.vector(geometry, position)
            sample_index_1 = g.SampleIndex.point.vector(geometry, position, 1)
            mix = g.Mix.vector(0.5, sample_index, sample_index_1).props(hide=True)
            align_rotation_to_vector = g.AlignRotationToVector(vector=(sample_index_1.o.value - sample_index).props(hide=True))
            vector_math = sample_index.o.value.distance(sample_index_1).props(hide=True)
        with g.Frame():
            material_pass_through = MaterialPassThrough(**{"Geom To paint": SPDiscCP(Radius=radius).props(width=167.5), "Painted Geom": geometry}).props(width=236.83)
            reroute = g.Reroute(input=material_pass_through.o.output).props(width=19.0)
            reroute_1 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            reroute_2 = g.Reroute(input=align_rotation_to_vector.o.rotation).props(width=19.0)
            transform_geometry = g.TransformGeometry(geometry=reroute, translation=reroute_1, rotation=reroute_2).props(width=140.0)
            store_named_attribute = (g.GeometryToInstance(transform_geometry) >> g.StoreNamedAttribute.instance.boolean(name="Flip_Normal")).props(width=140.0)
            sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=store_named_attribute).props(width=185.0)
            transform_geometry_1 = g.TransformGeometry(geometry=reroute, translation=g.CombineXYZ(z=vector_math)).props(width=140.0)
            transform_geometry_2 = g.TransformGeometry(geometry=transform_geometry_1, translation=reroute_1, rotation=reroute_2).props(width=140.0)
            store_named_attribute_1 = (g.GeometryToInstance(transform_geometry_2) >> g.StoreNamedAttribute.instance.boolean(name="Flip_Normal", value=True)).props(width=140.0)
            sp_set_patch_instance_type_1 = SPSetPatchInstanceType(Geometry=store_named_attribute_1).props(width=185.0)
        with g.Frame():
            reroute_3 = g.Reroute(input=radius).props(width=19.0)
            rotate_vector = g.CombineXYZ(reroute_3).o.vector.rotate(align_rotation_to_vector)
            _linear_gizmo = g.LinearGizmo(value=(reroute_3,), position=mix.o.result_vector + rotate_vector, direction=rotate_vector, draw_style="BOX").props(pin_gizmo=True)
            vector_math_1 = rotate_vector + sample_index
        with g.Frame():
            geometry_to_instance = g.GeometryToInstance(g.JoinGeometry((geometry, g.PointsToVertices(g.Points(position=vector_math_1)))))
            sp_set_patch_instance_type_2 = SPSetPatchInstanceType(Geometry=geometry_to_instance, Menu="Cylinder").props(width=185.0)
        join_geometry = g.JoinGeometry((sp_set_patch_instance_type_1, sp_set_patch_instance_type, sp_set_patch_instance_type_2))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector.002": ("FunctionNodeAlignRotationToVector", (703.45, -30.42), "Frame.001", (("Vector", "Vector Math.001", "Vector"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (376.19, -210.69), "Frame", (("Z", "Vector Math.004", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (62.25, -286.63), "Frame.002", (("X", "Reroute", "Output"), )),
            "Frame": ("NodeFrame", (27.53, 519.35), None, ()),
            "Frame.001": ("NodeFrame", (-1078.41, -221.82), None, ()),
            "Frame.002": ("NodeFrame", (202.32, -324.0), None, ()),
            "Frame.003": ("NodeFrame", (1356.88, -160.41), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (589.36, -30.41), "Frame.003", (("Geometry", "Join Geometry", "Geometry"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (1138.65, -272.48), "Frame", (("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (1128.92, -118.56), "Frame", (("Geometry", "Transform Geometry", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1145.5, -2.4), None, ()),
            "Group Output": ("NodeGroupOutput", (2947.78, -35.87), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (30.41, -32.38), "Frame", (("Radius", "Group Input", "Radius"), )),
            "Group.028": ("GeometryNodeGroup", (226.05, -30.29), "Frame", (("Geom To paint", "Group.001", "Geometry"), ("Painted Geom", "Group Input", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (423.32, -44.42), "Frame.003", (("Geometry", "Group Input", "Geometry"), ("Geometry", "Points to Vertices", "Mesh"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2658.36, -82.32), None, (("Geometry", "SP - Set Patch Intance Type", "Geometry"), ("Geometry", "SP - Set Patch Intance Type.001", "Geometry"), ("Geometry", "SP - Set Patch Intance Type.002", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (799.19, -278.01), "Frame.002", (("Direction", "Rotate Vector.001", "Vector"), ("Position", "Vector Math.003", "Vector"), ("Value", "Reroute", "Output"), )),
            "Mix": ("ShaderNodeMix", (451.56, -253.09), "Frame.001", (("A#1", "Sample Index", "Value"), ("B#1", "Sample Index.001", "Value"), )),
            "Points": ("GeometryNodePoints", (29.93, -109.34), "Frame.003", (("Position", "Vector Math.006", "Vector"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (200.81, -113.98), "Frame.003", (("Points", "Points", "Points"), )),
            "Position": ("GeometryNodeInputPosition", (30.06, -273.0), "Frame.001", ()),
            "Reroute": ("NodeReroute", (35.21, -118.86), "Frame.002", (("Input", "Group Input", "Radius"), )),
            "Reroute.001": ("NodeReroute", (500.44, -97.69), "Frame", (("Input", "Group.028", "Output"), )),
            "Reroute.002": ("NodeReroute", (665.71, -376.03), "Frame", (("Input", "Sample Index", "Value"), )),
            "Reroute.003": ("NodeReroute", (696.27, -433.45), "Frame", (("Input", "Align Rotation to Vector.002", "Rotation"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (244.76, -345.92), "Frame.002", (("Rotation", "Align Rotation to Vector.002", "Rotation"), ("Vector", "Combine XYZ.003", "Vector"), )),
            "SP - Set Patch Intance Type": ("GeometryNodeGroup", (790.59, -51.14), "Frame.003", (("Geometry", "Geometry to Instance", "Instances"), )),
            "SP - Set Patch Intance Type.001": ("GeometryNodeGroup", (1533.19, -266.36), "Frame", (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "SP - Set Patch Intance Type.002": ("GeometryNodeGroup", (1531.75, -58.36), "Frame", (("Geometry", "Store Named Attribute.003", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (265.91, -41.28), "Frame.001", (("Geometry", "Group Input", "Geometry"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (260.11, -254.75), "Frame.001", (("Geometry", "Group Input", "Geometry"), ("Value", "Position", "Position"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1354.14, -261.38), "Frame", (("Geometry", "Geometry to Instance.001", "Instances"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1352.71, -53.38), "Frame", (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Transform Geometry": ("GeometryNodeTransform", (838.6, -66.84), "Frame", (("Geometry", "Transform Geometry.002", "Geometry"), ("Rotation", "Reroute.003", "Output"), ("Translation", "Reroute.002", "Output"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (849.12, -307.76), "Frame", (("Geometry", "Reroute.001", "Output"), ("Rotation", "Reroute.003", "Output"), ("Translation", "Reroute.002", "Output"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (669.44, -47.3), "Frame", (("Geometry", "Reroute.001", "Output"), ("Translation", "Combine XYZ", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (445.97, -202.04), "Frame.001", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (480.72, -192.92), "Frame.002", (("Vector", "Mix", "Result#1"), ("Vector#1", "Rotate Vector.001", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (446.09, -152.52), "Frame.001", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (486.34, -30.3), "Frame.002", (("Vector", "Rotate Vector.001", "Vector"), ("Vector#1", "Sample Index", "Value"), )),
        }