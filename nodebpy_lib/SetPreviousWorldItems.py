from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SetPreviousWorldItems(CustomGeometryGroup):
    _name = "Set Previous World Items"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        cache = tree.inputs.bundle("Cache")
        world_1 = tree.outputs.bundle("World")

        get_nested_bundle_paths = world.paths("Bundle Type", "Wildcard", "*", "Bundle")
        repeat_zone = g.RepeatZone(get_nested_bundle_paths.list_length().props(hide=True))
        world_2 = repeat_zone.items.bundle(world, "World")
        get_list_item = get_nested_bundle_paths[repeat_zone.iteration]
        get_bundle_item = g.GetBundleItem.bundle(world_2.current, get_list_item, True)
        get_bundle_item_1 = g.GetBundleItem.bundle(cache, get_list_item)
        store_bundle_item = g.StoreBundleItem.bundle(world_2.current, get_list_item, g.StoreBundleItem.bundle(get_bundle_item.o.item, "previous", get_bundle_item_1.o.item))
        switch = (get_bundle_item.o.exists & get_bundle_item_1.o.exists).props(hide=True).switch.bundle(world_2.current, store_bundle_item)
        switch >> world_2.next

        world_2.result >> world_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (100.0, 40.0), None, (("Boolean", "Get Bundle Item", "Exists"), ("Boolean#1", "Get Bundle Item.001", "Exists"), )),
            "Get Bundle Item": ("NodeGetBundleItem", (-80.0, -40.0), None, (("Bundle", "Repeat Input", "World"), ("Path", "Get List Item", "Value"), )),
            "Get Bundle Item.001": ("NodeGetBundleItem", (-80.0, -220.0), None, (("Bundle", "Group Input.002", "Cache"), ("Path", "Get List Item", "Value"), )),
            "Get List Item": ("GeometryNodeListGetItem", (-260.0, -40.0), None, (("Index", "Repeat Input", "Iteration"), ("List", "Get Nested Bundle Paths", "Paths"), )),
            "Get Nested Bundle Paths": ("NodeGetNestedBundlePaths", (-840.0, -80.0), None, (("Bundle", "Group Input", "World"), )),
            "Group Input": ("NodeGroupInput", (-1020.0, -100.0), None, ()),
            "Group Output": ("NodeGroupOutput", (840.0, 100.0), None, (("World", "Repeat Output", "World"), )),
            "List Length": ("GeometryNodeListLength", (-620.0, 80.0), None, (("List", "Get Nested Bundle Paths", "Paths"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-440.0, 100.0), None, (("Iterations", "List Length", "Length"), ("World", "Group Input.001", "World"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (660.0, 100.0), None, (("World", "Switch", "Output"), )),
            "Store Bundle Item": ("NodeStoreBundleItem", (100.0, -100.0), None, (("Bundle", "Get Bundle Item", "Item"), ("Item", "Get Bundle Item.001", "Item"), )),
            "Store Bundle Item.001": ("NodeStoreBundleItem", (300.0, 0.0), None, (("Bundle", "Repeat Input", "World"), ("Item", "Store Bundle Item", "Bundle"), ("Path", "Get List Item", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (480.0, 100.0), None, (("False", "Repeat Input", "World"), ("Switch", "Boolean Math", "Boolean"), ("True", "Store Bundle Item.001", "Bundle"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-620.0, 40.0),
                "parent": None,
                "links": [
                    ("World", "Repeat Input", "World"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (-260.0, -240.0),
                "parent": None,
                "links": [
                    ("Cache", "Get Bundle Item.001", "Bundle"),
                ],
            },
        ]