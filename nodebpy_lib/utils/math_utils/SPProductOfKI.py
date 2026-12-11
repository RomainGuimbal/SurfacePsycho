from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPProductOfKI(CustomGeometryGroup):
    _name = "SP - Product of (k-i)"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_product_of_k_i_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        k = tree.inputs.integer("k", 0)
        k_1_k_2_k_3 = tree.outputs.integer("(k-1)(k-2)(k-3)")
        k_1_k_2 = tree.outputs.integer("(k-1)(k-2)")
        k_1 = tree.outputs.integer("k-1")

        with g.Frame():
            with g.Frame():
                with g.Frame("k(k-1)"):
                    reroute = g.Reroute(input=k).props(width=19.0)
                    integer_math = (reroute.o.output - 1) * reroute
                integer_math_1 = (reroute.o.output - 2) * integer_math
            (reroute.o.output - 3) * integer_math_1 >> k_1_k_2_k_3

        integer_math_1 >> k_1_k_2
        integer_math >> k_1