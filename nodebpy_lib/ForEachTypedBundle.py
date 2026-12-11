from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ForEachTypedBundle(CustomGeometryGroup):
    _name = "For Each Typed Bundle"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        type = tree.inputs.string("Type", "", optional_label=True)
        closure = tree.inputs.closure("Closure")
        world_1 = tree.outputs.bundle("World")

        get_nested_bundle_paths = world.paths("Bundle Type", bundle_type=type)
        repeat_zone = g.RepeatZone(get_nested_bundle_paths.list_length().props(hide=True))
        world_2 = repeat_zone.items.bundle(world, "World")
        get_list_item = get_nested_bundle_paths[repeat_zone.iteration].props(hide=True)
        get_bundle_item = g.GetBundleItem.bundle(world_2.current, get_list_item, True)
        evaluate_closure = g.EvaluateClosure(closure)
        evaluate_closure.inputs.bundle(get_bundle_item.o.bundle, "World")
        evaluate_closure.inputs.bundle(get_bundle_item.o.item, "Item")
        evaluate_closure.inputs.string(get_list_item, "Path")
        world_3 = evaluate_closure.outputs.bundle("World")
        item = evaluate_closure.outputs.bundle("Item")
        g.StoreBundleItem.bundle(world_3.output, get_list_item, item.output) >> world_2.next

        world_2.result >> world_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate Closure": ("NodeEvaluateClosure", (140.0, 160.0), None, (("Closure", "Group Input.001", "Closure"), ("Item", "Get Bundle Item", "Item"), ("Path", "Get List Item.001", "Value"), ("World", "Get Bundle Item", "Bundle"), )),
            "Get Bundle Item": ("NodeGetBundleItem", (-40.0, 160.0), None, (("Bundle", "Repeat Input.001", "World"), ("Path", "Get List Item.001", "Value"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (-220.0, -40.0), None, (("Index", "Repeat Input.001", "Iteration"), ("List", "Get Nested Bundle Paths", "Paths"), )),
            "Get Nested Bundle Paths": ("NodeGetNestedBundlePaths", (-800.0, -100.0), None, (("Bundle", "Group Input", "World"), ("Bundle Type", "Group Input", "Type"), )),
            "Group Input": ("NodeGroupInput", (-980.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (680.0, 160.0), None, (("World", "Repeat Output.001", "World"), )),
            "List Length": ("GeometryNodeListLength", (-580.0, -100.0), None, (("List", "Get Nested Bundle Paths", "Paths"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (-400.0, -20.0), None, (("Iterations", "List Length", "Length"), ("World", "Group Input", "World"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (500.0, 160.0), None, (("World", "Store Bundle Item.001", "Bundle"), )),
            "Store Bundle Item.001": ("NodeStoreBundleItem", (320.0, 160.0), None, (("Bundle", "Evaluate Closure", "World"), ("Item", "Evaluate Closure", "Item"), ("Path", "Get List Item.001", "Value"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-40.0, 220.0),
                "parent": None,
                "links": [
                    ("Closure", "Evaluate Closure", "Closure"),
                ],
            },
        ]