from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEllipseInfo import SPEllipseInfo


class SPEvaluateEllipse(CustomGeometryGroup):
    _name = "SP - Evaluate Ellipse"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_evaluate_ellipse", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        resolution = tree.inputs.integer("Resolution", 0)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t = tree.inputs.float("Custom t", 0.0, min_value=-10_000.0, max_value=10_000.0)
        meshed_ellipse = tree.outputs.geometry("Meshed Ellipse")
        basis = tree.outputs.matrix("Basis")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        a_radius = tree.outputs.float("a radius")
        b_radius = tree.outputs.float("b radius")

        sp_ellipse_info = SPEllipseInfo(Input=segment_cp)
        transform_geometry = g.TransformGeometry(geometry=g.MeshCircle(resolution).props(hide=True), transform=sp_ellipse_info.o.perspective_like_deformation, mode="Matrix").props(width=140.0)
        transform_point = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=custom_t).o.vector.euler_to_rotation()).transform(sp_ellipse_info.o.scaled_basis)
        (
            use_custom_t.switch.geometry(transform_geometry, g.SetPosition(geometry=transform_geometry, position=transform_point))
            >> meshed_ellipse
        )

        sp_ellipse_info.o.basis >> basis
        sp_ellipse_info.o.scaled_basis >> scaled_basis
        sp_ellipse_info.o.a_radius >> a_radius
        sp_ellipse_info.o.b_radius >> b_radius

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-208.07, -389.53), None, ()),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (-199.39, -538.09), None, (("Z", "Group Input", "Custom t"), )),
            "Euler to Rotation": ("FunctionNodeEulerToRotation", (-40.22, -505.4), None, (("Euler", "Combine XYZ.001", "Vector"), )),
            "Group": ("GeometryNodeGroup", (-139.56, -110.5), None, (("Input", "Group Input", "Segment CP"), )),
            "Group Input": ("NodeGroupInput", (-469.01, 113.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1190.57, 133.47), None, (("Basis", "Group", "Basis"), ("Meshed Ellipse", "Switch.001", "Output"), ("Scaled Basis", "Group", "Scaled Basis"), ("a radius", "Group", "a radius"), ("b radius", "Group", "b radius"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (206.51, 173.2), None, (("Vertices", "Group Input", "Resolution"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (141.61, -431.54), None, (("Rotation", "Euler to Rotation", "Rotation"), ("Vector", "Combine XYZ", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (607.28, 205.33), None, (("Geometry", "Transform Geometry.002", "Geometry"), ("Position", "Transform Point", "Vector"), )),
            "Switch.001": ("GeometryNodeSwitch", (786.75, 194.7), None, (("False", "Transform Geometry.002", "Geometry"), ("Switch", "Group Input", "Use Custom t"), ("True", "Set Position", "Geometry"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (401.51, 216.63), None, (("Geometry", "Mesh Circle", "Mesh"), ("Transform", "Group", "Perspective Like Deformation"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (333.89, -419.96), None, (("Transform", "Group", "Scaled Basis"), ("Vector", "Rotate Vector", "Vector"), )),
        }