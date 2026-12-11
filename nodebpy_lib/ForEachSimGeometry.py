from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ForEachSimGeometry(CustomGeometryGroup):
    _name = "For Each Sim Geometry"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        closure = tree.inputs.closure("Closure")
        world_1 = tree.outputs.bundle("World")

        get_nested_bundle_paths = world.paths("Data Type", data_type="Geometry")
        repeat_zone = g.RepeatZone(get_nested_bundle_paths.list_length().props(hide=True))
        world_2 = repeat_zone.items.bundle(world, "World")
        get_list_item = get_nested_bundle_paths[repeat_zone.iteration].props(hide=True)
        get_bundle_item = g.GetBundleItem.geometry(world_2.current, get_list_item, True)
        evaluate_closure = g.EvaluateClosure(closure, define_signature=True)
        evaluate_closure.inputs.bundle(get_bundle_item.o.bundle, "World", structure_type="SINGLE")
        evaluate_closure.inputs.geometry(get_bundle_item.o.item, "Geometry", structure_type="SINGLE")
        evaluate_closure.inputs.string(get_list_item, "Path", structure_type="SINGLE")
        world_3 = evaluate_closure.outputs.bundle("World", structure_type="SINGLE")
        geometry = evaluate_closure.outputs.geometry("Geometry", structure_type="SINGLE")
        (
            g.StoreBundleItem.geometry(world_3.output, get_list_item, geometry.output)
            >> world_2.next
        )

        world_2.result >> world_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate Closure": ("NodeEvaluateClosure", (880.0, -280.0), None, (("Closure", "Group Input.001", "Closure"), ("Geometry", "Get Bundle Item.002", "Item"), ("Path", "Get List Item.001", "Value"), ("World", "Get Bundle Item.002", "Bundle"), )),
            "Get Bundle Item.002": ("NodeGetBundleItem", (700.0, -340.0), None, (("Bundle", "Repeat Input.001", "World"), ("Path", "Get List Item.001", "Value"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (520.0, -440.0), None, (("Index", "Repeat Input.001", "Iteration"), ("List", "Get Nested Bundle Paths", "Paths"), )),
            "Get Nested Bundle Paths": ("NodeGetNestedBundlePaths", (-60.0, -320.0), None, (("Bundle", "Group Input", "World"), )),
            "Group Input": ("NodeGroupInput", (-240.0, -340.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1420.0, -340.0), None, (("World", "Repeat Output.001", "World"), )),
            "List Length": ("GeometryNodeListLength", (160.0, -420.0), None, (("List", "Get Nested Bundle Paths", "Paths"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (340.0, -340.0), None, (("Iterations", "List Length", "Length"), ("World", "Group Input.002", "World"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1240.0, -340.0), None, (("World", "Store Bundle Item", "Bundle"), )),
            "Store Bundle Item": ("NodeStoreBundleItem", (1060.0, -340.0), None, (("Bundle", "Evaluate Closure", "World"), ("Item", "Evaluate Closure", "Geometry"), ("Path", "Get List Item.001", "Value"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (700.0, -260.0),
                "parent": None,
                "links": [
                    ("Closure", "Evaluate Closure", "Closure"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (340.0, -460.0),
                "parent": None,
                "links": [
                    ("World", "Repeat Input.001", "World"),
                ],
            },
        ]