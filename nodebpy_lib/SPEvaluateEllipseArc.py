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