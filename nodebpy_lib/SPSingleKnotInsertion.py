from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight
from nodebpy_lib.utils.knot_and_param.SPDemultiplyKnot import SPDemultiplyKnot


class SPSingleKnotInsertion(CustomGeometryGroup):
    _name = "SP - Single Knot Insertion"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_single_knot_insertion", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        degree = tree.inputs.integer("Degree", 1, structure_type="SINGLE", force_non_field=True)
        unique_knot = tree.inputs.float("Unique Knot", 0.0, hide_value=True)
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        compact_knot_length = tree.inputs.integer("Compact Knot Length", 23, min_value=0)
        new_knot = tree.inputs.float("New Knot", 0.5, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")
        unique_knot_1 = tree.outputs.float("Unique Knot")
        multiplicity_1 = tree.outputs.integer("Multiplicity")
        compact_knot_length_1 = tree.outputs.integer("Compact Knot Length")
        added_unique_knot_index = tree.outputs.integer("Added Unique Knot Index")

        with g.Frame("Knot support"):
            attribute_statistic = g.AttributeStatistic.point.float(control_geom, attribute=multiplicity).props(hide=True, hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            mesh_line = g.MeshLine(g.IntegerMath(value_001=attribute_statistic.o.sum).props(hide=True)).props(hide=True)
        with g.Frame():
            boolean = g.Boolean().props(label="Merge Knots too close", width=176.06)
            integer = g.Integer(-8)
            _reroute = g.Reroute().props(label="When too close, the 2nd derivative is unstable", width=19.0)
            _reroute_1 = g.Reroute().props(label="Sadly the threashold needed is inconsistent", width=19.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=g.Index().o.index).props(label="i", width=19.0)
            reroute_3 = g.Reroute(input=(reroute_2.o.output - 1).props(hide=True)).props(label="i-1", width=19.0)
            integer_math = reroute_3.o.output.max(0).props(hide=True)
            reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=multiplicity).props(width=19.0)
        reroute_6 = g.Reroute(input=unique_knot).props(width=19.0)
        reroute_7 = g.Reroute(input=compact_knot_length).props(width=19.0)
        sp_demultiply_knot = SPDemultiplyKnot(**{"Unique Knot": reroute_6}, Multiplicity=reroute_5, **{"Multiplicity Length": reroute_7}).props(width=252.2)
        reroute_8 = g.Reroute(input=new_knot).props(width=19.0)
        reroute_9 = g.Reroute(input=g.Reroute(input=mesh_line.o.mesh).props(width=19.0).o.output).props(label="Knot Support", width=19.0)
        reroute_10 = g.Reroute(input=g.Reroute(input=control_geom).props(width=19.0).o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=g.Reroute(input=degree).props(label="Degree", width=19.0).o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=g.Reroute(input=reroute_5.o.output).props(label="Mult", width=19.0).o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=g.Reroute(input=reroute_13.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(label="Unique", width=19.0).o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=g.Reroute(input=reroute_15.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=new_knot).props(width=19.0)
        reroute_19 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_20 = g.Reroute(input=g.Reroute(input=reroute_17.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=unique_knot).props(width=19.0)
        with g.Frame("Knot Position For Unique"):
            attribute_statistic_1 = g.AttributeStatistic.point.float(reroute_19, (g.Index() < reroute_7).props(hide=True), (reroute_18 > reroute_21).props(hide=True)).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(float=attribute_statistic_1.o.sum, rounding_mode="FLOOR").props(width=100.0, hide=True)
            reroute_22 = g.Reroute(input=float_to_integer.o.integer).props(label="New unique knot index", width=19.0)
        with g.Frame("On existing Knot"):
            _reroute_23 = g.Reroute().props(label="Exact new knot is ignored to avoid comparison failure", width=19.0)
            reroute_24 = g.Reroute(input=boolean.o.boolean).props(width=19.0)
            reroute_25 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
            reroute_26 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
            reroute_27 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            compare = g.Compare.float.equal(reroute_27, reroute_25, (10.0 ** integer).props(hide=True))
            attribute_statistic_2 = g.AttributeStatistic.point.float(reroute_26, compare, reroute_27).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            reroute_28 = g.Reroute(input=attribute_statistic_2.o.sum).props(label="Old knot close to new", width=19.0)
            switch = reroute_24.o.output.switch.boolean(g.Compare.float.equal(reroute_27, reroute_25, 0.0), compare).props(hide=True)
            attribute_statistic_3 = g.AttributeStatistic.point.float(reroute_26, attribute=switch).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            reroute_29 = g.Reroute(input=g.Compare.integer.greater_than(attribute_statistic_3.o.sum, 0).o.result).props(label="Is existing Knot", width=19.0)
        reroute_30 = g.Reroute(input=g.Reroute(input=reroute_22.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_31 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
        with g.Frame():
            index = g.Index()
            reroute_32 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
            integer_math_1 = g.IntegerMath.subtract(index, (index > reroute_32).props(hide=True)).props(hide=True)
            reroute_33 = g.Reroute(input=g.Compare.integer.equal(index, reroute_32).props(hide=True).o.result).props(width=19.0)
        reroute_34 = g.Reroute(input=reroute_33.o.output).props(width=19.0)
        g.Reroute(input=reroute_31.o.output).props(width=19.0) >> added_unique_knot_index
        reroute_35 = g.Reroute(input=integer_math_1.o.value).props(width=19.0)
        reroute_36 = g.Reroute(input=g.Reroute(input=reroute_20.o.output).props(width=19.0).o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.float(mesh_line, sp_demultiply_knot, g.Index()).props(hide=True)
        reroute_37 = g.Reroute(input=g.Reroute(input=sample_index.o.value).props(width=19.0).o.output).props(label="Knot", width=19.0)
        integer_math_2 = g.IntegerMath(value=g.Reroute(input=reroute_7.o.output).props(width=19.0), value_001=(~reroute_29.o.output).props(width=100.0, hide=True)).props(hide=True)
        reroute_38 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
        with g.Frame("Knot position"):
            attribute_statistic_4 = g.AttributeStatistic.point.float(mesh_line, attribute=(reroute_8 > sample_index).props(hide=True)).props(hide=True, hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            integer_math_3 = g.IntegerMath(value=g.IntegerMath.subtract(attribute_statistic_4.o.sum, 1).props(hide=True), value_001=reroute_38).props(hide=True)
        reroute_39 = g.Reroute(input=g.Reroute(input=integer_math_2.o.value).props(width=19.0).o.output).props(width=19.0)
        g.Reroute(input=reroute_39.o.output).props(width=19.0) >> compact_knot_length_1
        reroute_40 = g.Reroute(input=g.Reroute(input=integer_math_3.o.value).props(label="Knot position", width=19.0).o.output).props(width=19.0)
        reroute_41 = g.Reroute(input=g.Reroute(input=reroute_40.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_42 = g.Reroute(input=reroute_40.o.output).props(width=19.0)
        with g.Frame("Index Offset"):
            index_1 = g.Index()
            integer_math_4 = g.IntegerMath.subtract(index_1, index_1 >= reroute_42).props(hide=True)
        reroute_43 = g.Reroute(input=g.Reroute(input=reroute_38.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Affected CP"):
            index_2 = g.Index()
            reroute_44 = g.Reroute(input=reroute_42.o.output).props(width=19.0)
            integer_math_5 = (reroute_44.o.output - g.Reroute(input=reroute_17.o.output).props(width=19.0)).props(hide=True)
            integer_math_6 = g.IntegerMath.subtract(index_2, (~reroute_43.o.output).props(hide=True)).props(hide=True)
            boolean_math = (index_2 >= integer_math_5) & (integer_math_6 < reroute_44)
        reroute_45 = g.Reroute(input=g.Reroute(input=reroute_43.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Needs +1 point"):
            sample_index_1 = g.SampleIndex.point.integer(reroute_12, reroute_13, reroute_30)
            _compare_1 = g.Compare.integer.equal(sample_index_1, reroute_20.o.output + 1)
            boolean_math_1 = (~((sample_index_1 > reroute_20) & reroute_45).props(hide=True)).props(hide=True)
        reroute_46 = g.Reroute(input=g.Reroute(input=sample_index_1.o.value).props(label="Mult at position", width=19.0).o.output).props(width=19.0)
        reroute_47 = g.Reroute(input=g.Reroute(input=reroute_45.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Mult"):
            reroute_48 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            reroute_49 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
            reroute_50 = g.Reroute(input=g.Reroute(input=reroute_36.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_51 = g.Reroute(input=reroute_47.o.output).props(width=19.0)
            integer_math_7 = g.IntegerMath(value=reroute_48, value_001=(reroute_49.o.output & reroute_51).props(hide=True)).props(label="+1 on existing knot")
            switch_1 = reroute_49.o.output.switch.integer(reroute_48.o.output.point.at(g.Reroute(input=reroute_35.o.output).props(width=19.0)), 1).props(label="1 on new knot")
            switch_2 = g.Reroute(input=reroute_51.o.output).props(width=19.0).o.output.switch.integer(switch_1, integer_math_7)
            with g.Frame("Clamp mult"):
                (
                    switch_2.min((reroute_50.o.output + 1).props(hide=True)).props(hide=True)
                    >> multiplicity_1
                )
        with g.Frame("Skip"):
            boolean_math_2 = ((reroute_46 >= (reroute_36.o.output + 1).props(width=100.0, hide=True)).props(hide=True) & g.Reroute(input=reroute_47.o.output).props(width=19.0)).props(hide=True)
            boolean_math_3 = (g.Compare.integer.equal(reroute_41, 0).props(hide=True).o.result | boolean_math_2).props(hide=True)
        switch_3 = (reroute_24.o.output & reroute_29).props(width=100.0, hide=True).switch.float(reroute_8, reroute_28).props(hide=True)
        reroute_52 = g.Reroute(input=switch_3).props(label="New Knot", width=19.0)
        with g.Frame("Alpha"):
            reroute_53 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            reroute_54 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            integer_math_8 = (reroute_54.o.output + g.Reroute(input=reroute_11.o.output).props(width=19.0)).props(width=100.0, hide=True)
            reroute_55 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
            reroute_56 = g.Reroute(input=g.SampleIndex.point.float(reroute_53, reroute_55, reroute_54).o.value).props(label="U_i", width=19.0)
            reroute_57 = g.Reroute(input=g.SampleIndex.point.float(reroute_53, reroute_55, integer_math_8).o.value).props(label="U_i+p", width=19.0)
            math_1 = g.Math.divide(g.Reroute(input=reroute_52.o.output).props(width=19.0).o.output - reroute_56, reroute_57.o.output - reroute_56, use_clamp=True)
        with g.Frame("Weight"):
            reroute_58 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_59 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            sp_get_weight = SPGetWeight(Geometry=reroute_10)
            sample_index_2 = g.SampleIndex.point.float(reroute_10, sp_get_weight.o.weights, g.Index()).props(hide=True)
            sample_index_3 = g.SampleIndex.point.float(reroute_10, sp_get_weight.o.weights, reroute_59).props(hide=True)
            sample_index_4 = g.SampleIndex.point.float(reroute_10, sp_get_weight.o.weights, reroute_58).props(hide=True)
            reroute_60 = g.Reroute(input=integer_math_4.o.value).props(width=19.0)
            with g.Frame():
                evaluate_at_index = sample_index_2.o.value.point.at(reroute_60).props(hide=True)
            reroute_61 = g.Reroute(input=boolean_math).props(width=19.0)
            reroute_62 = g.Reroute(input=math_1.o.value).props(width=19.0)
            mix = reroute_62.o.output.mix.float(sample_index_4, sample_index_3)
            switch_4 = reroute_61.o.output.switch.float(evaluate_at_index, mix)
        with g.Frame("Position"):
            position = g.Position()
            reroute_63 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            sample_index_5 = g.SampleIndex.point.vector(reroute_63, position, g.Index()).props(hide=True)
            with g.Frame("Offset End CP"):
                evaluate_at_index_1 = sample_index_5.o.value.point.at(reroute_60).props(hide=True)
            vector_math = (position.o.position * sp_get_weight.o.weights).props(hide=True)
            mix_1 = reroute_62.o.output.mix.vector(g.SampleIndex.point.vector(reroute_63, vector_math, reroute_58).props(hide=True), g.SampleIndex.point.vector(reroute_63, vector_math, reroute_59).props(hide=True))
            switch_5 = reroute_61.o.output.switch.vector(evaluate_at_index_1, g.Reroute(input=(mix_1 / mix).props(hide=True)).props(label="New CPs", width=19.0))
        with g.Frame("Set position"):
            reroute_64 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            with g.Frame("Last point"):
                domain_size = g.DomainSize(reroute_64).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                compare_2 = g.Compare.integer.equal((domain_size.o.point_count - 1).props(hide=True), g.Index().props(hide=True)).props(hide=True)
            set_position = (
                boolean_math_1.switch.geometry(reroute_64, g.ExtrudeMesh.vertices(reroute_64, compare_2, offset_scale=0.0))
                >> g.SetPosition(position=switch_5)
            )
        with g.Frame("Store Weight"):
            _named_attribute = g.NamedAttribute.float("Weight")
            reroute_65 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.float(reroute_65, name="Weight", value=switch_4).props(width=140.0)
            switch_6 = sp_get_weight.o.exists.switch.geometry(reroute_65, store_named_attribute).props(hide=True)
        reroute_66 = g.Reroute(input=g.Reroute(input=reroute_52.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_67 = g.Reroute(input=reroute_66.o.output).props(width=19.0)
        with g.Frame("Knot"):
            reroute_68 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            switch_7 = g.Reroute(input=reroute_34.o.output).props(width=19.0).o.output.switch.float(reroute_68.o.output.point.at(g.Reroute(input=reroute_35.o.output).props(width=19.0)), g.Reroute(input=reroute_67.o.output).props(width=19.0))
            (
                g.Reroute(input=reroute_47.o.output).props(width=19.0).o.output.switch.float(switch_7, reroute_68)
                >> unique_knot_1
            )
        boolean_math_3.switch.geometry(switch_6, control_geom) >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (191.25, -40.34), "Frame.003", (("Attribute", "Compare.004", "Result"), ("Geometry", "Mesh Line", "Mesh"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (29.99, -46.62), "Frame.015", (("Attribute", "Group Input.003", "Multiplicity"), ("Geometry", "Group Input.003", "Control Geom"), )),
            "Attribute Statistic.005": ("GeometryNodeAttributeStatistic", (604.91, -40.94), "Frame.021", (("Attribute", "Switch.002", "Output"), ("Geometry", "Reroute.005", "Output"), )),
            "Attribute Statistic.006": ("GeometryNodeAttributeStatistic", (389.05, -36.15), "Frame.033", (("Attribute", "Compare.025", "Result"), ("Geometry", "Reroute.159", "Output"), ("Selection", "Compare.029", "Result"), )),
            "Attribute Statistic.007": ("GeometryNodeAttributeStatistic", (736.6, -241.56), "Frame.021", (("Attribute", "Reroute.027", "Output"), ("Geometry", "Reroute.005", "Output"), ("Selection", "Compare.019", "Result"), )),
            "Boolean": ("FunctionNodeInputBool", (30.18, -30.14), "Frame", ()),
            "Boolean Math": ("FunctionNodeBooleanMath", (-363.35, -1829.84), None, (("Boolean", "Reroute.029", "Output"), ("Boolean#1", "Reroute.118", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-75.07, -1816.85), None, (("Boolean", "Reroute.118", "Output"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (599.56, -108.8), "Frame.028", (("Boolean", "Compare.014", "Result"), ("Boolean#1", "Compare.018", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (130.78, -308.08), "Frame.031", (("Boolean", "Reroute.131", "Output"), ("Boolean#1", "Reroute.140", "Output"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (30.27, -342.37), "Frame.028", (("Boolean", "Reroute.137", "Output"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (391.19, -137.04), "Frame.034", (("Boolean", "Compare.024", "Result"), ("Boolean#1", "Reroute.010", "Output"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (392.5, -102.99), "Frame.034", (("Boolean", "Boolean Math.009", "Boolean"), )),
            "Boolean Math.012": ("FunctionNodeBooleanMath", (367.1, -125.63), "Frame.038", (("Boolean", "Compare.027", "Result"), ("Boolean#1", "Boolean Math.013", "Boolean"), )),
            "Boolean Math.013": ("FunctionNodeBooleanMath", (366.28, -83.3), "Frame.038", (("Boolean", "Compare.030", "Result"), ("Boolean#1", "Reroute", "Output"), )),
            "Compare": ("FunctionNodeCompare", (237.16, -34.42), "Frame.036", (("A", "Index.014", "Index"), ("B", "Reroute.014", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (30.08, -79.2), "Frame.003", (("A", "Reroute.035", "Output"), ("B", "Sample Index.005", "Value"), )),
            "Compare.014": ("FunctionNodeCompare", (423.12, -44.51), "Frame.028", (("A", "Index.008", "Index"), ("B", "Integer Math.021", "Value"), )),
            "Compare.017": ("FunctionNodeCompare", (192.05, -84.58), "Frame.027", (("A", "Index.012", "Index"), ("B", "Reroute.124", "Output"), )),
            "Compare.018": ("FunctionNodeCompare", (428.22, -209.6), "Frame.028", (("A", "Integer Math.022", "Value"), ("B", "Reroute.125", "Output"), )),
            "Compare.019": ("FunctionNodeCompare", (219.64, -326.74), "Frame.021", (("A", "Reroute.027", "Output"), ("B", "Reroute.028", "Output"), ("Epsilon", "Math", "Value"), )),
            "Compare.020": ("FunctionNodeCompare", (769.14, -38.51), "Frame.021", (("A", "Attribute Statistic.005", "Sum"), )),
            "Compare.021": ("FunctionNodeCompare", (215.55, -93.18), "Frame.021", (("A", "Reroute.027", "Output"), ("B", "Reroute.028", "Output"), )),
            "Compare.022": ("FunctionNodeCompare", (227.28, -98.53), "Frame.036", (("A", "Index.014", "Index"), ("B", "Reroute.014", "Output"), )),
            "Compare.023": ("FunctionNodeCompare", (34.06, -39.98), "Frame.001", (("A", "Integer Math.015", "Value"), ("B", "Index.015", "Index"), )),
            "Compare.024": ("FunctionNodeCompare", (201.27, -51.2), "Frame.034", (("A", "Sample Index.019", "Value"), ("B", "Reroute.039", "Output"), )),
            "Compare.025": ("FunctionNodeCompare", (216.56, -186.57), "Frame.033", (("A", "Reroute.158", "Output"), ("B", "Reroute.165", "Output"), )),
            "Compare.026": ("FunctionNodeCompare", (575.72, -154.49), "Frame.034", (("A", "Sample Index.019", "Value"), ("B", "Integer Math.006", "Value"), )),
            "Compare.027": ("FunctionNodeCompare", (187.06, -123.05), "Frame.038", (("A", "Reroute.018", "Output"), )),
            "Compare.029": ("FunctionNodeCompare", (195.83, -89.99), "Frame.033", (("A", "Index.017", "Index"), ("B", "Reroute.033", "Output"), )),
            "Compare.030": ("FunctionNodeCompare", (175.98, -40.18), "Frame.038", (("A", "Reroute.023", "Output"), ("B", "Integer Math.024", "Value"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (34.06, -157.32), "Frame.001", (("Geometry", "Reroute.145", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (30.08, -40.31), "Frame.023", (("Index", "Reroute.102", "Output"), ("Value", "Sample Index.011", "Value"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (29.99, -34.2), "Frame.025", (("Index", "Reroute.102", "Output"), ("Value", "Sample Index.012", "Value"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (139.44, -155.76), "Frame.032", (("Index", "Reroute.132", "Output"), ("Value", "Reroute.139", "Output"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (98.23, -36.2), "Frame.031", (("Index", "Reroute.156", "Output"), ("Value", "Reroute.126", "Output"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (77.53, -149.57), "Frame.030", (("Mesh", "Reroute.145", "Output"), ("Selection", "Compare.023", "Result"), )),
            "Float to Integer.004": ("FunctionNodeFloatToInt", (549.84, -64.29), "Frame.033", (("Float", "Attribute Statistic.006", "Sum"), )),
            "Frame": ("NodeFrame", (-1671.35, -2243.65), None, ()),
            "Frame.001": ("NodeFrame", (43.34, -368.15), "Frame.030", ()),
            "Frame.003": ("NodeFrame", (-619.41, -1150.06), None, ()),
            "Frame.015": ("NodeFrame", (-1334.12, -1134.71), None, ()),
            "Frame.017": ("NodeFrame", (391.67, -1743.32), None, ()),
            "Frame.021": ("NodeFrame", (-1387.06, -1922.05), None, ()),
            "Frame.022": ("NodeFrame", (1078.41, -634.38), None, ()),
            "Frame.023": ("NodeFrame", (1021.24, -36.04), "Frame.022", ()),
            "Frame.024": ("NodeFrame", (1063.18, -1118.56), None, ()),
            "Frame.025": ("NodeFrame", (1029.58, -62.77), "Frame.024", ()),
            "Frame.026": ("NodeFrame", (3.71, -1229.51), None, ()),
            "Frame.027": ("NodeFrame", (1485.53, -1757.08), None, ()),
            "Frame.028": ("NodeFrame", (1443.18, -2039.46), None, ()),
            "Frame.029": ("NodeFrame", (3761.47, -759.62), None, ()),
            "Frame.030": ("NodeFrame", (2997.6, -380.61), None, ()),
            "Frame.031": ("NodeFrame", (3770.72, -1135.55), None, ()),
            "Frame.032": ("NodeFrame", (3804.2, -1850.26), None, ()),
            "Frame.033": ("NodeFrame", (-1125.0, -1636.38), None, ()),
            "Frame.034": ("NodeFrame", (2737.59, -1182.67), None, ()),
            "Frame.035": ("NodeFrame", (781.7, -196.62), "Frame.031", ()),
            "Frame.036": ("NodeFrame", (2891.12, -1838.86), None, ()),
            "Frame.038": ("NodeFrame", (3983.82, -1591.59), None, ()),
            "Group": ("GeometryNodeGroup", (-1084.95, -1322.25), None, (("Multiplicity", "Reroute.031", "Output"), ("Multiplicity Length", "Reroute.033", "Output"), ("Unique Knot", "Reroute.032", "Output"), )),
            "Group Input.003": ("NodeGroupInput", (-2059.09, -1440.11), None, ()),
            "Group Output.001": ("NodeGroupOutput", (5460.46, -1707.44), None, (("Added Unique Knot Index", "Reroute.021", "Output"), ("Compact Knot Length", "Reroute.034", "Output"), ("Geometry", "Switch.019", "Output"), ("Multiplicity", "Integer Math.017", "Value"), ("Unique Knot", "Switch.001", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (-777.86, -1396.1), None, ()),
            "Index.007": ("GeometryNodeInputIndex", (30.4, -53.09), "Frame.026", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.86, -259.67), "Frame.028", ()),
            "Index.009": ("GeometryNodeInputIndex", (334.03, -183.04), "Frame.024", ()),
            "Index.012": ("GeometryNodeInputIndex", (30.12, -36.22), "Frame.027", ()),
            "Index.013": ("GeometryNodeInputIndex", (361.43, -236.86), "Frame.022", ()),
            "Index.014": ("GeometryNodeInputIndex", (30.42, -45.15), "Frame.036", ()),
            "Index.015": ("GeometryNodeInputIndex", (30.1, -78.73), "Frame.001", ()),
            "Index.017": ("GeometryNodeInputIndex", (30.03, -57.41), "Frame.033", ()),
            "Integer": ("FunctionNodeInputInt", (48.48, -135.34), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (347.92, -40.14), "Frame.003", (("Value", "Attribute Statistic", "Sum"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (345.56, -78.06), "Frame.003", (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (347.72, -70.7), "Frame.027", (("Value", "Index.012", "Index"), ("Value#1", "Compare.017", "Result"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-82.67, -1781.61), None, (("Value", "Reroute.038", "Output"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (378.28, -203.2), "Frame.031", (("Value", "Reroute.126", "Output"), ("Value#1", "Boolean Math.007", "Boolean"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (389.33, -77.02), "Frame.036", (("Value", "Index.014", "Index"), ("Value#1", "Compare.022", "Result"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (417.33, -202.03), "Frame.034", (("Value", "Reroute.039", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (208.2, -39.92), "Frame.015", (("Value#1", "Attribute Statistic.001", "Sum"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (106.35, -412.28), "Frame.017", (("Value", "Reroute.091", "Output"), ("Value#1", "Reroute.144", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (237.37, -38.25), "Frame.026", (("Value", "Reroute.071", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (34.06, -118.01), "Frame.001", (("Value", "Domain Size.002", "Point Count"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (32.88, -77.95), "Frame.035", (("Value", "Switch.015", "Output"), ("Value#1", "Integer Math.018", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (30.01, -39.95), "Frame.035", (("Value", "Reroute.149", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (211.81, -133.43), "Frame.028", (("Value", "Reroute.125", "Output"), ("Value#1", "Reroute.119", "Output"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (216.96, -336.68), "Frame.028", (("Value", "Index.008", "Index"), ("Value#1", "Boolean Math.008", "Boolean"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (449.63, -34.43), "Frame.026", (("Value", "Reroute.107", "Output"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (30.1, -51.65), "Frame.038", (("Value", "Reroute.175", "Output"), )),
            "Math": ("ShaderNodeMath", (30.24, -468.72), "Frame.021", (("Value#1", "Integer", "Integer"), )),
            "Math.004": ("ShaderNodeMath", (502.57, -36.08), "Frame.017", (("Value", "Reroute.109", "Output"), ("Value#1", "Reroute.087", "Output"), )),
            "Math.005": ("ShaderNodeMath", (690.71, -98.3), "Frame.017", (("Value", "Math.004", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (503.2, -199.06), "Frame.017", (("Value", "Reroute.088", "Output"), ("Value#1", "Reroute.087", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (378.2, -50.56), "Frame.015", (("Count", "Integer Math.011", "Value"), )),
            "Mix.002": ("ShaderNodeMix", (777.95, -111.6), "Frame.022", (("A#1", "Sample Index.016", "Value"), ("B#1", "Sample Index.014", "Value"), ("Factor", "Reroute.104", "Output"), )),
            "Mix.003": ("ShaderNodeMix", (672.85, -170.54), "Frame.024", (("A", "Sample Index.017", "Value"), ("B", "Sample Index.015", "Value"), ("Factor", "Reroute.104", "Output"), )),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (30.06, -191.86), "Frame.029", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.35, -161.07), "Frame.022", ()),
            "Reroute": ("NodeReroute", (65.87, -154.31), "Frame.038", (("Input", "Reroute.143", "Output"), )),
            "Reroute.001": ("NodeReroute", (-457.03, -1511.26), None, (("Input", "Mesh Line", "Mesh"), )),
            "Reroute.002": ("NodeReroute", (-464.73, -1530.17), None, (("Input", "Sample Index.005", "Value"), )),
            "Reroute.003": ("NodeReroute", (3532.16, -1855.42), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.004": ("NodeReroute", (2937.92, -1737.33), None, (("Input", "Reroute.146", "Output"), )),
            "Reroute.005": ("NodeReroute", (512.61, -209.34), "Frame.021", (("Input", "Reroute.159", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -57.56), "Frame.032", (("Input", "Reroute.003", "Output"), )),
            "Reroute.007": ("NodeReroute", (129.96, -107.09), "Frame", ()),
            "Reroute.008": ("NodeReroute", (2927.91, -1557.71), None, (("Input", "Sample Index.019", "Value"), )),
            "Reroute.009": ("NodeReroute", (906.69, -241.46), "Frame.021", (("Input", "Attribute Statistic.007", "Sum"), )),
            "Reroute.010": ("NodeReroute", (2936.25, -1710.25), None, (("Input", "Reroute.115", "Output"), )),
            "Reroute.011": ("NodeReroute", (827.95, -454.2), "Frame.021", ()),
            "Reroute.012": ("NodeReroute", (-348.61, -1642.17), None, (("Input", "Reroute.118", "Output"), )),
            "Reroute.013": ("NodeReroute", (3688.67, -1683.07), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.014": ("NodeReroute", (189.54, -46.98), "Frame.036", (("Input", "Reroute.004", "Output"), )),
            "Reroute.015": ("NodeReroute", (523.61, -50.88), "Frame.036", (("Input", "Compare", "Result"), )),
            "Reroute.016": ("NodeReroute", (3795.48, -1661.74), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.017": ("NodeReroute", (3771.53, -1701.78), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.018": ("NodeReroute", (3497.25, -1717.79), None, (("Input", "Reroute.117", "Output"), )),
            "Reroute.019": ("NodeReroute", (3497.25, -1693.74), None, (("Input", "Reroute.121", "Output"), )),
            "Reroute.020": ("NodeReroute", (3497.25, -1621.59), None, (("Input", "Reroute.039", "Output"), )),
            "Reroute.021": ("NodeReroute", (3497.25, -1765.89), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.022": ("NodeReroute", (3497.25, -1645.64), None, (("Input", "Reroute.120", "Output"), )),
            "Reroute.023": ("NodeReroute", (3497.25, -1597.54), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.024": ("NodeReroute", (3497.25, -1741.84), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.025": ("NodeReroute", (3497.25, -1669.69), None, (("Input", "Reroute.114", "Output"), )),
            "Reroute.026": ("NodeReroute", (578.45, -1473.27), None, (("Input", "Group Input.003", "Control Geom"), )),
            "Reroute.027": ("NodeReroute", (137.67, -247.96), "Frame.021", (("Input", "Reroute.165", "Output"), )),
            "Reroute.028": ("NodeReroute", (123.24, -273.21), "Frame.021", (("Input", "Reroute.158", "Output"), )),
            "Reroute.029": ("NodeReroute", (401.86, -252.53), "Frame.021", (("Input", "Boolean", "Boolean"), )),
            "Reroute.030": ("NodeReroute", (116.42, -229.81), "Frame", ()),
            "Reroute.031": ("NodeReroute", (-1189.55, -1560.98), None, (("Input", "Group Input.003", "Multiplicity"), )),
            "Reroute.032": ("NodeReroute", (-1189.55, -1539.27), None, (("Input", "Group Input.003", "Unique Knot"), )),
            "Reroute.033": ("NodeReroute", (-1177.83, -1578.24), None, (("Input", "Group Input.003", "Compact Knot Length"), )),
            "Reroute.034": ("NodeReroute", (3496.24, -1785.35), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.035": ("NodeReroute", (-787.77, -1602.65), None, (("Input", "Group Input.003", "New Knot"), )),
            "Reroute.036": ("NodeReroute", (99.84, -1686.41), None, (("Input", "Integer Math.003", "Value"), )),
            "Reroute.037": ("NodeReroute", (2616.2, -1728.25), None, (("Input", "Reroute.036", "Output"), )),
            "Reroute.038": ("NodeReroute", (-206.34, -1589.9), None, (("Input", "Reroute.033", "Output"), )),
            "Reroute.039": ("NodeReroute", (2784.93, -1573.74), None, (("Input", "Reroute.161", "Output"), )),
            "Reroute.071": ("NodeReroute", (194.85, -87.47), "Frame.026", (("Input", "Index.007", "Index"), )),
            "Reroute.073": ("NodeReroute", (98.05, -1535.3), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.078": ("NodeReroute", (98.05, -1513.31), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.087": ("NodeReroute", (453.91, -193.52), "Frame.017", (("Input", "Sample Index.010", "Value"), )),
            "Reroute.088": ("NodeReroute", (447.81, -285.88), "Frame.017", (("Input", "Sample Index.013", "Value"), )),
            "Reroute.089": ("NodeReroute", (36.38, -238.24), "Frame.017", (("Input", "Reroute.078", "Output"), )),
            "Reroute.090": ("NodeReroute", (39.83, -259.8), "Frame.017", (("Input", "Reroute.073", "Output"), )),
            "Reroute.091": ("NodeReroute", (75.76, -135.45), "Frame.017", (("Input", "Reroute.108", "Output"), )),
            "Reroute.092": ("NodeReroute", (1154.23, -1048.22), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.094": ("NodeReroute", (1319.01, -143.97), "Frame.024", (("Input", "Boolean Math.006", "Boolean"), )),
            "Reroute.095": ("NodeReroute", (98.05, -1623.26), None, (("Input", "Integer Math.001", "Value"), )),
            "Reroute.096": ("NodeReroute", (1298.02, -1644.41), None, (("Input", "Reroute.095", "Output"), )),
            "Reroute.098": ("NodeReroute", (455.34, -112.86), "Frame.022", (("Input", "Reroute.092", "Output"), )),
            "Reroute.099": ("NodeReroute", (98.05, -1491.32), None, (("Input", "Group Input.003", "Degree"), )),
            "Reroute.100": ("NodeReroute", (153.46, -1531.91), None, (("Input", "Reroute.099", "Output"), )),
            "Reroute.101": ("NodeReroute", (2696.98, -1066.62), None, (("Input", "Reroute.092", "Output"), )),
            "Reroute.102": ("NodeReroute", (953.04, -132.43), "Frame.024", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.103": ("NodeReroute", (1289.61, -189.51), "Frame.022", (("Input", "Vector Math", "Vector"), )),
            "Reroute.104": ("NodeReroute", (542.39, -280.33), "Frame.024", (("Input", "Math.005", "Value"), )),
            "Reroute.105": ("NodeReroute", (35.21, -53.87), "Frame.024", (("Input", "Integer Math.023", "Value"), )),
            "Reroute.106": ("NodeReroute", (58.87, -77.66), "Frame.024", (("Input", "Reroute.108", "Output"), )),
            "Reroute.107": ("NodeReroute", (409.63, -48.39), "Frame.026", (("Input", "Integer Math.014", "Value"), )),
            "Reroute.108": ("NodeReroute", (405.77, -91.31), "Frame.026", (("Input", "Reroute.071", "Output"), )),
            "Reroute.109": ("NodeReroute", (35.21, -284.29), "Frame.017", (("Input", "Reroute.122", "Output"), )),
            "Reroute.113": ("NodeReroute", (98.05, -1579.28), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.114": ("NodeReroute", (2634.09, -1610.64), None, (("Input", "Reroute.113", "Output"), )),
            "Reroute.115": ("NodeReroute", (2619.07, -1684.21), None, (("Input", "Reroute.137", "Output"), )),
            "Reroute.116": ("NodeReroute", (188.84, -46.34), "Frame.029", (("Input", "Set Position.001", "Geometry"), )),
            "Reroute.117": ("NodeReroute", (2624.08, -1659.69), None, (("Input", "Reroute.096", "Output"), )),
            "Reroute.118": ("NodeReroute", (921.97, -41.06), "Frame.021", (("Input", "Compare.020", "Result"), )),
            "Reroute.119": ("NodeReroute", (89.23, -41.06), "Frame.028", (("Input", "Reroute.129", "Output"), )),
            "Reroute.120": ("NodeReroute", (2639.09, -1586.12), None, (("Input", "Reroute.123", "Output"), )),
            "Reroute.121": ("NodeReroute", (2629.08, -1635.17), None, (("Input", "Reroute.122", "Output"), )),
            "Reroute.122": ("NodeReroute", (98.05, -1601.27), None, (("Input", "Switch", "Output"), )),
            "Reroute.123": ("NodeReroute", (98.05, -1557.29), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.124": ("NodeReroute", (1397.02, -1972.78), None, (("Input", "Reroute.096", "Output"), )),
            "Reroute.125": ("NodeReroute", (47.63, -192.59), "Frame.028", (("Input", "Reroute.124", "Output"), )),
            "Reroute.126": ("NodeReroute", (35.21, -353.84), "Frame.031", (("Input", "Reroute.013", "Output"), )),
            "Reroute.129": ("NodeReroute", (1410.25, -1547.69), None, (("Input", "Reroute.100", "Output"), )),
            "Reroute.131": ("NodeReroute", (35.21, -254.84), "Frame.031", (("Input", "Reroute.003", "Output"), )),
            "Reroute.132": ("NodeReroute", (35.21, -85.93), "Frame.032", (("Input", "Reroute.152", "Output"), )),
            "Reroute.136": ("NodeReroute", (35.21, -171.04), "Frame.032", (("Input", "Reroute.017", "Output"), )),
            "Reroute.137": ("NodeReroute", (1258.55, -1664.25), None, (("Input", "Reroute.142", "Output"), )),
            "Reroute.139": ("NodeReroute", (35.21, -142.67), "Frame.032", (("Input", "Reroute.016", "Output"), )),
            "Reroute.140": ("NodeReroute", (35.21, -386.84), "Frame.031", (("Input", "Reroute.143", "Output"), )),
            "Reroute.141": ("NodeReroute", (561.47, -360.42), "Frame.031", (("Input", "Reroute.140", "Output"), )),
            "Reroute.142": ("NodeReroute", (98.05, -1645.25), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.143": ("NodeReroute", (3665.25, -1742.46), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.144": ("NodeReroute", (44.33, -213.27), "Frame.017", (("Input", "Reroute.100", "Output"), )),
            "Reroute.145": ("NodeReroute", (35.21, -141.42), "Frame.030", (("Input", "Reroute.101", "Output"), )),
            "Reroute.146": ("NodeReroute", (2614.07, -1708.74), None, (("Input", "Reroute.147", "Output"), )),
            "Reroute.147": ("NodeReroute", (98.05, -1667.23), None, (("Input", "Reroute.157", "Output"), )),
            "Reroute.148": ("NodeReroute", (35.21, -114.3), "Frame.032", (("Input", "Reroute.143", "Output"), )),
            "Reroute.149": ("NodeReroute", (731.16, -383.7), "Frame.031", (("Input", "Reroute.151", "Output"), )),
            "Reroute.151": ("NodeReroute", (35.21, -320.84), "Frame.031", (("Input", "Reroute.175", "Output"), )),
            "Reroute.152": ("NodeReroute", (3536.03, -1884.71), None, (("Input", "Integer Math.005", "Value"), )),
            "Reroute.156": ("NodeReroute", (35.21, -287.84), "Frame.031", (("Input", "Reroute.152", "Output"), )),
            "Reroute.157": ("NodeReroute", (691.09, -55.29), "Frame.033", (("Input", "Float to Integer.004", "Integer"), )),
            "Reroute.158": ("NodeReroute", (-1478.84, -1902.27), None, (("Input", "Group Input.003", "New Knot"), )),
            "Reroute.159": ("NodeReroute", (-1443.41, -1872.53), None, (("Input", "Group Input.003", "Control Geom"), )),
            "Reroute.161": ("NodeReroute", (2642.9, -1560.67), None, (("Input", "Reroute.129", "Output"), )),
            "Reroute.165": ("NodeReroute", (-1438.47, -1908.83), None, (("Input", "Group Input.003", "Unique Knot"), )),
            "Reroute.175": ("NodeReroute", (3703.08, -1630.93), None, (("Input", "Reroute.020", "Output"), )),
            "SP - Get Weight": ("GeometryNodeGroup", (97.13, -126.55), "Frame.024", (("Geometry", "Reroute.092", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-776.14, -1363.43), None, (("Geometry", "Mesh Line", "Mesh"), ("Index", "Index.003", "Index"), ("Value", "Group", "Knot"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (240.56, -44.98), "Frame.017", (("Geometry", "Reroute.089", "Output"), ("Index", "Reroute.091", "Output"), ("Value", "Reroute.090", "Output"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (542.96, -194.01), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Index.013", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (353.77, -126.2), "Frame.024", (("Geometry", "Reroute.092", "Output"), ("Index", "Index.009", "Index"), ("Value", "SP - Get Weight", "Weights"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (234.87, -261.2), "Frame.017", (("Geometry", "Reroute.089", "Output"), ("Index", "Integer Math.013", "Value"), ("Value", "Reroute.090", "Output"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (542.96, -154.24), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Reroute.106", "Output"), ("Value", "Vector Math.003", "Vector"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (353.77, -85.55), "Frame.024", (("Geometry", "Reroute.092", "Output"), ("Index", "Reroute.106", "Output"), ("Value", "SP - Get Weight", "Weights"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (542.96, -114.47), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Reroute.105", "Output"), ("Value", "Vector Math.003", "Vector"), )),
            "Sample Index.017": ("GeometryNodeSampleIndex", (353.77, -44.9), "Frame.024", (("Geometry", "Reroute.092", "Output"), ("Index", "Reroute.105", "Output"), ("Value", "SP - Get Weight", "Weights"), )),
            "Sample Index.019": ("GeometryNodeSampleIndex", (30.3, -35.94), "Frame.034", (("Geometry", "Reroute.101", "Output"), ("Index", "Reroute.146", "Output"), ("Value", "Reroute.114", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (485.54, -177.01), "Frame.030", (("Geometry", "Switch.014", "Output"), ("Position", "Switch.005", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (203.0, -151.32), "Frame.029", (("Geometry", "Reroute.116", "Output"), ("Value", "Switch.011", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (-91.9, -1593.51), None, (("False", "Reroute.035", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Reroute.009", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (471.48, -35.92), "Frame.032", (("False", "Switch.017", "Output"), ("Switch", "Reroute.148", "Output"), ("True", "Reroute.139", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (407.39, -297.14), "Frame.021", (("False", "Compare.021", "Result"), ("Switch", "Reroute.029", "Output"), ("True", "Compare.019", "Result"), )),
            "Switch.005": ("GeometryNodeSwitch", (1378.22, -51.4), "Frame.022", (("False", "Evaluate at Index.004", "Value"), ("Switch", "Reroute.094", "Output"), ("True", "Reroute.103", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (1363.23, -88.61), "Frame.024", (("False", "Evaluate at Index.005", "Value"), ("Switch", "Reroute.094", "Output"), ("True", "Mix.003", "Result"), )),
            "Switch.013": ("GeometryNodeSwitch", (391.28, -44.9), "Frame.029", (("False", "Reroute.116", "Output"), ("Switch", "SP - Get Weight", "Exists"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.014": ("GeometryNodeSwitch", (299.11, -36.24), "Frame.030", (("False", "Reroute.145", "Output"), ("Switch", "Boolean Math.010", "Boolean"), ("True", "Extrude Mesh.001", "Mesh"), )),
            "Switch.015": ("GeometryNodeSwitch", (600.96, -74.46), "Frame.031", (("False", "Switch.016", "Output"), ("Switch", "Reroute.141", "Output"), ("True", "Integer Math.004", "Value"), )),
            "Switch.016": ("GeometryNodeSwitch", (373.55, -46.76), "Frame.031", (("False", "Evaluate at Index.007", "Value"), ("Switch", "Reroute.131", "Output"), )),
            "Switch.017": ("GeometryNodeSwitch", (312.92, -136.48), "Frame.032", (("False", "Evaluate at Index.006", "Value"), ("Switch", "Reroute.006", "Output"), ("True", "Reroute.136", "Output"), )),
            "Switch.019": ("GeometryNodeSwitch", (4821.31, -949.66), None, (("False", "Switch.013", "Output"), ("Switch", "Boolean Math.012", "Boolean"), ("True", "Group Input.004", "Control Geom"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1081.57, -182.22), "Frame.022", (("Vector", "Mix.002", "Result#1"), ("Vector#1", "Mix.003", "Result"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (276.42, -160.29), "Frame.022", (("Scale", "SP - Get Weight", "Weights"), ("Vector", "Position.001", "Position"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.004",
                "location": (4618.7, -1043.35),
                "parent": None,
                "links": [
                    ("Control Geom", "Switch.019", "True"),
                ],
            },
        ]