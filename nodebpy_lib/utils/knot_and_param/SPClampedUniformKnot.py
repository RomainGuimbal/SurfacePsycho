from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPClampedUniformKnot(CustomGeometryGroup):
    _name = "SP - Clamped Uniform Knot"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_clamped_uniform_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        p_count = tree.inputs.integer("P Count", 0, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        knot = tree.outputs.integer("Knot")

        index = g.Index()
        (
            (index > p_count + degree).switch.integer((index.o.index - degree).max(0).min(p_count - degree))
            >> knot
        )