from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ClearPreviousWorldItems(CustomGeometryGroup):
    _name = "Clear Previous World Items"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        world_1 = tree.outputs.bundle("World")

        get_nested_bundle_paths = world.paths("Bundle Type", "Wildcard", "*", "Bundle")
        repeat_zone = g.RepeatZone(get_nested_bundle_paths.list_length().props(hide=True))
        world_2 = repeat_zone.items.bundle(world, "World")
        join_strings = g.JoinStrings((get_nested_bundle_paths[repeat_zone.iteration], g.String("previous")), delimiter="/")
        get_bundle_item = g.GetBundleItem.bundle(world_2.current, join_strings, True).props(warning_propagation="ERRORS")
        get_bundle_item >> world_2.next

        world_2.result >> world_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Get Bundle Item.001": ("NodeGetBundleItem", (100.0, 100.0), None, (("Bundle", "Repeat Input", "World"), ("Path", "Join Strings", "String"), )),
            "Get List Item": ("GeometryNodeListGetItem", (-260.0, -40.0), None, (("Index", "Repeat Input", "Iteration"), ("List", "Get Nested Bundle Paths", "Paths"), )),
            "Get Nested Bundle Paths": ("NodeGetNestedBundlePaths", (-840.0, -80.0), None, (("Bundle", "Group Input", "World"), )),
            "Group Input": ("NodeGroupInput", (-1020.0, -100.0), None, ()),
            "Group Output": ("NodeGroupOutput", (460.0, 100.0), None, (("World", "Repeat Output", "World"), )),
            "Join Strings": ("GeometryNodeStringJoin", (-80.0, -40.0), None, (("Strings", "Get List Item", "Value"), ("Strings", "String", "String"), )),
            "List Length": ("GeometryNodeListLength", (-620.0, 80.0), None, (("List", "Get Nested Bundle Paths", "Paths"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-440.0, 100.0), None, (("Iterations", "List Length", "Length"), ("World", "Group Input.001", "World"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (280.0, 100.0), None, (("World", "Get Bundle Item.001", "Bundle"), )),
            "String": ("FunctionNodeInputString", (-80.0, -140.0), None, ()),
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
        ]