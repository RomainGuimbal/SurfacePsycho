from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOChordLengthParametrizationCyclicUnclamped import PROTOChordLengthParametrizationCyclicUnclamped
from nodebpy_lib.SPAutoKnot import SPAutoKnot
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples
from nodebpy_lib.utils.attribute_utils.SPRetrieveSegmentKnot import SPRetrieveSegmentKnot
from nodebpy_lib.utils.knot_and_param.SPAutoMult import SPAutoMult
from nodebpy_lib.utils.knot_and_param.SPCyclicKnotWrap import SPCyclicKnotWrap
from nodebpy_lib.utils.knot_and_param.SPDemultiplyKnot import SPDemultiplyKnot
from nodebpy_lib.utils.knot_and_param.SPMultiplicityLength import SPMultiplicityLength


class SPPrepareKnot(CustomGeometryGroup):
    _name = "SP - Prepare Knot"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_prepare_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        count = tree.inputs.integer("Count", 0, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False, structure_type="SINGLE", force_non_field=True)
        knot_name = tree.inputs.string("Knot Name", "Knot")
        multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity")
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, structure_type="SINGLE", force_non_field=True)
        overwrite_knot = tree.inputs.boolean("Overwrite Knot", False, structure_type="SINGLE", force_non_field=True)
        support = tree.outputs.geometry("Support")
        knot = tree.outputs.float("Knot")
        unique_knot = tree.outputs.float("Unique Knot")
        multiplicity = tree.outputs.integer("Multiplicity")
        compact_knot_length = tree.outputs.integer("Compact Knot Length")
        min_parameter = tree.outputs.float("Min Parameter")
        max_parameter = tree.outputs.float("Max Parameter")

        with g.Frame("Curve mode"):
            with g.Frame():
                with g.Frame():
                    _reroute = g.Reroute().props(label="Cyclic", width=19.0)
                    _reroute_1 = g.Reroute().props(label="3", width=19.0)
                    _reroute_2 = g.Reroute().props(label="2", width=19.0)
                with g.Frame():
                    _reroute_3 = g.Reroute().props(label="Clamped", width=19.0)
                    _reroute_4 = g.Reroute().props(label="3", width=19.0)
                    _reroute_5 = g.Reroute().props(label="1", width=19.0)
                _reroute_6 = g.Reroute().props(label="0", width=19.0)
            reroute_7 = g.Reroute(input=cyclic).props(width=19.0)
            integer_math = g.IntegerMath(value=g.Reroute(input=clamped).props(width=19.0), value_001=g.IntegerMath(value=reroute_7, value_001=reroute_7).props(hide=True)).props(hide=True)
        reroute_8 = g.Reroute(input=knot_name).props(width=19.0)
        reroute_9 = g.Reroute(input=multiplicity_name).props(width=19.0)
        with g.Frame("Stored Knot"):
            sp_retrieve_segment_knot = SPRetrieveSegmentKnot(Segment=segment_cp, **{"Knot Name": reroute_8, "Multiplicity Name": reroute_9}).props(width=235.53)
            boolean_math = g.BooleanMath.subtract(sp_retrieve_segment_knot.o.custom_knot_exists, overwrite_knot).props(hide=True)
        reroute_10 = g.Reroute(input=degree).props(width=19.0)
        reroute_11 = g.Reroute(input=auto_knot_method).props(label="Method", width=19.0)
        with g.Frame():
            _proto_chord_length_parametrization_cyclic_unclamped = PROTOChordLengthParametrizationCyclicUnclamped().props(width=390.52)
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=g.Compare.integer.equal(reroute_12, 0).props(label="Uniform", hide=True).o.result).props(width=19.0)
            sp_parametrize_segment_samples = SPParametrizeSegmentSamples(**{"Segment CP": g.Reroute(input=segment_cp).props(width=19.0)}, Method=g.Reroute(input=reroute_12.o.output).props(label="Wrong here", width=19.0)).props(width=285.56)
        reroute_14 = g.Reroute(input=count).props(width=19.0)
        with g.Frame("Virtual points"):
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            index_switch = g.IndexSwitch.integer(integer_math, (reroute_15, reroute_15, (reroute_15.o.output + reroute_10).props(hide=True), (reroute_15.o.output + 1).props(hide=True)))
            reroute_16 = g.Reroute(input=index_switch.o.output).props(label="Virtual CP Count", width=19.0)
        reroute_17 = g.Reroute(input=reroute_10.o.output).props(label="Degree", width=19.0)
        reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=cyclic).props(width=19.0)
        with g.Frame("Expanded Knot Length"):
            integer_math_1 = ((reroute_16.o.output + reroute_17).props(hide=True) + 1).props(hide=True)
        with g.Frame("Support"):
            mesh_line = g.MeshLine(count=integer_math_1, offset=(0.0, 0.0, 0.0)).props(hide=True)
        reroute_20 = g.Reroute(input=mesh_line.o.mesh).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=g.Reroute(input=reroute_16.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Virtual points"):
            reroute_23 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            index_switch_1 = g.IndexSwitch.integer(integer_math, (reroute_23, reroute_23, reroute_23, (reroute_23.o.output + 1).props(hide=True)))
        reroute_24 = g.Reroute(input=clamped).props(width=19.0)
        with g.Frame("Generated knot"):
            sp_auto_knot = SPAutoKnot(**{"Curve Mode": integer_math, "Virtual count 1": reroute_16, "Virtual count 2": index_switch_1, "Expanded Knot Length": integer_math_1}, Degree=reroute_17, Uniform=reroute_13, Parameter=sp_parametrize_segment_samples.o.t_k).props(width=180.0)
            sp_auto_mult = SPAutoMult(Count=reroute_22, Degree=reroute_18, Clamped=reroute_24, Cyclic=reroute_19).props(width=180.0)
        with g.Frame("Chop off tail"):
            switch = (g.Index() >= sp_auto_mult.o.length).props(hide=True).switch.float(sp_auto_knot.o.condensed_knot)
        with g.Frame("Mult"):
            reroute_25 = g.Reroute(input=sp_retrieve_segment_knot.o.custom_multiplicity).props(width=19.0)
            reroute_26 = g.Reroute(input=sp_retrieve_segment_knot.o.uses_existing_mult).props(width=19.0)
            sp_multiplicity_length = SPMultiplicityLength(Geometry=g.Reroute(input=mesh_line.o.mesh).props(width=19.0), Multiplicity=reroute_25).props(label="Mult length", width=127.71)
            switch_1 = reroute_26.o.output.switch.integer(sp_auto_mult.o.mult, reroute_25).props(label="Auto mult if no mult", width=137.0)
            switch_2 = reroute_26.o.output.switch.integer(sp_auto_mult.o.length, sp_multiplicity_length).props(label="Mult length", width=137.0)
        reroute_27 = g.Reroute(input=sp_auto_knot.o.expanded_knot).props(width=19.0)
        reroute_28 = g.Reroute(input=g.Reroute(input=index_switch_1.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Knot"):
            reroute_29 = g.Reroute(input=boolean_math.o.boolean).props(width=19.0)
            reroute_30 = g.Reroute(input=sp_retrieve_segment_knot.o.custom_knot_unique).props(width=19.0)
            switch_3 = reroute_29.o.output.switch.float(switch, reroute_30).props(label="Unique Knot")
            sp_demultiply_knot = SPDemultiplyKnot(**{"Unique Knot": SPCyclicKnotWrap(Knot=reroute_30, **{"CP Count": reroute_28}).props(width=200.0)}, Multiplicity=switch_1, **{"Multiplicity Length": switch_2}).props(width=229.18)
            switch_4 = reroute_29.o.output.switch.float(reroute_27, sp_demultiply_knot).props(label="Knot")
        with g.Frame():
            sample_index = g.SampleIndex.point.float(reroute_21, switch_3, g.Index())
            sample_index_1 = g.SampleIndex.point.integer(reroute_21, switch_1, g.Index())
            sample_index_2 = g.SampleIndex.point.float(reroute_21, switch_4, g.Index())
        reroute_31 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        reroute_32 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
        with g.Frame():
            reroute_33 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            reroute_34 = g.Reroute(input=switch_4).props(width=19.0)
            sample_index_3 = g.SampleIndex.point.float(reroute_33, reroute_34, g.Reroute(input=reroute_32.o.output).props(width=19.0))
            sample_index_4 = g.SampleIndex.point.float(reroute_33, reroute_34, g.Reroute(input=reroute_31.o.output).props(width=19.0))
        g.Reroute(input=switch_2).props(width=19.0) >> compact_knot_length

        reroute_20 >> support
        sample_index_2 >> knot
        sample_index >> unique_knot
        sample_index_1 >> multiplicity
        sample_index_3 >> min_parameter
        sample_index_4 >> max_parameter