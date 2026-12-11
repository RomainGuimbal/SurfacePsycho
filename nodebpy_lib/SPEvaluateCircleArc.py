from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.utils.math_utils.SPAreColinear import SPAreColinear


class SPEvaluateCircleArc(CustomGeometryGroup):
    _name = "SP - Evaluate Circle Arc"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_evaluate_circle_arc", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        resolution = tree.inputs.integer("Resolution", 0)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t_angle = tree.inputs.float("Custom t Angle", 0.0, min_value=-10_000.0, max_value=10_000.0, subtype="ANGLE")
        meshed_arc = tree.outputs.geometry("Meshed Arc")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        center = tree.outputs.vector("Center")
        radius = tree.outputs.float("Radius")

        sp_arc_info = SPArcInfo(Geometry=segment_cp).props(width=173.0)
        position = g.Position()
        rotate_vector = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=custom_t_angle).o.vector.euler_to_rotation())
        sample_index = g.SampleIndex.point.vector(segment_cp, position)
        sample_index_1 = g.SampleIndex.point.vector(segment_cp, position, 1)
        sample_index_2 = g.SampleIndex.point.vector(segment_cp, position, 2)
        arc = g.Arc.points((resolution + 1).props(hide=True), sample_index, sample_index_1, sample_index_2)
        curve_to_mesh = arc >> g.CurveToMesh()
        set_position = g.SetPosition(geometry=curve_to_mesh, position=rotate_vector.transform(sp_arc_info.o.scaled_basis))
        with g.Frame():
            sp_are_colinear = SPAreColinear(_named_links=[("Vector", sample_index.o.value - sample_index_1), ("Vector", sample_index_2.o.value - sample_index_1)]).props(width=131.81)
            warning = g.Warning(show=sp_are_colinear, message="Arc control edges cannot be collinear").props(width=231.27)
        (
            warning.o.show.switch.geometry(use_custom_t.switch.geometry(curve_to_mesh, set_position))
            >> meshed_arc
        )

        sp_arc_info.o.scaled_basis >> scaled_basis
        arc.o.center >> center
        arc.o.radius >> radius

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Arc.001": ("GeometryNodeCurveArc", (-48.75, 706.74), None, (("End", "Sample Index.002", "Value"), ("Middle", "Sample Index.001", "Value"), ("Resolution", "Integer Math", "Value"), ("Start", "Sample Index", "Value"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-338.75, 48.77), None, ()),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (-335.87, -93.1), None, (("Z", "Group Input", "Custom t Angle"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (350.33, 440.26), None, (("Curve", "Arc.001", "Curve"), )),
            "Euler to Rotation": ("FunctionNodeEulerToRotation", (-176.7, -60.41), None, (("Euler", "Combine XYZ.001", "Vector"), )),
            "Frame": ("NodeFrame", (-114.35, 1109.65), None, ()),
            "Group": ("GeometryNodeGroup", (-340.05, -249.31), None, (("Geometry", "Group Input", "Segment CP"), )),
            "Group Input": ("NodeGroupInput", (-941.47, 181.85), None, ()),
            "Group Output": ("NodeGroupOutput", (1145.51, 469.12), None, (("Center", "Arc.001", "Center"), ("Meshed Arc", "Switch", "Output"), ("Radius", "Arc.001", "Radius"), ("Scaled Basis", "Group", "Scaled Basis"), )),
            "Group.001": ("GeometryNodeGroup", (203.16, -65.17), "Frame", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-662.77, 475.26), None, (("Value", "Group Input", "Resolution"), )),
            "Position": ("GeometryNodeInputPosition", (-611.44, 405.21), None, ()),
            "Rotate Vector": ("FunctionNodeRotateVector", (-13.43, 7.32), None, (("Rotation", "Euler to Rotation", "Rotation"), ("Vector", "Combine XYZ", "Vector"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-340.86, 677.38), None, (("Geometry", "Group Input", "Segment CP"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-344.3, 466.98), None, (("Geometry", "Group Input", "Segment CP"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-347.73, 264.31), None, (("Geometry", "Group Input", "Segment CP"), ("Value", "Position", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (433.74, 219.09), None, (("Geometry", "Curve to Mesh.001", "Mesh"), ("Position", "Transform Point", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (870.52, 682.36), None, (("False", "Switch.001", "Output"), ("Switch", "Warning", "Show"), )),
            "Switch.001": ("GeometryNodeSwitch", (651.87, 328.44), None, (("False", "Curve to Mesh.001", "Mesh"), ("Switch", "Group Input", "Use Custom t"), ("True", "Set Position", "Geometry"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (176.64, 11.23), None, (("Transform", "Group", "Scaled Basis"), ("Vector", "Rotate Vector", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.88, -30.37), "Frame", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.02, -166.47), "Frame", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Warning": ("GeometryNodeWarning", (352.12, -55.82), "Frame", (("Show", "Group.001", "Result"), )),
        }