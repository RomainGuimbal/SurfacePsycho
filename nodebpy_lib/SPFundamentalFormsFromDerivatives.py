from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPFundamentalFormsFromDerivatives(CustomGeometryGroup):
    _name = "SP - Fundamental Forms from Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_fundamental_forms_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        su = tree.inputs.vector("Su", (0.0, 0.0, 0.0), hide_value=True)
        suu = tree.inputs.vector("Suu", (0.0, 0.0, 0.0), hide_value=True)
        suv = tree.inputs.vector("Suv", (0.0, 0.0, 0.0), hide_value=True)
        svv = tree.inputs.vector("Svv", (0.0, 0.0, 0.0), hide_value=True)
        sv = tree.inputs.vector("Sv", (0.0, 0.0, 0.0), hide_value=True)
        flipped_normal = tree.inputs.boolean("Flipped Normal", False)
        e = tree.outputs.float("E")
        f = tree.outputs.float("F")
        g_ = tree.outputs.float("G")
        l = tree.outputs.float("L")
        m = tree.outputs.float("M")
        n = tree.outputs.float("N")
        normal = tree.outputs.vector("Normal")
        u_derivative = tree.outputs.vector("U Derivative")
        v_derivative = tree.outputs.vector("V Derivative")
        fundamental_forms = tree.outputs.bundle("Fundamental Forms")

        reroute = g.Reroute(input=su).props(width=19.0)
        with g.Frame("Normal"):
            with g.Frame():
                reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
                switch = flipped_normal.switch.vector(reroute_1, ((0.0, 0.0, 0.0) - reroute_1).props(hide=True)).props(hide=True)
            vector_math = switch.cross(sv).normalize()
        with g.Frame("Metric tensor"):
            reroute_2 = g.Reroute(input=suu).props(label="x_uu", width=19.0)
            reroute_3 = g.Reroute(input=suv).props(label="x_uv", width=19.0)
            reroute_4 = g.Reroute(input=svv).props(label="x_vv", width=19.0)
        reroute_5 = g.Reroute(input=sv).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute.o.output).props(width=19.0)
        with g.Frame():
            reroute_7 = g.Reroute(input=reroute_6.o.output).props(label="x_u", width=19.0)
            reroute_8 = g.Reroute(input=reroute_5.o.output).props(label="x_v", width=19.0)
            reroute_9 = g.Reroute(input=reroute_7.o.output.dot(reroute_7)).props(label="g11", width=19.0)
            reroute_10 = g.Reroute(input=reroute_7.o.output.dot(reroute_8)).props(label="g12", width=19.0)
            reroute_11 = g.Reroute(input=reroute_8.o.output.dot(reroute_8)).props(label="g22", width=19.0)
        with g.Frame():
            reroute_12 = g.Reroute(input=vector_math).props(label="normal", width=19.0)
            reroute_13 = g.Reroute(input=reroute_2.o.output.dot(reroute_12)).props(label="h11", width=19.0)
            reroute_14 = g.Reroute(input=reroute_3.o.output.dot(reroute_12)).props(label="h12", width=19.0)
            reroute_15 = g.Reroute(input=reroute_4.o.output.dot(reroute_12)).props(label="h22", width=19.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.float(reroute_9, "E")
        combine_bundle.items.float(reroute_10, "F")
        combine_bundle.items.float(reroute_11, "G")
        combine_bundle.items.float(reroute_13, "L")
        combine_bundle.items.float(reroute_14, "M")
        combine_bundle.items.float(reroute_15, "N")
        combine_bundle.items.vector(vector_math, "Normal")
        combine_bundle.items.vector(su, "U Derivative")
        combine_bundle.items.vector(sv, "V Derivative")

        reroute_9 >> e
        reroute_10 >> f
        reroute_11 >> g_
        reroute_13 >> l
        reroute_14 >> m
        reroute_15 >> n
        vector_math >> normal
        su >> u_derivative
        sv >> v_derivative
        combine_bundle.o.bundle >> fundamental_forms