from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ForEachSimGeometry import ForEachSimGeometry


class ApplyEachGeometryCache(CustomGeometryGroup):
    _name = "Apply Each Geometry Cache"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        cache = tree.inputs.bundle("Cache")
        post_sim = tree.inputs.boolean("Post Sim", False)
        world_1 = tree.outputs.bundle("World")

        closure_zone = g.ClosureZone()
        world_2 = closure_zone.inputs.bundle("World", structure_type="SINGLE")
        geometry = closure_zone.inputs.geometry("Geometry", structure_type="SINGLE")
        path = closure_zone.inputs.string("Path", structure_type="SINGLE")
        world_3 = closure_zone.outputs.bundle("World", structure_type="SINGLE")
        geometry_1 = closure_zone.outputs.geometry("Geometry", structure_type="SINGLE")
        get_bundle_item = g.GetBundleItem.geometry(cache, path.output)
        get_geometry_bundle = g.GetGeometryBundle(geometry.output).props(width=140.0)
        evaluate_closure = g.EvaluateClosure(get_geometry_bundle.o.bundle.get.closure("sim_apply_cache"))
        evaluate_closure.inputs.geometry(get_geometry_bundle.o.geometry, "Geometry")
        evaluate_closure.inputs.geometry(get_bundle_item.o.item, "Cache")
        evaluate_closure.inputs.boolean(post_sim, "Post Sim")
        geometry_2 = evaluate_closure.outputs.geometry("Geometry")
        world_2.output >> world_3.input
        (
            get_bundle_item.o.exists.switch.geometry(get_geometry_bundle, geometry_2.output)
            >> geometry_1.input
        )
        (
            ForEachSimGeometry(World=world, Closure=closure_zone.closure).props(width=160.0)
            >> world_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (-340.0, 740.0), None, ()),
            "Closure Output": ("NodeClosureOutput", (580.0, 740.0), None, (("Geometry", "Switch.001", "Output"), ("World", "Closure Input", "World"), )),
            "Evaluate Closure": ("NodeEvaluateClosure", (220.0, 580.0), None, (("Cache", "Get Bundle Item", "Item"), ("Closure", "Get Bundle Item.001", "Item"), ("Geometry", "Get Geometry Bundle", "Geometry"), ("Post Sim", "Group Input.002", "Post Sim"), )),
            "For Each Sim Geometry": ("GeometryNodeGroup", (760.0, 780.0), None, (("Closure", "Closure Output", "Closure"), ("World", "Group Input.001", "World"), )),
            "Get Bundle Item": ("NodeGetBundleItem", (-140.0, 500.0), None, (("Bundle", "Group Input", "Cache"), ("Path", "Closure Input", "Path"), )),
            "Get Bundle Item.001": ("NodeGetBundleItem", (40.0, 620.0), None, (("Bundle", "Get Geometry Bundle", "Bundle"), )),
            "Get Geometry Bundle": ("GeometryNodeGetGeometryBundle", (-140.0, 640.0), None, (("Geometry", "Closure Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-320.0, 480.0), None, ()),
            "Group Output": ("NodeGroupOutput", (960.0, 780.0), None, (("World", "For Each Sim Geometry", "World"), )),
            "Switch.001": ("GeometryNodeSwitch", (400.0, 740.0), None, (("False", "Get Geometry Bundle", "Geometry"), ("Switch", "Get Bundle Item", "Exists"), ("True", "Evaluate Closure", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (580.0, 820.0),
                "parent": None,
                "links": [
                    ("World", "For Each Sim Geometry", "World"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (220.0, 360.0),
                "parent": None,
                "links": [
                    ("Post Sim", "Evaluate Closure", "Post Sim"),
                ],
            },
        ]