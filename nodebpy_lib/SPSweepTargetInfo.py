from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildSegment import SPRebuildSegment


class SPSweepTargetInfo(CustomGeometryGroup):
    _name = "SP - Sweep target info"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_loft_target_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        object = tree.inputs.object("Object", optional_label=True)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        is_target_present = tree.outputs.boolean("Is Target Present")
        segment_1 = tree.outputs.geometry("Segment")
        segment_info = tree.outputs.bundle("Segment Info")
        transform = tree.outputs.matrix("Transform", description="Transformation matrix containing the location, rotation and scale of the object")
        location = tree.outputs.vector("Location")

        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        object_info_1 = g.ObjectInfo(object)
        (
            g.Compare(a=object_info_1.o.scale, b=(0.0, 0.0, 0.0), operation="NOT_EQUAL", data_type="VECTOR", mode="ELEMENT")
            >> is_target_present
        )
        sp_rebuild_segment = SPRebuildSegment(**{"Meshed Geom": object_info_1.o.geometry}, Segment=segment).props(width=208.33, warning_propagation="ERRORS")

        sp_rebuild_segment >> segment_1
        sp_rebuild_segment.o.segment_info >> segment_info
        object_info >> transform
        object_info.o.location >> location

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (607.31, 415.73), None, (("A", "Object Info.007", "Scale"), )),
            "Group": ("GeometryNodeGroup", (354.15, 149.21), None, (("Meshed Geom", "Object Info.007", "Geometry"), ("Segment", "Group Input", "Segment"), )),
            "Group Input": ("NodeGroupInput", (-188.48, -1.49), None, ()),
            "Group Output": ("NodeGroupOutput", (1025.94, 179.57), None, (("Is Target Present", "Compare.002", "Result"), ("Location", "Object Info.003", "Location"), ("Segment", "Group", "Segment"), ("Segment Info", "Group", "Segment Info"), ("Transform", "Object Info.003", "Transform"), )),
            "Object Info.003": ("GeometryNodeObjectInfo", (413.37, -153.01), None, (("Object", "Group Input", "Object"), )),
            "Object Info.007": ("GeometryNodeObjectInfo", (85.91, 351.34), None, (("Object", "Group Input", "Object"), )),
        }