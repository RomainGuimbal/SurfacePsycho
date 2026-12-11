from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEllipseArcInfo import SPEllipseArcInfo


class SPEvaluateEllipseArc(CustomGeometryGroup):
    _name = "SP - Evaluate Ellipse Arc"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_evaluate_ellipse_arc", "show_modifier_manage_panel": False}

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

        sp_ellipse_arc_info = SPEllipseArcInfo(CP=segment_cp).props(width=192.41)
        transform_geometry = (g.Arc(resolution=resolution + 1, start_angle=sp_ellipse_arc_info.o.start_angle_before_perspective, sweep_angle=sp_ellipse_arc_info.o.range_angle_before_perspective) >> g.CurveToMesh() >> g.TransformGeometry(transform=sp_ellipse_arc_info.o.perspective_like_deformation, mode="Matrix")).props(width=140.0)
        transform_point = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=custom_t).o.vector.euler_to_rotation()).transform(sp_ellipse_arc_info.o.scaled_basis)
        (
            use_custom_t.switch.geometry(transform_geometry, g.SetPosition(geometry=transform_geometry, position=transform_point))
            >> meshed_ellipse
        )

        sp_ellipse_arc_info.o.basis >> basis
        sp_ellipse_arc_info.o.scaled_basis >> scaled_basis
        sp_ellipse_arc_info.o.a_radius >> a_radius
        sp_ellipse_arc_info.o.b_radius >> b_radius

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Arc": ("GeometryNodeCurveArc", (1203.28, 271.44), None, (("Resolution", "Integer Math", "Value"), ("Start Angle", "Group", "Start Angle before perspective"), ("Sweep Angle", "Group", "Range Angle before perspective"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (675.06, -151.92), None, ()),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (683.74, -300.48), None, (("Z", "Group Input", "Custom t"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1353.63, 262.3), None, (("Curve", "Arc", "Curve"), )),
            "Euler to Rotation": ("FunctionNodeEulerToRotation", (842.91, -267.78), None, (("Euler", "Combine XYZ.001", "Vector"), )),
            "Group": ("GeometryNodeGroup", (571.47, 140.98), None, (("CP", "Group Input", "Segment CP"), )),
            "Group Input": ("NodeGroupInput", (306.09, -34.8), None, ()),
            "Group Output": ("NodeGroupOutput", (2044.1, 116.19), None, (("Basis", "Group", "Basis"), ("Meshed Ellipse", "Switch.001", "Output"), ("Scaled Basis", "Group", "Scaled Basis"), ("a radius", "Group", "a radius"), ("b radius", "Group", "b radius"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (1014.62, 279.25), None, (("Value", "Group Input", "Resolution"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (997.83, -196.71), None, (("Rotation", "Euler to Rotation", "Rotation"), ("Vector", "Combine XYZ", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (1626.43, 179.28), None, (("Geometry", "Transform Geometry.002", "Geometry"), ("Position", "Transform Point", "Vector"), )),
            "Switch.001": ("GeometryNodeSwitch", (1808.48, 213.09), None, (("False", "Transform Geometry.002", "Geometry"), ("Switch", "Group Input", "Use Custom t"), ("True", "Set Position", "Geometry"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (1543.49, 413.16), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Transform", "Group", "Perspective Like Deformation"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (1190.11, -185.13), None, (("Transform", "Group", "Scaled Basis"), ("Vector", "Rotate Vector", "Vector"), )),
        }