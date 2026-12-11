from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOChordLengthParametrizationCyclicUnclamped(CustomGeometryGroup):
    _name = "PROTO Chord-length Parametrization Cyclic Unclamped"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 310, "node_tool_idname": "geometry.sp_chord_length_parametrization_cyclic_unclamped", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        degree = tree.inputs.integer("Degree", 5)
        value = tree.outputs.float("Value")

        edge_vertices = g.EdgeVertices()
        sample_index = g.SampleIndex.edge.float(segment_cp, edge_vertices.o.position_1.distance(edge_vertices.o.position_2), (g.Index().o.index - degree) % g.DomainSize(segment_cp).o.point_count)
        accumulate_field = g.AccumulateField.point.float(sample_index)
        (
            (accumulate_field.o.leading / accumulate_field.o.total).props(mute=True).point.at(g.Index().o.index - 1)
            >> value
        )