from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropSegmentAtIntersectionUnilateral import SPCropSegmentAtIntersectionUnilateral
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SP2DTrimSegmentWithSegment(CustomGeometryGroup):
    _name = "SP - 2D Trim Segment with Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_trim_curve_with_curve", "show_modifier_manage_panel": False, "is_modifier": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        cutter = tree.inputs.object("Cutter", optional_label=True)
        cutter_segment = tree.inputs.integer("Cutter Segment", 0, structure_type="SINGLE", force_non_field=True)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -6, min_value=-15, max_value=20)
        switch_side = tree.inputs.boolean("Switch Side", False)
        max_iteration = tree.inputs.integer("Max Iteration", 10, min_value=0)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(cutter).o.geometry}).props(width=303.84)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=cutter_segment).props(width=303.84)
        sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=200.0)
        with g.Frame("Flatten"):
            transform_geometry = (sp_isolate_segment_from_flat_list >> g.TransformGeometry(scale=(1.0, 1.0, 0.0))).props(width=140.0, hide=True, hide_inputs=["Mode", "Translation", "Rotation", "Scale", "Transform"])
            transform_geometry_1 = (sp_prepare_wire >> g.TransformGeometry(scale=(1.0, 1.0, 0.0))).props(width=140.0, hide=True, hide_inputs=["Mode", "Translation", "Rotation", "Scale", "Transform"])
        sp_isolate_segment = SPIsolateSegment(Wire=transform_geometry_1, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": True}, Segment=segment).props(width=230.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed}).props(width=230.0)
        sp_crop_segment_at_intersection_unilateral = SPCropSegmentAtIntersectionUnilateral(Cutter=transform_geometry, **{"Cutter Segment Info": sp_isolate_segment_from_flat_list.o.segment_info}, Cutted=sp_isolate_segment.o.segment, **{"Cutted Segment Info": sp_segment_info, "Tolerance Exponent": tolerance_exponent, "Max Iteration": max_iteration, "Switch Side": switch_side}).props(width=320.0)
        join_geometry = g.JoinGeometry((sp_isolate_segment.o.inverted, sp_crop_segment_at_intersection_unilateral.o.cutted))
        (
            sp_crop_segment_at_intersection_unilateral.o.intersects_in_range.switch.geometry(geometry, g.MergeByDistance(geometry=join_geometry, distance=0.00001))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.010": ("NodeFrame", (2836.59, -200.29), None, ()),
            "Group": ("GeometryNodeGroup", (4128.98, -319.74), None, (("Cutted", "Group.009", "Segment"), ("Cutted Segment Info", "Group.010", "Segment Info"), ("Cutter", "Transform Geometry", "Geometry"), ("Cutter Segment Info", "Group.007", "Segment Info"), ("Max Iteration", "Group Input", "Max Iteration"), ("Switch Side", "Group Input", "Switch Side"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group Input": ("NodeGroupInput", (1538.25, -370.55), None, ()),
            "Group Output": ("NodeGroupOutput", (5244.48, -378.89), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1988.43, -171.44), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (2445.77, -179.57), None, (("Segment", "Group Input", "Cutter Segment"), ("Wires", "Group.006", "Prepared Wires"), )),
            "Group.009": ("GeometryNodeGroup", (3264.4, -611.5), None, (("Segment", "Group Input", "Segment"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "Transform Geometry.001", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (3673.67, -867.55), None, (("Clamped", "SP - Prepare Wire", "Clamped"), ("On Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment CP", "Group.009", "Segment"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (4655.37, -643.93), None, (("Geometry", "Group", "Cutted"), ("Geometry", "Group.009", "Inverted"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (4828.49, -627.82), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (1831.65, -174.01), None, (("Object", "Group Input", "Cutter"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (2412.49, -938.84), None, (("Wire", "Group Input", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (5072.62, -382.17), None, (("False", "Group Input", "Geometry"), ("Switch", "Group", "Intersects In Range"), ("True", "Merge by Distance", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (30.31, -40.18), "Frame.010", (("Geometry", "Group.007", "Segment"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (30.87, -73.85), "Frame.010", (("Geometry", "SP - Prepare Wire", "Wire"), )),
        }