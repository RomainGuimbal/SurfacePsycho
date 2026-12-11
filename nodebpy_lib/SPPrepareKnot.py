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
        reroute_35 = g.Reroute(input=switch_2).props(width=19.0)
        _field_to_list = g.FieldToList(count=reroute_35, items={"Value": sample_index, "Value.001": sample_index_1})
        _field_to_list_1 = g.FieldToList(count=integer_math_1, items={"Value": sample_index_2})

        reroute_20 >> support
        sample_index_2 >> knot
        sample_index >> unique_knot
        sample_index_1 >> multiplicity
        reroute_35 >> compact_knot_length
        sample_index_3 >> min_parameter
        sample_index_4 >> max_parameter

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (313.76, -97.39), "Frame.008", (("Boolean", "Group.012", "Custom knot exists"), ("Boolean#1", "Group Input", "Overwrite Knot"), )),
            "Compare.001": ("FunctionNodeCompare", (178.48, -88.25), "Frame.004", (("A", "Reroute.035", "Output"), )),
            "Compare.006": ("FunctionNodeCompare", (30.18, -93.91), "Frame.006", (("A", "Index.004", "Index"), ("B", "Group", "Length"), )),
            "Field to List": ("GeometryNodeFieldToList", (2749.43, 99.89), None, (("Count", "Integer Math.002", "Value"), ("Value", "Sample Index", "Value"), )),
            "Field to List.001": ("GeometryNodeFieldToList", (2756.94, -4.61), None, (("Count", "Reroute.001", "Output"), ("Value", "Sample Index.001", "Value"), ("Value.001", "Sample Index.002", "Value"), )),
            "Frame": ("NodeFrame", (-386.47, 873.88), None, ()),
            "Frame.001": ("NodeFrame", (314.47, 872.03), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -137.43), "Frame.005", ()),
            "Frame.003": ("NodeFrame", (175.49, -30.18), "Frame.005", ()),
            "Frame.004": ("NodeFrame", (-1846.37, -355.91), None, ()),
            "Frame.005": ("NodeFrame", (59.53, -36.04), "Frame.013", ()),
            "Frame.006": ("NodeFrame", (694.59, 263.68), None, ()),
            "Frame.007": ("NodeFrame", (133.41, 574.98), None, ()),
            "Frame.008": ("NodeFrame", (-290.65, -254.08), None, ()),
            "Frame.009": ("NodeFrame", (466.06, -475.91), None, ()),
            "Frame.010": ("NodeFrame", (1012.91, -141.32), None, ()),
            "Frame.013": ("NodeFrame", (-1475.54, 1070.41), None, ()),
            "Frame.014": ("NodeFrame", (2216.65, 102.18), None, ()),
            "Frame.015": ("NodeFrame", (2302.29, -703.06), None, ()),
            "Frame.017": ("NodeFrame", (-1104.72, 616.8), None, ()),
            "Frame.018": ("NodeFrame", (-1078.13, 325.09), None, ()),
            "Group": ("GeometryNodeGroup", (30.09, -322.38), "Frame.007", (("Clamped", "Reroute.050", "Output"), ("Count", "Reroute.040", "Output"), ("Cyclic", "Reroute.045", "Output"), ("Degree", "Reroute.039", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2124.66, 58.22), None, ()),
            "Group Output": ("NodeGroupOutput", (2973.38, 155.01), None, (("Compact Knot Length", "Reroute.001", "Output"), ("Knot", "Sample Index", "Value"), ("Max Parameter", "Sample Index.004", "Value"), ("Min Parameter", "Sample Index.003", "Value"), ("Multiplicity", "Sample Index.002", "Value"), ("Support", "Reroute.010", "Output"), ("Unique Knot", "Sample Index.001", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (749.42, -68.63), "Frame.004", (("Method", "Reroute.011", "Output"), ("Segment CP", "Reroute.007", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (90.11, -187.97), "Frame.009", (("Geometry", "Reroute.020", "Output"), ("Multiplicity", "Reroute.012", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (347.42, -85.14), "Frame.010", (("Multiplicity", "Switch.013", "Output"), ("Multiplicity Length", "Switch.014", "Output"), ("Unique Knot", "Group.010", "Wrapped Knot"), )),
            "Group.009": ("GeometryNodeGroup", (655.21, -248.72), "Frame.004", ()),
            "Group.010": ("GeometryNodeGroup", (103.65, -82.6), "Frame.010", (("CP Count", "Reroute.051", "Output"), ("Knot", "Reroute.054", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (31.58, -36.15), "Frame.007", (("Curve Mode", "Integer Math.004", "Value"), ("Degree", "Reroute.044", "Output"), ("Expanded Knot Length", "Integer Math.002", "Value"), ("Parameter", "Group.001", "t_k"), ("Uniform", "Reroute.003", "Output"), ("Virtual count 1", "Reroute.017", "Output"), ("Virtual count 2", "Index Switch.003", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (30.15, -35.99), "Frame.008", (("Knot Name", "Reroute.008", "Output"), ("Multiplicity Name", "Reroute.009", "Output"), ("Segment", "Group Input", "Segment CP"), )),
            "Index": ("GeometryNodeInputIndex", (29.92, -189.85), "Frame.014", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (231.33, -36.0), "Frame.017", (("0", "Reroute", "Output"), ("1", "Reroute", "Output"), ("2", "Integer Math.010", "Value"), ("3", "Integer Math.012", "Value"), ("Index", "Integer Math.004", "Value"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (231.33, -36.14), "Frame.018", (("0", "Reroute.049", "Output"), ("1", "Reroute.049", "Output"), ("2", "Reroute.049", "Output"), ("3", "Integer Math.013", "Value"), ("Index", "Integer Math.004", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (31.01, -438.08), "Frame.014", ()),
            "Index.003": ("GeometryNodeInputIndex", (36.52, -686.08), "Frame.014", ()),
            "Index.004": ("GeometryNodeInputIndex", (31.45, -138.26), "Frame.006", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (30.27, -40.22), "Frame", (("Value", "Reroute.017", "Output"), ("Value#1", "Reroute.044", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (195.76, -43.66), "Frame", (("Value", "Integer Math", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (54.21, -312.25), "Frame.013", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.026", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (210.23, -297.32), "Frame.013", (("Value", "Reroute.047", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (56.11, -166.46), "Frame.017", (("Value", "Reroute", "Output"), ("Value#1", "Reroute.028", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (58.05, -200.38), "Frame.017", (("Value", "Reroute", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (58.05, -200.53), "Frame.018", (("Value", "Reroute.049", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (29.95, -45.14), "Frame.001", (("Count", "Integer Math.002", "Value"), )),
            "Reroute": ("NodeReroute", (35.21, -142.88), "Frame.017", (("Input", "Reroute.037", "Output"), )),
            "Reroute.001": ("NodeReroute", (2602.4, -684.4), None, (("Input", "Switch.014", "Output"), )),
            "Reroute.002": ("NodeReroute", (615.78, -268.12), "Frame.010", (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.003": ("NodeReroute", (1062.06, -35.21), "Frame.004", (("Input", "Compare.001", "Result"), )),
            "Reroute.004": ("NodeReroute", (1145.57, 297.67), None, (("Input", "Group.011", "Expanded Knot"), )),
            "Reroute.005": ("NodeReroute", (35.21, -35.72), "Frame.002", ()),
            "Reroute.006": ("NodeReroute", (39.48, -35.21), "Frame.003", ()),
            "Reroute.007": ("NodeReroute", (542.79, -178.51), "Frame.004", (("Input", "Group Input", "Segment CP"), )),
            "Reroute.008": ("NodeReroute", (-578.04, -88.37), None, (("Input", "Group Input", "Knot Name"), )),
            "Reroute.009": ("NodeReroute", (-584.01, -109.46), None, (("Input", "Group Input", "Multiplicity Name"), )),
            "Reroute.010": ("NodeReroute", (2310.46, 370.64), None, (("Input", "Mesh Line", "Mesh"), )),
            "Reroute.011": ("NodeReroute", (529.89, -212.22), "Frame.004", (("Input", "Reroute.035", "Output"), )),
            "Reroute.012": ("NodeReroute", (35.21, -166.56), "Frame.009", (("Input", "Group.012", "Custom Multiplicity"), )),
            "Reroute.013": ("NodeReroute", (180.0, -35.21), "Frame.002", ()),
            "Reroute.014": ("NodeReroute", (-305.04, -9.53), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.015": ("NodeReroute", (235.33, -123.37), "Frame.009", (("Input", "Group.012", "Uses Existing Mult"), )),
            "Reroute.016": ("NodeReroute", (-436.16, 13.77), None, (("Input", "Index Switch.003", "Output"), )),
            "Reroute.017": ("NodeReroute", (420.86, -126.96), "Frame.017", (("Input", "Index Switch", "Output"), )),
            "Reroute.018": ("NodeReroute", (2341.14, 59.26), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.019": ("NodeReroute", (91.86, -82.3), "Frame.015", (("Input", "Reroute.018", "Output"), )),
            "Reroute.020": ("NodeReroute", (39.31, -141.77), "Frame.009", (("Input", "Mesh Line", "Mesh"), )),
            "Reroute.021": ("NodeReroute", (112.74, -35.72), "Frame.002", ()),
            "Reroute.025": ("NodeReroute", (35.21, -142.46), "Frame.003", ()),
            "Reroute.026": ("NodeReroute", (35.21, -338.17), "Frame.013", (("Input", "Group Input", "Cyclic"), )),
            "Reroute.028": ("NodeReroute", (-1262.12, -21.65), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.030": ("NodeReroute", (148.55, -108.48), "Frame.005", ()),
            "Reroute.031": ("NodeReroute", (-1902.38, -331.22), None, (("Input", "Group Input", "Auto Knot Method"), )),
            "Reroute.033": ("NodeReroute", (39.98, -76.42), "Frame.003", ()),
            "Reroute.035": ("NodeReroute", (35.21, -160.91), "Frame.004", (("Input", "Reroute.031", "Output"), )),
            "Reroute.036": ("NodeReroute", (35.21, -143.9), "Frame.015", (("Input", "Switch.005", "Output"), )),
            "Reroute.037": ("NodeReroute", (-1282.7, 3.93), None, (("Input", "Group Input", "Count"), )),
            "Reroute.039": ("NodeReroute", (-11.5, -35.61), None, (("Input", "Reroute.044", "Output"), )),
            "Reroute.040": ("NodeReroute", (-11.51, -17.21), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.041": ("NodeReroute", (50.4, -312.33), "Frame.015", (("Input", "Reroute.052", "Output"), )),
            "Reroute.042": ("NodeReroute", (46.54, -263.53), "Frame.015", (("Input", "Reroute.053", "Output"), )),
            "Reroute.044": ("NodeReroute", (-578.92, -25.71), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.045": ("NodeReroute", (-16.71, -72.81), None, (("Input", "Group Input", "Cyclic"), )),
            "Reroute.047": ("NodeReroute", (51.9, -297.62), "Frame.013", (("Input", "Group Input", "Clamped"), )),
            "Reroute.049": ("NodeReroute", (35.21, -143.03), "Frame.018", (("Input", "Reroute.037", "Output"), )),
            "Reroute.050": ("NodeReroute", (-14.13, -53.64), None, (("Input", "Group Input", "Clamped"), )),
            "Reroute.051": ("NodeReroute", (761.32, 6.38), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.052": ("NodeReroute", (1608.19, -10.84), None, (("Input", "Reroute.040", "Output"), )),
            "Reroute.053": ("NodeReroute", (1662.48, -39.7), None, (("Input", "Reroute.039", "Output"), )),
            "Reroute.054": ("NodeReroute", (35.21, -199.01), "Frame.010", (("Input", "Group.012", "Custom Knot Unique"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (207.49, -30.22), "Frame.014", (("Geometry", "Reroute.018", "Output"), ("Index", "Index", "Index"), ("Value", "Switch.005", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (208.58, -278.45), "Frame.014", (("Geometry", "Reroute.018", "Output"), ("Index", "Index.001", "Index"), ("Value", "Switch.006", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (214.09, -526.44), "Frame.014", (("Geometry", "Reroute.018", "Output"), ("Index", "Index.003", "Index"), ("Value", "Switch.013", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (124.77, -30.37), "Frame.015", (("Geometry", "Reroute.019", "Output"), ("Index", "Reroute.042", "Output"), ("Value", "Reroute.036", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (122.99, -240.35), "Frame.015", (("Geometry", "Reroute.019", "Output"), ("Index", "Reroute.041", "Output"), ("Value", "Reroute.036", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (709.99, -36.26), "Frame.010", (("False", "Reroute.004", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Group.006", "Knot"), )),
            "Switch.006": ("GeometryNodeSwitch", (708.33, -254.18), "Frame.010", (("False", "Switch.007", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Reroute.054", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (216.57, -36.23), "Frame.006", (("False", "Group.011", "Condensed Knot"), ("Switch", "Compare.006", "Result"), )),
            "Switch.013": ("GeometryNodeSwitch", (289.76, -35.96), "Frame.009", (("False", "Group", "Mult"), ("Switch", "Reroute.015", "Output"), ("True", "Reroute.012", "Output"), )),
            "Switch.014": ("GeometryNodeSwitch", (289.76, -191.07), "Frame.009", (("False", "Group", "Length"), ("Switch", "Reroute.015", "Output"), ("True", "Group.005", "Length"), )),
        }