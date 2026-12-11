from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropAtDistanceFromPoint import SPCropAtDistanceFromPoint
from nodebpy_lib.SPCropOrExtendCurve import SPCropOrExtendCurve
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOCropAtDistanceFromEnd2(CustomGeometryGroup):
    _name = "PROTO Crop at distance from end 2"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.proto_crop_at_distance_from_end_002", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        distance_from_origin = tree.inputs.float("Distance from Origin", 0.5, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        mesh_circle = g.MeshCircle(radius=distance_from_origin, vertices=64)
        mesh_line = g.MeshLine(1).props(hide=True)
        reroute = g.Reroute(input=(geometry >> g.MeshToCurve() >> g.CurveToMesh()).o.mesh).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute, "Fallback Resolution": 0}).props(width=210.0)
        reroute_1 = g.Reroute(input=g.SampleIndex.point.vector(reroute, g.Position()).o.value).props(width=19.0)
        sp_crop_at_distance_from_point = SPCropAtDistanceFromPoint(**{"Parameter Support": mesh_line}, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": 0.07}, Origin=reroute_1, **{"Distance from Origin": distance_from_origin}, CP=reroute, **{"Segment Info": sp_segment_info}).props(width=283.83)
        sample_index = g.SampleIndex.point.vector(reroute, g.Position(), g.DomainSize(reroute).o.edge_count)
        sp_crop_at_distance_from_point_1 = SPCropAtDistanceFromPoint(**{"Parameter Support": mesh_line}, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": 0.89}, Origin=sample_index, **{"Distance from Origin": distance_from_origin}, CP=reroute, **{"Segment Info": sp_segment_info}).props(width=283.83)
        sample_index_1 = (
            sp_crop_at_distance_from_point
            >> g.SampleIndex.point.float(value=sp_crop_at_distance_from_point.o.parameter)
        )
        sample_index_2 = (
            sp_crop_at_distance_from_point_1
            >> g.SampleIndex.point.float(value=sp_crop_at_distance_from_point_1.o.parameter)
        )
        sp_crop_or_extend_curve = SPCropOrExtendCurve(Geometry=reroute, **{"End 1": 1.0 - sample_index_1, "End 2": sample_index_2})
        join_geometry = g.JoinGeometry((SPCurveMeshing(Geometry=sp_crop_or_extend_curve, **{"Control Polygon": True}, Scale=1.0), g.TransformGeometry(geometry=mesh_circle, translation=reroute_1).props(width=140.0), g.TransformGeometry(geometry=mesh_circle, translation=sample_index).props(width=140.0)))
        _vector = g.Vector((-0.3, 0.0, 0.0))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-252.16, 61.6), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-415.78, -814.67), None, (("Geometry", "Reroute.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-675.58, -10.82), None, ()),
            "Group Output": ("NodeGroupOutput", (1780.98, -77.24), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (290.43, -72.23), None, (("CP", "Reroute.001", "Output"), ("Distance from Origin", "Group Input", "Distance from Origin"), ("Iterations", "Group Input", "Iterations"), ("Origin", "Reroute", "Output"), ("Parameter Support", "Mesh Line", "Mesh"), ("Segment Info", "Group.005", "Segment Info"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.004": ("GeometryNodeGroup", (282.42, -568.84), None, (("CP", "Reroute.001", "Output"), ("Distance from Origin", "Group Input", "Distance from Origin"), ("Iterations", "Group Input", "Iterations"), ("Origin", "Sample Index.001", "Value"), ("Parameter Support", "Mesh Line", "Mesh"), ("Segment Info", "Group.005", "Segment Info"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.005": ("GeometryNodeGroup", (-6.4, 409.16), None, (("Segment CP", "Reroute.001", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1598.75, -73.82), None, (("Geometry", "SP - Crop or Extend Curve.001", "Geometry"), ("Geometry", "Transform Geometry", "Geometry"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (902.65, -46.19), None, (("Value#1", "Sample Index.004", "Value"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (973.29, -328.07), None, (("Radius", "Group Input", "Distance from Origin"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (53.47, -94.19), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-451.69, 50.3), None, (("Mesh", "Group Input", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (-397.64, -574.05), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (-221.19, -779.95), None, ()),
            "Reroute": ("NodeReroute", (77.26, -428.0), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.001": ("NodeReroute", (-58.28, -49.12), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "SP - Crop or Extend Curve": ("GeometryNodeGroup", (1117.69, 59.8), None, (("End 1", "Math", "Value"), ("End 2", "Sample Index.005", "Value"), ("Geometry", "Reroute.001", "Output"), )),
            "SP - Crop or Extend Curve.001": ("GeometryNodeGroup", (1338.64, 30.5), None, (("Geometry", "SP - Crop or Extend Curve", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-232.24, -430.47), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-47.84, -675.34), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Domain Size", "Edge Count"), ("Value", "Position.001", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (665.66, -99.95), None, (("Geometry", "Group.003", "Points"), ("Value", "Group.003", "Parameter"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (685.75, -519.12), None, (("Geometry", "Group.004", "Points"), ("Value", "Group.004", "Parameter"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1172.01, -394.12), None, (("Geometry", "Mesh Circle", "Mesh"), ("Translation", "Reroute", "Output"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (1179.96, -695.43), None, (("Geometry", "Mesh Circle", "Mesh"), ("Translation", "Sample Index.001", "Value"), )),
            "Vector": ("FunctionNodeInputVector", (-222.91, -278.7), None, ()),
        }