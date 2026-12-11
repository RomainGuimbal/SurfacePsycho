from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPChordLengthParametrization(CustomGeometryGroup):
    _name = "SP - Chord-length Parametrization"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_chord_length_parametrization", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        value = tree.outputs.float("Value")

        edge_vertices = g.EdgeVertices()
        accumulate_field = g.AccumulateField.edge.float(edge_vertices.o.position_1.distance(edge_vertices.o.position_2))
        math_1 = accumulate_field.o.leading / accumulate_field.o.total
        evaluate_on_domain = g.SampleIndex.edge.float(segment_cp, math_1, (g.Index().o.index - 1).props(hide=True)).o.value.point.evaluate()
        (
            evaluate_on_domain.min(1.0).props(label="Clamp slight overshoot", width=173.22)
            >> value
        )
        viewer = g.Viewer(domain="EDGE")
        viewer.items.geometry(segment_cp, "Segment CP")
        viewer.items.float(math_1, "Value")