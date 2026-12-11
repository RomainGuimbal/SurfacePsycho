from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegemntSegmentNearestPoints import SPSegemntSegmentNearestPoints


class SPCurveCurveNearestPoints(CustomGeometryGroup):
    _name = "SP - Curve-Curve Nearest Points"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_curve_curve_nearest_points", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        curve_1 = tree.inputs.object("Curve 1", optional_label=True)
        segment = tree.inputs.integer("Segment", 5, structure_type="SINGLE", force_non_field=True)
        curve_2 = tree.inputs.object("Curve 2", optional_label=True)
        segment_1 = tree.inputs.integer("Segment", 5, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -6, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(curve_1).o.geometry}).props(width=253.88)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=segment).props(width=253.88)
        sp_rebuild_contour_control_geom_1 = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(curve_2).o.geometry}).props(width=253.88)
        sp_isolate_segment_from_flat_list_1 = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom_1, Segment=segment_1).props(width=253.88)
        position = g.Position()
        reroute = g.Reroute(input=sp_isolate_segment_from_flat_list_1.o.segment_info).props(width=19.0)
        reroute_1 = g.Reroute(input=sp_isolate_segment_from_flat_list_1.o.segment).props(width=19.0)
        sp_segemnt_segment_nearest_points = SPSegemntSegmentNearestPoints(Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}, _named_links=[("Geometry", sp_isolate_segment_from_flat_list.o.segment), ("Segment Info", sp_isolate_segment_from_flat_list.o.segment_info), ("Geometry", reroute_1), ("Segment Info", reroute)]).props(width=240.0)
        sample_index = (SPEvaluateSegment(**{"Segment CP": sp_isolate_segment_from_flat_list.o.segment, "Use Custom Evaluation Points": True, "Custom Evaluation Points": sp_segemnt_segment_nearest_points.o.factor_guess_1, "Segment Info": sp_isolate_segment_from_flat_list.o.segment_info}).props(width=273.94) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
        sample_index_1 = (SPEvaluateSegment(**{"Segment CP": reroute_1, "Use Custom Evaluation Points": True, "Custom Evaluation Points": sp_segemnt_segment_nearest_points.o.factor_guess_2, "Segment Info": reroute}).props(width=273.94) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
        mesh_line = g.MeshLine.end_points(2, sample_index, sample_index_1).props(hide=True)

        mesh_line >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-2423.9, -336.01), None, ()),
            "Group Output": ("NodeGroupOutput", (415.41, -469.38), None, (("Geometry", "Mesh Line.002", "Mesh"), )),
            "Group.001": ("GeometryNodeGroup", (-1796.45, -249.98), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (-1495.92, -263.16), None, (("Segment", "Group Input", "Segment"), ("Wires", "Group.001", "Prepared Wires"), )),
            "Group.003": ("GeometryNodeGroup", (-1823.27, -704.57), None, (("Target meshed Curve", "Object Info.001", "Geometry"), )),
            "Group.004": ("GeometryNodeGroup", (-1496.91, -697.8), None, (("Segment", "Group Input", "Segment#1"), ("Wires", "Group.003", "Prepared Wires"), )),
            "Group.007": ("GeometryNodeGroup", (-957.83, -471.89), None, (("Geometry", "Group.002", "Segment"), ("Geometry#1", "Reroute.010", "Output"), ("Iterations", "Group Input", "Iterations"), ("Segment Info", "Group.002", "Segment Info"), ("Segment Info#1", "Reroute", "Output"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.020": ("GeometryNodeGroup", (-463.01, -327.02), None, (("Custom Evaluation Points", "Group.007", "Factor Guess 1"), ("Segment CP", "Group.002", "Segment"), ("Segment Info", "Group.002", "Segment Info"), )),
            "Group.021": ("GeometryNodeGroup", (-463.01, -565.34), None, (("Custom Evaluation Points", "Group.007", "Factor Guess 2"), ("Segment CP", "Reroute.010", "Output"), ("Segment Info", "Reroute", "Output"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (219.49, -499.65), None, (("Offset", "Sample Index.001", "Value"), ("Start Location", "Sample Index", "Value"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-1972.15, -208.57), None, (("Object", "Group Input", "Curve 1"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (-1998.97, -663.16), None, (("Object", "Group Input", "Curve 2"), )),
            "Position": ("GeometryNodeInputPosition", (-123.69, -485.0), None, ()),
            "Reroute": ("NodeReroute", (-1077.42, -791.01), None, (("Input", "Group.004", "Segment Info"), )),
            "Reroute.010": ("NodeReroute", (-1066.8, -739.93), None, (("Input", "Group.004", "Segment"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (46.4, -472.28), None, (("Geometry", "Group.020", "Meshed"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (47.42, -530.77), None, (("Geometry", "Group.021", "Meshed"), ("Value", "Position", "Position"), )),
        }