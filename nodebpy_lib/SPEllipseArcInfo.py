import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEllipseInfo import SPEllipseInfo
from nodebpy_lib.utils.SPEllipseParameterOfPoint import SPEllipseParameterOfPoint
from nodebpy_lib.utils.math_utils.SPAngleBetween2DVectors import SPAngleBetween2DVectors


class SPEllipseArcInfo(CustomGeometryGroup):
    _name = "SP - Ellipse Arc Info"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_ellipse_arc_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        perspective_like_deformation = tree.outputs.matrix("Perspective Like Deformation")
        basis = tree.outputs.matrix("Basis")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        a_radius = tree.outputs.float("a radius")
        b_radius = tree.outputs.float("b radius")
        start_angle_before_perspective = tree.outputs.float("Start Angle before perspective")
        range_angle_before_perspective = tree.outputs.float("Range Angle before perspective")
        start_pseudo_angle = tree.outputs.float("Start (Pseudo angle)")
        range_pseudo_angle = tree.outputs.float("Range (Pseudo Angle)")

        sp_ellipse_info = SPEllipseInfo(Input=cp, **{"Passing point 1": 1}, Center=2, **{"Passing point 2": 3}).props(width=243.89)
        with g.Frame():
            sp_ellipse_parameter_of_point = SPEllipseParameterOfPoint(Vector=g.Position(), **{"Scaled Basis": sp_ellipse_info.o.perspective_like_deformation}).props(width=271.13)
            reroute = g.Reroute(input=cp).props(width=19.0)
            sample_index = g.SampleIndex.point.float(reroute, sp_ellipse_parameter_of_point).props(hide=True)
            reroute_1 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            reroute_2 = g.Reroute(input=g.SampleIndex.point.float(reroute, sp_ellipse_parameter_of_point, 4).props(hide=True).o.value).props(width=19.0)
            (
                (reroute_1 > reroute_2).props(width=100.0, hide=True).switch.float((reroute_2.o.output - reroute_1).props(width=100.0, hide=True), math.tau - (reroute_1.o.output - reroute_2).props(width=100.0, hide=True))
                >> range_angle_before_perspective
            )
        reroute_3 = g.Reroute(input=sp_ellipse_info.o.scaled_basis).props(width=19.0)
        reroute_4 = g.Reroute(input=cp).props(width=19.0)
        with g.Frame("Range"):
            project_point = g.Position().o.position.project_point(reroute_3.o.output.invert())
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            sp_angle_between_2d_vectors = SPAngleBetween2DVectors(_named_links=[("Vector", g.SampleIndex.point.vector(reroute_5, project_point)), ("Vector", g.SampleIndex.point.vector(reroute_5, project_point, 4))]).props(width=213.48)
            (
                sp_angle_between_2d_vectors.o.angle.wrap(math.tau, -math.tau)
                >> range_pseudo_angle
            )
        with g.Frame():
            sp_ellipse_parameter_of_point_1 = SPEllipseParameterOfPoint(Vector=g.Position(), **{"Scaled Basis": reroute_3}).props(width=271.13)
            sample_index_1 = g.SampleIndex.point.float(reroute_4, sp_ellipse_parameter_of_point_1).props(hide=True)

        sp_ellipse_info >> perspective_like_deformation
        sp_ellipse_info.o.basis >> basis
        sp_ellipse_info.o.scaled_basis >> scaled_basis
        sp_ellipse_info.o.a_radius >> a_radius
        sp_ellipse_info.o.b_radius >> b_radius
        sample_index >> start_angle_before_perspective
        sample_index_1 >> start_pseudo_angle