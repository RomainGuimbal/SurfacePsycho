from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRebuildSegmentFromSamples import SPRebuildSegmentFromSamples
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator


class SPResampleCurve(CustomGeometryGroup):
    _name = "SP - Resample Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_resample_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        degree = tree.inputs.integer("Degree", 3)
        _resolution = tree.inputs.integer("Resolution", 16, min_value=1)
        skip_straight = tree.inputs.boolean("Skip straight", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        closure_zone = g.ClosureZone()
        closure_zone.inputs.integer("Index")
        segment = closure_zone.inputs.geometry("Segment")
        segment_info = closure_zone.inputs.bundle("Segment Info")
        closure_zone.inputs.integer("Segment Count")
        geometry_2 = closure_zone.outputs.geometry("Geometry")
        mesh_island = g.MeshIsland()
        points = g.Points(g.SampleIndex.point.integer(geometry, mesh_island.o.island_count).props(hide=True)).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        index_of_first_point = for_each.main_items.integer(name="Index of first point")
        point_count = for_each.main_items.integer(name="Point Count")
        mesh = for_each.generated_items.geometry(name="Mesh")
        with g.Frame("Isolate wire"):
            separate_geometry = g.SeparateGeometry.point(geometry, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index).props(hide=True))
        domain_size = g.DomainSize(separate_geometry.o.selection).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=259.48)
        sp_rebuild_segment_from_samples = SPRebuildSegmentFromSamples(**{"Segment CVs": segment.output, "Wire Segment Count": sp_prepare_wire.o.segment_count, "New Degree": degree, "Segment Info": segment_info.output, "Skip straight": skip_straight}).props(width=320.52)
        sp_rebuild_segment_from_samples >> geometry_2.input
        sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": sp_prepare_wire}, Closure=closure_zone.closure).props(width=160.0)
        with g.Frame():
            merge_by_distance = (
                (sp_segment_iterator >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), name="Endpoints", value=True)).props(width=140.0)
                >> g.MergeByDistance(selection=g.NamedAttribute.boolean("Endpoints").o.attribute, mode="Connected", distance=0.0001)
            )
        sp_prepare_wire.o.index_of_first_point >> index_of_first_point.input
        domain_size >> point_count.input
        merge_by_distance >> mesh.input

        mesh.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (1381.8, -823.85), None, ()),
            "Closure Output": ("NodeClosureOutput", (2069.57, -826.03), None, (("Geometry", "Group.003", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (30.28, -40.29), "Frame.001", (("A", "For Each Geometry Element Input.001", "Index"), ("B", "Mesh Island.003", "Island Index"), )),
            "Compare.006": ("FunctionNodeCompare", (205.63, -249.12), "Frame.002", (("A", "Vertex Neighbors.002", "Vertex Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1073.37, -397.07), None, (("Geometry", "Separate Geometry.003", "Selection"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (495.66, -477.25), None, (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (3586.41, -507.34), None, (("Index of first point", "Group.004", "Index of first point"), ("Mesh", "Merge by Distance.001", "Geometry"), ("Point Count", "Domain Size", "Point Count"), )),
            "Frame.001": ("NodeFrame", (666.0, -389.82), None, ()),
            "Frame.002": ("NodeFrame", (2689.94, -672.88), None, ()),
            "Group Input.001": ("NodeGroupInput", (-12.73, -712.53), None, ()),
            "Group Output": ("NodeGroupOutput", (3781.06, -578.21), None, (("Geometry", "For Each Geometry Element Output.001", "Mesh"), )),
            "Group.003": ("GeometryNodeGroup", (1670.17, -841.06), None, (("New Degree", "Group Input.001", "Degree"), ("Segment CVs", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), ("Skip straight", "Group Input.001", "Skip straight"), ("Wire Segment Count", "Group.004", "Segment Count"), )),
            "Group.004": ("GeometryNodeGroup", (1056.27, -537.35), None, (("Wire", "Separate Geometry.003", "Selection"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (561.91, -61.08), "Frame.002", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Selection", "Named Attribute.002", "Attribute"), )),
            "Mesh Island.003": ("GeometryNodeInputMeshIsland", (158.67, -413.85), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (402.92, -273.94), "Frame.002", ()),
            "Points.003": ("GeometryNodePoints", (323.02, -574.11), None, (("Count", "Sample Index.003", "Value"), )),
            "SP - Segment Iterator": ("GeometryNodeGroup", (2313.31, -696.18), None, (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Group.004", "Wire"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (323.82, -523.49), None, (("Geometry", "Group Input.001", "Geometry"), ("Value", "Mesh Island.003", "Island Count"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (42.22, -174.67), "Frame.001", (("Geometry", "Group Input.001", "Geometry"), ("Selection", "Compare.004", "Result"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (375.49, -30.21), "Frame.002", (("Geometry", "SP - Segment Iterator", "Geometry"), ("Selection", "Compare.006", "Result"), )),
            "Vertex Neighbors.002": ("GeometryNodeInputMeshVertexNeighbors", (30.26, -277.65), "Frame.002", ()),
        }