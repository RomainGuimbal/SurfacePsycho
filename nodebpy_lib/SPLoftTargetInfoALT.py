from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildSegment import SPRebuildSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPLoftTargetInfoALT(CustomGeometryGroup):
    _name = "SP - Loft target info ALT"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_loft_target_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        object = tree.inputs.object("Object", optional_label=True)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        is_target_present = tree.outputs.boolean("Is Target Present")
        geometry = tree.outputs.geometry("Geometry")
        segment_info = tree.outputs.bundle("Segment Info")

        object_info = g.ObjectInfo(object).props(hide=True)
        (
            g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="NOT_EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            >> is_target_present
        )
        sp_rebuild_segment = SPRebuildSegment(**{"Meshed Geom": object_info.o.geometry}, Segment=segment).props(width=208.33, warning_propagation="ERRORS")
        (
            SPSegmentInfo(**{"Segment CP": sp_rebuild_segment.o.segment}).props(width=180.0)
            >> segment_info
        )

        sp_rebuild_segment >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (787.64, 211.83), None, (("A", "Object Info.007", "Scale"), )),
            "Group": ("GeometryNodeGroup", (354.15, 149.21), None, (("Meshed Geom", "Object Info.007", "Geometry"), ("Segment", "Group Input", "Segment"), )),
            "Group Input": ("NodeGroupInput", (-127.06, -1.49), None, ()),
            "Group Output": ("NodeGroupOutput", (1033.6, 172.91), None, (("Geometry", "Group", "Segment"), ("Is Target Present", "Compare.002", "Result"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Object Info.007": ("GeometryNodeObjectInfo", (143.92, 235.29), None, (("Object", "Group Input", "Object"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (714.8, 65.05), None, (("Segment CP", "Group", "Segment"), )),
        }