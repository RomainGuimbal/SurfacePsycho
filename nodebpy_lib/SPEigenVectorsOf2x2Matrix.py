from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEigenVectorsOf2x2Matrix(CustomGeometryGroup):
    _name = "SP - Eigen Vectors of 2x2 Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_eigen_vectors_of_2x2_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        n_1 = tree.inputs.float("λ1", 0.5, min_value=-10_000.0, max_value=10_000.0)
        n_2 = tree.inputs.float("λ2", 0.5, min_value=-10_000.0, max_value=10_000.0)
        a = tree.inputs.float("a", 0.5, min_value=-10_000.0, max_value=10_000.0)
        b = tree.inputs.float("b", 0.0, min_value=-10_000.0, max_value=10_000.0)
        c_ = tree.inputs.float("c", 0.0)
        d = tree.inputs.float("d", 0.5, min_value=-10_000.0, max_value=10_000.0)
        x1 = tree.outputs.float("x1")
        y1 = tree.outputs.float("y1")
        x2 = tree.outputs.float("x2")
        y2 = tree.outputs.float("y2")

        reroute = g.Reroute(input=c_).props(width=19.0)
        boolean_math = (g.Compare.float.equal(reroute, 0.0, 0.000001).o.result & g.Compare.float.equal(n_2, d, 0.0000001)).props(hide=True)
        reroute_1 = g.Reroute(input=b).props(width=19.0)
        boolean_math_1 = (g.Compare.float.equal(reroute_1, 0.0, 0.0000001).o.result & g.Compare.float.equal(n_1, a, 0.0000001)).props(hide=True)
        with g.Frame():
            math_1 = (g.Reroute(input=n_2).props(width=19.0).o.output - g.Reroute(input=d).props(width=19.0)).props(hide=True)
            math_2 = (g.Reroute(input=n_1).props(width=19.0).o.output - g.Reroute(input=a).props(width=19.0)).props(hide=True)
            reroute_2 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(label="x1", width=19.0)
            reroute_3 = g.Reroute(input=math_2).props(label="y1", width=19.0)
            reroute_4 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(label="y2", width=19.0)
            reroute_5 = g.Reroute(input=math_1).props(label="x2", width=19.0)
        boolean_math_1.switch.float(reroute_2, 1.0) >> x1
        boolean_math_1.switch.float(reroute_3) >> y1
        boolean_math.switch.float(reroute_5) >> x2
        boolean_math.switch.float(reroute_4, 1.0) >> y2