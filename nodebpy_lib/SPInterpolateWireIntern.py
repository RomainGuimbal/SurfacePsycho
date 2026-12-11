from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPInterpolateWireIntern(CustomGeometryGroup):
    _name = "SP - Interpolate Wire [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_interpolate_wire_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire = tree.inputs.geometry("Wire")
        segment_index = tree.inputs.integer("Segment Index", 0)
        segment_count = tree.inputs.integer("Segment Count", 0)
        clamped = tree.inputs.boolean("Clamped", True)
        closed_wire = tree.inputs.boolean("Closed Wire", False)
        parametrization_method = tree.inputs.integer("Parametrization Method", 0, min_value=0, max_value=10)
        knot_method = tree.inputs.integer("Knot Method", 0, min_value=0, max_value=10, structure_type="SINGLE", force_non_field=True)
        overwrite_knot = tree.inputs.boolean("Overwrite Knot", True, structure_type="SINGLE", force_non_field=True)
        wire_1 = tree.outputs.geometry("Wire")

        for_each = g.ForEachGeometryElementZone(geometry=g.Points(segment_count).props(hide=True))
        geometry = for_each.generated_items.geometry(name="Geometry")
        sp_isolate_segment = SPIsolateSegment(Wire=wire, **{"Segment index": segment_index, "Segment Count": segment_count, "Closed Wire": closed_wire}, Segment=for_each.index).props(width=160.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Count": segment_count}, Clamped=clamped, **{"On Closed Wire": closed_wire, "Auto Knot Method": knot_method, "Overwrite Knot": overwrite_knot}).props(width=180.0)
        sp_interpolate_segment = SPInterpolateSegment(CP=sp_isolate_segment.o.segment, **{"Segment Info": sp_segment_info, "Parametrization Method": parametrization_method}).props(width=307.93)
        sp_interpolate_segment >> geometry.input
        with g.Frame():
            compare = g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1)
            (
                g.StoreNamedAttribute.point.boolean(geometry.output, name="Endpoints", value=compare)
                >> g.MergeByDistance(selection=compare, distance=0.000001)
                >> wire_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (204.3, -193.16), "Frame", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-161.09, 38.3), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (944.68, -107.3), None, (("Geometry", "Group.002", "Output"), )),
            "Frame": ("NodeFrame", (1094.29, -84.82), None, ()),
            "Group Input": ("NodeGroupInput", (-706.52, -200.25), None, ()),
            "Group Output": ("NodeGroupOutput", (1858.91, -181.31), None, (("Wire", "Merge by Distance", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (571.62, -159.52), None, (("CP", "SP - Isolate segment", "Segment"), ("Parametrization Method", "Group Input", "Parametrization Method"), ("Segment Info", "Group.003", "Segment Info"), )),
            "Group.003": ("GeometryNodeGroup", (310.26, -238.84), None, (("Auto Knot Method", "Group Input", "Knot Method"), ("Clamped", "Group Input", "Clamped"), ("On Closed Wire", "Group Input", "Closed Wire"), ("Overwrite Knot", "Group Input", "Overwrite Knot"), ("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Count", "Group Input", "Segment Count"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (559.61, -168.32), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Points": ("GeometryNodePoints", (-357.38, -60.33), None, (("Count", "Group Input", "Segment Count"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (81.3, -11.69), None, (("Closed Wire", "Group Input", "Closed Wire"), ("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Group Input", "Segment Count"), ("Segment index", "Group Input", "Segment Index"), ("Wire", "Group Input", "Wire"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (364.87, -50.06), "Frame", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Value", "Compare.001", "Result"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.39, -262.45), "Frame", ()),
        }