from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildSegment import SPRebuildSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment


class SPBezierSegmentThroughSegment(CustomGeometryGroup):
    _name = "SP - Bezier Segment Through Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        self_segment = tree.inputs.integer("Self Segment", 0, structure_type="SINGLE", force_non_field=True)
        target = tree.inputs.object("Target", optional_label=True)
        target_segment = tree.inputs.integer("Target Segment", 0)
        target_parameter = tree.inputs.float("Target Parameter", 0.5, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Target point"):
            object_info = g.ObjectInfo(object=target, transform_space="RELATIVE")
            sp_rebuild_segment = SPRebuildSegment(**{"Object Transform": object_info.o.transform, "Meshed Geom": object_info.o.geometry}, Segment=target_segment).props(width=208.33, warning_propagation="ERRORS")
            sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_rebuild_segment.o.segment, "Fallback Resolution": 0}).props(width=208.33, warning_propagation="ERRORS")
            sample_index = (
                SPEvaluateSegment(**{"Segment CP": sp_rebuild_segment.o.segment, "Use Custom Evaluation Points": True, "Custom Evaluation Points": target_parameter, "Segment Info": sp_segment_info}).props(width=208.33, warning_propagation="ERRORS")
                >> g.SampleIndex.point.vector(value=g.Position())
            )
        compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
        split_to_instances = (
            (g.MeshToCurve(geometry).props(hide=True) >> g.CurveToMesh()).props(hide=True)
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=split_to_instances, Segment=self_segment)
        domain_size = g.DomainSize(sp_isolate_segment_from_flat_list.o.segment).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=sp_isolate_segment_from_flat_list.o.segment).props(width=208.33, warning_propagation="ERRORS")
        switch = g.Switch.geometry((domain_size.o.point_count % 2).props(hide=True), sp_raise_degree_bezier_segment, sp_isolate_segment_from_flat_list.o.segment)
        domain_size_1 = g.DomainSize(switch).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": switch, "Fallback Resolution": (domain_size_1.o.point_count - 1).props(hide=True)}).props(width=208.33, warning_propagation="ERRORS")
        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": switch, "Custom Evaluation Points": 0.5, "Segment Info": sp_segment_info_1}).props(width=208.33, warning_propagation="ERRORS")
        integer_math = domain_size_1.o.point_count // 2
        map_range = g.MapRange.float(abs(integer_math - g.Index()), from_max=integer_math, to_min=1.0, to_max=0.0, clamp=False)
        sample_index_1 = g.SampleIndex.point.vector(sp_evaluate_segment, g.Position(), integer_math).props(hide=True)
        set_position = (
            g.Reroute(input=sp_evaluate_segment.o.meshed).props(width=19.0)
            >> g.SetPosition(offset=(sample_index.o.value - sample_index_1) * map_range.o.result)
        )
        sp_interpolate_segment = SPInterpolateSegment(CP=set_position, **{"Segment Info": sp_segment_info_1}).props(width=208.33, warning_propagation="ERRORS")
        merge_by_distance = g.MergeByDistance(geometry=g.JoinGeometry((sp_interpolate_segment, sp_isolate_segment_from_flat_list.o.inverted)), distance=0.0001)
        compare.o.result.switch.geometry(merge_by_distance, geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (3493.32, 515.88), None, (("A", "Object Info", "Scale"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-308.69, -183.44), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (332.5, -327.38), None, (("Geometry", "SP - Isolate Segment from Flat List", "Segment"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (936.28, -284.21), None, (("Geometry", "Switch", "Output"), )),
            "Frame": ("NodeFrame", (-178.41, 725.86), None, ()),
            "Group": ("GeometryNodeGroup", (287.84, -99.73), "Frame", (("Meshed Geom", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), ("Segment", "Group Input", "Target Segment"), )),
            "Group Input": ("NodeGroupInput", (-825.15, 8.86), None, ()),
            "Group Output": ("NodeGroupOutput", (4646.15, -127.89), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (971.8, -39.47), "Frame", (("Custom Evaluation Points", "Group Input", "Target Parameter"), ("Segment CP", "Group", "Segment"), ("Segment Info", "Group.002", "Segment Info"), )),
            "Group.002": ("GeometryNodeGroup", (606.54, -188.43), "Frame", (("Segment CP", "Group", "Segment"), )),
            "Group.003": ("GeometryNodeGroup", (1615.37, -240.46), None, (("Segment CP", "Switch", "Output"), ("Segment Info", "Group.004", "Segment Info"), )),
            "Group.004": ("GeometryNodeGroup", (1352.83, -398.22), None, (("Fallback Resolution", "Integer Math", "Value"), ("Segment CP", "Switch", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (3558.78, -239.74), None, (("CP", "Set Position", "Geometry"), ("Segment Info", "Group.004", "Segment Info"), )),
            "Group.006": ("GeometryNodeGroup", (353.86, -59.49), None, (("Geometry", "SP - Isolate Segment from Flat List", "Segment"), )),
            "Index": ("GeometryNodeInputIndex", (1993.62, 27.16), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1099.42, -543.62), None, (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1672.77, -46.75), None, (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (2173.43, 163.22), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Index", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (2337.93, 135.43), None, (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (361.02, -369.19), None, (("Value", "Domain Size", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3915.79, -385.71), None, (("Geometry", "Group.005", "Output"), ("Geometry", "SP - Isolate Segment from Flat List", "Inverted"), )),
            "Map Range": ("ShaderNodeMapRange", (2557.94, 141.72), None, (("From Max", "Integer Math.001", "Value"), ("Value", "Integer Math.003", "Value"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (4094.55, -369.03), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-308.73, -278.33), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-310.86, -137.06), None, (("Mesh", "Group Input", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (30.23, -35.78), "Frame", (("Object", "Group Input", "Target"), )),
            "Position": ("GeometryNodeInputPosition", (1062.33, -267.01), "Frame", ()),
            "Position.001": ("GeometryNodeInputPosition", (1931.58, -378.36), None, ()),
            "Reroute": ("NodeReroute", (2423.05, -201.79), None, (("Input", "Group.003", "Meshed"), )),
            "SP - Isolate Segment from Flat List": ("GeometryNodeGroup", (53.66, -143.37), None, (("Segment", "Group Input", "Self Segment"), ("Wires", "Split to Instances", "Instances"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1283.0, -84.69), "Frame", (("Geometry", "Group.001", "Meshed"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (2140.96, -355.42), None, (("Geometry", "Group.003", "Meshed"), ("Index", "Integer Math.001", "Value"), ("Value", "Position.001", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (3275.19, -145.65), None, (("Geometry", "Reroute", "Output"), ("Offset", "Vector Math.001", "Vector"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-123.48, -154.1), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Switch": ("GeometryNodeSwitch", (713.02, -294.75), None, (("False", "Group.006", "Geometry"), ("Switch", "Integer Math.004", "Value"), ("True", "SP - Isolate Segment from Flat List", "Segment"), )),
            "Switch.001": ("GeometryNodeSwitch", (4312.03, -23.54), None, (("False", "Merge by Distance", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Group Input", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (2598.15, -244.46), None, (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (3080.68, -209.98), None, (("Scale", "Map Range", "Result"), ("Vector", "Vector Math", "Vector"), )),
        }