from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCoonPatchIntern import SPCoonPatchIntern
from nodebpy_lib.SPCopySegment import SPCopySegment
from nodebpy_lib.SPOrder4SegmentsHeadToTail import SPOrder4SegmentsHeadToTail
from nodebpy_lib.SPPassTrough import SPPassTrough


class SPSquareFill(CustomGeometryGroup):
    _name = "SP - Square Fill"
    _color_tag = "GEOMETRY"
    _tree_properties = {"is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        selection_overlay = tree.inputs.boolean("Selection Overlay", False, structure_type="SINGLE", force_non_field=True)
        target_1 = tree.inputs.object("Target 1", optional_label=True)
        target_segment_1 = tree.inputs.integer("Target Segment 1", 0)
        target_2 = tree.inputs.object("Target 2", optional_label=True)
        target_segment_2 = tree.inputs.integer("Target Segment 2", 0)
        target_3 = tree.inputs.object("Target 3", optional_label=True)
        target_segment_3 = tree.inputs.integer("Target Segment 3", 0)
        target_4 = tree.inputs.object("Target 4", optional_label=True)
        target_segment_4 = tree.inputs.integer("Target Segment 4", 0)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=target_1, transform_space="RELATIVE").props(hide=True)
        object_info_1 = g.ObjectInfo(object=target_2, transform_space="RELATIVE").props(hide=True)
        object_info_2 = g.ObjectInfo(object=target_3, transform_space="RELATIVE").props(hide=True)
        object_info_3 = g.ObjectInfo(object=target_4, transform_space="RELATIVE").props(hide=True)
        with g.Frame("Skip"):
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            compare_1 = g.Compare(a=object_info_1.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            compare_2 = g.Compare(a=object_info_2.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            compare_3 = g.Compare(a=object_info_3.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            boolean_math = compare.o.result & compare_1 & (compare_2.o.result & compare_3)
        sp_copy_segment = SPCopySegment(**{"Target Transform": object_info.o.transform, "Meshed Geom": object_info.o.geometry}, Auto=False, **{"Target Segment": target_segment_1}).props(width=227.7)
        with g.Frame("auto ?"):
            _index_of_nearest = g.IndexOfNearest()
            named_attribute = g.NamedAttribute.integer("segment_id")
            reroute = g.Reroute(input=object_info.o.geometry).props(width=19.0)
            capture = g.CaptureAttribute.point(geometry=reroute)
            capture.items.integer(named_attribute.o.attribute, "Index")
            sample_nearest = g.SampleNearest.edge(reroute, g.SampleIndex.point.vector(sp_copy_segment.o.segment_cp, g.Position()))
            _sample_index = g.SampleIndex.edge.integer(reroute, named_attribute.o.attribute, sample_nearest)
        sp_copy_segment_1 = SPCopySegment(**{"Target Transform": object_info_1.o.transform, "Meshed Geom": object_info_1.o.geometry}, Auto=False, **{"Target Segment": target_segment_2}).props(width=227.7, warning_propagation="ERRORS")
        sp_copy_segment_2 = SPCopySegment(**{"Target Transform": object_info_2.o.transform, "Meshed Geom": object_info_2.o.geometry}, Auto=False, **{"Target Segment": target_segment_3}).props(width=227.7)
        sp_copy_segment_3 = SPCopySegment(**{"Target Transform": object_info_3.o.transform, "Meshed Geom": object_info_3.o.geometry}, Auto=False, **{"Target Segment": target_segment_4}).props(width=227.7)
        sp_order_4_segments_head_to_tail = SPOrder4SegmentsHeadToTail(**{"Side 0": sp_copy_segment.o.segment_cp, "Side 1": sp_copy_segment_1.o.segment_cp, "Side 2": sp_copy_segment_2.o.segment_cp, "Side 3": sp_copy_segment_3.o.segment_cp}).props(width=276.1)
        join_geometry = g.JoinGeometry((sp_copy_segment.o.overlays, sp_copy_segment_1.o.overlays, sp_copy_segment_2.o.overlays, sp_copy_segment_3.o.overlays))
        sp_coon_patch_intern = SPCoonPatchIntern(**{"Segment 1": sp_order_4_segments_head_to_tail.o.side_0, "Segment 2": sp_order_4_segments_head_to_tail.o.side_1, "Segment 3": sp_order_4_segments_head_to_tail.o.side_2, "Segment 4": sp_order_4_segments_head_to_tail.o.side_3}).props(width=227.7)
        sp_pass_trough = SPPassTrough(Geom=sp_coon_patch_intern, All=geometry, **{"Skip Condition": boolean_math}).props(width=160.0)
        (
            selection_overlay.switch.geometry(sp_pass_trough, g.JoinGeometry((sp_pass_trough, g.GeometryToInstance(join_geometry))))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (201.91, -35.98), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (201.91, -182.21), "Frame", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (361.47, -102.83), "Frame", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (390.78, -36.22), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Index", "Named Attribute", "Attribute"), )),
            "Compare": ("FunctionNodeCompare", (30.01, -67.28), "Frame", (("A", "Object Info", "Scale"), )),
            "Compare.001": ("FunctionNodeCompare", (30.01, -130.5), "Frame", (("A", "Object Info.001", "Scale"), )),
            "Compare.002": ("FunctionNodeCompare", (30.01, -193.72), "Frame", (("A", "Object Info.002", "Scale"), )),
            "Compare.003": ("FunctionNodeCompare", (30.01, -256.95), "Frame", (("A", "Object Info.003", "Scale"), )),
            "Frame": ("NodeFrame", (2361.71, 209.15), None, ()),
            "Frame.001": ("NodeFrame", (1822.24, 987.92), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (2561.92, -691.37), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (934.66, -153.96), None, ()),
            "Group Output": ("NodeGroupOutput", (4043.47, -188.7), None, (("Geometry", "Switch", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (2391.45, -327.09), None, (("Side 0", "SP - Copy Curve or FlatPatch.002", "Segment CP"), ("Side 1", "SP - Copy Curve or FlatPatch.004", "Segment CP"), ("Side 2", "SP - Copy Curve or FlatPatch.005", "Segment CP"), ("Side 3", "SP - Copy Curve or FlatPatch.006", "Segment CP"), )),
            "Index of Nearest": ("GeometryNodeIndexOfNearest", (568.42, -89.22), "Frame.001", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2390.64, -703.61), None, (("Geometry", "SP - Copy Curve or FlatPatch.002", "Overlays"), ("Geometry", "SP - Copy Curve or FlatPatch.004", "Overlays"), ("Geometry", "SP - Copy Curve or FlatPatch.005", "Overlays"), ("Geometry", "SP - Copy Curve or FlatPatch.006", "Overlays"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (3421.65, -378.48), None, (("Geometry", "Geometry to Instance", "Instances"), ("Geometry", "SP - Pass Trough", "Geom"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (29.99, -128.89), "Frame.001", ()),
            "Object Info": ("GeometryNodeObjectInfo", (1346.88, 154.51), None, (("Object", "Group Input", "Target 1"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (1346.88, 83.17), None, (("Object", "Group Input", "Target 2"), )),
            "Object Info.002": ("GeometryNodeObjectInfo", (1346.88, 11.83), None, (("Object", "Group Input", "Target 3"), )),
            "Object Info.003": ("GeometryNodeObjectInfo", (1346.88, -59.51), None, (("Object", "Group Input", "Target 4"), )),
            "Position": ("GeometryNodeInputPosition", (61.74, -535.18), "Frame.001", ()),
            "Reroute.001": ("NodeReroute", (144.79, -410.01), "Frame.001", (("Input", "Object Info", "Geometry"), )),
            "SP - Copy Curve or FlatPatch.002": ("GeometryNodeGroup", (1742.22, -241.95), None, (("Meshed Geom", "Object Info", "Geometry"), ("Target Segment", "Group Input", "Target Segment 1"), ("Target Transform", "Object Info", "Transform"), )),
            "SP - Copy Curve or FlatPatch.003": ("GeometryNodeGroup", (2728.22, -318.13), None, (("Segment 1", "Group.006", "Side 0"), ("Segment 2", "Group.006", "Side 1"), ("Segment 3", "Group.006", "Side 2"), ("Segment 4", "Group.006", "Side 3"), )),
            "SP - Copy Curve or FlatPatch.004": ("GeometryNodeGroup", (1742.22, -505.65), None, (("Meshed Geom", "Object Info.001", "Geometry"), ("Target Segment", "Group Input", "Target Segment 2"), ("Target Transform", "Object Info.001", "Transform"), )),
            "SP - Copy Curve or FlatPatch.005": ("GeometryNodeGroup", (1742.22, -769.36), None, (("Meshed Geom", "Object Info.002", "Geometry"), ("Target Segment", "Group Input", "Target Segment 3"), ("Target Transform", "Object Info.002", "Transform"), )),
            "SP - Copy Curve or FlatPatch.006": ("GeometryNodeGroup", (1742.22, -1033.07), None, (("Meshed Geom", "Object Info.003", "Geometry"), ("Target Segment", "Group Input", "Target Segment 4"), ("Target Transform", "Object Info.003", "Transform"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (3251.41, -24.89), None, (("All", "Group Input", "Geometry"), ("Geom", "SP - Copy Curve or FlatPatch.003", "Geometry"), ("Skip Condition", "Boolean Math.002", "Boolean"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (601.0, -264.7), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Index", "Sample Nearest", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (231.18, -505.0), "Frame.001", (("Geometry", "SP - Copy Curve or FlatPatch.002", "Segment CP"), ("Value", "Position", "Position"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (395.52, -412.66), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Sample Position", "Sample Index.001", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (3806.47, -181.98), None, (("False", "SP - Pass Trough", "Geom"), ("Switch", "Group Input", "Selection Overlay"), ("True", "Join Geometry.001", "Geometry"), )),
        }