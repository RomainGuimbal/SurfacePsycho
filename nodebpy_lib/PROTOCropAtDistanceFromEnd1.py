from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropAtDistanceFromPoint import SPCropAtDistanceFromPoint
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOCropAtDistanceFromEnd1(CustomGeometryGroup):
    _name = "PROTO Crop at distance from end 1"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.proto_crop_at_distance_from_end_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        distance_from_origin = tree.inputs.float("Distance from Origin", 0.5, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        mesh_line = g.MeshLine(32).props(hide=True)
        math_1 = g.Index().o.index / (g.DomainSize(mesh_line).props(hide=True).o.point_count - 1).props(hide=True)
        reroute = g.Reroute(input=(geometry >> g.MeshToCurve() >> g.CurveToMesh()).o.mesh).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Vector((-0.23, 0.0, 0.0)).o.vector).props(width=19.0)
        sp_crop_at_distance_from_point = SPCropAtDistanceFromPoint(**{"Parameter Support": mesh_line}, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": math_1}, Origin=reroute_1, **{"Distance from Origin": distance_from_origin}, CP=reroute, **{"Segment Info": SPSegmentInfo(**{"Segment CP": reroute, "Fallback Resolution": 64}).props(width=210.0)}).props(width=283.83)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute, "Fallback Resolution": g.DomainSize(sp_crop_at_distance_from_point).o.point_count - 1}).props(width=210.0)
        sample_index = g.SampleIndex.point.float(sp_crop_at_distance_from_point, sp_crop_at_distance_from_point.o.parameter, g.Index())
        mesh_to_points = (SPEvaluateSegment(**{"Segment CP": reroute, "Use Custom Evaluation Points": True, "Custom Evaluation Points": sample_index, "Segment Info": sp_segment_info}).props(width=253.7) >> g.MeshToPoints(radius=0.02)).props(width=168.03)
        transform_geometry = g.TransformGeometry(geometry=g.MeshCircle(radius=distance_from_origin, vertices=64), translation=reroute_1).props(width=140.0)
        join_geometry = g.JoinGeometry((SPCurveMeshing(Geometry=reroute, **{"Control Polygon": True}, Scale=1.0), transform_geometry, mesh_to_points))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-252.16, 61.6), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (33.7, -665.72), None, (("Geometry", "Group.003", "Points"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-343.5, -286.91), None, (("Geometry", "Mesh Line.001", "Mesh"), )),
            "Group Input": ("NodeGroupInput", (-675.58, -10.82), None, ()),
            "Group Output": ("NodeGroupOutput", (1780.98, -77.24), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (290.43, -72.23), None, (("CP", "Reroute.001", "Output"), ("Distance from Origin", "Group Input", "Distance from Origin"), ("Initial Guess", "Math.001", "Value"), ("Iterations", "Group Input", "Iterations"), ("Origin", "Reroute", "Output"), ("Parameter Support", "Mesh Line.001", "Mesh"), ("Segment Info", "SP - Segment Info.001", "Segment Info"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.012": ("GeometryNodeGroup", (978.55, -595.72), None, (("Custom Evaluation Points", "Sample Index.004", "Value"), ("Segment CP", "Reroute.001", "Output"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Index": ("GeometryNodeInputIndex", (-355.01, -387.59), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (596.59, -341.48), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (23.89, -852.28), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-335.99, -325.18), None, (("Value", "Domain Size.002", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1598.75, -73.82), None, (("Geometry", "Mesh to Points", "Points"), ("Geometry", "SP - Crop or Extend Curve.001", "Geometry"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Math.001": ("ShaderNodeMath", (-179.02, -280.4), None, (("Value", "Index", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (1033.73, -276.23), None, (("Radius", "Group Input", "Distance from Origin"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (-542.86, -240.69), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-451.69, 50.3), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (1283.89, -644.81), None, (("Mesh", "Group.012", "Meshed"), )),
            "Reroute": ("NodeReroute", (77.26, -428.0), None, (("Input", "Vector", "Vector"), )),
            "Reroute.001": ("NodeReroute", (-58.28, -49.12), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "SP - Crop or Extend Curve.001": ("GeometryNodeGroup", (1338.64, 30.5), None, (("Geometry", "Reroute.001", "Output"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (255.21, -581.81), None, (("Fallback Resolution", "Integer Math", "Value"), ("Segment CP", "Reroute.001", "Output"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (6.67, 389.5), None, (("Segment CP", "Reroute.001", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (775.05, -180.07), None, (("Geometry", "Group.003", "Points"), ("Index", "Index.001", "Index"), ("Value", "Group.003", "Parameter"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1232.45, -342.28), None, (("Geometry", "Mesh Circle", "Mesh"), ("Translation", "Reroute", "Output"), )),
            "Vector": ("FunctionNodeInputVector", (-242.44, -490.92), None, ()),
        }