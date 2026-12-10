from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSwitchUAndV(CustomGeometryGroup):
    _name = "SP - Switch U and V"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_switch_u_and_v", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        enable = tree.inputs.boolean("Enable", True)
        u_count = tree.inputs.integer("U Count", -1)
        v_count = tree.inputs.integer("V Count", -1)
        index = tree.inputs.integer("Index", -1, default_input="INDEX")
        index_1 = tree.outputs.integer("Index")
        u_count_1 = tree.outputs.integer("U Count")
        v_count_1 = tree.outputs.integer("V Count")

        reroute = g.Reroute(input=v_count).props(width=19.0)
        reroute_1 = g.Reroute(input=u_count).props(width=19.0)
        (
            enable.switch.integer(index, (index % reroute_1).props(label="U") * reroute + index // reroute_1)
            >> index_1
        )
        enable.switch.integer(reroute, reroute_1) >> v_count_1
        enable.switch.integer(reroute_1, reroute) >> u_count_1