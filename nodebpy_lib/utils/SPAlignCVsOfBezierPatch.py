from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPAlignCVsOfBezierPatch(CustomGeometryGroup):
    _name = "SP - Align CVs of Bezier Patch"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_correct_curvature_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        row_0 = tree.inputs.vector("Row 0", (0.0, 0.0, 0.0), hide_value=True)
        row_1 = tree.inputs.vector("Row 1", (0.0, 0.0, 0.0), hide_value=True)
        row_2 = tree.inputs.vector("Row 2", (0.0, 0.0, 0.0), hide_value=True)
        row_3 = tree.inputs.vector("Row 3", (0.0, 0.0, 0.0), hide_value=True)
        row_4 = tree.inputs.vector("Row 4", (0.0, 0.0, 0.0), hide_value=True)
        k = tree.inputs.integer("k", 0)
        n = tree.inputs.integer("n", 0)
        row_0_1 = tree.outputs.vector("Row 0")
        row_1_1 = tree.outputs.vector("Row 1")
        row_2_1 = tree.outputs.vector("Row 2")
        row_3_1 = tree.outputs.vector("Row 3")
        row_4_1 = tree.outputs.vector("Row 4")

        integer_math = (n - 1).props(label="n")
        integer_math_1 = (k - 1).props(label="k")
        with g.Frame():
            with g.Frame():
                with g.Frame("k(k-1)"):
                    reroute = g.Reroute(input=integer_math_1).props(width=19.0)
                    integer_math_2 = (reroute.o.output - 1) * reroute
                integer_math_3 = (reroute.o.output - 2) * integer_math_2
            integer_math_4 = (reroute.o.output - 3) * integer_math_3
        with g.Frame():
            with g.Frame():
                with g.Frame("n(n-1)"):
                    reroute_1 = g.Reroute(input=integer_math).props(width=19.0)
                    integer_math_5 = (reroute_1.o.output - 1) * reroute_1
                integer_math_6 = (reroute_1.o.output - 2) * integer_math_5
            integer_math_7 = (reroute_1.o.output - 3) * integer_math_6
        reroute_2 = g.Reroute(input=g.Reroute(input=g.Reroute(input=row_3).props(width=19.0).o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=g.Reroute(input=row_4).props(width=19.0).o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=row_0).props(width=19.0)
        g.Reroute(input=reroute_4.o.output).props(width=19.0) >> row_0_1
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=row_1).props(width=19.0)
        with g.Frame("P1"):
            reroute_8 = g.Reroute(input=integer_math).props(label="n", width=19.0)
            reroute_9 = g.Reroute(input=integer_math_1).props(label="k", width=19.0)
            math_1 = (g.Math.subtract(reroute_9, reroute_8).props(label="k-n").o.value / reroute_9).props(label="k_n/k")
            vector_math = g.Reroute(input=reroute_7.o.output).props(label="P11", width=19.0).o.output * (reroute_8.o.output / reroute_9).props(label="n/k")
            vector_math_1 = vector_math + g.Reroute(input=reroute_4.o.output).props(label="P0", width=19.0).o.output * math_1
        reroute_10 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=g.Reroute(input=row_2).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("P2"):
            reroute_13 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            vector_math_2 = g.Reroute(input=reroute_12.o.output).props(width=19.0).o.output + g.Reroute(input=reroute_10.o.output).props(width=19.0).o.output * -2.0
            vector_math_3 = (vector_math_2 + reroute_13) * (integer_math_5 / integer_math_2) + vector_math_1 * 2.0 - reroute_13
        reroute_14 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        with g.Frame("P3"):
            reroute_15 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            vector_math_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output - g.Reroute(input=reroute_14.o.output).props(width=19.0).o.output * 3.0
            vector_math_5 = g.Reroute(input=reroute_11.o.output).props(width=19.0).o.output * 3.0 - reroute_15 + vector_math_4
            vector_math_6 = vector_math_5 * (integer_math_6 / integer_math_3) - vector_math_1 * 3.0 + vector_math_3 * 3.0
            vector_math_7 = vector_math_6 + reroute_15
        with g.Frame("P4"):
            reroute_16 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            vector_math_8 = g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output - g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output * 4.0
            vector_math_9 = reroute_16.o.output - g.Reroute(input=reroute_11.o.output).props(width=19.0).o.output * 4.0
            vector_math_10 = vector_math_9 + vector_math_8 + g.Reroute(input=reroute_14.o.output).props(width=19.0).o.output * 6.0
            vector_math_11 = vector_math_10 * (integer_math_7 / integer_math_4) + vector_math_1 * 4.0 - vector_math_3 * 6.0
            vector_math_12 = vector_math_11 + vector_math_7 * 4.0 - reroute_16
        g.Reroute(input=vector_math_1).props(width=19.0) >> row_1_1
        g.Reroute(input=vector_math_3).props(width=19.0) >> row_2_1
        g.Reroute(input=vector_math_7).props(width=19.0) >> row_3_1
        g.Reroute(input=vector_math_12).props(width=19.0) >> row_4_1