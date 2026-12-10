from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCommonPointOf2Segments(CustomGeometryGroup):
    _name = "SP - Common Point of 2 Segments"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        max_distance = tree.inputs.float("Max Distance", 0.0, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        are_connected = tree.outputs.boolean("Are Connected")
        index_on_segment_1 = tree.outputs.integer("Index on Segment 1")
        index_on_segment_2 = tree.outputs.integer("Index on Segment 2")

        with g.Frame("Edge 1"):
            domain_size = g.DomainSize(segment_1).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = (domain_size.o.point_count - 1).props(hide=True)
            position = g.Position()
            reroute = g.Reroute(input=segment_1).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute, position)
            sample_index_1 = g.SampleIndex.point.vector(reroute, position, integer_math)
        with g.Frame("Edge 2"):
            domain_size_1 = g.DomainSize(segment_2).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math_1 = (domain_size_1.o.point_count - 1).props(hide=True)
            position_1 = g.Position()
            reroute_1 = g.Reroute(input=segment_2).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.vector(reroute_1, position_1)
            sample_index_3 = g.SampleIndex.point.vector(reroute_1, position_1, integer_math_1)
        with g.Frame():
            vector_math = sample_index.o.value.distance(sample_index_2)
            vector_math_1 = sample_index_1.o.value.distance(sample_index_2)
            math_1 = vector_math.min(vector_math_1)
            vector_math_2 = sample_index.o.value.distance(sample_index_3)
            math_2 = vector_math.min(vector_math_2)
            vector_math_3 = sample_index_1.o.value.distance(sample_index_3)
            math_3 = vector_math_2.min(vector_math_3)
            math_4 = vector_math_1.min(vector_math_3)
        with g.Frame():
            (math_1 > math_3).switch.integer(true=integer_math_1) >> index_on_segment_2
            (math_2 > math_4).switch.integer(true=integer_math) >> index_on_segment_1
        with g.Frame():
            compare = g.Compare.float.not_equal(math_1.min(math_3), 0.0, max_distance)
            ~compare.o.result >> are_connected
            _warning = g.Warning.warning(compare, "Segments NOT connected").props(width=245.62)