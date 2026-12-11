from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPProductOfCollocationsMatrices(CustomGeometryGroup):
    _name = "SP - Product of Collocations Matrices"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_product_of_basis", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp_count = tree.inputs.integer("CP Count", 0)
        t_count = tree.inputs.integer("t Count", 0)
        u_count = tree.inputs.integer("U Count", 0)
        basis_u = tree.inputs.float("Basis U", 0.0, hide_value=True)
        basis_v = tree.inputs.float("Basis V", 0.0, hide_value=True)
        basis_support = tree.outputs.geometry("Basis Support")
        value = tree.outputs.float("Value")

        index = g.Index()
        points = g.Points(count=(cp_count * t_count).props(hide=True), radius=0.0).props(hide=True)
        reroute = g.Reroute(input=u_count).props(width=19.0)
        integer_math = (((index.o.index // cp_count).props(hide=True) * reroute).props(hide=True) + (index.o.index % reroute).props(hide=True)).props(hide=True)
        math_1 = (basis_u.point.at(integer_math) * basis_v.point.at((index.o.index // reroute).props(hide=True))).props(hide=True)
        sample_index = g.SampleIndex.point.float(points, math_1, g.Index())

        points >> basis_support
        sample_index >> value