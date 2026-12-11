from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurvatureSecondDerivative(CustomGeometryGroup):
    _name = "SP - Curvature Second Derivative"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        k = tree.inputs.float("k", 3.0, min_value=-10_000.0, max_value=10_000.0)
        k_1 = tree.inputs.float("k'", 3.0, min_value=-10_000.0, max_value=10_000.0)
        v = tree.inputs.float("v", 0.0)
        v_1 = tree.inputs.float("v'", 0.0)
        v_2 = tree.inputs.float("v''", 0.5, min_value=-10_000.0, max_value=10_000.0)
        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), hide_value=True)
        jerk = tree.inputs.vector("Jerk", (0.0, 0.0, 0.0), hide_value=True)
        snap = tree.inputs.vector("Snap", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        d2k_dt2 = tree.outputs.float("d²k/dt²")

        with g.Frame():
            math_1 = (3.0 * v_2 * k + 4.0 * v_1 * k_1) / v
        with g.Frame():
            reroute = g.Reroute(input=v).props(width=19.0)
            reroute_1 = g.Reroute(input=v_1).props(width=19.0)
            math_2 = 12.0 * (reroute_1.o.output * reroute_1).props(hide=True) * k / (reroute.o.output * reroute).props(hide=True)
        with g.Frame():
            vector_math = velocity.cross(acceleration)
            vector_math_1 = velocity.cross(snap).dot(vector_math)
            vector_math_2 = velocity.cross(jerk)
            vector_math_3 = vector_math_2.dot(vector_math_2)
        with g.Frame():
            with g.Frame():
                math_3 = 8.0 * v_1 * vector_math_2.dot(vector_math)
            with g.Frame():
                math_4 = vector_math.length() * v ** 5.0
            with g.Frame():
                math_5 = vector_math_1 + vector_math_3
            math_6 = (math_5 - math_3) / math_4
        math_6 + (math_2 - math_1) >> d2k_dt2