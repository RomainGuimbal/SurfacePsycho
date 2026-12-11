from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.CombineSpherical import CombineSpherical
from nodebpy_lib.SPSphereInfo import SPSphereInfo
from nodebpy_lib.utils.SPLocalToGlobal import SPLocalToGlobal


class SPEvaluateSphere(CustomGeometryGroup):
    _name = "SP - Evaluate Sphere"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_evaluate_sphere", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        uv_space_geom = tree.inputs.geometry("UV Space Geom")
        flip_normals = tree.inputs.boolean("Flip Normals", True, hide_value=True)
        geometry = tree.outputs.geometry("Geometry")
        output = tree.outputs.vector("Output")
        radius = tree.outputs.float("Radius")

        sp_sphere_info = SPSphereInfo(CP=control_geom).props(width=160.0)
        with g.Frame():
            reroute = g.Reroute(input=sp_sphere_info.o.radius).props(width=19.0)
            position = g.Position().o.position
            combine_spherical = CombineSpherical(R=reroute, Phi=position.x, Theta=position.y).props(width=154.05)
            combine_spherical_1 = CombineSpherical(R=1.0, Phi=position.x, Theta=position.y).props(width=154.05)
        reroute_1 = g.Reroute(input=sp_sphere_info.o.basis).props(width=19.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=flip_normals).props(width=19.0)
            rotate_vector = combine_spherical_1.o.vector.rotate(reroute_1.o.output.rotation)
            switch = reroute_2.o.output.switch.vector(rotate_vector, ((0.0, 0.0, 0.0) - rotate_vector).props(hide=True)).props(hide=True)
            flip_faces = (
                uv_space_geom
                >> g.SetMeshNormal.free(custom_normal=switch)
                >> g.FlipFaces(selection=reroute_2)
            )
        object_info = g.ObjectInfo(g.SelfObject())
        (
            g.IndexSwitch.vector(g.Index(), (SPLocalToGlobal(Vector=sp_sphere_info.o.center), sp_sphere_info.o.polar_axis.rotate(object_info.o.rotation), sp_sphere_info.o.second_axis.rotate(object_info.o.rotation)))
            >> output
        )
        (
            flip_faces
            >> g.SetPosition(position=combine_spherical.o.vector.transform(reroute_1))
            >> geometry
        )

        reroute >> radius

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Spherical": ("GeometryNodeGroup", (491.58, -287.35), "Frame.001", (("Phi", "Separate XYZ", "X"), ("R", "Reroute", "Output"), ("Theta", "Separate XYZ", "Y"), )),
            "Combine Spherical.001": ("GeometryNodeGroup", (472.4, -50.18), "Frame.001", (("Phi", "Separate XYZ", "X"), ("Theta", "Separate XYZ", "Y"), )),
            "Flip Faces.001": ("GeometryNodeFlipFaces", (812.64, -149.3), "Frame.002", (("Mesh", "Set Mesh Normal.001", "Mesh"), ("Selection", "Reroute.011", "Output"), )),
            "Frame.001": ("NodeFrame", (982.59, 398.53), None, ()),
            "Frame.002": ("NodeFrame", (1920.71, 589.65), None, ()),
            "Group Input": ("NodeGroupInput", (-184.48, 416.2), None, ()),
            "Group Output": ("NodeGroupOutput", (3313.59, 287.38), None, (("Geometry", "Set Position.001", "Geometry"), ("Output", "Index Switch", "Output"), ("Radius", "Reroute", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1453.28, -219.05), None, (("Vector", "Group.003", "Center"), )),
            "Group.003": ("GeometryNodeGroup", (439.04, 76.23), None, (("CP", "Group Input", "Control Geom"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1638.24, -234.23), None, (("0", "Group.002", "Vector"), ("1", "Rotate Vector.003", "Vector"), ("2", "Rotate Vector.002", "Vector"), ("Index", "Index.002", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (1451.36, -147.26), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (1191.82, -385.06), None, (("Object", "Self Object", "Self Object"), )),
            "Position.001": ("GeometryNodeInputPosition", (30.04, -388.07), "Frame.001", ()),
            "Reroute": ("NodeReroute", (325.39, -221.43), "Frame.001", (("Input", "Group.003", "Radius"), )),
            "Reroute.001": ("NodeReroute", (1876.42, 163.38), None, (("Input", "Group.003", "Basis"), )),
            "Reroute.011": ("NodeReroute", (343.48, -182.72), "Frame.002", (("Input", "Group Input", "Flip Normals"), )),
            "Rotate Vector.002": ("FunctionNodeRotateVector", (1450.57, -428.24), None, (("Rotation", "Object Info", "Rotation"), ("Vector", "Group.003", "Second Axis"), )),
            "Rotate Vector.003": ("FunctionNodeRotateVector", (1449.52, -335.5), None, (("Rotation", "Object Info", "Rotation"), ("Vector", "Group.003", "Polar Axis"), )),
            "Rotate Vector.007": ("FunctionNodeRotateVector", (217.88, -218.53), "Frame.002", (("Rotation", "Separate Transform", "Rotation"), ("Vector", "Combine Spherical.001", "Vector"), )),
            "Self Object": ("GeometryNodeSelfObject", (1034.0, -503.84), None, ()),
            "Separate Transform": ("FunctionNodeSeparateTransform", (29.96, -291.87), "Frame.002", (("Transform", "Reroute.001", "Output"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (200.48, -326.25), "Frame.001", (("Vector", "Position.001", "Position"), )),
            "Set Mesh Normal.001": ("GeometryNodeSetMeshNormal", (629.27, -50.22), "Frame.002", (("Custom Normal", "Switch", "Output"), ("Mesh", "Group Input", "UV Space Geom"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (2983.2, 413.22), None, (("Geometry", "Flip Faces.001", "Mesh"), ("Position", "Transform Point", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (433.32, -80.7), "Frame.002", (("False", "Rotate Vector.007", "Vector"), ("Switch", "Reroute.011", "Output"), ("True", "Vector Math.004", "Vector"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (2043.38, 114.98), None, (("Transform", "Reroute.001", "Output"), ("Vector", "Combine Spherical", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (433.35, -133.65), "Frame.002", (("Vector#1", "Rotate Vector.007", "Vector"), )),
        }