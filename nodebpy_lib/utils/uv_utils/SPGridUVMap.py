from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPGridUVMap(CustomGeometryGroup):
    _name = "SP - Grid UV Map"
    _color_tag = "CONVERTER"
    _tree_properties = {"node_tool_idname": "geometry.sp_grid_coordinates", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        index = tree.inputs.integer("Index", 0, min_value=0, default_input="INDEX")
        uv_map = tree.outputs.vector("UV Map")

        math_1 = ((index // u_count).props(hide=True) / (v_count - 1.0).props(hide=True)).props(hide=True)
        combine_xyz = g.CombineXYZ(x=((index % u_count).props(hide=True) / (u_count - 1.0).props(hide=True)).props(hide=True), y=math_1).props(hide_inputs=["Z"])

        combine_xyz >> uv_map