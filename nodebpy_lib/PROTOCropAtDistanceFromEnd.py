from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropAtDistanceFromPoint import SPCropAtDistanceFromPoint
from nodebpy_lib.SPCropOrExtendCurve import SPCropOrExtendCurve
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOCropAtDistanceFromEnd(CustomGeometryGroup):
    _name = "PROTO Crop at distance from end"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.proto_crop_at_distance_from_end", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        distance_from_origin = tree.inputs.float("Distance from Origin", 0.5, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=(geometry >> g.MeshToCurve() >> g.CurveToMesh()).o.mesh).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute, g.Position())
        sp_crop_at_distance_from_point = SPCropAtDistanceFromPoint(**{"Parameter Support": g.MeshLine(1).props(hide=True)}, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": 0.07}, Origin=sample_index, **{"Distance from Origin": distance_from_origin}, CP=reroute, **{"Segment Info": SPSegmentInfo(**{"Segment CP": reroute, "Fallback Resolution": 0}).props(width=210.0)}).props(width=283.83)
        sample_index_1 = (
            sp_crop_at_distance_from_point
            >> g.SampleIndex.point.float(value=sp_crop_at_distance_from_point.o.parameter)
        )
        sp_curve_meshing = SPCurveMeshing(Geometry=SPCropOrExtendCurve(Geometry=reroute, **{"End 1": 1.0 - sample_index_1}), **{"Control Polygon": True}, Scale=1.0)
        transform_geometry = g.TransformGeometry(geometry=g.MeshCircle(radius=distance_from_origin, vertices=64), translation=sample_index).props(width=140.0)
        join_geometry = g.JoinGeometry((sp_curve_meshing, transform_geometry))
        _vector = g.Vector((-0.3, 0.0, 0.0))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-252.16, 61.6), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-675.58, -10.82), None, ()),
            "Group Output": ("NodeGroupOutput", (1780.98, -77.24), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (290.43, -72.23), None, (("CP", "Reroute.001", "Output"), ("Distance from Origin", "Group Input", "Distance from Origin"), ("Iterations", "Group Input", "Iterations"), ("Origin", "Sample Index", "Value"), ("Parameter Support", "Mesh Line", "Mesh"), ("Segment Info", "Group.004", "Segment Info"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.004": ("GeometryNodeGroup", (36.97, -474.21), None, (("Segment CP", "Reroute.001", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1598.75, -73.82), None, (("Geometry", "SP - Crop or Extend Curve.001", "Geometry"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Math": ("ShaderNodeMath", (902.65, -46.19), None, (("Value#1", "Sample Index.004", "Value"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (973.29, -328.07), None, (("Radius", "Group Input", "Distance from Origin"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (53.47, -102.76), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-451.69, 50.3), None, (("Mesh", "Group Input", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (-408.18, -572.57), None, ()),
            "Reroute.001": ("NodeReroute", (-58.28, -49.12), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "SP - Crop or Extend Curve": ("GeometryNodeGroup", (1117.69, 59.8), None, (("End 1", "Math", "Value"), ("Geometry", "Reroute.001", "Output"), )),
            "SP - Crop or Extend Curve.001": ("GeometryNodeGroup", (1338.64, 30.5), None, (("Geometry", "SP - Crop or Extend Curve", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-242.78, -428.99), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (665.66, -99.95), None, (("Geometry", "Group.003", "Points"), ("Value", "Group.003", "Parameter"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1172.01, -394.12), None, (("Geometry", "Mesh Circle", "Mesh"), ("Translation", "Sample Index", "Value"), )),
            "Vector": ("FunctionNodeInputVector", (-347.49, -297.3), None, ()),
        }