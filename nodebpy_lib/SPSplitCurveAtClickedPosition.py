from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDNearestPointOnCurve import OLDNearestPointOnCurve
from nodebpy_lib.SPNearestPointsOnWire import SPNearestPointsOnWire
from nodebpy_lib.SPSplitCurve import SPSplitCurve
from nodebpy_lib.utils.SPWireInfo import SPWireInfo


class SPSplitCurveAtClickedPosition(CustomGeometryGroup):
    _name = "SP - Split Curve at Clicked Position"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_split_curve_at_clicked_position", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_edit": True, "use_wait_for_click": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        adjust_parameter = tree.inputs.float("Adjust Parameter", 0.0, min_value=-1.0, max_value=1.0, subtype="FACTOR")
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6)
        geometry_1 = tree.outputs.geometry("Geometry")

        _invert_matrix = g.InvertMatrix()
        curve_to_mesh = geometry >> g.MeshToCurve() >> g.CurveToMesh()
        with g.Frame():
            mouse_position = g.MousePosition()
            map_range = g.MapRange.float(mouse_position.o.mouse_x, from_max=mouse_position.o.region_width, to_min=-1.0, clamp=False)
            map_range_1 = g.MapRange.float(mouse_position.o.mouse_y, from_max=mouse_position.o.region_height, to_min=-1.0, clamp=False)
            combine_xyz = g.CombineXYZ(x=map_range.o.result, y=map_range_1.o.result)
        reroute = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        viewport_transform = g.ViewportTransform()
        multiply_matrices = g.MultiplyMatrices(matrix=viewport_transform.o.projection, matrix_001=viewport_transform.o.view)
        project_point = g.Position().o.position.project_point(multiply_matrices)
        _vector_math = (project_point - multiply_matrices.o.matrix.translation).props(mute=True)
        _set_position = g.SetPosition(position=project_point * (1.0, 1.0, 0.0))
        viewport_transform_1 = g.ViewportTransform()
        transform_point = combine_xyz.o.vector.transform(viewport_transform_1.o.projection.invert()).transform(viewport_transform_1.o.view.invert())
        points_to_vertices = g.PointsToVertices(g.Points(position=transform_point))
        with g.Frame():
            sp_wire_info = SPWireInfo().props(width=209.26)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_2 = g.Reroute(input=tolerence_exponent).props(width=19.0)
            old_nearest_point_on_curve = OLDNearestPointOnCurve(**{"Control Geometry": reroute_1, "Segment index": sp_wire_info.o.segment_index, "Segment Count": g.SampleIndex.point.integer(reroute_1, sp_wire_info.o.segment_count).props(hide=True)}, Iterations=20, **{"Tolerence Exponent": reroute_2}, Target=transform_point).props(width=249.58)
            sample_index = (
                SPNearestPointsOnWire(Geometry=reroute_1, Points=points_to_vertices, **{"Tolerence Exponent": reroute_2}).props(width=260.0)
                >> g.SampleIndex.point.float(value=g.NamedAttribute.float("Parameter").o.attribute)
            )
            (
                SPSplitCurve(Geometry=curve_to_mesh, **{"Parameter Position": g.Math.add(sample_index, adjust_parameter, use_clamp=True)}).props(width=266.01)
                >> geometry_1
            )
            _warning = g.Warning.warning(~old_nearest_point_on_curve.o.achieved_tolerance, "Tolerance Not Achieved").props(width=187.01)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (792.45, -551.23), "Frame.001", (("Boolean", "Group.004", "Achieved Tolerance"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (394.47, -189.48), "Frame", (("X", "Map Range", "Result"), ("Y", "Map Range.002", "Result"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (127.91, 201.33), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Frame": ("NodeFrame", (-805.24, -552.71), None, ()),
            "Frame.001": ("NodeFrame", (1005.35, 345.71), None, ()),
            "Group": ("GeometryNodeGroup", (30.41, -561.86), "Frame.001", ()),
            "Group Input": ("NodeGroupInput", (-469.78, 75.27), None, ()),
            "Group Output": ("NodeGroupOutput", (2878.03, 2.15), None, (("Geometry", "Group.003", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (611.16, -30.41), "Frame.001", (("Geometry", "Reroute", "Output"), ("Points", "Points to Vertices", "Mesh"), ("Tolerence Exponent", "Reroute.002", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1551.72, -143.37), "Frame.001", (("Geometry", "Curve to Mesh.001", "Mesh"), ("Parameter Position", "Math", "Value"), )),
            "Group.004": ("GeometryNodeGroup", (482.21, -452.91), "Frame.001", (("Control Geometry", "Reroute", "Output"), ("Segment Count", "Sample Index", "Value"), ("Segment index", "Group", "Segment Index"), ("Target", "Transform Point.001", "Vector"), ("Tolerence Exponent", "Reroute.002", "Output"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (-54.65, -448.13), None, ()),
            "Invert Matrix.001": ("FunctionNodeInvertMatrix", (-52.62, -807.8), None, (("Matrix", "Viewport Transform.001", "Projection"), )),
            "Invert Matrix.002": ("FunctionNodeInvertMatrix", (-49.53, -915.07), None, (("Matrix", "Viewport Transform.001", "View"), )),
            "Map Range": ("ShaderNodeMapRange", (216.65, -30.09), "Frame", (("From Max", "Mouse Position", "Region Width"), ("Value", "Mouse Position", "Mouse X"), )),
            "Map Range.002": ("ShaderNodeMapRange", (220.01, -281.76), "Frame", (("From Max", "Mouse Position", "Region Height"), ("Value", "Mouse Position", "Mouse Y"), )),
            "Math": ("ShaderNodeMath", (1312.0, -279.45), "Frame.001", (("Value", "Sample Index.001", "Value"), ("Value#1", "Group Input", "Adjust Parameter"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-25.62, 178.92), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mouse Position": ("GeometryNodeToolMousePosition", (30.22, -226.63), "Frame", ()),
            "Multiply Matrices": ("FunctionNodeMatrixMultiply", (-513.38, -254.84), None, (("Matrix", "Viewport Transform", "Projection"), ("Matrix#1", "Viewport Transform", "View"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (729.97, -219.2), "Frame.001", ()),
            "Points": ("GeometryNodePoints", (851.6, -660.72), None, (("Position", "Transform Point.001", "Vector"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (1038.97, -657.11), None, (("Points", "Points", "Points"), )),
            "Position": ("GeometryNodeInputPosition", (-453.76, -142.13), None, ()),
            "Project Point": ("FunctionNodeProjectPoint", (-235.59, -152.76), None, (("Transform", "Multiply Matrices", "Matrix"), ("Vector", "Position", "Position"), )),
            "Reroute": ("NodeReroute", (254.65, -540.92), "Frame.001", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (816.77, -182.37), None, (("Input", "Curve to Mesh.001", "Mesh"), )),
            "Reroute.002": ("NodeReroute", (383.84, -708.97), "Frame.001", (("Input", "Group Input", "Tolerence Exponent"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (303.63, -625.88), "Frame.001", (("Geometry", "Reroute", "Output"), ("Value", "Group", "Segment Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (928.5, -48.65), "Frame.001", (("Geometry", "Group.002", "Geometry"), ("Value", "Named Attribute", "Attribute"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (-320.51, -296.2), None, (("Transform", "Multiply Matrices", "Matrix"), )),
            "Set Position": ("GeometryNodeSetPosition", (316.5, -118.7), None, (("Position", "Vector Math.002", "Vector"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (126.55, -712.55), None, (("Transform", "Invert Matrix.001", "Matrix"), ("Vector", "Combine XYZ", "Vector"), )),
            "Transform Point.001": ("FunctionNodeTransformPoint", (519.86, -662.42), None, (("Transform", "Invert Matrix.002", "Matrix"), ("Vector", "Transform Point", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-51.58, -320.59), None, (("Vector", "Project Point", "Vector"), ("Vector#1", "Separate Transform", "Translation"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (113.08, -183.31), None, (("Vector", "Project Point", "Vector"), )),
            "Viewport Transform": ("GeometryNodeViewportTransform", (-723.66, -265.23), None, ()),
            "Viewport Transform.001": ("GeometryNodeViewportTransform", (-220.64, -848.33), None, ()),
            "Warning": ("GeometryNodeWarning", (952.42, -550.87), "Frame.001", (("Show", "Boolean Math", "Boolean"), )),
        }