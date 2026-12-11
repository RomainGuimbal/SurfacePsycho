from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildSegment import SPRebuildSegment
from nodebpy_lib.SPSegmentType import SPSegmentType


class SPLoftTargetInfo(CustomGeometryGroup):
    _name = "SP - Loft target info"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_loft_target_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        object = tree.inputs.object("Object", optional_label=True)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        is_target_present = tree.outputs.boolean("Is Target Present")
        geometry = tree.outputs.geometry("Geometry")
        p_count = tree.outputs.integer("P Count")

        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        (
            g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="NOT_EQUAL", data_type="VECTOR", mode="ELEMENT")
            >> is_target_present
        )
        sp_rebuild_segment = SPRebuildSegment(**{"Object Transform": object_info.o.transform, "Meshed Geom": object_info.o.geometry}, Segment=segment).props(width=208.33, warning_propagation="ERRORS")
        domain_size = g.DomainSize(sp_rebuild_segment.o.segment).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        compare = g.Compare.integer.not_equal(SPSegmentType(**{"Segment CP": sp_rebuild_segment.o.segment}).o.segment_type, 0)
        _warning = g.Warning(show=compare, message="Only Bezier segments are supported").props(width=232.92)

        sp_rebuild_segment >> geometry
        domain_size >> p_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (909.94, -116.74), None, (("A", "SP - Segment Type", "Segment Type"), )),
            "Compare.002": ("FunctionNodeCompare", (881.39, 415.73), None, (("A", "Object Info.007", "Scale"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (714.67, 79.32), None, (("Geometry", "Group", "Segment"), )),
            "Group": ("GeometryNodeGroup", (354.15, 149.21), None, (("Meshed Geom", "Object Info.007", "Geometry"), ("Object Transform", "Object Info.007", "Transform"), ("Segment", "Group Input", "Segment"), )),
            "Group Input": ("NodeGroupInput", (-188.48, -1.49), None, ()),
            "Group Output": ("NodeGroupOutput", (1300.01, 179.57), None, (("Geometry", "Group", "Segment"), ("Is Target Present", "Compare.002", "Result"), ("P Count", "Domain Size", "Point Count"), )),
            "Object Info.007": ("GeometryNodeObjectInfo", (85.91, 351.34), None, (("Object", "Group Input", "Object"), )),
            "SP - Segment Type": ("GeometryNodeGroup", (722.24, -59.59), None, (("Segment CP", "Group", "Segment"), )),
            "Warning": ("GeometryNodeWarning", (1075.86, -133.97), None, (("Show", "Compare", "Result"), )),
        }