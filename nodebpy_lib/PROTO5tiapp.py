from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPMeshWire import SPMeshWire
from nodebpy_lib.SPPrepareWire import SPPrepareWire


class PROTO5tiapp(CustomGeometryGroup):
    _name = "PROTO 5tiapp"
    _tree_properties = {"default_group_node_width": 120}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to store a new attribute with the given name on")
        resolution = tree.inputs.integer("Resolution", 16)
        meshed_wire = tree.outputs.geometry("Meshed Wire")

        merge_by_distance = (
            (geometry >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1))).props(width=140.0)
            >> g.MergeByDistance()
        )
        sp_prepare_wire = SPPrepareWire(Wire=merge_by_distance, **{"Auto Close": True}).props(width=259.48)
        (
            SPMeshWire(**{"Control Geom": sp_prepare_wire, "Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count}, Resolution=resolution, Clamped=sp_prepare_wire.o.clamped, **{"Closed Wire": sp_prepare_wire.o.is_closed}).props(width=259.48)
            >> meshed_wire
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-322.54, 165.53), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Group Input": ("NodeGroupInput", (-707.17, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1086.31, 16.81), None, (("Meshed Wire", "Group.002", "Meshed Wire"), )),
            "Group.002": ("GeometryNodeGroup", (622.26, 137.1), None, (("Clamped", "Group.005", "Clamped"), ("Closed Wire", "Group.005", "Is Closed"), ("Control Geom", "Group.005", "Wire"), ("Resolution", "Group Input", "Resolution"), ("Segment Count", "Group.005", "Segment Count"), ("Segment Index", "Group.005", "Segment Index"), )),
            "Group.005": ("GeometryNodeGroup", (204.67, 239.56), None, (("Wire", "Merge by Distance", "Geometry"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (22.95, 210.2), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (-150.62, 280.67), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Compare", "Result"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (-475.25, 97.33), None, ()),
        }