from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class CopySolverData(CustomGeometryGroup):
    _name = "Copy Solver Data"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Copy solver output data bundle from simulation cache into a world bundle"}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        cache = tree.inputs.bundle("Cache")
        world_1 = tree.outputs.bundle("World")

        get_nested_bundle_paths = cache.paths("Bundle Type", bundle_type="Blender.XPBDSolverData")
        repeat_zone = g.RepeatZone(get_nested_bundle_paths.list_length().props(hide=True))
        world_2 = repeat_zone.items.bundle(world, "World")
        get_list_item = get_nested_bundle_paths[repeat_zone.iteration].props(hide=True)
        store_bundle_item = g.StoreBundleItem.bundle(world_2.current, get_list_item, cache.get.bundle(get_list_item))
        store_bundle_item >> world_2.next

        world_2.result >> world_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Get Bundle Item": ("NodeGetBundleItem", (80.0, 100.0), None, (("Bundle", "Group Input.001", "Cache"), ("Path", "Get List Item", "Value"), )),
            "Get List Item": ("GeometryNodeListGetItem", (-140.0, -60.0), None, (("Index", "Repeat Input", "Iteration"), ("List", "Get Nested Bundle Paths", "Paths"), )),
            "Get Nested Bundle Paths": ("NodeGetNestedBundlePaths", (-800.0, 60.0), None, (("Bundle", "Group Input", "Cache"), )),
            "Group Input": ("NodeGroupInput", (-1000.0, 40.0), None, ()),
            "Group Output": ("NodeGroupOutput", (780.0, 100.0), None, (("World", "Repeat Output", "World"), )),
            "List Length": ("GeometryNodeListLength", (-540.0, 40.0), None, (("List", "Get Nested Bundle Paths", "Paths"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-320.0, 60.0), None, (("Iterations", "List Length", "Length"), ("World", "Group Input.002", "World"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (540.0, 100.0), None, (("World", "Store Bundle Item", "Bundle"), )),
            "Store Bundle Item": ("NodeStoreBundleItem", (320.0, 100.0), None, (("Bundle", "Repeat Input", "World"), ("Item", "Get Bundle Item", "Item"), ("Path", "Get List Item", "Value"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-100.0, 80.0),
                "parent": None,
                "links": [
                    ("Cache", "Get Bundle Item", "Bundle"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (-520.0, 0.0),
                "parent": None,
                "links": [
                    ("World", "Repeat Input", "World"),
                ],
            },
        ]