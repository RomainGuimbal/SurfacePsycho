from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPInitBasis(CustomGeometryGroup):
    _name = "SP - Init Basis "
    _color_tag = "CONVERTER"
    _tree_properties = {"node_tool_idname": "geometry.sp_init_basis_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        knot = tree.inputs.float("knot", 0.0)
        t = tree.inputs.float("t", 0.0)
        cp_count = tree.inputs.integer("CP Count", 0)
        cp_i = tree.inputs.integer("CP i", 0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0)
        zero_basis = tree.outputs.float("Zero Basis")

        boolean_math = (t == max_parameter).props(width=145.35) & g.Compare.integer.equal(cp_i, (cp_count - 1).props(hide=True))
        reroute = g.Reroute(input=cp_i).props(width=19.0)
        reroute_1 = g.Reroute(input=knot).props(width=19.0)
        reroute_2 = g.Reroute(input=t).props(width=19.0)
        boolean_math_1 = (reroute_2 >= reroute_1.o.output.point.at(reroute)) & (reroute_2 < reroute_1.o.output.point.at((reroute.o.output + 1).props(hide=True)))
        (boolean_math_1 | boolean_math) >> zero_basis