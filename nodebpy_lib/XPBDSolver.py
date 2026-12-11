from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class XPBDSolver(CustomGeometryGroup):
    _name = "XPBD Solver"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 120}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World", description="World state that is updated by the solver")
        delta_time = tree.inputs.float("Delta Time", 0.04, min_value=0.0, subtype="TIME_ABSOLUTE")
        filter = tree.inputs.string("Filter", "", description="Filters the geometry sets to process based on their tags", optional_label=True)
        simulation_to_world = tree.inputs.matrix("Simulation to World")
        with tree.inputs.panel("Solver", default_closed=True):
            substeps = tree.inputs.integer("Substeps", 10, min_value=1)
            constraint_iterations = tree.inputs.integer("Constraint Iterations", 1, min_value=1)
            solver_output_path = tree.inputs.string("Solver Output Path", "", description="Optional output path in the world bundle for solver data", optional_label=True)
        world_1 = tree.outputs.bundle("World")

        with g.Frame("Evaluate substeps one at a time"):
            math_1 = 1.0 / substeps
            repeat_zone = g.RepeatZone(substeps)
            world_2 = repeat_zone.items.bundle(world, "World")
            math_2 = (repeat_zone.iteration * math_1).props(hide=True)
            xpbd_solver = g.XPBDSolver(world=world_2.current, delta_time=(delta_time / substeps).props(hide=True), filter=filter, simulation_to_world=simulation_to_world, constraint_iterations=constraint_iterations, solver_path=solver_output_path, begin=math_2, end=(math_2 + math_1).props(hide=True), substeps=1).props(width=186.76)
            xpbd_solver >> world_2.next
        with g.Frame("Evaluate all substeps at once"):
            xpbd_solver_1 = g.XPBDSolver(world=world, delta_time=delta_time, filter=filter, simulation_to_world=simulation_to_world, substeps=substeps, constraint_iterations=constraint_iterations, solver_path=solver_output_path).props(width=186.76)
        with g.Frame("The result of approaches should be equal", shrink=False).props(width=460.0, height=209.21):
            switch = g.Switch.bundle(false=xpbd_solver_1, true=world_2.result)

        switch >> world_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (90.0, 135.98), None, ()),
            "Frame.001": ("NodeFrame", (-450.0, -240.0), None, ()),
            "Frame.002": ("NodeFrame", (710.0, -23.79), None, ()),
            "Group Input": ("NodeGroupInput", (30.0, -55.98), "Frame", ()),
            "Group Output": ("NodeGroupOutput", (1280.0, -80.0), None, (("World", "Switch", "Output"), )),
            "Math": ("ShaderNodeMath", (230.0, -40.0), "Frame.001", (("Value", "Group Input.001", "Delta Time"), ("Value#1", "Group Input.001", "Substeps"), )),
            "Math.001": ("ShaderNodeMath", (230.0, -320.0), "Frame.001", (("Value#1", "Group Input.004", "Substeps"), )),
            "Math.002": ("ShaderNodeMath", (410.0, -300.0), "Frame.001", (("Value", "Repeat Input", "Iteration"), ("Value#1", "Math.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (410.0, -340.0), "Frame.001", (("Value", "Math.002", "Value"), ("Value#1", "Math.001", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (230.0, -80.0), "Frame.001", (("Iterations", "Group Input.001", "Substeps"), ("World", "Group Input.001", "World"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (810.0, -80.0), "Frame.001", (("World", "XPBD Solver Test Wrapper.001", "World"), )),
            "Switch": ("GeometryNodeSwitch", (150.0, -36.21), "Frame.002", (("False", "XPBD Solver Test Wrapper", "World"), ("True", "Repeat Output", "World"), )),
            "XPBD Solver Test Wrapper": ("GeometryNodeXPBDSolver", (210.0, -55.98), "Frame", (("Constraint Iterations", "Group Input", "Constraint Iterations"), ("Delta Time", "Group Input", "Delta Time"), ("Filter", "Group Input", "Filter"), ("Simulation to World", "Group Input", "Simulation to World"), ("Solver Path", "Group Input", "Solver Output Path"), ("Substeps", "Group Input", "Substeps"), ("World", "Group Input", "World"), )),
            "XPBD Solver Test Wrapper.001": ("GeometryNodeXPBDSolver", (590.0, -80.0), "Frame.001", (("Begin", "Math.002", "Value"), ("Constraint Iterations", "Group Input.002", "Constraint Iterations"), ("Delta Time", "Math", "Value"), ("End", "Math.003", "Value"), ("Filter", "Group Input.002", "Filter"), ("Simulation to World", "Group Input.002", "Simulation to World"), ("Solver Path", "Group Input.002", "Solver Output Path"), ("World", "Repeat Input", "World"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (30.0, -60.0),
                "parent": "Frame.001",
                "links": [
                    ("Delta Time", "Math", "Value"),
                    ("Substeps", "Math", "Value#1"),
                    ("Substeps", "Repeat Input", "Iterations"),
                    ("World", "Repeat Input", "World"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (410.0, -160.0),
                "parent": "Frame.001",
                "links": [
                    ("Constraint Iterations", "XPBD Solver Test Wrapper.001", "Constraint Iterations"),
                    ("Filter", "XPBD Solver Test Wrapper.001", "Filter"),
                    ("Simulation to World", "XPBD Solver Test Wrapper.001", "Simulation to World"),
                    ("Solver Output Path", "XPBD Solver Test Wrapper.001", "Solver Path"),
                ],
            },
            {
                "name": "Group Input.004",
                "location": (50.0, -400.0),
                "parent": "Frame.001",
                "links": [
                    ("Substeps", "Math.001", "Value#1"),
                ],
            },
        ]