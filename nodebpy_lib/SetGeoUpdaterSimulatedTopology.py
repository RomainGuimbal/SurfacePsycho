from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ApplyGeoCacheTopologyChanging import ApplyGeoCacheTopologyChanging
from nodebpy_lib.SimAttributes import SimAttributes


class SetGeoUpdaterSimulatedTopology(CustomGeometryGroup):
    _name = "Set Geo Updater - Simulated Topology"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        extra_sim_attributes = tree.inputs.string("Extra Sim Attributes", "", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        closure_zone = g.ClosureZone()
        geometry_2 = closure_zone.inputs.geometry("Geometry")
        cache = closure_zone.inputs.geometry("Cache")
        closure_zone.inputs.boolean("Post Sim")
        geometry_3 = closure_zone.outputs.geometry("Geometry")
        with g.Frame("Initialize original id attributes"):
            index = g.Index()
            store_named_attribute = ((((((geometry >> g.StoreNamedAttribute.point.integer(name="original_point_index", value=index)).props(width=140.0) >> g.StoreNamedAttribute.edge.integer(name="original_edge_index", value=index)).props(width=140.0) >> g.StoreNamedAttribute.face.integer(name="original_face_index", value=index)).props(width=140.0) >> g.StoreNamedAttribute.corner.integer(name="original_corner_index", value=index)).props(width=140.0) >> g.StoreNamedAttribute.spline.integer(name="original_curve_index", value=index)).props(width=140.0) >> g.StoreNamedAttribute.instance.integer(name="original_instance_index", value=index)).props(width=140.0)
        apply_geo_cache_topology_changing = ApplyGeoCacheTopologyChanging(**{"New Geometry": geometry_2.output, "Cached Geometry": cache.output, "Sim Attributes": SimAttributes(Extra=extra_sim_attributes), "Point ID": g.NamedAttribute.integer("original_point_index").o.attribute, "Edge ID": g.NamedAttribute.integer("original_edge_index").o.attribute, "Face ID": g.NamedAttribute.integer("original_face_index").o.attribute, "Corner ID": g.NamedAttribute.integer("original_corner_index").o.attribute, "Curve ID": g.NamedAttribute.integer("original_curve_index").o.attribute, "Instance ID": g.NamedAttribute.integer("original_instance_index").o.attribute}).props(width=258.55)
        apply_geo_cache_topology_changing >> geometry_3.input
        get_geometry_bundle = store_named_attribute >> g.GetGeometryBundle(remove=True)
        store_bundle_item = g.StoreBundleItem.closure(get_geometry_bundle.o.bundle, "sim_apply_cache", closure_zone.closure, structure_type="SINGLE")
        set_geometry_bundle = get_geometry_bundle.o.geometry.set_bundle(store_bundle_item)
        viewer = g.Viewer()
        viewer.items.geometry(set_geometry_bundle, "Geometry")

        set_geometry_bundle >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Apply Geo Cache - Deform Only.001": ("GeometryNodeGroup", (-520.0, -300.0), None, (("Cached Geometry", "Closure Input.001", "Cache"), ("Corner ID", "Named Attribute.003", "Attribute"), ("Curve ID", "Named Attribute.004", "Attribute"), ("Edge ID", "Named Attribute.001", "Attribute"), ("Face ID", "Named Attribute.002", "Attribute"), ("Instance ID", "Named Attribute.005", "Attribute"), ("New Geometry", "Closure Input.001", "Geometry"), ("Point ID", "Named Attribute.006", "Attribute"), ("Sim Attributes", "Sim Attributes.002", "Sim Attributes"), )),
            "Closure Input.001": ("NodeClosureInput", (-700.0, -320.0), None, ()),
            "Closure Output.001": ("NodeClosureOutput", (-240.0, -320.0), None, (("Geometry", "Apply Geo Cache - Deform Only.001", "Mixed Geometry"), )),
            "Frame": ("NodeFrame", (-1270.06, 216.04), None, ()),
            "Get Geometry Bundle": ("GeometryNodeGetGeometryBundle", (-60.0, 0.0), None, (("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (30.06, -36.04), "Frame", ()),
            "Group Output": ("NodeGroupOutput", (520.0, 0.0), None, (("Geometry", "Set Geometry Bundle", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (30.06, -356.04), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-880.0, -700.0), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (-880.0, -840.0), None, ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (-880.0, -980.0), None, ()),
            "Named Attribute.004": ("GeometryNodeInputNamedAttribute", (-880.0, -1120.0), None, ()),
            "Named Attribute.005": ("GeometryNodeInputNamedAttribute", (-880.0, -1260.0), None, ()),
            "Named Attribute.006": ("GeometryNodeInputNamedAttribute", (-880.0, -560.0), None, ()),
            "Set Geometry Bundle": ("GeometryNodeSetGeometryBundle", (320.0, 0.0), None, (("Bundle", "Store Bundle Item.001", "Bundle"), ("Geometry", "Get Geometry Bundle", "Geometry"), )),
            "Sim Attributes.002": ("GeometryNodeGroup", (-700.0, -460.0), None, (("Extra", "Group Input.005", "Extra Sim Attributes"), )),
            "Store Bundle Item.001": ("NodeStoreBundleItem", (140.0, -40.0), None, (("Bundle", "Get Geometry Bundle", "Bundle"), ("Item", "Closure Output.001", "Closure"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (370.06, -56.04), "Frame", (("Geometry", "Store Named Attribute.006", "Geometry"), ("Value", "Index", "Index"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (530.06, -96.04), "Frame", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Value", "Index", "Index"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (690.06, -136.04), "Frame", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Index", "Index"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (850.06, -176.04), "Frame", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Value", "Index", "Index"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1010.06, -216.04), "Frame", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Index", "Index"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (210.06, -36.04), "Frame", (("Geometry", "Group Input", "Geometry"), ("Value", "Index", "Index"), )),
            "Viewer": ("GeometryNodeViewer", (520.0, 110.0), None, (("Geometry", "Set Geometry Bundle", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.005",
                "location": (-880.0, -460.0),
                "parent": None,
                "links": [
                    ("Extra Sim Attributes", "Sim Attributes.002", "Extra"),
                ],
            },
        ]