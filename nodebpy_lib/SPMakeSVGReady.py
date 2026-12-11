from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPMakeSegmentSVGReady import SPMakeSegmentSVGReady
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPMakeSVGReady(CustomGeometryGroup):
    _name = "SP - Make SVG Ready"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_make_svg_ready", "show_modifier_manage_panel": False, "is_modifier": True, "is_mode_edit": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        bezier_reduction_method = tree.inputs.menu("Bezier Reduction Method", "Accurate", optional_label=True)
        rebuild_resolution = tree.inputs.integer("Rebuild Resolution", 16, description="For Curves with not exact Bezier representation", min_value=1)
        geometry_1 = tree.outputs.geometry("Geometry")

        mesh_island = g.MeshIsland()
        points = g.Points(g.SampleIndex.point.integer(geometry, mesh_island.o.island_count).props(hide=True)).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        separate_geometry = g.SeparateGeometry.point(geometry, g.Compare.integer.equal(mesh_island.o.island_index, for_each.index).props(hide=True))
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=180.0)
        for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire.o.segment_count).props(hide=True))
        geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
        reroute = g.Reroute(input=sp_prepare_wire.o.is_closed).props(width=19.0)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": reroute}, Segment=for_each_1.index).props(width=239.13)
        reroute_1 = g.Reroute(input=sp_prepare_wire.o.segment_count).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Fallback Resolution": g.Reroute(input=rebuild_resolution).props(width=19.0), "Segment Count": reroute_1, "On Closed Wire": reroute}).props(width=160.0)
        sp_make_segment_svg_ready = SPMakeSegmentSVGReady(CP=sp_isolate_segment.o.segment, **{"Wire Segment Count": reroute_1, "Bezier Reduction Method": bezier_reduction_method, "Segment Info": sp_segment_info}).props(width=250.63)
        sp_make_segment_svg_ready >> geometry_3.input
        store_named_attribute = g.StoreNamedAttribute.point.boolean(geometry_3.output, g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), "Endpoints", True).props(width=140.0)
        merge_by_distance = g.MergeByDistance(geometry=store_named_attribute, selection=g.NamedAttribute.boolean("Endpoints").o.attribute, distance=0.0000001)
        merge_by_distance >> geometry_2.input
        (
            SPPassTrough(Geom=geometry_2.output, All=g.Reroute(input=g.Reroute(input=geometry).props(width=19.0).o.output).props(width=19.0)).props(width=160.0)
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(sp_make_segment_svg_ready, "Output")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.006": ("FunctionNodeCompare", (1775.54, -891.9), None, (("A", "Vertex Neighbors.002", "Vertex Count"), )),
            "Compare.007": ("FunctionNodeCompare", (-618.57, -595.0), None, (("A", "Mesh Island", "Island Index"), ("B", "For Each Geometry Element Input.001", "Index"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-827.89, -631.48), None, (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (411.56, -698.82), None, (("Geometry", "Points.002", "Points"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (2319.32, -676.32), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (1644.51, -670.18), None, (("Geometry", "Group.002", "Output"), )),
            "Group": ("GeometryNodeGroup", (-165.55, -551.99), None, (("Wire", "Separate Geometry", "Selection"), )),
            "Group Input": ("NodeGroupInput", (-1603.77, -824.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2998.83, -686.94), None, (("Geometry", "Group.028", "Geom"), )),
            "Group.002": ("GeometryNodeGroup", (1246.69, -714.12), None, (("Bezier Reduction Method", "Group Input", "Bezier Reduction Method"), ("CP", "Group.011", "Segment"), ("Segment Info", "Group.015", "Segment Info"), ("Wire Segment Count", "Reroute.004", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (761.45, -547.34), None, (("Closed Wire", "Reroute.002", "Output"), ("Segment", "For Each Geometry Element Input.002", "Index"), ("Segment Count", "Group", "Segment Count"), ("Segment index", "Group", "Segment Index"), ("Wire", "Group", "Wire"), )),
            "Group.015": ("GeometryNodeGroup", (1059.85, -896.34), None, (("Fallback Resolution", "Reroute.005", "Output"), ("On Closed Wire", "Reroute.002", "Output"), ("Segment CP", "Group.011", "Segment"), ("Segment Count", "Reroute.004", "Output"), )),
            "Group.028": ("GeometryNodeGroup", (2654.12, -599.13), None, (("All", "Reroute.003", "Output"), ("Geom", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2131.82, -703.87), None, (("Geometry", "Store Named Attribute.003", "Geometry"), ("Selection", "Named Attribute.002", "Attribute"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-1211.42, -556.2), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (1972.83, -916.73), None, ()),
            "Points.001": ("GeometryNodePoints", (-1026.64, -683.45), None, (("Count", "Sample Index.005", "Value"), )),
            "Points.002": ("GeometryNodePoints", (202.53, -706.21), None, (("Count", "Group", "Segment Count"), )),
            "Reroute.001": ("NodeReroute", (-1270.87, -467.71), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (687.95, -897.22), None, (("Input", "Group", "Is Closed"), )),
            "Reroute.003": ("NodeReroute", (2029.35, -467.71), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.004": ("NodeReroute", (482.99, -974.71), None, (("Input", "Group", "Segment Count"), )),
            "Reroute.005": ("NodeReroute", (376.41, -941.74), None, (("Input", "Group Input", "Rebuild Resolution"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-1029.47, -646.67), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Mesh Island", "Island Count"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-372.2, -646.83), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare.007", "Result"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1945.41, -673.0), None, (("Geometry", "For Each Geometry Element Output.002", "Geometry#1"), ("Selection", "Compare.006", "Result"), )),
            "Vertex Neighbors.002": ("GeometryNodeInputMeshVertexNeighbors", (1612.71, -962.03), None, ()),
            "Viewer": ("GeometryNodeViewer", (1583.25, -563.4), None, (("Output", "Group.002", "Output"), )),
        }