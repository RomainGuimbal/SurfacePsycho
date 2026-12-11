from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ForEachSimGeometry import ForEachSimGeometry
from nodebpy_lib.IsEffectorForGeometry import IsEffectorForGeometry


class EvaluateCustomEffectors(CustomGeometryGroup):
    _name = "Evaluate Custom Effectors"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World", structure_type="SINGLE", force_non_field=True)
        stage = tree.inputs.string("Stage", "", optional_label=True, structure_type="SINGLE", force_non_field=True)
        to_world_transform = tree.inputs.matrix("To World Transform", structure_type="SINGLE", force_non_field=True)
        world_1 = tree.outputs.bundle("World")

        with g.Frame("Evaluate Geometry Effectors", label_size=50):
            closure_zone = g.ClosureZone()
            world_2 = closure_zone.inputs.bundle("World", structure_type="SINGLE")
            geometry = closure_zone.inputs.geometry("Geometry", structure_type="SINGLE")
            path = closure_zone.inputs.string("Path", structure_type="SINGLE")
            world_3 = closure_zone.outputs.bundle("World", structure_type="SINGLE")
            geometry_1 = closure_zone.outputs.geometry("Geometry", structure_type="SINGLE")
            get_nested_bundle_paths = world.paths("Bundle Type", bundle_type="Blender.CustomEffector.Geometry").props(width=220.0)
            repeat_zone = g.RepeatZone(get_nested_bundle_paths.list_length().props(hide=True))
            world_4 = repeat_zone.items.bundle(world, "World")
            get_list_item = g.GetListItem.string(get_nested_bundle_paths, repeat_zone.iteration, structure_type="SINGLE")
            get_bundle_item = world_4.current.get.bundle(get_list_item)
            is_effector_for_geometry = IsEffectorForGeometry(Effector=get_bundle_item, **{"Effector Path": get_list_item}, Geometry=geometry.output, **{"Geometry Path": path.output}).props(width=180.0)
            separate_bundle = g.SeparateBundle(get_bundle_item)
            closure = separate_bundle.items.closure("closure")
            stage_1 = separate_bundle.items.string("stage")
            evaluate_closure = g.EvaluateClosure(closure.output)
            evaluate_closure.inputs.geometry(geometry.output, "Geometry", structure_type="SINGLE")
            evaluate_closure.inputs.matrix(to_world_transform, "To World Transform", structure_type="SINGLE")
            geometry_2 = evaluate_closure.outputs.geometry("Geometry", structure_type="SINGLE")
            switch = is_effector_for_geometry.o.affects_geometry.switch.geometry(geometry.output, geometry_2.output)
            world_2.output >> world_3.input
            switch >> geometry_1.input
            for_each_sim_geometry = ForEachSimGeometry(World=world_4.current, Closure=closure_zone.closure).props(width=180.0)
            switch_1 = g.Compare.string.equal(stage_1.output, stage).o.result.switch.bundle(world_4.current, for_each_sim_geometry)
            switch_1 >> world_4.next
        with g.Frame("Evaluate World Effectors", label_size=50):
            get_nested_bundle_paths_1 = world_4.result.paths("Bundle Type", bundle_type="Blender.CustomEffector.World").props(width=220.0)
            repeat_zone_1 = g.RepeatZone(get_nested_bundle_paths_1.list_length().props(hide=True))
            world_5 = repeat_zone_1.items.bundle(world_4.result, "World")
            get_list_item_1 = g.GetListItem.string(get_nested_bundle_paths_1, repeat_zone_1.iteration, structure_type="SINGLE").props(hide=True)
            separate_bundle_1 = g.SeparateBundle(world_5.current.get.bundle(get_list_item_1))
            stage_2 = separate_bundle_1.items.string("stage", structure_type="SINGLE")
            closure_1 = separate_bundle_1.items.closure("closure")
            evaluate_closure_1 = g.EvaluateClosure(closure_1.output)
            evaluate_closure_1.inputs.bundle(world_5.current, "World", structure_type="SINGLE")
            evaluate_closure_1.inputs.matrix(to_world_transform, "To World Transform")
            world_6 = evaluate_closure_1.outputs.bundle("World", structure_type="SINGLE")
            switch_2 = g.Compare.string.equal(stage, stage_2.output).o.result.switch.bundle(world_5.current, world_6.output)
            switch_2 >> world_5.next

        world_5.result >> world_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input.002": ("NodeClosureInput", (830.35, -560.86), "Frame", ()),
            "Closure Output.002": ("NodeClosureOutput", (1570.35, -560.86), "Frame", (("Geometry", "Switch.004", "Output"), ("World", "Closure Input.002", "World"), )),
            "Compare.001": ("FunctionNodeCompare", (1010.0, -261.39), "Frame.001", (("A", "Group Input.007", "Stage"), ("B", "Separate Bundle.001", "stage"), )),
            "Compare.003": ("FunctionNodeCompare", (1210.35, -280.86), "Frame", (("A", "Separate Bundle.003", "stage"), ("B", "Group Input.006", "Stage"), )),
            "Evaluate Closure.001": ("NodeEvaluateClosure", (1010.0, -421.39), "Frame.001", (("Closure", "Separate Bundle.001", "closure"), ("To World Transform", "Group Input.008", "To World Transform"), ("World", "Repeat Input.001", "World"), )),
            "Evaluate Closure.003": ("NodeEvaluateClosure", (1210.35, -560.86), "Frame", (("Closure", "Separate Bundle.003", "closure"), ("Geometry", "Closure Input.002", "Geometry"), ("To World Transform", "Group Input.011", "To World Transform"), )),
            "For Each Sim Geometry.002": ("GeometryNodeGroup", (1770.35, -300.86), "Frame", (("Closure", "Closure Output.002", "Closure"), ("World", "Repeat Input.003", "World"), )),
            "Frame": ("NodeFrame", (-5370.35, -219.14), None, ()),
            "Frame.001": ("NodeFrame", (-2970.0, -218.61), None, ()),
            "Get Bundle Item.001": ("NodeGetBundleItem", (650.0, -281.39), "Frame.001", (("Bundle", "Repeat Input.001", "World"), ("Path", "Get List Item.001", "Value"), )),
            "Get Bundle Item.003": ("NodeGetBundleItem", (837.35, -247.78), "Frame", (("Bundle", "Repeat Input.003", "World"), ("Path", "Get List Item.003", "Value"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (470.0, -381.39), "Frame.001", (("Index", "Repeat Input.001", "Iteration"), ("List", "Get Nested Bundle Paths.002", "Paths"), )),
            "Get List Item.003": ("GeometryNodeListGetItem", (650.35, -280.86), "Frame", (("Index", "Repeat Input.003", "Iteration"), ("List", "Get Nested Bundle Paths.001", "Paths"), )),
            "Get Nested Bundle Paths.001": ("NodeGetNestedBundlePaths", (210.35, -420.86), "Frame", (("Bundle", "Group Input.005", "World"), )),
            "Get Nested Bundle Paths.002": ("NodeGetNestedBundlePaths", (30.0, -281.39), "Frame.001", (("Bundle", "Repeat Output.003", "World"), )),
            "Group Input.004": ("NodeGroupInput", (470.35, -80.86), "Frame", ()),
            "Group Output.001": ("NodeGroupOutput", (-1400.0, -320.0), None, (("World", "Repeat Output.001", "World"), )),
            "Is Effector for Geometry.002": ("GeometryNodeGroup", (990.35, -560.86), "Frame", (("Effector", "Get Bundle Item.003", "Item"), ("Effector Path", "Get List Item.003", "Value"), ("Geometry", "Closure Input.002", "Geometry"), ("Geometry Path", "Closure Input.002", "Path"), )),
            "List Length.001": ("GeometryNodeListLength", (290.35, -380.86), "Frame", (("List", "Get Nested Bundle Paths.001", "Paths"), )),
            "List Length.002": ("GeometryNodeListLength", (110.0, -241.39), "Frame.001", (("List", "Get Nested Bundle Paths.002", "Paths"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (290.0, -101.39), "Frame.001", (("Iterations", "List Length.002", "Length"), ("World", "Repeat Output.003", "World"), )),
            "Repeat Input.003": ("GeometryNodeRepeatInput", (470.35, -160.86), "Frame", (("Iterations", "List Length.001", "Length"), ("World", "Group Input.004", "World"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1370.0, -101.39), "Frame.001", (("World", "Switch.001", "Output"), )),
            "Repeat Output.003": ("GeometryNodeRepeatOutput", (2150.35, -160.86), "Frame", (("World", "Switch.003", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (830.0, -321.39), "Frame.001", (("Bundle", "Get Bundle Item.001", "Item"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (1002.72, -299.31), "Frame", (("Bundle", "Get Bundle Item.003", "Item"), )),
            "Switch.001": ("GeometryNodeSwitch", (1190.0, -121.39), "Frame.001", (("False", "Repeat Input.001", "World"), ("Switch", "Compare.001", "Result"), ("True", "Evaluate Closure.001", "World"), )),
            "Switch.003": ("GeometryNodeSwitch", (1970.35, -160.86), "Frame", (("False", "Repeat Input.003", "World"), ("Switch", "Compare.003", "Result"), ("True", "For Each Sim Geometry.002", "World"), )),
            "Switch.004": ("GeometryNodeSwitch", (1390.35, -560.86), "Frame", (("False", "Closure Input.002", "Geometry"), ("Switch", "Is Effector for Geometry.002", "Affects Geometry"), ("True", "Evaluate Closure.003", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.005",
                "location": (30.35, -440.86),
                "parent": "Frame",
                "links": [
                    ("World", "Get Nested Bundle Paths.001", "Bundle"),
                ],
            },
            {
                "name": "Group Input.006",
                "location": (1210.35, -440.86),
                "parent": "Frame",
                "links": [
                    ("Stage", "Compare.003", "B"),
                ],
            },
            {
                "name": "Group Input.007",
                "location": (750.0, -261.39),
                "parent": "Frame.001",
                "links": [
                    ("Stage", "Compare.001", "A"),
                ],
            },
            {
                "name": "Group Input.008",
                "location": (930.0, -621.39),
                "parent": "Frame.001",
                "links": [
                    ("To World Transform", "Evaluate Closure.001", "To World Transform"),
                ],
            },
            {
                "name": "Group Input.011",
                "location": (1210.35, -760.86),
                "parent": "Frame",
                "links": [
                    ("To World Transform", "Evaluate Closure.003", "To World Transform"),
                ],
            },
        ]