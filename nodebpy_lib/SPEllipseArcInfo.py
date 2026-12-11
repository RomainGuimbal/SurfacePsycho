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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (762.08, -91.6), "Frame.001", (("A", "Reroute.003", "Output"), ("B", "Reroute", "Output"), )),
            "Frame.001": ("NodeFrame", (1021.24, -104.82), None, ()),
            "Frame.003": ("NodeFrame", (1447.94, -446.24), None, ()),
            "Frame.004": ("NodeFrame", (902.65, -670.2), None, ()),
            "Group Input": ("NodeGroupInput", (123.29, -174.82), None, ()),
            "Group Output": ("NodeGroupOutput", (2445.79, 96.1), None, (("Basis", "Group.002", "Basis"), ("Perspective Like Deformation", "Group.002", "Perspective Like Deformation"), ("Range (Pseudo Angle)", "Math.007", "Value"), ("Range Angle before perspective", "Switch.002", "Output"), ("Scaled Basis", "Group.002", "Scaled Basis"), ("Start (Pseudo angle)", "Sample Index.011", "Value"), ("Start Angle before perspective", "Sample Index.009", "Value"), ("a radius", "Group.002", "a radius"), ("b radius", "Group.002", "b radius"), )),
            "Group.002": ("GeometryNodeGroup", (388.68, 96.1), None, (("Input", "Group Input", "CP"), )),
            "Group.005": ("GeometryNodeGroup", (656.99, -151.46), "Frame.004", (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Sample Index.012", "Value"), )),
            "Group.020": ("GeometryNodeGroup", (203.74, -148.81), "Frame.001", (("Scaled Basis", "Group.002", "Perspective Like Deformation"), ("Vector", "Position.003", "Position"), )),
            "Group.021": ("GeometryNodeGroup", (203.97, -47.63), "Frame.003", (("Scaled Basis", "Reroute.002", "Output"), ("Vector", "Position.004", "Position"), )),
            "Invert Matrix.001": ("FunctionNodeInvertMatrix", (35.13, -318.81), "Frame.004", (("Matrix", "Reroute.002", "Output"), )),
            "Math.001": ("ShaderNodeMath", (759.68, -125.87), "Frame.001", (("Value", "Reroute", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.002": ("ShaderNodeMath", (876.32, -147.18), "Frame.001", (("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (758.92, -162.2), "Frame.001", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Math.007": ("ShaderNodeMath", (903.57, -107.29), "Frame.004", (("Value", "Group.005", "Angle"), )),
            "Position.002": ("GeometryNodeInputPosition", (30.0, -241.79), "Frame.004", ()),
            "Position.003": ("GeometryNodeInputPosition", (29.96, -166.73), "Frame.001", ()),
            "Position.004": ("GeometryNodeInputPosition", (30.19, -65.55), "Frame.003", ()),
            "Project Point.006": ("FunctionNodeProjectPoint", (250.19, -281.63), "Frame.004", (("Transform", "Invert Matrix.001", "Matrix"), ("Vector", "Position.002", "Position"), )),
            "Reroute": ("NodeReroute", (715.26, -154.54), "Frame.001", (("Input", "Sample Index.013", "Value"), )),
            "Reroute.001": ("NodeReroute", (438.36, -168.91), "Frame.004", (("Input", "Reroute.005", "Output"), )),
            "Reroute.002": ("NodeReroute", (821.49, -597.57), None, (("Input", "Group.002", "Scaled Basis"), )),
            "Reroute.003": ("NodeReroute", (734.37, -94.92), "Frame.001", (("Input", "Sample Index.009", "Value"), )),
            "Reroute.004": ("NodeReroute", (468.43, -113.5), "Frame.001", (("Input", "Group Input", "CP"), )),
            "Reroute.005": ("NodeReroute", (1087.32, -473.18), None, (("Input", "Group Input", "CP"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (480.9, -35.81), "Frame.004", (("Geometry", "Reroute.001", "Output"), ("Value", "Project Point.006", "Vector"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (538.68, -90.16), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Group.020", "Parameter Angle"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (550.66, -39.49), "Frame.003", (("Geometry", "Reroute.005", "Output"), ("Value", "Group.021", "Parameter Angle"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (485.9, -252.52), "Frame.004", (("Geometry", "Reroute.001", "Output"), ("Value", "Project Point.006", "Vector"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (534.52, -140.13), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Group.020", "Parameter Angle"), )),
            "Switch.002": ("GeometryNodeSwitch", (1041.26, -29.99), "Frame.001", (("False", "Math.001", "Value"), ("Switch", "Compare", "Result"), ("True", "Math.002", "Value"), )),
        }