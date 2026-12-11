from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCentripetalParametrization(CustomGeometryGroup):
    _name = "SP - Centripetal Parametrization"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_centripetal_parametrization", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        value = tree.outputs.float("Value")

        edge_vertices = g.EdgeVertices()
        accumulate_field = g.AccumulateField.edge.float(edge_vertices.o.position_1.distance(edge_vertices.o.position_2).sqrt())
        sample_index = g.SampleIndex.edge.float(segment_cp, accumulate_field.o.leading / accumulate_field.o.total, g.Index().o.index - 1)
        (
            sample_index.o.value.point.evaluate().min(1.0).props(label="Clamp slight overshoot", width=181.62)
            >> value
        )