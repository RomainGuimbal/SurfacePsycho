from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ForEachSimGeometry import ForEachSimGeometry
from nodebpy_lib.IsEffectorForGeometry import IsEffectorForGeometry


class EvaluateForces(CustomGeometryGroup):
    _name = "Evaluate Forces"
    _color_tag = "GEOMETRY"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        to_world_transform = tree.inputs.matrix("To World Transform")
        name = tree.inputs.string("Name", "external_force", optional_label=True)
        world_1 = tree.outputs.bundle("World")

        closure_zone = g.ClosureZone()
        world_2 = closure_zone.inputs.bundle("World", structure_type="SINGLE")
        geometry = closure_zone.inputs.geometry("Geometry", structure_type="SINGLE")
        path = closure_zone.inputs.string("Path", structure_type="SINGLE")
        world_3 = closure_zone.outputs.bundle("World", structure_type="SINGLE")
        geometry_1 = closure_zone.outputs.geometry("Geometry", structure_type="SINGLE")
        get_nested_bundle_paths = world.paths("Bundle Type", bundle_type="Blender.Force")
        repeat_zone = g.RepeatZone(get_nested_bundle_paths.list_length().props(hide=True))
        total_force = repeat_zone.items.vector(name="Total Force")
        get_list_item = get_nested_bundle_paths[repeat_zone.iteration]
        get_bundle_item = world_2.output.get.bundle(get_list_item)
        is_effector_for_geometry = IsEffectorForGeometry(Effector=get_bundle_item, **{"Effector Path": get_list_item}, Geometry=geometry.output, **{"Geometry Path": path.output}).props(width=180.0)
        reroute = g.Reroute(input=total_force.current).props(width=19.0)
        separate_bundle = g.SeparateBundle(get_bundle_item)
        closure = separate_bundle.items.closure("closure")
        evaluate_closure = g.EvaluateClosure(closure.output)
        evaluate_closure.inputs.geometry(geometry.output, "Geometry")
        evaluate_closure.inputs.matrix(to_world_transform, "To World Transform")
        geometry_2 = evaluate_closure.outputs.geometry("Geometry")
        selection = evaluate_closure.outputs.boolean("Selection")
        force = evaluate_closure.outputs.vector("Force")
        capture = g.CaptureAttribute.point(geometry=geometry_2.output, selection=selection.output)
        force_1 = capture.items.vector(force.output, "Force")
        vector_math = reroute.o.output + (capture.o.geometry >> g.SampleIndex.point.vector(value=force_1.output, index=g.Index()))
        (
            is_effector_for_geometry.o.affects_geometry.switch.vector(reroute, vector_math)
            >> total_force.next
        )
        world_2.output >> world_3.input
        (
            g.StoreNamedAttribute.point.vector(geometry.output, name=name, value=total_force.result)
            >> geometry_1.input
        )
        (
            ForEachSimGeometry(World=world, Closure=closure_zone.closure).props(width=160.0)
            >> world_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (80.0, -480.0), None, (("Force", "Evaluate Closure", "Force"), ("Geometry", "Evaluate Closure", "Geometry"), ("Selection", "Evaluate Closure", "Selection"), )),
            "Closure Input": ("NodeClosureInput", (-1040.0, -140.0), None, ()),
            "Closure Output": ("NodeClosureOutput", (1220.0, -120.0), None, (("Geometry", "Store Named Attribute", "Geometry"), ("World", "Closure Input", "World"), )),
            "Evaluate Closure": ("NodeEvaluateClosure", (-100.0, -480.0), None, (("Closure", "Separate Bundle", "closure"), ("Geometry", "Closure Input", "Geometry"), ("To World Transform", "Group Input.002", "To World Transform"), )),
            "For Each Sim Geometry": ("GeometryNodeGroup", (1380.0, 60.0), None, (("Closure", "Closure Output", "Closure"), ("World", "Group Input", "World"), )),
            "Get Bundle Item": ("NodeGetBundleItem", (-480.0, -360.0), None, (("Bundle", "Closure Input", "World"), ("Path", "Get List Item", "Value"), )),
            "Get List Item": ("GeometryNodeListGetItem", (-660.0, -460.0), None, (("Index", "Repeat Input", "Iteration"), ("List", "Get Nested Bundle Paths.001", "Paths"), )),
            "Get Nested Bundle Paths.001": ("NodeGetNestedBundlePaths", (-1060.0, -440.28), None, (("Bundle", "Group Input.001", "World"), )),
            "Group Input": ("NodeGroupInput", (1200.0, 60.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1580.0, 60.0), None, (("World", "For Each Sim Geometry", "World"), )),
            "Index": ("GeometryNodeInputIndex", (260.0, -640.0), None, ()),
            "Is Effector for Geometry": ("GeometryNodeGroup", (-300.0, -280.0), None, (("Effector", "Get Bundle Item", "Item"), ("Effector Path", "Get List Item", "Value"), ("Geometry", "Closure Input", "Geometry"), ("Geometry Path", "Closure Input", "Path"), )),
            "List Length.001": ("GeometryNodeListLength", (-1020.0, -400.0), None, (("List", "Get Nested Bundle Paths.001", "Paths"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-840.0, -280.0), None, (("Iterations", "List Length.001", "Length"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (840.0, -280.0), None, (("Total Force", "Switch", "Output"), )),
            "Reroute.001": ("NodeReroute", (420.0, -400.0), None, (("Input", "Repeat Input", "Total Force"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (260.0, -440.0), None, (("Geometry", "Capture Attribute", "Geometry"), ("Index", "Index", "Index"), ("Value", "Capture Attribute", "Force"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-300.0, -460.0), None, (("Bundle", "Get Bundle Item", "Item"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1020.0, -120.0), None, (("Geometry", "Closure Input", "Geometry"), ("Name", "Group Input.003", "Name"), ("Value", "Repeat Output", "Total Force"), )),
            "Switch": ("GeometryNodeSwitch", (660.0, -300.0), None, (("False", "Reroute.001", "Output"), ("Switch", "Is Effector for Geometry", "Affects Geometry"), ("True", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (440.0, -440.0), None, (("Vector", "Reroute.001", "Output"), ("Vector#1", "Sample Index", "Value"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-1220.0, -440.0),
                "parent": None,
                "links": [
                    ("World", "Get Nested Bundle Paths.001", "Bundle"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (-100.0, -640.0),
                "parent": None,
                "links": [
                    ("To World Transform", "Evaluate Closure", "To World Transform"),
                ],
            },
            {
                "name": "Group Input.003",
                "location": (1020.0, -300.0),
                "parent": None,
                "links": [
                    ("Name", "Store Named Attribute", "Name"),
                ],
            },
        ]