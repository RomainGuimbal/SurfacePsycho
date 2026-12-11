from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom


class PROTO8(CustomGeometryGroup):
    _name = "PROTO 8"
    _tree_properties = {"default_group_node_width": 100, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object", optional_label=True)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(object).o.geometry}).props(width=295.62)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=g.Reroute(input=segment).props(width=19.0)).props(width=272.33)
        compare = g.Compare.integer.equal(g.VertexNeighbors().props(hide=True).o.vertex_count, 1).props(hide=True)
        (
            g.JoinGeometry((geometry, sp_isolate_segment_from_flat_list.o.segment))
            >> g.StoreNamedAttribute.point.boolean(selection=compare, name="Endpoints", value=True)
            >> g.MergeByDistance(distance=0.00001)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (619.64, -141.3), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Group Input": ("NodeGroupInput", (-784.7, -1.78), None, ()),
            "Group Output": ("NodeGroupOutput", (1360.64, 1.09), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (165.91, -150.73), None, (("Segment", "Reroute", "Output"), ("Wires", "Group.014", "Prepared Wires"), )),
            "Group.014": ("GeometryNodeGroup", (-188.3, -153.19), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (625.08, -19.19), None, (("Geometry", "Group Input", "Geometry"), ("Geometry", "Group.001", "Segment"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1008.62, -0.36), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-399.2, -96.12), None, (("Object", "Group Input", "Object"), )),
            "Reroute": ("NodeReroute", (-433.55, -337.93), None, (("Input", "Group Input", "Segment"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (790.38, 23.36), None, (("Geometry", "Join Geometry", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (618.61, -96.19), None, ()),
        }