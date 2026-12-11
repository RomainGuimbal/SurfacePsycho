from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPUniformParametrization import SPUniformParametrization
from nodebpy_lib.utils.knot_and_param.SPCentripetalParametrization import SPCentripetalParametrization
from nodebpy_lib.utils.knot_and_param.SPChebyshevParametrization import SPChebyshevParametrization
from nodebpy_lib.utils.knot_and_param.SPChordLengthParametrization import SPChordLengthParametrization
from nodebpy_lib.utils.knot_and_param.SPFoleyParametrization import SPFoleyParametrization


class SPParametrizeSegmentSamples(CustomGeometryGroup):
    _name = "SP - Parametrize Segment Samples"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_parametrize_segment_samples", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        method = tree.inputs.integer("Method", 0, description="Uniform | Chord-Length | Centripetal", min_value=0, max_value=4, structure_type="SINGLE", force_non_field=True)
        t_k = tree.outputs.float("t_k")
        is_symmetric = tree.outputs.boolean("Is Symmetric")

        reroute = g.Reroute(input=method).props(width=19.0)
        (
            (g.Compare.integer.equal(reroute, 0).o.result | g.Compare.integer.equal(reroute, 3))
            >> is_symmetric
        )
        (
            g.IndexSwitch.float(reroute, (SPUniformParametrization(Input=segment_cp).props(width=250.61), SPChordLengthParametrization(**{"Segment CP": segment_cp}).props(width=242.66), SPCentripetalParametrization(**{"Segment CP": segment_cp}).props(width=251.94), SPChebyshevParametrization(Input=segment_cp).props(width=260.36), SPFoleyParametrization(Input=segment_cp).props(width=250.61)))
            >> t_k
        )