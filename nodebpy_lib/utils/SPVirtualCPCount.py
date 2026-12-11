from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPVirtualCPCount(CustomGeometryGroup):
    _name = "SP - Virtual CP Count"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_virtual_cp_count", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp_count = tree.inputs.integer("CP Count", 0, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False, structure_type="SINGLE", force_non_field=True)
        virtual_cp_count = tree.outputs.integer("Virtual CP Count")

        with g.Frame("Knot mode"):
            with g.Frame():
                with g.Frame():
                    _reroute = g.Reroute().props(label="Cyclic", width=19.0)
                    _reroute_1 = g.Reroute().props(label="3", width=19.0)
                    _reroute_2 = g.Reroute().props(label="2", width=19.0)
                with g.Frame():
                    _reroute_3 = g.Reroute().props(label="Clamped", width=19.0)
                    _reroute_4 = g.Reroute().props(label="3", width=19.0)
                    _reroute_5 = g.Reroute().props(label="1", width=19.0)
                _reroute_6 = g.Reroute().props(label="0", width=19.0)
            reroute_7 = g.Reroute(input=cyclic).props(width=19.0)
            integer_math = g.IntegerMath(value=g.Reroute(input=clamped).props(width=19.0), value_001=g.IntegerMath(value=reroute_7, value_001=reroute_7).props(width=100.0, hide=True)).props(hide=True)
        with g.Frame("Virtual CP Count"):
            reroute_8 = g.Reroute(input=cp_count).props(width=19.0)
            index_switch = g.IndexSwitch.integer(integer_math, (reroute_8, reroute_8, (reroute_8.o.output + degree).props(label="+p", width=100.0, hide=True), (reroute_8.o.output + 1).props(width=100.0, hide=True)))
            (
                g.Reroute(input=index_switch.o.output).props(label="virtual count", width=19.0)
                >> virtual_cp_count
            )