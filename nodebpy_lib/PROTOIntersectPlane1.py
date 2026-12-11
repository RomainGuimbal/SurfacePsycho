from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPIntersectSegmentWithPlane import SPIntersectSegmentWithPlane
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOIntersectPlane1(CustomGeometryGroup):
    _name = "PROTO intersect plane 1"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.proto_intersect_plane_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        object = tree.inputs.object("Object")
        geometry_1 = tree.outputs.geometry("Geometry")

        mesh_line = g.MeshLine(32).props(hide=True)
        math_1 = (g.Index().o.index / (g.DomainSize(mesh_line).props(hide=True).o.point_count - 1).props(hide=True)).props(hide=True)
        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        reroute = g.Reroute(input=(geometry >> g.MeshToCurve() >> g.CurveToMesh()).o.mesh).props(width=19.0)
        separate_matrix = g.SeparateMatrix(object_info.o.transform)
        combine_xyz = g.CombineXYZ(x=separate_matrix.o.column_3_row_1, y=separate_matrix.o.column_3_row_2, z=separate_matrix.o.column_3_row_3)
        sp_intersect_segment_with_plane = SPIntersectSegmentWithPlane(Points=mesh_line, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": math_1}, Origin=object_info.o.location, Normal=combine_xyz.o.vector.normalize(), CP=reroute, **{"Segment Info": SPSegmentInfo(**{"Segment CP": reroute}).props(width=210.0)}).props(width=283.83)
        with g.Frame():
            _reroute_1 = g.Reroute().props(label="Count - 3 solutions", width=19.0)
            reroute_2 = g.Reroute(input=sp_intersect_segment_with_plane.o.parameter).props(width=19.0)
            with g.Frame("Clamped points"):
                boolean_math = (g.Compare.float.equal(reroute_2, 0.0, 0.0).props(hide=True).o.result | g.Compare.float.equal(reroute_2, 1.0, 0.0).props(hide=True)).props(hide=True)
            boolean_math_1 = g.Reroute(input=sp_intersect_segment_with_plane.o.achieved_tolerance).props(width=19.0).o.output & (~boolean_math).props(hide=True)
            capture = g.CaptureAttribute.point(geometry=g.Reroute(input=sp_intersect_segment_with_plane.o.points).props(width=19.0))
            parameter = capture.items.float(reroute_2, "Parameter")
            separate_geometry = (
                capture.o.geometry
                >> g.SeparateGeometry.point(selection=boolean_math_1)
            )
            integer_math = (g.DomainSize(separate_geometry.o.selection).props(hide=True).o.point_count - 1).props(hide=True)
            reroute_3 = g.Reroute(input=g.SampleIndex.point.float(separate_geometry.o.selection, parameter.output, g.Index()).o.value).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute, "Fallback Resolution": integer_math}).props(width=210.0)
        mesh_to_points = (SPEvaluateSegment(**{"Segment CP": reroute, "Use Custom Evaluation Points": True, "Custom Evaluation Points": reroute_3, "Segment Info": sp_segment_info}).props(width=253.7) >> g.MeshToPoints(radius=0.01)).props(width=168.03)
        join_geometry = g.JoinGeometry((SPCurveMeshing(Geometry=reroute, Resolution=64, Scale=1.0), mesh_to_points))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (189.71, -61.9), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (592.13, -190.76), "Frame.002", (("Boolean", "Reroute.004", "Output"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (408.51, -286.97), "Frame.002", (("Boolean", "Boolean Math", "Boolean"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (95.58, -63.05), "Frame.002", (("Geometry", "Reroute.006", "Output"), ("Parameter", "Reroute.005", "Output"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-375.7, -352.24), None, (("X", "Separate Matrix", "Column 3 Row 1"), ("Y", "Separate Matrix", "Column 3 Row 2"), ("Z", "Separate Matrix", "Column 3 Row 3"), )),
            "Compare": ("FunctionNodeCompare", (30.37, -45.3), "Frame", (("A", "Reroute.005", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (33.96, -84.7), "Frame", (("A", "Reroute.005", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-754.02, 28.85), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-86.16, -677.75), None, (("Geometry", "Mesh Line.001", "Mesh"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (850.89, -480.12), "Frame.002", (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame": ("NodeFrame", (58.99, -344.44), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (1241.78, -130.35), None, ()),
            "Group Input": ("NodeGroupInput", (-1177.45, -43.57), None, ()),
            "Group Output": ("NodeGroupOutput", (3214.9, -116.01), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (807.21, -249.32), None, (("CP", "Reroute.001", "Output"), ("Initial Guess", "Math.001", "Value"), ("Iterations", "Group Input", "Iterations"), ("Normal", "Vector Math", "Vector"), ("Origin", "Object Info", "Location"), ("Points", "Mesh Line.001", "Mesh"), ("Segment Info", "Group.004", "Segment Info"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.004": ("GeometryNodeGroup", (397.74, -586.45), None, (("Segment CP", "Reroute.001", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (2576.03, -513.16), None, (("Custom Evaluation Points", "Reroute.003", "Output"), ("Segment CP", "Reroute.001", "Output"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Index": ("GeometryNodeInputIndex", (-76.8, -601.28), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (1075.82, -362.5), "Frame.002", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-78.65, -716.02), None, (("Value", "Domain Size.002", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (859.06, -528.79), "Frame.002", (("Value", "Domain Size.004", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3032.67, -112.59), None, (("Geometry", "Mesh to Points", "Points"), ("Geometry", "SP - Crop or Extend Curve.001", "Geometry"), )),
            "Math.001": ("ShaderNodeMath", (86.96, -666.2), None, (("Value", "Index", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (-263.72, -592.63), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-953.55, 17.55), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (2877.1, -575.02), None, (("Mesh", "Group.012", "Meshed"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-756.8, -255.68), None, (("Object", "Group Input", "Object"), )),
            "Reroute.001": ("NodeReroute", (102.1, -37.84), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.002": ("NodeReroute", (611.58, -510.83), "Frame.002", ()),
            "Reroute.003": ("NodeReroute", (1257.41, -348.86), "Frame.002", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.004": ("NodeReroute", (39.27, -231.44), "Frame.002", (("Input", "Group.003", "Achieved Tolerance"), )),
            "Reroute.005": ("NodeReroute", (35.21, -208.88), "Frame.002", (("Input", "Group.003", "Parameter"), )),
            "Reroute.006": ("NodeReroute", (36.22, -184.57), "Frame.002", (("Input", "Group.003", "Points"), )),
            "SP - Crop or Extend Curve.001": ("GeometryNodeGroup", (2772.56, -8.27), None, (("Geometry", "Reroute.001", "Output"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (2308.78, -759.27), None, (("Fallback Resolution", "Integer Math.002", "Value"), ("Segment CP", "Reroute.001", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1088.36, -142.8), "Frame.002", (("Geometry", "Separate Geometry", "Selection"), ("Index", "Index.004", "Index"), ("Value", "Capture Attribute", "Parameter"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (821.76, -50.23), "Frame.002", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Separate Matrix": ("FunctionNodeSeparateMatrix", (-569.8, -360.87), None, (("Matrix", "Object Info", "Transform"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-206.86, -391.6), None, (("Vector", "Combine XYZ", "Vector"), )),
        }