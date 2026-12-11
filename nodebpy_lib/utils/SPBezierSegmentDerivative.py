from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPBezierSegmentDerivative(CustomGeometryGroup):
    _name = "SP - Bezier Segment Derivative"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_bezier_segment_derivative", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), default_input="POSITION")
        cp_count = tree.inputs.integer("CP count", 0)
        vector = tree.outputs.vector("Vector")
        cp_count_1 = tree.outputs.integer("CP count -1")

        integer_math = (cp_count - 1).props(hide=True)
        with g.Frame():
            reroute = g.Reroute(input=position).props(width=19.0)
            vector_math = (reroute.o.output.point.at((g.Index().o.index + 1).props(hide=True)) - reroute).props(label="P_i+1 - P_i")
            vector_math_1 = (vector_math * integer_math).props(label="*n")
        (
            (g.Index() < integer_math).props(hide=True).switch.vector((0.0, 0.0, 0.0), vector_math_1)
            >> vector
        )

        integer_math >> cp_count_1