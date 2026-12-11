from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCircleInfo import SPCircleInfo


class SPEvaluateCircle(CustomGeometryGroup):
    _name = "SP - Evaluate Circle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_evaluate_circle", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        resolution = tree.inputs.integer("Resolution", 32, min_value=3)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t_angle = tree.inputs.float("Custom t Angle", 0.0, min_value=-10_000.0, max_value=10_000.0)
        mesh = tree.outputs.geometry("Mesh")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        center = tree.outputs.vector("Center")
        raduis = tree.outputs.float("Raduis")

        sp_circle_info = SPCircleInfo(Input=segment_cp).props(width=218.21)
        rotate_vector = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=custom_t_angle).o.vector.euler_to_rotation())
        transform_geometry = g.TransformGeometry(geometry=g.MeshCircle(resolution), transform=sp_circle_info.o.scaled_basis, mode="Matrix").props(width=140.0)
        set_position = g.SetPosition(geometry=transform_geometry, position=rotate_vector.transform(sp_circle_info.o.scaled_basis))
        (
            sp_circle_info.o.are_cp_collinear.switch.geometry(use_custom_t.switch.geometry(transform_geometry, set_position)).props(hide=True)
            >> mesh
        )

        sp_circle_info >> scaled_basis
        sp_circle_info.o.center >> center
        sp_circle_info.o.raduis >> raduis

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (281.95, -138.36), None, ()),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (279.89, -282.79), None, (("Z", "Group Input", "Custom t Angle"), )),
            "Euler to Rotation": ("FunctionNodeEulerToRotation", (439.05, -250.1), None, (("Euler", "Combine XYZ.001", "Vector"), )),
            "Group Input": ("NodeGroupInput", (-76.21, -43.88), None, ()),
            "Group Output": ("NodeGroupOutput", (1905.01, 93.22), None, (("Center", "Group.002", "Center"), ("Mesh", "Switch", "Output"), ("Raduis", "Group.002", "Raduis"), ("Scaled Basis", "Group.002", "Scaled Basis"), )),
            "Group.002": ("GeometryNodeGroup", (420.78, 70.21), None, (("Input", "Group Input", "Segment CP"), )),
            "Mesh Circle.001": ("GeometryNodeMeshCircle", (332.71, 261.14), None, (("Vertices", "Group Input", "Resolution"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (593.97, -179.02), None, (("Rotation", "Euler to Rotation", "Rotation"), ("Vector", "Combine XYZ", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (941.11, 181.64), None, (("Geometry", "Transform Geometry.001", "Geometry"), ("Position", "Transform Point", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (1680.1, 73.2), None, (("False", "Switch.001", "Output"), ("Switch", "Group.002", "Are CP Collinear"), )),
            "Switch.001": ("GeometryNodeSwitch", (1150.82, 303.82), None, (("False", "Transform Geometry.001", "Geometry"), ("Switch", "Group Input", "Use Custom t"), ("True", "Set Position", "Geometry"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (664.25, 247.16), None, (("Geometry", "Mesh Circle.001", "Mesh"), ("Transform", "Group.002", "Scaled Basis"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (775.03, -173.05), None, (("Transform", "Group.002", "Scaled Basis"), ("Vector", "Rotate Vector", "Vector"), )),
        }