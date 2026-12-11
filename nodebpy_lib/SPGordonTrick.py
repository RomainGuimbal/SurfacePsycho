from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPGordonTrick(CustomGeometryGroup):
    _name = "SP - Gordon Trick"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 150}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        segment_3 = tree.inputs.geometry("Segment 3")
        segment_4 = tree.inputs.geometry("Segment 4")
        vector = tree.outputs.vector("Vector")

        reroute = g.Reroute(input=u_count).props(width=9.5)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=9.5)
        reroute_2 = g.Reroute(input=v_count).props(width=9.5)
        with g.Frame():
            reroute_3 = g.Reroute(input=segment_2).props(width=9.5)
            reroute_4 = g.Reroute(input=segment_1).props(width=9.5)
            reroute_5 = g.Reroute(input=segment_3).props(width=9.5)
            reroute_6 = g.Reroute(input=segment_4).props(width=9.5)
            integer_math = (reroute.o.output - 1).props(hide=True)
            integer_math_1 = (reroute_2.o.output - 1).props(hide=True)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute_4, "Fallback Resolution": integer_math}).props(width=180.0)
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": reroute_4, "Segment Info": sp_segment_info}).props(width=231.66)
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": reroute_3, "Fallback Resolution": integer_math_1}).props(width=180.0)
            sp_evaluate_segment_1 = SPEvaluateSegment(**{"Segment CP": reroute_3, "Segment Info": sp_segment_info_1}).props(width=231.66)
            sp_segment_info_2 = SPSegmentInfo(**{"Segment CP": reroute_5, "Fallback Resolution": integer_math}).props(width=180.0)
            sp_evaluate_segment_2 = SPEvaluateSegment(**{"Segment CP": reroute_5, "Segment Info": sp_segment_info_2}).props(width=231.66)
            sp_segment_info_3 = SPSegmentInfo(**{"Segment CP": reroute_6, "Fallback Resolution": integer_math_1}).props(width=180.0)
            sp_evaluate_segment_3 = SPEvaluateSegment(**{"Segment CP": reroute_6, "Segment Info": sp_segment_info_3}).props(width=231.66)
        reroute_7 = g.Reroute(input=reroute_2.o.output).props(width=9.5)
        with g.Frame("Corners"):
            position = g.Position()
            sample_index = (g.Reroute(input=sp_evaluate_segment.o.meshed).props(width=9.5) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_1 = (g.Reroute(input=sp_evaluate_segment_1.o.meshed).props(width=9.5) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_2 = (g.Reroute(input=sp_evaluate_segment_2.o.meshed).props(width=9.5) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_3 = (g.Reroute(input=sp_evaluate_segment_3.o.meshed).props(width=9.5) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            uv_map = SPGridUVMap(**{"U Count": reroute_1, "V Count": reroute_7}).o.uv_map
            mix = uv_map.y.mix.vector(uv_map.x.mix.vector(sample_index, sample_index_1), uv_map.x.mix.vector(sample_index_3, sample_index_2))
        with g.Frame():
            reroute_8 = g.Reroute(input=reroute_1.o.output).props(width=9.5)
            integer_math_2 = (g.Reroute(input=reroute_7.o.output).props(width=9.5).o.output - 1).props(width=133.9, hide=True)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_8})
            integer_math_3 = (integer_math_2 - sp_grid_coordinates.o.index_v).props(hide=True)
            integer_math_4 = ((reroute_8.o.output - 1).props(width=133.9, hide=True) - sp_grid_coordinates.o.index_u).props(hide=True)
        with g.Frame("Su"):
            reroute_9 = g.Reroute(input=sp_evaluate_segment.o.meshed).props(width=9.5)
            with g.Frame():
                sample_index_4 = (reroute_9 >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates.o.index_u)).props(hide=True)
            reroute_10 = g.Reroute(input=sp_evaluate_segment_2.o.meshed).props(width=9.5)
            with g.Frame():
                sample_index_5 = (reroute_10 >> g.SampleIndex.point.vector(value=g.Position(), index=integer_math_4)).props(hide=True)
            mix_1 = uv_map.y.mix.vector(sample_index_4, sample_index_5)
        reroute_11 = g.Reroute(input=sp_evaluate_segment_1.o.meshed).props(width=9.5)
        reroute_12 = g.Reroute(input=sp_evaluate_segment_3.o.meshed).props(width=9.5)
        with g.Frame("Sv"):
            reroute_13 = g.Reroute(input=reroute_11.o.output).props(width=9.5)
            with g.Frame():
                sample_index_6 = (reroute_13 >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates.o.index_v)).props(hide=True)
            reroute_14 = g.Reroute(input=reroute_12.o.output).props(width=9.5)
            with g.Frame():
                sample_index_7 = (reroute_14 >> g.SampleIndex.point.vector(value=g.Position(), index=integer_math_3)).props(hide=True)
            mix_2 = uv_map.x.mix.vector(sample_index_7, sample_index_6)
        with g.Frame("Gordon Su + Sv - S_corners"):
            ((mix_1 + mix_2).props(hide=True) - mix).props(hide=True) >> vector