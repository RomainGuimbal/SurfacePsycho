from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPAvoidSharpTwist(CustomGeometryGroup):
    _name = "SP - Avoid sharp twist"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_avoid_sharp_twist", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        enable = tree.inputs.boolean("Enable", False)
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), hide_value=True)
        vector_1 = tree.outputs.vector("Vector")

        reroute = g.Reroute(input=vector).props(width=19.0)
        accumulate_field = g.AccumulateField.point.integer(reroute.o.output.dot(vector.point.at(g.Index().o.index - 1)) < 0.0)
        boolean_math = (g.Reroute(input=enable).props(width=19.0).o.output & accumulate_field.o.leading % 2.0).props(hide=True)
        (
            g.Reroute(input=reroute.o.output).props(width=19.0).o.output * boolean_math.switch.float(1.0, -1.0)
            >> vector_1
        )