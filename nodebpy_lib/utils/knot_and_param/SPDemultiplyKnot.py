from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPDemultiplyKnot(CustomGeometryGroup):
    _name = "SP - Demultiply Knot"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_demultiply_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        unique_knot = tree.inputs.float("Unique Knot", 0.5, min_value=-10_000.0, max_value=10_000.0)
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        multiplicity_length = tree.inputs.integer("Multiplicity Length", 23, min_value=0)
        knot = tree.outputs.float("Knot", 0.5, min_value=-10_000.0, max_value=10_000.0)

        with g.Frame("Mult always 1 (or 0 on tail)"):
            boolean_math = (g.Compare.integer.equal(multiplicity, 0).o.result | g.Compare.integer.equal(multiplicity, 1)).props(hide=True)
            compare = g.Compare.integer.equal(g.AccumulateField.point.integer((~boolean_math).props(hide=True)).o.total, 0)
        index = g.Index()
        repeat_zone = g.RepeatZone(multiplicity_length)
        repeat_zone.output.node.inspection_index = 1
        index_1 = repeat_zone.items.integer(name="Index")
        offset = repeat_zone.items.integer(name="Offset")
        integer_math = (offset.current + multiplicity.point.at(repeat_zone.iteration).max(1)).props(width=100.0, hide=True)
        boolean_math_1 = ((index >= offset.current).props(hide=True) & (index < integer_math).props(hide=True)).props(width=100.0, hide=True)
        (
            boolean_math_1.switch.integer(index_1.current, repeat_zone.iteration)
            >> index_1.next
        )
        integer_math >> offset.next
        (
            compare.o.result.switch.float(unique_knot.point.at(index_1.result), unique_knot).props(label="Skip")
            >> knot
        )
        viewer = g.Viewer()
        viewer.items.boolean(compare, "Result")