from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ApplyEachGeometryCache import ApplyEachGeometryCache
from nodebpy_lib.ClearPreviousWorldItems import ClearPreviousWorldItems
from nodebpy_lib.CopySolverData import CopySolverData
from nodebpy_lib.EvaluateCustomEffectors import EvaluateCustomEffectors
from nodebpy_lib.EvaluateEffectorAttributes import EvaluateEffectorAttributes
from nodebpy_lib.EvaluateForces import EvaluateForces
from nodebpy_lib.RemoveSimAttributes import RemoveSimAttributes
from nodebpy_lib.RenameSimAttributes import RenameSimAttributes
from nodebpy_lib.SetPreviousWorldItems import SetPreviousWorldItems
from nodebpy_lib.SimplifyCachedColliderInfo import SimplifyCachedColliderInfo
from nodebpy_lib.XPBDSolver import XPBDSolver


class XPBDSimulationSPEdited(CustomGeometryGroup):
    _name = "XPBD Simulation SP Edited"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        substeps = tree.inputs.integer("Substeps", 10, min_value=1)
        constraint_steps = tree.inputs.integer("Constraint Steps", 1, min_value=1)
        simulation_to_world = tree.inputs.matrix("Simulation to World")
        _time_scale = tree.inputs.float("Time Scale", 1.0, min_value=0.0, max_value=10.0)
        solver_output_path = tree.inputs.string("Solver Output Path", "", description="Optional output path in the world bundle for solver data", optional_label=True)
        iterations = tree.inputs.integer("Iterations", 1, min_value=0)
        world_1 = tree.outputs.bundle("World")

        evaluate_custom_effectors = EvaluateCustomEffectors(World=world, Stage="PRE_SIMULATION", **{"To World Transform": simulation_to_world}).props(width=180.0)
        position = g.Position()
        repeat_zone = g.RepeatZone(iterations)
        cached = repeat_zone.items.bundle(name="Cached")
        string = repeat_zone.items.string(name="String")
        rename_sim_attributes = RenameSimAttributes(World=cached.current, Mode="Prefix", Old="sim:prop:", New="sim:prop_prev:").props(width=160.0)
        set_previous_world_items = SetPreviousWorldItems(World=evaluate_custom_effectors, Cache=rename_sim_attributes).props(width=180.0)
        apply_each_geometry_cache = ApplyEachGeometryCache(World=set_previous_world_items, Cache=rename_sim_attributes).props(width=200.0)
        evaluate_custom_effectors_1 = EvaluateCustomEffectors(World=apply_each_geometry_cache, Stage="PRE_SOLVE", **{"To World Transform": simulation_to_world}).props(width=180.0)
        evaluate_forces = EvaluateForces(World=EvaluateEffectorAttributes(World=evaluate_custom_effectors_1).props(width=180.0), **{"To World Transform": simulation_to_world}).props(width=160.0, mute=True)
        sample_index = g.SampleIndex.point.vector(evaluate_forces.o.world.get.geometry("Cloth/Geometry"), position, g.Index())
        vector_math = position.o.position.distance(sample_index)
        xpbd_solver = XPBDSolver(World=evaluate_forces, **{"Simulation to World": simulation_to_world}, Substeps=substeps, **{"Constraint Iterations": constraint_steps, "Solver Output Path": solver_output_path}).props(width=186.76, warning_propagation="ERRORS_AND_WARNINGS")
        get_bundle_item = xpbd_solver.o.world.get.geometry("Cloth/Geometry")
        evaluate_custom_effectors_2 = EvaluateCustomEffectors(World=xpbd_solver, Stage="POST_SOLVE", **{"To World Transform": simulation_to_world}).props(width=180.0)
        evaluate_custom_effectors_3 = EvaluateCustomEffectors(World=evaluate_custom_effectors_2, Stage="DEFAULT", **{"To World Transform": simulation_to_world}).props(width=180.0, mute=True)
        simplify_cached_collider_info = SimplifyCachedColliderInfo(World=evaluate_custom_effectors_3).props(width=200.0, mute=True)
        remove_sim_attributes = RemoveSimAttributes(World=ClearPreviousWorldItems(World=simplify_cached_collider_info).props(width=180.0), Mode="Wildcard", Name="sim:prop_prev:*").props(width=160.0)
        value_to_string = g.AttributeStatistic.point.float(get_bundle_item, attribute=vector_math).o.sum.to_string(5)
        remove_sim_attributes >> cached.next
        (
            g.JoinStrings((g.String("Total Delta"), value_to_string), delimiter=" ")
            >> string.next
        )
        remove_sim_attributes_1 = RemoveSimAttributes(World=g.Reroute(input=cached.result).props(width=19.0), Mode="Wildcard", Name="sim:prop:*").props(width=160.0)
        apply_each_geometry_cache_1 = ApplyEachGeometryCache(World=world, Cache=remove_sim_attributes_1, **{"Post Sim": True}).props(width=200.0)
        (
            CopySolverData(World=apply_each_geometry_cache_1, Cache=remove_sim_attributes_1).props(width=180.0)
            >> world_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(get_bundle_item, "Item")
        viewer.items.float(vector_math, "Value")
        _warning = g.Warning.info(message=g.Reroute(input=string.result).props(width=19.0))

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1117.71, -131.02), None, (("Attribute", "Vector Math", "Value"), ("Geometry", "Get Bundle Item.001", "Item"), )),
            "Get Bundle Item": ("NodeGetBundleItem", (484.58, -521.55), None, (("Bundle", "Group.004", "World"), )),
            "Get Bundle Item.001": ("NodeGetBundleItem", (699.67, -207.27), None, (("Bundle", "XPBD Solver", "World"), )),
            "Group": ("GeometryNodeGroup", (2703.46, 109.41), None, (("Cache", "Group.007", "World"), ("World", "Group.012", "World"), )),
            "Group Input": ("NodeGroupInput", (-1350.62, 42.26), None, ()),
            "Group Output": ("NodeGroupOutput", (2963.46, 109.41), None, (("World", "Group", "World"), )),
            "Group.001": ("GeometryNodeGroup", (-640.0, 20.0), None, (("Cache", "Group.005", "World"), ("World", "Group.015", "World"), )),
            "Group.002": ("GeometryNodeGroup", (-420.0, 20.0), None, (("Cache", "Group.005", "World"), ("World", "Group.001", "World"), )),
            "Group.003": ("GeometryNodeGroup", (1360.0, 20.0), None, (("World", "Group.008", "World"), )),
            "Group.004": ("GeometryNodeGroup", (260.0, 20.0), None, (("To World Transform", "Group Input.003", "Simulation to World"), ("World", "Group.010", "World"), )),
            "Group.005": ("GeometryNodeGroup", (-840.0, -160.0), None, (("World", "Repeat Input", "Cached"), )),
            "Group.006": ("GeometryNodeGroup", (1580.0, 20.0), None, (("World", "Group.003", "World"), )),
            "Group.007": ("GeometryNodeGroup", (2203.46, 9.41), None, (("World", "Reroute.003", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (1120.0, 20.0), None, (("World", "Group.016", "World"), )),
            "Group.010": ("GeometryNodeGroup", (40.0, 20.0), None, (("World", "Group.014", "World"), )),
            "Group.012": ("GeometryNodeGroup", (2423.46, 109.41), None, (("Cache", "Group.007", "World"), ("World", "Group Input.001", "World"), )),
            "Group.013": ("GeometryNodeGroup", (680.0, 20.0), None, (("To World Transform", "Group Input.004", "Simulation to World"), ("World", "XPBD Solver", "World"), )),
            "Group.014": ("GeometryNodeGroup", (-180.0, 20.0), None, (("To World Transform", "Group Input.007", "Simulation to World"), ("World", "Group.002", "World"), )),
            "Group.015": ("GeometryNodeGroup", (-922.78, 65.08), None, (("To World Transform", "Group Input", "Simulation to World"), ("World", "Group Input", "World"), )),
            "Group.016": ("GeometryNodeGroup", (900.0, 20.0), None, (("To World Transform", "Group Input.004", "Simulation to World"), ("World", "Group.013", "World"), )),
            "Index": ("GeometryNodeInputIndex", (494.8, -454.5), None, ()),
            "Join Strings": ("GeometryNodeStringJoin", (1482.76, -279.68), None, (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Position": ("GeometryNodeInputPosition", (496.24, -397.2), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1019.06, -199.59), None, (("Iterations", "Group Input", "Iterations"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1945.89, 4.43), None, (("Cached", "Group.006", "World"), ("String", "Join Strings", "String"), )),
            "Reroute.002": ("NodeReroute", (2186.09, -105.44), None, (("Input", "Repeat Output", "String"), )),
            "Reroute.003": ("NodeReroute", (2180.74, -46.06), None, (("Input", "Repeat Output", "Cached"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (675.25, -448.58), None, (("Geometry", "Get Bundle Item", "Item"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "String": ("FunctionNodeInputString", (1294.25, -339.55), None, ()),
            "Value to String": ("FunctionNodeValueToString", (1297.48, -195.71), None, (("Value", "Attribute Statistic", "Sum"), )),
            "Vector Math": ("ShaderNodeVectorMath", (849.2, -349.12), None, (("Vector", "Position", "Position"), ("Vector#1", "Sample Index", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (1644.06, -204.88), None, (("Item", "Get Bundle Item.001", "Item"), ("Value", "Vector Math", "Value"), )),
            "Warning": ("GeometryNodeWarning", (2324.46, -250.78), None, (("Message", "Reroute.002", "Output"), )),
            "XPBD Solver": ("GeometryNodeGroup", (460.0, -40.0), None, (("Constraint Iterations", "Group Input.002", "Constraint Steps"), ("Simulation to World", "Group Input.002", "Simulation to World"), ("Solver Output Path", "Group Input.002", "Solver Output Path"), ("Substeps", "Group Input.002", "Substeps"), ("World", "Group.004", "World"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (2223.46, 89.41),
                "parent": None,
                "links": [
                    ("World", "Group.012", "World"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (280.0, -140.0),
                "parent": None,
                "links": [
                    ("Constraint Steps", "XPBD Solver", "Constraint Iterations"),
                    ("Simulation to World", "XPBD Solver", "Simulation to World"),
                    ("Solver Output Path", "XPBD Solver", "Solver Output Path"),
                    ("Substeps", "XPBD Solver", "Substeps"),
                ],
            },
            {
                "name": "Group Input.003",
                "location": (80.0, -80.0),
                "parent": None,
                "links": [
                    ("Simulation to World", "Group.004", "To World Transform"),
                ],
            },
            {
                "name": "Group Input.004",
                "location": (680.0, -100.0),
                "parent": None,
                "links": [
                    ("Simulation to World", "Group.013", "To World Transform"),
                    ("Simulation to World", "Group.016", "To World Transform"),
                ],
            },
            {
                "name": "Group Input.007",
                "location": (-400.0, -120.0),
                "parent": None,
                "links": [
                    ("Simulation to World", "Group.014", "To World Transform"),
                ],
            },
        ]