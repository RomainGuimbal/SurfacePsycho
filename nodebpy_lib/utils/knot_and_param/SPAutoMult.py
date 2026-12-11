from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPAutoMult(CustomGeometryGroup):
    _name = "SP - Auto Mult"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_auto_mult", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        count = tree.inputs.integer("Count", 0, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False, structure_type="SINGLE", force_non_field=True)
        mult = tree.outputs.integer("Mult")
        length = tree.outputs.integer("Length")

        integer_math = (count - degree).props(hide=True)
        with g.Frame("clamped non-periodic"):
            index = g.Index()
            boolean_math = (g.Compare.integer.equal(index, 0).props(label="=0", hide=True).o.result | g.Compare.integer.equal(index, integer_math).props(label="=last knot id", hide=True)).props(width=100.0, hide=True)
            switch = boolean_math.switch.integer(1, (degree + 1).props(label="degree +1", hide=True))
        with g.Frame("clamped periodic"):
            index_1 = g.Index()
            boolean_math_1 = (g.Compare.integer.equal(index_1, 1).props(label="=1", hide=True).o.result | g.Compare.integer.equal(index_1, integer_math + 1).props(label="=last knot -1")).props(width=100.0, hide=True)
            switch_1 = boolean_math_1.switch.integer(1, degree)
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
            integer_math_1 = g.IntegerMath(value=g.Reroute(input=clamped).props(width=19.0), value_001=g.IntegerMath(value=reroute_7, value_001=reroute_7).props(hide=True)).props(hide=True)
        index_switch = g.IndexSwitch.integer(integer_math_1, (count + degree + 1, integer_math + 1, count + 1, integer_math + 3))
        index_switch_1 = g.IndexSwitch.integer(integer_math_1, (1, switch, 1, switch_1))
        with g.Frame():
            switch_2 = (g.Index() >= index_switch).props(hide=True).switch.integer(index_switch_1).props(label="clear tail")
        viewer = g.Viewer()
        viewer.items.geometry(g.MeshLine(40), "Mesh")
        viewer.items.integer(switch_2, "Output")

        switch_2 >> mult
        index_switch >> length