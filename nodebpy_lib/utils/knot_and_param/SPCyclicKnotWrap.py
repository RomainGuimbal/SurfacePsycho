from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCyclicKnotWrap(CustomGeometryGroup):
    _name = "SP - Cyclic Knot Wrap"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_cyclic_knot_wrap", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        knot = tree.inputs.float("Knot", 0.0)
        cp_count = tree.inputs.integer("CP Count", 0)
        wrapped_knot = tree.outputs.float("Wrapped Knot")

        _mesh_line = g.MeshLine(31)
        reroute = g.Reroute(input=knot).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        with g.Frame("Derivative"):
            evaluate_at_index = (reroute_1.o.output.point.at(g.Index().o.index + 1) - reroute_1).point.at(g.Index().o.index % cp_count)
        (
            (evaluate_at_index.point.trailing() + reroute.o.output.point.at().props(label="Last knot")).props(hide=True)
            >> wrapped_knot
        )