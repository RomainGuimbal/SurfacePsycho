from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPNormalizedDerivativesFromFrenetSerretConstantsWRONG(CustomGeometryGroup):
    _name = "SP - Normalized Derivatives from Frenet-Serret Constants WRONG"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 360, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tension = tree.inputs.float("Tension", 1.0, structure_type="SINGLE", force_non_field=True)
        tangent = tree.inputs.vector("Tangent", (0.0, 0.0, 0.0), hide_value=True)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        binormal = tree.inputs.vector("Binormal", (0.0, 0.0, 0.0), hide_value=True)
        k = tree.inputs.float("k", 0.0)
        dk_ds = tree.inputs.float("dk/ds", 0.0)
        d2k_ds2 = tree.inputs.float("d²k/ds²", 0.0)
        node = tree.inputs.float("τ", 0.0)
        d_ds = tree.inputs.float("dτ/ds", 0.0)
        velocity = tree.outputs.vector("Velocity")
        acceleration = tree.outputs.vector("Acceleration")
        jerk = tree.outputs.vector("Jerk")
        snap = tree.outputs.vector("Snap")

        reroute = g.Reroute(input=(tension * d_ds).props(hide=True)).props(width=19.0)
        reroute_1 = g.Reroute(input=d2k_ds2).props(width=19.0)
        reroute_2 = g.Reroute(input=(tension * dk_ds).props(hide=True)).props(width=19.0)
        reroute_3 = g.Reroute(input=tangent).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=normal).props(width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=g.Reroute(input=tension).props(width=19.0).o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=node).props(width=19.0)
        reroute_8 = g.Reroute(input=binormal).props(width=19.0)
        reroute_9 = g.Reroute(input=k).props(width=19.0)
        with g.Frame():
            reroute_10 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            math_1 = (reroute_13.o.output * (reroute_12.o.output * reroute_12).props(hide=True)).props(hide=True)
            math_2 = (g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output - (reroute_13.o.output ** 3.0 + math_1).props(hide=True)).props(hide=True)
            math_3 = (reroute_13.o.output * g.Reroute(input=reroute.o.output).props(width=19.0)).props(hide=True)
            vector_math = g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output * ((2.0 * reroute_10 * reroute_11).props(hide=True) + math_3).props(hide=True)
            vector_math_1 = g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output * ((reroute_13.o.output * reroute_10).props(hide=True) * 3.0)
            vector_math_2 = (g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output * math_2 - vector_math_1).props(hide=True)
            vector_math_3 = (vector_math_2 + vector_math).props(hide=True)
        with g.Frame():
            reroute_14 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            vector_math_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output * (reroute_15.o.output * reroute_15).props(hide=True)
            vector_math_5 = g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output * (reroute_7.o.output * reroute_14).props(hide=True)
            vector_math_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output * g.Reroute(input=reroute_2.o.output).props(width=19.0)
            vector_math_7 = ((vector_math_6 - vector_math_4).props(hide=True) + vector_math_5).props(hide=True)
        vector_math_8 = reroute_5.o.output * reroute_9
        with g.Frame():
            reroute_16 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_17 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_4.o.output * reroute_16 >> velocity
            vector_math_8 * (reroute_17.o.output * reroute_17) >> acceleration
            vector_math_7 * reroute_6.o.output ** 3.0 >> jerk
            vector_math_3 * reroute_6.o.output ** 4.0 >> snap
        viewer = g.Viewer()
        viewer.items.float(reroute_16, "Tension")