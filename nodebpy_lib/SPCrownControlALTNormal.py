from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCrownControlALTNormal(CustomGeometryGroup):
    _name = "SP - Crown Control [ALT normal]"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 220, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        end_1 = tree.inputs.vector("End 1", (0.0, 0.0, 0.0), hide_value=True)
        end_2 = tree.inputs.vector("End 2", (0.0, 0.0, 0.0), hide_value=True)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        ratio = tree.inputs.float("Ratio", 0.1, min_value=0.0, max_value=1.0, subtype="FACTOR")
        bias = tree.inputs.float("Bias", 0.0, min_value=-1.0, max_value=1.0, subtype="FACTOR")
        spread = tree.inputs.float("Spread", 0.0, min_value=0.0, max_value=1.0)
        config = tree.inputs.integer("Config", 0, structure_type="SINGLE", force_non_field=True)
        input = tree.inputs.boolean("Input", False, structure_type="SINGLE", force_non_field=True)
        position = tree.outputs.vector("Position")

        with g.Frame("Factor between ends"):
            with g.Frame("Bias"):
                math_1 = bias / 2.0 + 0.5
            with g.Frame("Bias and spread"):
                reroute = g.Reroute(input=spread).props(width=9.5)
                reroute_1 = g.Reroute(input=bias).props(width=9.5)
                math_2 = (1.0 + reroute_1 - reroute) / 3.0
                math_3 = (2.0 + reroute_1 + reroute) / 3.0
            switch = input.switch.float(math_1, math_2)
        reroute_2 = g.Reroute(input=normal).props(width=9.5)
        reroute_3 = g.Reroute(input=spread).props(width=9.5)
        reroute_4 = g.Reroute(input=bias).props(width=9.5)
        reroute_5 = g.Reroute(input=ratio).props(width=9.5)
        with g.Frame("Points info"):
            reroute_6 = g.Reroute(input=end_2).props(width=9.5)
            reroute_7 = g.Reroute(input=end_1).props(width=9.5)
        with g.Frame():
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=9.5)
            reroute_9 = g.Reroute(input=reroute_7.o.output).props(width=9.5)
            mix = g.Mix.vector(math_3, reroute_9, reroute_8, clamp_factor=False).props(hide=True)
            mix_1 = g.Mix.vector(switch, reroute_9, reroute_8, clamp_factor=False).props(hide=True)
        with g.Frame("Tangent"):
            vector_math = (reroute_6.o.output - reroute_7).props(hide=True)
        reroute_10 = g.Reroute(input=reroute_7.o.output.distance(reroute_6).props(hide=True)).props(label="Length", width=9.5)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=9.5)
        with g.Frame("Max height point"):
            with g.Frame():
                mix_2 = g.Mix.vector((math_1 + 0.5) / 2.0, reroute_9, reroute_8, clamp_factor=False)
            math_4 = (reroute_5.o.output * reroute_11).props(hide=True)
            switch_1 = input.switch.float((math_4 * 2.0).props(label="*2", hide=True), (math_4 * 1.3333334).props(label="*4/3", hide=True))
            vector_math_1 = (mix_2.o.result_vector + (reroute_2.o.output * math_4).props(hide=True)).props(hide=True)
        with g.Frame("Gizmos"):
            reroute_12 = g.Reroute(input=vector_math).props(width=9.5, mute=True)
            reroute_13 = g.Reroute(input=vector_math_1).props(width=9.5)
            _linear_gizmo = g.LinearGizmo(value=((reroute_4.o.output * (reroute_11.o.output / 4.0).props(hide=True)).props(hide=True),), position=reroute_13, direction=reroute_12, color_id="X")
            _linear_gizmo_1 = g.LinearGizmo(value=(math_4,), position=reroute_13, direction=reroute_2, color_id="Z")
            _linear_gizmo_2 = g.LinearGizmo(value=(reroute_3,), position=reroute_13, direction=((0.0, 0.0, 0.0) - reroute_12).props(width=100.0, hide=True), draw_style="BOX")
        reroute_14 = g.Reroute(input=(reroute_2.o.output * switch_1).props(hide=True)).props(width=9.5)
        vector_math_2 = (mix_1.o.result_vector + reroute_14).props(hide=True)
        vector_math_3 = (mix.o.result_vector + reroute_14).props(hide=True)
        with g.Frame():
            index = g.Index()
            reroute_15 = g.Reroute(input=reroute_6.o.output).props(width=9.5)
            reroute_16 = g.Reroute(input=reroute_7.o.output).props(width=9.5)
            index_switch = g.IndexSwitch.vector(index, (reroute_16, reroute_15))
            index_switch_1 = g.IndexSwitch.vector(index, (reroute_16, vector_math_2, reroute_15))
            index_switch_2 = g.IndexSwitch.vector(index, (reroute_16, vector_math_2, vector_math_3, reroute_15))
        (
            g.IndexSwitch.vector(g.Reroute(input=config).props(width=9.5), (index_switch, index_switch_1, index_switch_2))
            >> position
        )