from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOSingleKnotInsertionOnNURBSSegment(CustomGeometryGroup):
    _name = "PROTO Single Knot Insertion on NURBS Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_single_knot_insertion_on_nurbs_segment_nnn", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        degree = tree.inputs.integer("Degree", 1, structure_type="SINGLE", force_non_field=True)
        knot_support = tree.inputs.geometry("Knot support")
        knot = tree.inputs.float("Knot", 0.0, hide_value=True)
        unique_knot = tree.inputs.float("Unique Knot", 0.0, hide_value=True)
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        new_knot = tree.inputs.float("New Knot", 0.0, structure_type="SINGLE", force_non_field=True)
        knot_name = tree.inputs.string("Knot Name", "Knot")
        multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity")
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame():
            reroute = g.Reroute(input=g.Index().o.index).props(label="i", width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            integer_math = g.Reroute(input=(reroute.o.output - 1).props(hide=True)).props(label="i-1", width=19.0).o.output.max(0).props(hide=True, mute=True)
        reroute_2 = g.Reroute(input=knot).props(label="Knot", width=19.0)
        reroute_3 = g.Reroute(input=knot_support).props(width=19.0)
        reroute_4 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=degree).props(label="Degree", width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=multiplicity).props(label="Mult", width=19.0).o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=new_knot).props(label="New Knot", width=19.0)
        with g.Frame("Alpha"):
            reroute_9 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            integer_math_1 = (reroute_11.o.output + g.Reroute(input=reroute_5.o.output).props(width=19.0)).props(width=100.0, hide=True)
            reroute_12 = g.Reroute(input=g.SampleIndex.point.float(reroute_9, reroute_10, reroute_11).o.value).props(label="U_i", width=19.0)
            reroute_13 = g.Reroute(input=g.SampleIndex.point.float(reroute_9, reroute_10, integer_math_1).o.value).props(label="U_i+p", width=19.0)
            math_1 = g.Math.divide(g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output - reroute_12, reroute_13.o.output - reroute_12, use_clamp=True)
        reroute_14 = g.Reroute(input=g.Reroute(input=unique_knot).props(label="Unique", width=19.0).o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=g.Reroute(input=reroute_14.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=g.Reroute(input=new_knot).props(width=19.0).o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=knot_support).props(width=19.0)
        with g.Frame("Length of Unique knot"):
            attribute_statistic = g.AttributeStatistic.point.float(reroute_23, attribute=(multiplicity > 0).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(float=attribute_statistic.o.sum, rounding_mode="FLOOR")
        reroute_24 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=g.Reroute(input=knot).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("New Knot Position"):
            attribute_statistic_1 = g.AttributeStatistic.point.float(reroute_25, attribute=(reroute_21 > reroute_26).props(hide=True)).props(label="k", hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            reroute_27 = g.Reroute(input=g.FloatToInteger(float=attribute_statistic_1.o.sum, rounding_mode="FLOOR").o.integer).props(label="k", width=19.0)
        reroute_28 = g.Reroute(input=g.Reroute(input=reroute_27.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=reroute_28.o.output).props(width=19.0)
        with g.Frame("Index Offset"):
            index = g.Index()
            integer_math_2 = g.IntegerMath.subtract(index, index >= reroute_29).props(hide=True)
        reroute_30 = g.Reroute(input=g.Reroute(input=reroute_28.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_31 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
        with g.Frame():
            reroute_32 = g.Reroute(input=reroute_19.o.output.point.trailing()).props(width=19.0)
            reroute_33 = g.Reroute(input=g.Compare.integer.equal(reroute_32, reroute_31).o.result).props(width=19.0)
            reroute_34 = g.Reroute(input=g.IntegerMath.subtract(g.Index(), reroute_32 > reroute_31).o.value).props(width=19.0)
        reroute_35 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
        evaluate_at_index = reroute_18.o.output.point.at(g.Reroute(input=reroute_35.o.output).props(width=19.0)).props(hide=True)
        reroute_36 = g.Reroute(input=reroute_33.o.output).props(width=19.0)
        reroute_37 = g.Reroute(input=g.Reroute(input=unique_knot).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Knot Position For Unique"):
            attribute_statistic_2 = g.AttributeStatistic.point.float(reroute_24, (g.Index() < float_to_integer).props(hide=True), (reroute_20 > reroute_37).props(hide=True)).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            reroute_38 = g.Reroute(input=g.FloatToInteger(float=attribute_statistic_2.o.sum, rounding_mode="FLOOR").o.integer).props(label="Knot Position Unique", width=19.0)
        with g.Frame("On existing Knot"):
            attribute_statistic_3 = g.AttributeStatistic.point.float(reroute_25, attribute=g.Compare.float.equal(reroute_37, reroute_21, 0.00000001)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            reroute_39 = g.Reroute(input=g.Compare.integer.greater_than(attribute_statistic_3.o.sum, 0).o.result).props(label="Is existing Knot", width=19.0)
        reroute_40 = g.Reroute(input=g.Reroute(input=reroute_38.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_41 = g.Reroute(input=g.Reroute(input=reroute_39.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Affected CP"):
            index_1 = g.Index()
            reroute_42 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
            integer_math_3 = (reroute_42.o.output - g.Reroute(input=reroute_15.o.output).props(width=19.0)).props(hide=True)
            integer_math_4 = g.IntegerMath.subtract(index_1, (~reroute_41.o.output).props(hide=True)).props(hide=True)
            boolean_math = (index_1 >= integer_math_3) & (integer_math_4 < reroute_42)
        with g.Frame("Weight"):
            named_attribute = g.NamedAttribute.float("Weight")
            reroute_43 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_44 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_45 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_46 = g.Reroute(input=integer_math_2.o.value).props(width=19.0)
            reroute_47 = g.Reroute(input=boolean_math).props(width=19.0)
            reroute_48 = g.Reroute(input=math_1.o.value).props(width=19.0)
            switch = named_attribute.o.exists.switch.float(1.0, named_attribute.o.attribute)
            sample_index = g.SampleIndex.point.float(reroute_43, switch, g.Index()).props(hide=True)
            with g.Frame():
                evaluate_at_index_1 = sample_index.o.value.point.at(reroute_46).props(hide=True)
            mix = reroute_48.o.output.mix.float(g.SampleIndex.point.float(reroute_43, switch, reroute_45).props(hide=True), g.SampleIndex.point.float(reroute_43, switch, reroute_44).props(hide=True))
            switch_1 = reroute_47.o.output.switch.float(evaluate_at_index_1, mix)
        with g.Frame("Position"):
            position = g.Position()
            reroute_49 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.vector(reroute_49, position, g.Index()).props(hide=True)
            with g.Frame("Offset End CP"):
                evaluate_at_index_2 = sample_index_1.o.value.point.at(reroute_46).props(hide=True)
            vector_math = (position.o.position * switch).props(hide=True)
            mix_1 = reroute_48.o.output.mix.vector(g.SampleIndex.point.vector(reroute_49, vector_math, reroute_45).props(hide=True), g.SampleIndex.point.vector(reroute_49, vector_math, reroute_44).props(hide=True))
            switch_2 = reroute_47.o.output.switch.vector(evaluate_at_index_2, g.Reroute(input=mix_1 * (1.0 / mix).props(hide=True)).props(label="New CPs", width=19.0))
        reroute_50 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
        reroute_51 = g.Reroute(input=g.Reroute(input=reroute_50.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_52 = g.Reroute(input=reroute_51.o.output).props(width=19.0)
        reroute_53 = g.Reroute(input=g.Reroute(input=float_to_integer.o.integer).props(width=19.0).o.output).props(width=19.0)
        integer_math_5 = g.IntegerMath(value=g.Reroute(input=reroute_53.o.output).props(width=19.0), value_001=(~reroute_52.o.output).props(hide=True)).props(hide=True)
        reroute_54 = g.Reroute(input=g.Reroute(input=reroute_22.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_55 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        with g.Frame("Needs +1 point"):
            sample_index_2 = g.SampleIndex.point.integer(reroute_6, reroute_7, reroute_40)
            boolean_math_1 = (~((sample_index_2 > reroute_22) & reroute_50).props(hide=True)).props(hide=True)
        with g.Frame("Set position"):
            reroute_56 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            domain_size = g.DomainSize(reroute_56).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = g.Compare.integer.equal((domain_size.o.point_count - 1).props(hide=True), g.Index()).props(hide=True)
            set_position = (
                g.Reroute(input=boolean_math_1).props(width=19.0).o.output.switch.geometry(reroute_56, g.ExtrudeMesh.vertices(reroute_56, compare, offset_scale=0.0))
                >> g.SetPosition(position=switch_2)
            )
        with g.Frame("Store Weight"):
            sample_index_3 = (reroute_16 >> g.SampleIndex.point.boolean(value=g.NamedAttribute.float("Weight").o.exists)).props(hide=True)
            reroute_57 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.float(reroute_57, name="Weight", value=switch_1).props(width=140.0)
            switch_3 = sample_index_3.o.value.switch.geometry(reroute_57, store_named_attribute).props(hide=True)
        with g.Frame("Mult"):
            reroute_58 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
            reroute_59 = g.Reroute(input=reroute_51.o.output).props(width=19.0)
            reroute_60 = g.Reroute(input=g.Reroute(input=reroute_54.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_61 = g.Reroute(input=reroute_55.o.output).props(width=19.0)
            integer_math_6 = g.IntegerMath(value=reroute_61, value_001=(reroute_58.o.output & reroute_59).props(hide=True)).props(label="+1 on existing knot")
            switch_4 = reroute_58.o.output.switch.integer(reroute_61.o.output.point.at(g.Reroute(input=reroute_35.o.output).props(width=19.0)), 1).props(label="1 on new knot")
            switch_5 = g.Reroute(input=reroute_59.o.output).props(width=19.0).o.output.switch.integer(switch_4, integer_math_6)
            with g.Frame("Clamp mult"):
                integer_math_7 = switch_5.min((reroute_60.o.output + 1).props(hide=True)).props(hide=True)
            store_named_attribute_1 = (switch_3 >> g.StoreNamedAttribute.point.integer(name=multiplicity_name, value=integer_math_7)).props(width=140.0)
        reroute_62 = g.Reroute(input=g.Reroute(input=sample_index_2.o.value).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Skip"):
            compare_1 = g.Compare.integer.equal(g.Reroute(input=reroute_30.o.output).props(width=19.0), 0).props(hide=True)
            with g.Frame("TO FIX"):
                compare_2 = (reroute_62 >= (reroute_54.o.output + 1).props(hide=True)).props(hide=True)
            boolean_math_2 = (compare_1.o.result | compare_2).props(hide=True, mute=True)
        switch_6 = g.Reroute(input=reroute_36.o.output).props(width=19.0).o.output.switch.float(evaluate_at_index, g.Reroute(input=reroute_17.o.output).props(width=19.0))
        store_named_attribute_2 = (store_named_attribute_1 >> g.StoreNamedAttribute.point.float(selection=g.Index() < integer_math_5, name=knot_name, value=reroute_52.o.output.switch.float(switch_6, reroute_18))).props(width=140.0)
        boolean_math_2.switch.geometry(store_named_attribute_2, control_geom) >> geometry
        viewer = g.Viewer()
        viewer.items.geometry(reroute_6, "Geometry")
        viewer.items.integer(reroute_62, "Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (29.97, -204.77), "Frame.018", (("Value", "Reroute.076", "Output"), )),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (218.35, -35.83), "Frame.002", (("Attribute", "Compare.002", "Result"), ("Geometry", "Reroute.041", "Output"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (308.26, -47.59), "Frame.003", (("Attribute", "Compare.004", "Result"), ("Geometry", "Reroute.041", "Output"), )),
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (388.94, -36.24), "Frame.014", (("Attribute", "Compare.009", "Result"), ("Geometry", "Reroute.081", "Output"), ("Selection", "Compare.016", "Result"), )),
            "Attribute Statistic.003": ("GeometryNodeAttributeStatistic", (191.35, -71.52), "Frame.019", (("Attribute", "Compare.013", "Result"), ("Geometry", "Reroute.083", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (649.55, -136.57), "Frame.010", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (122.46, -442.92), "Frame", (("Boolean", "Reroute.057", "Output"), ("Boolean#1", "Reroute.065", "Output"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (391.04, -137.1), "Frame.015", (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Reroute.043", "Output"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (30.21, -343.37), "Frame.010", (("Boolean", "Reroute.059", "Output"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (398.74, -94.74), "Frame.015", (("Boolean", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (5412.6, -1054.2), None, (("Boolean", "Reroute.064", "Output"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (412.46, -114.23), "Frame.017", (("Boolean", "Compare.010", "Result"), ("Boolean#1", "Compare.014", "Result"), )),
            "Compare": ("FunctionNodeCompare", (442.16, -44.51), "Frame.010", (("A", "Index.003", "Index"), ("B", "Integer Math.019", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (440.75, -224.82), "Frame.010", (("A", "Integer Math.020", "Value"), ("B", "Reroute.046", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (30.32, -164.18), "Frame.002", (("A", "Reroute.039", "Output"), ("B", "Reroute.040", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (192.05, -84.22), "Frame.009", (("A", "Index.005", "Index"), ("B", "Reroute.037", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (30.35, -36.27), "Frame.003", (("A", "Reroute.086", "Output"), ("B", "Reroute.039", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (479.92, -48.3), "Frame.003", (("A", "Attribute Statistic.001", "Sum"), )),
            "Compare.006": ("FunctionNodeCompare", (264.9, -265.91), "Frame.018", (("A", "Reroute.066", "Output"), ("B", "Reroute.050", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (814.25, -36.05), "Frame.013", (("A", "Index", "Index"), ("B", "Integer Math.008", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (201.12, -51.26), "Frame.015", (("A", "Sample Index.009", "Value"), ("B", "Reroute.082", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (211.6, -168.34), "Frame.014", (("A", "Reroute.049", "Output"), ("B", "Reroute.086", "Output"), )),
            "Compare.010": ("FunctionNodeCompare", (239.26, -149.61), "Frame.017", (("A", "Reroute.085", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (257.86, -93.1), "Frame.018", (("A", "Reroute.066", "Output"), ("B", "Reroute.050", "Output"), )),
            "Compare.012": ("FunctionNodeCompare", (85.05, -386.47), "Frame.012", (("A", "Integer Math.012", "Value"), ("B", "Index.011", "Index"), )),
            "Compare.013": ("FunctionNodeCompare", (29.95, -131.79), "Frame.019", (("A", "Group Input", "Multiplicity"), )),
            "Compare.014": ("FunctionNodeCompare", (192.86, -40.27), "Frame.020", (("A", "Reroute.090", "Output"), ("B", "Integer Math.002", "Value"), )),
            "Compare.016": ("FunctionNodeCompare", (195.72, -90.07), "Frame.014", (("A", "Index.001", "Index"), ("B", "Float to Integer.002", "Integer"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (85.05, -532.22), "Frame.012", (("Geometry", "Reroute.013", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (30.41, -40.05), "Frame.005", (("Index", "Reroute.034", "Output"), ("Value", "Sample Index.002", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (30.02, -33.96), "Frame.007", (("Index", "Reroute.034", "Output"), ("Value", "Sample Index.003", "Value"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (204.13, -369.14), "Frame.013", (("Index", "Reroute.058", "Output"), ("Value", "Reroute.068", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (107.48, -172.99), "Frame", (("Index", "Reroute.077", "Output"), ("Value", "Reroute.025", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (99.26, -147.26), "Frame.012", (("Mesh", "Reroute.013", "Output"), ("Selection", "Compare.012", "Result"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (400.19, -96.31), "Frame.002", (("Float", "Attribute Statistic", "Sum"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (573.25, -40.01), "Frame.014", (("Float", "Attribute Statistic.002", "Sum"), )),
            "Float to Integer.002": ("FunctionNodeFloatToInt", (357.12, -36.0), "Frame.019", (("Float", "Attribute Statistic.003", "Sum"), )),
            "Frame": ("NodeFrame", (4916.4, -64.02), None, ()),
            "Frame.001": ("NodeFrame", (636.43, -523.55), None, ()),
            "Frame.002": ("NodeFrame", (-969.88, -1172.08), None, ()),
            "Frame.003": ("NodeFrame", (-1022.82, -1433.61), None, ()),
            "Frame.004": ("NodeFrame", (1209.18, 652.62), None, ()),
            "Frame.005": ("NodeFrame", (1102.24, -36.04), "Frame.004", ()),
            "Frame.006": ("NodeFrame", (1218.71, 118.15), None, ()),
            "Frame.007": ("NodeFrame", (1119.18, -83.95), "Frame.006", ()),
            "Frame.008": ("NodeFrame", (251.47, 18.85), None, ()),
            "Frame.009": ("NodeFrame", (1730.12, -541.02), None, ()),
            "Frame.010": ("NodeFrame", (1668.71, -822.77), None, ()),
            "Frame.011": ("NodeFrame", (4242.71, 382.32), None, ()),
            "Frame.012": ("NodeFrame", (3486.39, 802.62), None, ()),
            "Frame.013": ("NodeFrame", (4948.42, -896.26), None, ()),
            "Frame.014": ("NodeFrame", (-994.24, -911.61), None, ()),
            "Frame.015": ("NodeFrame", (3230.47, -56.61), None, ()),
            "Frame.016": ("NodeFrame", (742.49, -140.51), "Frame", ()),
            "Frame.017": ("NodeFrame", (5848.94, -611.61), None, ()),
            "Frame.018": ("NodeFrame", (3936.18, -139.76), None, ()),
            "Frame.019": ("NodeFrame", (-1183.76, -607.2), None, ()),
            "Frame.020": ("NodeFrame", (30.18, -36.04), "Frame.017", ()),
            "Group Input": ("NodeGroupInput", (-1640.68, -226.81), None, ()),
            "Group Output": ("NodeGroupOutput", (6867.43, -625.69), None, (("Geometry", "Switch.002", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (633.32, -51.81), "Frame.013", ()),
            "Index.001": ("GeometryNodeInputIndex", (29.92, -57.49), "Frame.014", ()),
            "Index.002": ("GeometryNodeInputIndex", (29.94, -56.34), "Frame.008", ()),
            "Index.003": ("GeometryNodeInputIndex", (30.81, -260.67), "Frame.010", ()),
            "Index.004": ("GeometryNodeInputIndex", (186.19, -132.1), "Frame.006", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.12, -35.86), "Frame.009", ()),
            "Index.006": ("GeometryNodeInputIndex", (361.47, -275.88), "Frame.004", ()),
            "Index.010": ("GeometryNodeInputIndex", (255.86, -30.4), "Frame.018", ()),
            "Index.011": ("GeometryNodeInputIndex", (85.05, -425.78), "Frame.012", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (347.72, -70.34), "Frame.009", (("Value", "Index.005", "Index"), ("Value#1", "Compare.003", "Result"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (354.86, -357.55), "Frame", (("Value", "Reroute.025", "Output"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (30.37, -59.71), "Frame.020", (("Value", "Reroute.091", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (430.09, -34.62), "Frame.018", (("Value", "Index.010", "Index"), ("Value#1", "Compare.011", "Result"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (106.35, -414.49), "Frame.001", (("Value", "Reroute.011", "Output"), ("Value#1", "Reroute.004", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (243.39, -52.97), "Frame.008", (("Value", "Reroute.002", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (633.26, -113.79), "Frame.013", (("Value", "Reroute.088", "Output"), ("Value#1", "Boolean Math.005", "Boolean"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (32.9, -78.15), "Frame.016", (("Value", "Switch.009", "Output"), ("Value#1", "Integer Math.010", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (30.03, -40.14), "Frame.016", (("Value", "Reroute.026", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (455.66, -34.19), "Frame.008", (("Value", "Reroute.036", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (85.05, -492.91), "Frame.012", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (230.86, -133.43), "Frame.010", (("Value", "Reroute.046", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (236.01, -336.68), "Frame.010", (("Value", "Index.003", "Index"), ("Value#1", "Boolean Math.003", "Boolean"), )),
            "Math": ("ShaderNodeMath", (509.61, -36.27), "Frame.001", (("Value", "Reroute.038", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.001": ("ShaderNodeMath", (690.71, -100.51), "Frame.001", (("Value", "Math", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (503.19, -201.27), "Frame.001", (("Value", "Reroute.008", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.003": ("ShaderNodeMath", (928.77, -371.01), "Frame.004", (("Value#1", "Mix.001", "Result"), )),
            "Mix": ("ShaderNodeMix", (896.45, -150.62), "Frame.004", (("A#1", "Sample Index.007", "Value"), ("B#1", "Sample Index.005", "Value"), ("Factor", "Reroute.023", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (762.46, -191.48), "Frame.006", (("A", "Sample Index.008", "Value"), ("B", "Sample Index.006", "Value"), ("Factor", "Reroute.023", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.05, -213.32), "Frame.006", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.08, -191.81), "Frame.011", ()),
            "Position": ("GeometryNodeInputPosition", (30.4, -200.09), "Frame.004", ()),
            "Reroute": ("NodeReroute", (108.27, -41.06), "Frame.010", (("Input", "Reroute.055", "Output"), )),
            "Reroute.001": ("NodeReroute", (1422.0, -120.92), "Frame.006", (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.002": ("NodeReroute", (194.39, -90.72), "Frame.008", (("Input", "Index.002", "Index"), )),
            "Reroute.003": ("NodeReroute", (570.39, -103.9), "Frame.002", (("Input", "Float to Integer", "Integer"), )),
            "Reroute.004": ("NodeReroute", (44.33, -215.47), "Frame.001", (("Input", "Reroute.024", "Output"), )),
            "Reroute.005": ("NodeReroute", (261.05, -314.05), None, (("Input", "Group Input", "Knot"), )),
            "Reroute.006": ("NodeReroute", (259.58, -292.1), None, (("Input", "Group Input", "Knot support"), )),
            "Reroute.007": ("NodeReroute", (453.91, -195.73), "Frame.001", (("Input", "Sample Index.001", "Value"), )),
            "Reroute.008": ("NodeReroute", (447.81, -288.08), "Frame.001", (("Input", "Sample Index.004", "Value"), )),
            "Reroute.009": ("NodeReroute", (36.38, -240.45), "Frame.001", (("Input", "Reroute.006", "Output"), )),
            "Reroute.010": ("NodeReroute", (39.83, -262.0), "Frame.001", (("Input", "Reroute.005", "Output"), )),
            "Reroute.011": ("NodeReroute", (75.76, -137.66), "Frame.001", (("Input", "Reroute.033", "Output"), )),
            "Reroute.012": ("NodeReroute", (939.46, 171.88), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.013": ("NodeReroute", (35.21, -149.44), "Frame.012", (("Input", "Reroute.028", "Output"), )),
            "Reroute.014": ("NodeReroute", (308.44, -75.11), "Frame.006", (("Input", "Reroute.012", "Output"), )),
            "Reroute.015": ("NodeReroute", (35.21, -152.07), "Frame.013", (("Input", "Reroute.075", "Output"), )),
            "Reroute.016": ("NodeReroute", (258.11, -270.15), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.017": ("NodeReroute", (119.67, -52.96), "Frame.011", (("Input", "Set Position", "Geometry"), )),
            "Reroute.018": ("NodeReroute", (779.63, -453.35), None, (("Input", "Reroute.051", "Output"), )),
            "Reroute.019": ("NodeReroute", (1528.88, -435.73), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.020": ("NodeReroute", (455.39, -151.88), "Frame.004", (("Input", "Reroute.012", "Output"), )),
            "Reroute.021": ("NodeReroute", (263.99, -357.95), None, (("Input", "Group Input", "Multiplicity"), )),
            "Reroute.022": ("NodeReroute", (746.42, -423.13), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.023": ("NodeReroute", (615.92, -323.38), "Frame.006", (("Input", "Math.001", "Value"), )),
            "Reroute.024": ("NodeReroute", (312.71, -318.62), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.025": ("NodeReroute", (73.15, -384.13), "Frame", (("Input", "Reroute.092", "Output"), )),
            "Reroute.026": ("NodeReroute", (722.84, -518.54), "Frame", (("Input", "Reroute.072", "Output"), )),
            "Reroute.027": ("NodeReroute", (124.82, -74.8), "Frame.006", (("Input", "Integer Math.011", "Value"), )),
            "Reroute.028": ("NodeReroute", (3191.96, 146.67), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.029": ("NodeReroute", (148.48, -98.59), "Frame.006", (("Input", "Reroute.033", "Output"), )),
            "Reroute.030": ("NodeReroute", (269.98, -341.66), "Frame.012", (("Input", "Boolean Math.004", "Boolean"), )),
            "Reroute.031": ("NodeReroute", (3103.96, -514.29), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.032": ("NodeReroute", (579.5, -470.89), None, (("Input", "Reroute.048", "Output"), )),
            "Reroute.033": ("NodeReroute", (408.81, -99.05), "Frame.008", (("Input", "Reroute.002", "Output"), )),
            "Reroute.034": ("NodeReroute", (1041.32, -124.14), "Frame.006", (("Input", "Integer Math", "Value"), )),
            "Reroute.035": ("NodeReroute", (1408.12, -228.53), "Frame.004", (("Input", "Vector Math", "Vector"), )),
            "Reroute.036": ("NodeReroute", (410.17, -58.12), "Frame.008", (("Input", "Integer Math.007", "Value"), )),
            "Reroute.037": ("NodeReroute", (1619.71, -759.49), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.038": ("NodeReroute", (35.21, -286.5), "Frame.001", (("Input", "Reroute.047", "Output"), )),
            "Reroute.039": ("NodeReroute", (-1099.75, -1334.9), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.040": ("NodeReroute", (-1056.33, -1358.47), None, (("Input", "Reroute.084", "Output"), )),
            "Reroute.041": ("NodeReroute", (-1050.96, -1312.36), None, (("Input", "Reroute.081", "Output"), )),
            "Reroute.042": ("NodeReroute", (3126.29, -404.87), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.043": ("NodeReroute", (3109.54, -486.93), None, (("Input", "Reroute.059", "Output"), )),
            "Reroute.044": ("NodeReroute", (3131.88, -377.51), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.045": ("NodeReroute", (3120.71, -432.22), None, (("Input", "Reroute.047", "Output"), )),
            "Reroute.046": ("NodeReroute", (66.68, -192.59), "Frame.010", (("Input", "Reroute.037", "Output"), )),
            "Reroute.047": ("NodeReroute", (265.46, -379.9), None, (("Input", "Group Input", "New Knot"), )),
            "Reroute.048": ("NodeReroute", (750.04, -42.24), "Frame.014", (("Input", "Float to Integer.001", "Integer"), )),
            "Reroute.049": ("NodeReroute", (-1211.01, -1067.14), None, (("Input", "Reroute.080", "Output"), )),
            "Reroute.050": ("NodeReroute", (4198.04, -474.63), None, (("Input", "Reroute.060", "Output"), )),
            "Reroute.051": ("NodeReroute", (656.63, -85.24), "Frame.003", (("Input", "Compare.005", "Result"), )),
            "Reroute.052": ("NodeReroute", (3115.13, -459.58), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.053": ("NodeReroute", (262.52, -336.0), None, (("Input", "Group Input", "Unique Knot"), )),
            "Reroute.054": ("NodeReroute", (3889.53, -831.5), None, (("Input", "Reroute.043", "Output"), )),
            "Reroute.055": ("NodeReroute", (1639.98, -334.39), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.056": ("NodeReroute", (4181.03, 148.81), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.057": ("NodeReroute", (35.54, -433.59), "Frame", (("Input", "Reroute.075", "Output"), )),
            "Reroute.058": ("NodeReroute", (35.21, -183.07), "Frame.013", (("Input", "Reroute.074", "Output"), )),
            "Reroute.059": ("NodeReroute", (1489.42, -460.79), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.060": ("NodeReroute", (3889.53, -803.79), None, (("Input", "Reroute.052", "Output"), )),
            "Reroute.061": ("NodeReroute", (3889.53, -720.66), None, (("Input", "Reroute.044", "Output"), )),
            "Reroute.062": ("NodeReroute", (3889.53, -776.08), None, (("Input", "Reroute.045", "Output"), )),
            "Reroute.063": ("NodeReroute", (125.89, -419.65), "Frame.013", (("Input", "Reroute.062", "Output"), )),
            "Reroute.064": ("NodeReroute", (35.21, -214.07), "Frame.013", (("Input", "Reroute.069", "Output"), )),
            "Reroute.065": ("NodeReroute", (36.88, -486.83), "Frame", (("Input", "Reroute.069", "Output"), )),
            "Reroute.066": ("NodeReroute", (207.5, -229.94), "Frame.018", (("Input", "Accumulate Field", "Trailing"), )),
            "Reroute.067": ("NodeReroute", (553.15, -495.26), "Frame", (("Input", "Reroute.065", "Output"), )),
            "Reroute.068": ("NodeReroute", (115.97, -336.73), "Frame.013", (("Input", "Reroute.061", "Output"), )),
            "Reroute.069": ("NodeReroute", (4636.25, -814.92), None, (("Input", "Reroute.054", "Output"), )),
            "Reroute.070": ("NodeReroute", (3891.13, -687.52), None, (("Input", "Reroute.082", "Output"), )),
            "Reroute.071": ("NodeReroute", (581.53, -313.01), "Frame.018", (("Input", "Compare.006", "Result"), )),
            "Reroute.072": ("NodeReroute", (35.21, -512.1), "Frame", (("Input", "Reroute.091", "Output"), )),
            "Reroute.073": ("NodeReroute", (552.56, -287.19), "Frame.018", (("Input", "Integer Math.003", "Value"), )),
            "Reroute.074": ("NodeReroute", (4636.54, -760.5), None, (("Input", "Reroute.073", "Output"), )),
            "Reroute.075": ("NodeReroute", (4643.08, -727.74), None, (("Input", "Reroute.071", "Output"), )),
            "Reroute.076": ("NodeReroute", (3889.53, -748.37), None, (("Input", "Reroute.042", "Output"), )),
            "Reroute.077": ("NodeReroute", (36.46, -459.01), "Frame", (("Input", "Reroute.074", "Output"), )),
            "Reroute.078": ("NodeReroute", (598.12, -492.61), None, (("Input", "Float to Integer.002", "Integer"), )),
            "Reroute.079": ("NodeReroute", (-1299.17, -807.2), None, (("Input", "Group Input", "Unique Knot"), )),
            "Reroute.080": ("NodeReroute", (-1318.71, -817.52), None, (("Input", "Group Input", "New Knot"), )),
            "Reroute.081": ("NodeReroute", (-1154.28, -1046.12), None, (("Input", "Reroute.083", "Output"), )),
            "Reroute.082": ("NodeReroute", (3136.11, -349.12), None, (("Input", "Reroute.055", "Output"), )),
            "Reroute.083": ("NodeReroute", (-1261.58, -787.48), None, (("Input", "Group Input", "Knot support"), )),
            "Reroute.084": ("NodeReroute", (-1282.46, -799.27), None, (("Input", "Group Input", "Knot"), )),
            "Reroute.085": ("NodeReroute", (182.31, -153.04), "Frame.017", (("Input", "Reroute.060", "Output"), )),
            "Reroute.086": ("NodeReroute", (-1184.06, -1089.22), None, (("Input", "Reroute.079", "Output"), )),
            "Reroute.087": ("NodeReroute", (3099.21, -533.92), None, (("Input", "Reroute.078", "Output"), )),
            "Reroute.088": ("NodeReroute", (3887.42, -886.67), None, (("Input", "Reroute.087", "Output"), )),
            "Reroute.089": ("NodeReroute", (3417.41, -432.73), None, (("Input", "Sample Index.009", "Value"), )),
            "Reroute.090": ("NodeReroute", (3896.13, -656.1), None, (("Input", "Reroute.089", "Output"), )),
            "Reroute.091": ("NodeReroute", (4824.64, -698.66), None, (("Input", "Reroute.070", "Output"), )),
            "Reroute.092": ("NodeReroute", (4562.63, -752.73), None, (("Input", "Reroute.076", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (199.72, -102.9), "Frame.011", (("Geometry", "Reroute.056", "Output"), ("Value", "Named Attribute.001", "Exists"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (240.56, -47.19), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Index", "Reroute.011", "Output"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (543.01, -254.76), "Frame.004", (("Geometry", "Reroute.020", "Output"), ("Index", "Index.006", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (416.87, -167.98), "Frame.006", (("Geometry", "Reroute.014", "Output"), ("Index", "Index.004", "Index"), ("Value", "Switch.003", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (234.87, -263.41), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (543.01, -193.26), "Frame.004", (("Geometry", "Reroute.020", "Output"), ("Index", "Reroute.029", "Output"), ("Value", "Vector Math.001", "Vector"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (416.87, -106.48), "Frame.006", (("Geometry", "Reroute.014", "Output"), ("Index", "Reroute.029", "Output"), ("Value", "Switch.003", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (543.01, -131.76), "Frame.004", (("Geometry", "Reroute.020", "Output"), ("Index", "Reroute.027", "Output"), ("Value", "Vector Math.001", "Vector"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (416.87, -44.98), "Frame.006", (("Geometry", "Reroute.014", "Output"), ("Index", "Reroute.027", "Output"), ("Value", "Switch.003", "Output"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (30.15, -36.01), "Frame.015", (("Geometry", "Reroute.028", "Output"), ("Index", "Reroute.031", "Output"), ("Value", "Reroute.042", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (506.76, -143.36), "Frame.012", (("Geometry", "Switch.006", "Output"), ("Position", "Switch", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (203.02, -151.26), "Frame.011", (("Geometry", "Reroute.017", "Output"), ("Value", "Switch.001", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1050.89, -36.26), "Frame", (("Geometry", "Switch.004", "Output"), ("Name", "Group Input.002", "Multiplicity Name"), ("Value", "Integer Math.009", "Value"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (1201.2, -45.75), "Frame.013", (("Geometry", "Store Named Attribute.005", "Geometry"), ("Name", "Group Input.002", "Knot Name"), ("Selection", "Compare.007", "Result"), ("Value", "Switch.010", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1498.8, -86.29), "Frame.004", (("False", "Evaluate at Index", "Value"), ("Switch", "Reroute.001", "Output"), ("True", "Reroute.035", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1479.41, -128.04), "Frame.006", (("False", "Evaluate at Index.001", "Value"), ("Switch", "Reroute.001", "Output"), ("True", "Mix.001", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (6677.98, -625.25), None, (("False", "Store Named Attribute.006", "Geometry"), ("Switch", "Boolean Math.006", "Boolean"), ("True", "Group Input.001", "Control Geom"), )),
            "Switch.003": ("GeometryNodeSwitch", (206.82, -199.25), "Frame.006", (("Switch", "Named Attribute", "Exists"), ("True", "Named Attribute", "Attribute"), )),
            "Switch.004": ("GeometryNodeSwitch", (391.3, -44.84), "Frame.011", (("False", "Reroute.017", "Output"), ("Switch", "Sample Index", "Value"), ("True", "Store Named Attribute", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (307.7, -35.95), "Frame.012", (("False", "Reroute.013", "Output"), ("Switch", "Reroute.030", "Output"), ("True", "Extrude Mesh", "Mesh"), )),
            "Switch.007": ("GeometryNodeSwitch", (365.23, -181.6), "Frame", (("False", "Evaluate at Index.003", "Value"), ("Switch", "Reroute.057", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (474.58, -293.85), "Frame.013", (("False", "Evaluate at Index.002", "Value"), ("Switch", "Reroute.015", "Output"), ("True", "Reroute.063", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (592.64, -209.3), "Frame", (("False", "Switch.007", "Output"), ("Switch", "Reroute.067", "Output"), ("True", "Integer Math.001", "Value"), )),
            "Switch.010": ("GeometryNodeSwitch", (734.84, -213.24), "Frame.013", (("False", "Switch.008", "Output"), ("Switch", "Reroute.064", "Output"), ("True", "Reroute.068", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1194.95, -197.98), "Frame.004", (("Scale", "Math.003", "Value"), ("Vector", "Mix", "Result#1"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (276.46, -199.31), "Frame.004", (("Scale", "Switch.003", "Output"), ("Vector", "Position", "Position"), )),
            "Viewer": ("GeometryNodeViewer", (3781.18, -442.04), None, (("Geometry", "Reroute.028", "Output"), ("Value", "Reroute.090", "Output"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (6397.45, -498.72),
                "parent": None,
                "links": [
                    ("Control Geom", "Switch.002", "True"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (5017.07, 233.48),
                "parent": None,
                "links": [
                    ("Knot Name", "Store Named Attribute.006", "Name"),
                    ("Multiplicity Name", "Store Named Attribute.005", "Name"),
                ],
            },
        ]