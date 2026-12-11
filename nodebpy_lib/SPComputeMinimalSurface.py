from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Damping import Damping
from nodebpy_lib.PinPositions import PinPositions
from nodebpy_lib.SetGeoUpdaterSimulatedTopology import SetGeoUpdaterSimulatedTopology
from nodebpy_lib.SetMass import SetMass
from nodebpy_lib.XPBDSimulationSPEdited import XPBDSimulationSPEdited


class SPComputeMinimalSurface(CustomGeometryGroup):
    _name = "SP - Compute Minimal Surface "
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Simulate dynamic cloth behavior on mesh geometry", "default_group_node_width": 210, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="The static cloth mesh.", structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 128, min_value=0)
        pin = tree.inputs.boolean("Pin", True, hide_value=True, structure_type="FIELD")
        effectors = tree.inputs.bundle("Effectors")
        with tree.inputs.panel("Solver", description="Settings affecting the solver speed and quality.", default_closed=True):
            substeps = tree.inputs.integer("Substeps", 5, description="Number of simulation steps per frame.", min_value=1, structure_type="SINGLE", force_non_field=True)
            constraint_steps = tree.inputs.integer("Constraint Steps", 15, description="Number of steps done to solve constraints in each substep.", min_value=1, structure_type="SINGLE", force_non_field=True)
            simulation_to_world = tree.inputs.matrix("Simulation to World", description="Custom simulation space (by default, simulation space is world space).", structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Structure", description="Settings for structural constraints like bendiness and stretchiness.", default_closed=True):
            mass = tree.inputs.float("Mass", 1.0, description="Mass assigned to each vertex in the solver.", min_value=0.0, structure_type="FIELD", subtype="MASS")
            _friction = tree.inputs.float("Friction", 0.5, description="Friction coefficient for each vertex.", min_value=0.0, structure_type="FIELD")
        with tree.inputs.panel("Damping", description="Damping settings for increased simulation stability.", default_closed=True):
            linear_damping = tree.inputs.float("Linear Damping", 1.0, description="Damping increases the stability of the simulation while also slowing it down.", min_value=0.0, structure_type="FIELD")
        geometry_1 = tree.outputs.geometry("Geometry", description="The simulated cloth mesh.")
        residual_error = tree.outputs.float("Residual Error", description="Average relative constraint error. 1 is good, higher is worse.")
        with tree.panel("Effectors", description="Optional additional simulation effectors.", default_closed=True, reuse=False):
            pass

        with g.Frame("Damping"):
            combine_bundle = g.CombineBundle()
            combine_bundle.items.bundle(Damping(Linear=linear_damping, Angular=1.0), "Damping")
        with g.Frame("Capture original"):
            capture = g.CaptureAttribute.point(geometry=geometry)
            position = capture.items.vector(g.Position(), "Position")
        with g.Frame("Pin Positions"):
            pin_positions = PinPositions(Selection=pin, Position=position.output, **{"Error Threshold": 0.000001}).props(width=200.0)
            combine_bundle_1 = g.CombineBundle()
            combine_bundle_1.items.bundle(pin_positions, "Pin Positions")
        with g.Frame("Setup Sim Geometry"):
            set_geo_updater_simulated_topology = SetGeoUpdaterSimulatedTopology(Geometry=SetMass(Geometry=capture.o.geometry, Mass=mass).props(width=160.0)).props(width=260.0)
            combine_bundle_2 = g.CombineBundle()
            combine_bundle_2.items.geometry(set_geo_updater_simulated_topology, "Geometry")
        with g.Frame("Edge Length Constraint"):
            combine_bundle_3 = g.CombineBundle()
            combine_bundle_3.items.string("Blender.Constraint.EdgeLength", "Type")
            combine_bundle_3.items.string(name="filter")
            combine_bundle_3.items.float(g.Value(0.001).props(label="Length"), "rest_length")
            combine_bundle_3.items.float(1.0, "compliance")
            combine_bundle_3.items.float(0.000001, "error_threshold")
            combine_bundle_4 = g.CombineBundle()
            combine_bundle_4.items.bundle(combine_bundle_3.o.bundle, "Edge Length")
        join_bundle = g.JoinBundle((combine_bundle_2.o.bundle, combine_bundle_1.o.bundle, combine_bundle_4.o.bundle, combine_bundle.o.bundle))
        combine_bundle_5 = g.CombineBundle()
        combine_bundle_5.items.bundle(join_bundle, "Cloth")
        combine_bundle_5.items.bundle(effectors, "Effectors")
        xpbd_simulation_sp_edited = XPBDSimulationSPEdited(World=combine_bundle_5.o.bundle, Substeps=substeps, **{"Constraint Steps": constraint_steps, "Simulation to World": simulation_to_world, "Solver Output Path": "SolverData"}, Iterations=iterations).props(width=246.42)
        xpbd_simulation_sp_edited.o.world.get.geometry("Cloth/Geometry") >> geometry_1
        get_bundle_item = g.GetBundleItem.float(xpbd_simulation_sp_edited, "SolverData/residual_error", structure_type="SINGLE")

        get_bundle_item.o.item >> residual_error

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (210.24, -35.83), "Frame.003", (("Geometry", "Group Input.006", "Geometry"), ("Position", "Position", "Position"), )),
            "Combine Bundle": ("NodeCombineBundle", (271.24, -35.86), "Frame.005", (("Pin Positions", "Pin Positions", "Constraint"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (520.35, -37.46), "Frame.004", (("Geometry", "Group.003", "Geometry"), )),
            "Combine Bundle.003": ("NodeCombineBundle", (522.16, -65.78), "Frame.006", (("Edge Length", "Combine Bundle.012", "Bundle"), )),
            "Combine Bundle.004": ("NodeCombineBundle", (210.21, -35.89), "Frame.008", (("Damping", "Damping", "Damping"), )),
            "Combine Bundle.006": ("NodeCombineBundle", (100.0, -434.36), None, (("Cloth", "Join Bundle", "Bundle"), ("Effectors", "Group Input.006", "Effectors"), )),
            "Combine Bundle.012": ("NodeCombineBundle", (247.57, -35.89), "Frame.006", (("rest_length", "Value", "Value"), )),
            "Damping": ("GeometryNodeGroup", (30.21, -35.89), "Frame.008", (("Linear", "Group Input.006", "Linear Damping"), )),
            "Frame.003": ("NodeFrame", (-1459.06, 15.92), None, ()),
            "Frame.004": ("NodeFrame", (-988.41, 103.27), None, ()),
            "Frame.005": ("NodeFrame", (-751.24, -198.49), None, ()),
            "Frame.006": ("NodeFrame", (-986.29, -476.96), None, ()),
            "Frame.008": ("NodeFrame", (-687.18, -746.44), None, ()),
            "Get Bundle Item": ("NodeGetBundleItem", (693.25, -388.38), None, (("Bundle", "XPBD Simulation", "World"), )),
            "Get Bundle Item.001": ("NodeGetBundleItem", (693.25, -568.38), None, (("Bundle", "XPBD Simulation", "World"), )),
            "Group Input.006": ("NodeGroupInput", (-1962.11, -465.67), None, ()),
            "Group Output": ("NodeGroupOutput", (975.68, -461.32), None, (("Geometry", "Get Bundle Item", "Item"), ("Residual Error", "Get Bundle Item.001", "Item"), )),
            "Group.003": ("GeometryNodeGroup", (228.56, -36.17), "Frame.004", (("Geometry", "Set Inertia", "Geometry"), )),
            "Join Bundle": ("NodeJoinBundle", (-80.0, -434.36), None, (("Bundle", "Combine Bundle", "Bundle"), ("Bundle", "Combine Bundle.001", "Bundle"), ("Bundle", "Combine Bundle.003", "Bundle"), ("Bundle", "Combine Bundle.004", "Bundle"), )),
            "Pin Positions": ("GeometryNodeGroup", (30.44, -54.22), "Frame.005", (("Position", "Capture Attribute", "Position"), ("Selection", "Group Input.006", "Pin"), )),
            "Position": ("GeometryNodeInputPosition", (30.24, -135.83), "Frame.003", ()),
            "Set Inertia": ("GeometryNodeGroup", (29.96, -36.26), "Frame.004", (("Geometry", "Capture Attribute", "Geometry"), ("Mass", "Group Input.006", "Mass"), )),
            "Value": ("ShaderNodeValue", (30.4, -88.06), "Frame.006", ()),
            "XPBD Simulation": ("GeometryNodeGroup", (330.3, -446.65), None, (("Constraint Steps", "Group Input.006", "Constraint Steps"), ("Iterations", "Group Input.006", "Iterations"), ("Simulation to World", "Group Input.006", "Simulation to World"), ("Substeps", "Group Input.006", "Substeps"), ("World", "Combine Bundle.006", "Bundle"), )),
        }