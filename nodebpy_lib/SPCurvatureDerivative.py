from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurvatureDerivative(CustomGeometryGroup):
    _name = "SP - Curvature Derivative"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        k = tree.inputs.float("k", 3.0, description="Curvature", min_value=-10_000.0, max_value=10_000.0)
        v = tree.inputs.float("v", 0.0)
        v_1 = tree.inputs.float("v'", 0.0)
        n = tree.inputs.vector("N", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        jerk = tree.inputs.vector("Jerk", (0.0, 0.0, 0.0), hide_value=True)
        dk_dt = tree.outputs.float("dk/dt")

        reroute = g.Reroute(input=v).props(width=19.0)
        with g.Frame():
            reroute_1 = g.Reroute(input=v).props(width=19.0)
            math_1 = ((reroute_1.o.output * reroute_1).props(hide=True) * acceleration.dot(jerk)).props(hide=True)
        math_2 = (g.Reroute(input=k).props(width=19.0).o.output * g.Reroute(input=v_1).props(width=19.0)).props(hide=True)
        (
            jerk.dot(n) / (reroute.o.output * reroute) - 3.0 * math_2 / g.Reroute(input=v).props(width=19.0)
            >> dk_dt
        )
        with g.Frame():
            vector_math = velocity.dot(acceleration)
            math_3 = (vector_math * velocity.dot(jerk)).props(hide=True)
        with g.Frame("h"):
            vector_math_1 = velocity.cross(acceleration).length()
        with g.Frame():
            math_4 = (vector_math_1 * v ** 3.0).props(hide=True)
        _math_5 = (math_1 - math_3) / math_4 - vector_math_1 * 3.0 * vector_math / v ** 5.0