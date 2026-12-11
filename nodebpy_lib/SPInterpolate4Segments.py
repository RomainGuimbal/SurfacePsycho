from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPInterpolate4Segments(CustomGeometryGroup):
    _name = "SP - Interpolate 4 Segments"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        side_0 = tree.inputs.geometry("Side 0")
        side_1 = tree.inputs.geometry("Side 1")
        side_2 = tree.inputs.geometry("Side 2")
        side_3 = tree.inputs.geometry("Side 3")
        vector = tree.outputs.vector("Vector")

        with g.Frame("Corners"):
            position = g.Position()
            sample_index = (g.Reroute(input=side_0).props(width=19.0) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_1 = (g.Reroute(input=side_1).props(width=19.0) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_2 = (g.Reroute(input=side_2).props(width=19.0) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_3 = (g.Reroute(input=side_3).props(width=19.0) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            uv_map = SPGridUVMap(**{"U Count": u_count, "V Count": v_count}).o.uv_map
            mix = uv_map.y.mix.vector(uv_map.x.mix.vector(sample_index, sample_index_1), uv_map.x.mix.vector(sample_index_3, sample_index_2))
        reroute = g.Reroute(input=side_3).props(width=19.0)
        reroute_1 = g.Reroute(input=side_1).props(width=19.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=u_count).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_2})
            integer_math = ((g.Reroute(input=v_count).props(width=19.0).o.output - 1).props(width=133.9, hide=True) - sp_grid_coordinates.o.index_v).props(hide=True)
            integer_math_1 = ((reroute_2.o.output - 1).props(width=133.9, hide=True) - sp_grid_coordinates.o.index_u).props(hide=True)
        with g.Frame("Su"):
            reroute_3 = g.Reroute(input=side_0).props(width=19.0)
            with g.Frame():
                sample_index_4 = (reroute_3 >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates.o.index_u)).props(hide=True)
            reroute_4 = g.Reroute(input=side_2).props(width=19.0)
            with g.Frame():
                sample_index_5 = (reroute_4 >> g.SampleIndex.point.vector(value=g.Position(), index=integer_math_1)).props(hide=True)
            mix_1 = uv_map.y.mix.vector(sample_index_4, sample_index_5)
        with g.Frame("Sv"):
            reroute_5 = g.Reroute(input=reroute.o.output).props(width=19.0)
            with g.Frame():
                sample_index_6 = (reroute_5 >> g.SampleIndex.point.vector(value=g.Position(), index=integer_math)).props(hide=True)
            reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame():
                sample_index_7 = (reroute_6 >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates.o.index_v)).props(hide=True)
            mix_2 = uv_map.x.mix.vector(sample_index_6, sample_index_7)
        with g.Frame("Gordon Su + Sv - S_corners"):
            ((mix_1 + mix_2).props(hide=True) - mix).props(hide=True) >> vector