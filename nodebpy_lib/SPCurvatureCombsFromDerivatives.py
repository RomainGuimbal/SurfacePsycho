from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveCurvature import SPCurveCurvature
from nodebpy_lib.utils.math_utils.SPCurveNormalFromDerivatives import SPCurveNormalFromDerivatives


class SPCurvatureCombsFromDerivatives(CustomGeometryGroup):
    _name = "SP - Curvature Combs From Derivatives"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_curvature_combs_from_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_segment = tree.inputs.geometry("Meshed Segment")
        evaluated_first_derivative = tree.inputs.vector("Evaluated First Derivative", (0.0, 0.0, 0.0), hide_value=True)
        evaluated_second_derivative = tree.inputs.vector("Evaluated Second Derivative", (0.0, 0.0, 0.0), hide_value=True)
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        outer_curve = tree.inputs.boolean("Outer Curve", True, structure_type="SINGLE", force_non_field=True)
        compress = tree.inputs.boolean("Compress", False, structure_type="SINGLE", force_non_field=True)
        comb = tree.outputs.geometry("Comb")

        sp_curve_curvature = SPCurveCurvature(Velocity=evaluated_first_derivative, Acceleration=evaluated_second_derivative).props(width=240.0)
        sp_curve_normal_from_derivatives = SPCurveNormalFromDerivatives(Velocity=evaluated_first_derivative, Acceleration=evaluated_second_derivative).props(width=240.0)
        with g.Frame("Scaling"):
            reroute = g.Reroute(input=sp_curve_curvature.o.k).props(width=19.0)
            math_1 = (compress.switch.float(reroute, reroute.o.output.atan().props(hide=True)) * scale).props(hide=True)
            vector_math = (sp_curve_normal_from_derivatives.o.normal * math_1).props(hide=True)
        capture = g.CaptureAttribute.point(geometry=meshed_segment)
        vector = capture.items.vector(vector_math, "Vector")
        output = capture.items.float(math_1, "Output")
        instance_on_points = g.InstanceOnPoints(points=capture.o.geometry, instance=g.CurveLine().props(hide=True), rotation=g.AlignRotationToVector(vector=vector.output), scale=output.output)
        set_position = g.SetPosition(geometry=capture.o.geometry, offset=vector.output)
        switch = outer_curve.switch.geometry(true=g.SetSplineType.catmull_rom(g.MeshToCurve(set_position)))
        switch_1 = g.Switch.geometry(false=instance_on_points, true=g.ExtrudeMesh.vertices(set_position, offset=vector.output * -1.0))
        join_geometry = g.JoinGeometry((switch, switch_1))
        viewer = g.Viewer()
        viewer.items.geometry(meshed_segment, "Meshed Segment")
        viewer.items.vector(evaluated_second_derivative, "Evaluated Second Derivative")

        join_geometry >> comb

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (501.9, 45.18), None, (("Vector", "Capture Attribute", "Vector"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-141.43, 311.99), None, (("Geometry", "Group Input", "Meshed Segment"), ("Output", "Math.012", "Value"), ("Vector", "Vector Math.009", "Vector"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (504.06, 88.29), None, ()),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (502.49, -129.93), None, (("Mesh", "Set Position.001", "Geometry"), ("Offset", "Vector Math", "Vector"), )),
            "Frame": ("NodeFrame", (-463.08, 117.88), None, ()),
            "Group": ("GeometryNodeGroup", (-797.17, -53.35), None, (("Acceleration", "Group Input", "Evaluated Second Derivative"), ("Velocity", "Group Input", "Evaluated First Derivative"), )),
            "Group Input": ("NodeGroupInput", (-1166.97, 260.62), None, ()),
            "Group Output": ("NodeGroupOutput", (1220.38, 237.61), None, (("Comb", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-791.14, 113.25), None, (("Acceleration", "Group Input", "Evaluated Second Derivative"), ("Velocity", "Group Input", "Evaluated First Derivative"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (686.0, 175.18), None, (("Instance", "Curve Line", "Curve"), ("Points", "Capture Attribute", "Geometry"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Capture Attribute", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1062.2, 237.38), None, (("Geometry", "Switch.001", "Output"), ("Geometry", "Switch.002", "Output"), )),
            "Math.006": ("ShaderNodeMath", (60.36, -309.38), "Frame", (("Value", "Reroute", "Output"), )),
            "Math.012": ("ShaderNodeMath", (68.89, -105.06), "Frame", (("Value", "Switch", "Output"), ("Value#1", "Group Input", "Scale"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (331.71, 408.28), None, (("Mesh", "Set Position.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (35.21, -277.88), "Frame", (("Input", "Group", "k"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (174.56, 408.35), None, (("Geometry", "Capture Attribute", "Geometry"), ("Offset", "Capture Attribute", "Vector"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (484.59, 412.41), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Switch": ("GeometryNodeSwitch", (58.22, -147.43), "Frame", (("False", "Reroute", "Output"), ("Switch", "Group Input", "Compress"), ("True", "Math.006", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (683.0, 362.74), None, (("Switch", "Group Input", "Outer Curve"), ("True", "Set Spline Type", "Curve"), )),
            "Switch.002": ("GeometryNodeSwitch", (874.74, 71.63), None, (("False", "Instance on Points", "Instances"), ("True", "Extrude Mesh", "Mesh"), )),
            "Vector Math": ("ShaderNodeVectorMath", (281.82, -146.32), None, (("Vector", "Capture Attribute", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (81.08, -40.12), "Frame", (("Scale", "Math.012", "Value"), ("Vector", "Group.001", "Normal"), )),
            "Viewer": ("GeometryNodeViewer", (-1005.65, 335.41), None, (("Evaluated Second Derivative", "Group Input", "Evaluated Second Derivative"), ("Meshed Segment", "Group Input", "Meshed Segment"), )),
        }