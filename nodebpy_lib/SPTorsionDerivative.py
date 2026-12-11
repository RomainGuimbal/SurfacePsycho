from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPTorsionDerivative(CustomGeometryGroup):
    _name = "SP - Torsion Derivative"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        node = tree.inputs.float("τ", 0.5, min_value=-10_000.0, max_value=10_000.0)
        k = tree.inputs.float("k", 0.5, min_value=-10_000.0, max_value=10_000.0)
        dk_dt = tree.inputs.float("dk/dt", 0.5, min_value=-10_000.0, max_value=10_000.0)
        v = tree.inputs.float("v", 0.5, min_value=-10_000.0, max_value=10_000.0)
        v_1 = tree.inputs.float("v'", 0.5, min_value=-10_000.0, max_value=10_000.0)
        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), hide_value=True)
        jerk = tree.inputs.vector("Jerk", (0.0, 0.0, 0.0), hide_value=True)
        snap = tree.inputs.vector("Snap", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        d_dt = tree.outputs.float("dτ/dt")

        with g.Frame("h"):
            vector_math = velocity.cross(acceleration)
        vector_math_1 = vector_math.dot(vector_math).props(label="h2")
        reroute = g.Reroute(input=vector_math_1).props(width=19.0)
        vector_math_2 = vector_math.dot(snap)
        with g.Frame():
            with g.Frame():
                reroute_1 = g.Reroute(input=k).props(width=19.0)
                math_1 = (v * (reroute_1.o.output * reroute_1).props(hide=True)).props(hide=True)
            _math_2 = vector_math_2 / math_1 - dk_dt * 2.0 * node / k
        math_3 = vector_math.dot(jerk) * 2.0 * vector_math.dot(velocity.cross(jerk)) / (reroute.o.output * reroute).props(label="h^4")
        math_4 = vector_math.dot(snap) / vector_math_1 - math_3
        with g.Frame():
            reroute_2 = g.Reroute(input=vector_math).props(width=19.0)
            math_5 = (vector_math_2 - node * 2.0 * vector_math.dot(velocity.cross(jerk))) / (reroute_2.o.output.dot(reroute_2).props(hide=True) * v).props(mute=True)
            _math_6 = (math_5 - node * v_1 / v).props(mute=True)
            viewer = g.Viewer()
            viewer.items.float(math_4, "Value")

        math_5 >> d_dt