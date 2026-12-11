from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotInsertionOnExistingKnot import SPKnotInsertionOnExistingKnot
from nodebpy_lib.SPPrepareKnot import SPPrepareKnot
from nodebpy_lib.SPSingleKnotInsertion import SPSingleKnotInsertion
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPSplitNURBSSegment(CustomGeometryGroup):
    _name = "SP - Split NURBS Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_split_nurbs_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        nurbs_segment = tree.inputs.geometry("NURBS Segment")
        parameter = tree.inputs.float("Parameter", 0.5, min_value=0.0, max_value=1.0, subtype="FACTOR")
        invert = tree.inputs.boolean("Invert", False, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.inputs.bundle("Segment Info")
        with tree.inputs.panel("Advanced", default_closed=True):
            clamped = tree.inputs.boolean("Clamped", True)
            cyclic = tree.inputs.boolean("Cyclic", False)
            knot_name = tree.inputs.string("Knot Name", "Knot")
            multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity")
            auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, structure_type="SINGLE", force_non_field=True)
        segment_1 = tree.outputs.geometry("Segment 1")
        segment_2 = tree.outputs.geometry("Segment 2")

        remove_named_attribute = g.RemoveNamedAttribute(geometry=nurbs_segment, name="Endpoints").props(width=170.0, warning_propagation="NONE")
        reroute = g.Reroute(input=invert).props(label="Invert", width=19.0)
        reroute_1 = g.Reroute(input=multiplicity_name).props(width=19.0)
        reroute_2 = g.Reroute(input=remove_named_attribute.o.geometry).props(width=19.0)
        reroute_3 = g.Reroute(input=knot_name).props(width=19.0)
        reroute_4 = g.Reroute(input=g.Reroute(input=parameter).props(label="Trim factor", width=19.0).o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=clamped).props(width=19.0)
        reroute_6 = g.Reroute(input=cyclic).props(width=19.0)
        reroute_7 = g.Reroute(input=remove_named_attribute.o.geometry).props(width=19.0)
        domain_size = g.DomainSize(reroute_7).props(width=100.0, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_8 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        reroute_15 = g.Reroute(input=degree.output).props(label="Degree", width=19.0)
        sp_prepare_knot = SPPrepareKnot(**{"Segment CP": reroute_7}, Count=domain_size.o.point_count, Degree=reroute_15, Clamped=reroute_5, Cyclic=reroute_6, **{"Knot Name": reroute_3, "Multiplicity Name": reroute_1, "Auto Knot Method": g.Reroute(input=auto_knot_method).props(width=19.0)}).props(width=300.24)
        reroute_16 = g.Reroute(input=g.Reroute(input=reroute_15.o.output).props(width=19.0).o.output).props(width=19.0)
        sp_single_knot_insertion = SPSingleKnotInsertion(**{"Control Geom": reroute_2}, Degree=reroute_16, **{"Unique Knot": sp_prepare_knot.o.unique_knot}, Multiplicity=sp_prepare_knot.o.multiplicity, **{"Compact Knot Length": sp_prepare_knot.o.compact_knot_length, "New Knot": reroute_4}).props(width=180.0)
        reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        sp_knot_insertion_on_existing_knot = SPKnotInsertionOnExistingKnot(**{"Control Geom": sp_single_knot_insertion}, Degree=reroute_17, **{"Unique Knot": sp_single_knot_insertion.o.unique_knot}, Multiplicity=sp_single_knot_insertion.o.multiplicity, **{"Compact Knot Length": sp_single_knot_insertion.o.compact_knot_length}, Clamped=g.Reroute(input=reroute_5.o.output).props(width=19.0), Cyclic=g.Reroute(input=reroute_6.o.output).props(width=19.0), **{"Added Unique Knot Index": sp_single_knot_insertion.o.added_unique_knot_index}, Iteration=(reroute_17.o.output - 1).props(width=100.0, hide=True)).props(width=240.0)
        reroute_18 = g.Reroute(input=sp_knot_insertion_on_existing_knot.o.unique_knot).props(width=19.0)
        reroute_19 = g.Reroute(input=sp_single_knot_insertion.o.added_unique_knot_index).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=sp_knot_insertion_on_existing_knot.o.control_geom).props(width=19.0)
        reroute_22 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        with g.Frame("New mult +1"):
            integer_math = g.IntegerMath(value=g.Compare.integer.equal(g.Index().props(hide=True), reroute_19).props(hide=True), value_001=sp_knot_insertion_on_existing_knot.o.multiplicity).props(hide=True)
            sample_index = g.SampleIndex.point.integer(reroute_21, integer_math.o.value.min((reroute_22.o.output + 1).props(hide=True)).props(hide=True), g.Index()).props(hide=True)
        reroute_23 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=sp_knot_insertion_on_existing_knot.o.knot_support).props(width=19.0)
        reroute_27 = g.Reroute(input=sample_index.o.value).props(width=19.0)
        with g.Frame("Split"):
            attribute_statistic = g.AttributeStatistic.point.float(sp_knot_insertion_on_existing_knot.o.knot_support, (g.Index() <= reroute_20).props(hide=True), reroute_27).props(label="Knot length", hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            integer_math_1 = g.IntegerMath.subtract(attribute_statistic.o.sum, (reroute_22.o.output + 1).props(label="degree +1", hide=True))
            separate_geometry = (
                reroute_23
                >> g.SeparateGeometry.edge(selection=(g.Index() > integer_math_1.o.value - 2).props(hide=True))
            )
        reroute_28 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
        switch = g.Compare.integer.equal(g.Index(), 0).o.result.switch.integer(true=reroute_22)
        with g.Frame("Segment 1 (end of knot)"):
            with g.Frame("Offset"):
                integer_math_2 = (g.Index().props(width=100.0, hide=True).o.index + reroute_25).props(width=100.0, hide=True)
            reroute_29 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            reroute_30 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
            reroute_31 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
            accumulate_field = g.AccumulateField.point.integer((reroute_31 >= reroute_29).props(hide=True))
            switch_1 = g.Compare.integer.equal(accumulate_field.o.trailing, accumulate_field.o.total).o.result.switch.float(reroute_31.o.output.map_range(reroute_29))
            store_named_attribute = (
                SPStoreSegmentKnot(**{"Segment CP": separate_geometry.o.selection, "Knot support": reroute_30, "Unique Knot": g.SampleIndex.point.float(reroute_30, switch_1, integer_math_2).props(hide=True)}, Multiplicity=g.SampleIndex.point.integer(reroute_30, reroute_28, integer_math_2).props(hide=True), **{"Knot Name": reroute_8, "Multiplicity Name": reroute_9}).props(width=180.0)
                >> g.StoreNamedAttribute.point.integer(name="Degree", value=switch)
            )
        with g.Frame("Segment 2 (start of knot)"):
            compare = (g.Index() <= reroute_24).props(hide=True)
            store_named_attribute_1 = (
                SPStoreSegmentKnot(**{"Segment CP": separate_geometry.o.inverted, "Knot support": g.Reroute(input=reroute_26.o.output).props(width=19.0), "Unique Knot": compare.switch.float(true=reroute_18.o.output.map_range(from_max=reroute_13))}, Multiplicity=compare.switch.integer(true=reroute_28), **{"Knot Name": reroute_8, "Multiplicity Name": reroute_9}).props(width=175.44)
                >> g.StoreNamedAttribute.point.integer(name="Degree", value=switch)
            )
        with g.Frame("Invert"):
            reroute_32 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_33 = g.Reroute(input=store_named_attribute_1.o.geometry).props(width=19.0)
            reroute_34 = g.Reroute(input=store_named_attribute.o.geometry).props(width=19.0)
            switch_2 = reroute_32.o.output.switch.geometry(reroute_33, reroute_34)
            switch_3 = reroute_32.o.output.switch.geometry(reroute_34, reroute_33)
        with g.Frame("Crossed skips"):
            reroute_35 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            compare_1 = g.Compare.float.equal(reroute_35, 0.0, 0.0).props(hide=True)
            compare_2 = g.Compare.float.equal(reroute_35, 1.0, 0.0).props(hide=True)
            reroute_36 = g.Reroute(input=(compare_2.o.result | compare_1).props(width=100.0, hide=True)).props(width=19.0)
            reroute_37 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            switch_4 = reroute_32.o.output.switch.boolean(compare_2, compare_1).props(width=100.0, hide=True)
            switch_5 = (~switch_4).props(width=100.0, hide=True).switch.geometry(reroute_37).props(hide=True)
            switch_6 = switch_4.switch.geometry(reroute_37).props(hide=True)
        reroute_36.o.output.switch.geometry(switch_2, switch_5) >> segment_2
        reroute_36.o.output.switch.geometry(switch_3, switch_6) >> segment_1
        viewer = g.Viewer()
        viewer.items.geometry(reroute_2, "Geometry")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.002": ("GeometryNodeAccumulateField", (274.6, -253.26), "Frame.005", (("Value", "Compare.010", "Result"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (369.74, -35.9), "Frame.006", (("Attribute", "Reroute.028", "Output"), ("Geometry", "Group.011", "Knot Support"), ("Selection", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (248.3, -145.41), "Frame.007", (("Boolean", "Switch.007", "Output"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (255.26, -58.08), "Frame.007", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Compare": ("FunctionNodeCompare", (31.45, -76.2), "Frame", (("A", "Index.001", "Index"), ("B", "Reroute.014", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (200.07, -156.97), "Frame.006", (("A", "Index.005", "Index"), ("B", "Reroute.004", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (72.27, -91.34), "Frame.007", (("A", "Reroute.030", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (73.61, -45.13), "Frame.007", (("A", "Reroute.030", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (866.43, -121.21), "Frame.006", (("A", "Index", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (3216.49, -1059.05), None, (("A", "Index.004", "Index"), )),
            "Compare.006": ("FunctionNodeCompare", (36.69, -109.49), "Frame.004", (("A", "Index.006", "Index"), ("B", "Reroute.032", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (461.75, -146.75), "Frame.005", (("A", "Accumulate Field.002", "Trailing"), ("B", "Accumulate Field.002", "Total"), )),
            "Compare.010": ("FunctionNodeCompare", (94.85, -334.96), "Frame.005", (("A", "Reroute.050", "Output"), ("B", "Reroute.054", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (126.32, -107.62), None, (("Geometry", "Reroute.024", "Output"), )),
            "Frame": ("NodeFrame", (1456.94, -561.88), None, ()),
            "Frame.001": ("NodeFrame", (4213.15, -295.91), None, ()),
            "Frame.003": ("NodeFrame", (644.47, -331.09), "Frame.005", ()),
            "Frame.004": ("NodeFrame", (3271.24, -506.75), None, ()),
            "Frame.005": ("NodeFrame", (2608.77, 550.62), None, ()),
            "Frame.006": ("NodeFrame", (1956.71, -25.91), None, ()),
            "Frame.007": ("NodeFrame", (4136.51, 10.68), None, ()),
            "Group Input": ("NodeGroupInput", (-1126.44, -327.16), None, ()),
            "Group Output": ("NodeGroupOutput", (5171.81, -306.26), None, (("Segment 1", "Switch.011", "Output"), ("Segment 2", "Switch.005", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (1300.0, 100.0), None, (("Added Unique Knot Index", "Group.012", "Added Unique Knot Index"), ("Clamped", "Reroute.033", "Output"), ("Compact Knot Length", "Group.012", "Compact Knot Length"), ("Control Geom", "Group.012", "Geometry"), ("Cyclic", "Reroute.031", "Output"), ("Degree", "Reroute.005", "Output"), ("Iteration", "Integer Math.002", "Value"), ("Multiplicity", "Group.012", "Multiplicity"), ("Unique Knot", "Group.012", "Unique Knot"), )),
            "Group.012": ("GeometryNodeGroup", (803.22, 21.86), None, (("Compact Knot Length", "Group.013", "Compact Knot Length"), ("Control Geom", "Reroute.010", "Output"), ("Degree", "Reroute.001", "Output"), ("Multiplicity", "Group.013", "Multiplicity"), ("New Knot", "Reroute.019", "Output"), ("Unique Knot", "Group.013", "Unique Knot"), )),
            "Group.013": ("GeometryNodeGroup", (292.27, 118.25), None, (("Auto Knot Method", "Reroute.057", "Output"), ("Clamped", "Reroute.020", "Output"), ("Count", "Domain Size.001", "Point Count"), ("Cyclic", "Reroute.021", "Output"), ("Degree", "Reroute.007", "Output"), ("Knot Name", "Reroute.018", "Output"), ("Multiplicity Name", "Reroute.008", "Output"), ("Segment CP", "Reroute.024", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (695.24, -55.32), "Frame.006", ()),
            "Index.001": ("GeometryNodeInputIndex", (30.07, -40.31), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (374.31, -112.27), "Frame", ()),
            "Index.003": ("GeometryNodeInputIndex", (31.54, -40.0), "Frame.003", ()),
            "Index.004": ("GeometryNodeInputIndex", (3049.37, -1094.91), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (30.42, -140.05), "Frame.006", ()),
            "Index.006": ("GeometryNodeInputIndex", (30.04, -43.81), "Frame.004", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (697.71, -120.97), "Frame.006", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (543.5, -84.65), "Frame.006", (("Value", "Attribute Statistic.001", "Sum"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1176.96, -262.05), None, (("Value", "Reroute.005", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (204.88, -39.91), "Frame", (("Value", "Compare", "Result"), ("Value#1", "Group.011", "Multiplicity"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (366.2, -224.59), "Frame.006", (("Value", "Reroute.023", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (30.27, -79.91), "Frame.003", (("Value", "Index.003", "Index"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (201.11, -82.53), "Frame", (("Value", "Reroute.023", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (352.53, -68.27), "Frame", (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.006", "Value"), )),
            "Map Range": ("ShaderNodeMapRange", (33.84, -161.38), "Frame.004", (("From Max", "Reroute.034", "Output"), ("Value", "Reroute.011", "Output"), )),
            "Map Range.001": ("ShaderNodeMapRange", (97.51, -63.41), "Frame.005", (("From Min", "Reroute.054", "Output"), ("Value", "Reroute.050", "Output"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (-483.36, -267.98), None, (("Geometry", "Group Input", "NURBS Segment"), )),
            "Reroute": ("NodeReroute", (-953.55, -405.95), None, (("Input", "Group Input", "Invert"), )),
            "Reroute.001": ("NodeReroute", (680.38, -300.17), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.002": ("NodeReroute", (3214.72, -334.1), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.003": ("NodeReroute", (241.24, -294.95), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.004": ("NodeReroute", (2076.25, -310.69), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.005": ("NodeReroute", (1073.22, -300.17), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.006": ("NodeReroute", (-952.7, -384.07), None, (("Input", "Group Input", "Parameter"), )),
            "Reroute.007": ("NodeReroute", (74.29, -146.52), None, (("Input", "Separate Bundle.001", "Degree"), )),
            "Reroute.008": ("NodeReroute", (-441.4, -493.69), None, (("Input", "Group Input", "Multiplicity Name"), )),
            "Reroute.009": ("NodeReroute", (321.12, -205.2), "Frame.007", (("Input", "Reroute.055", "Output"), )),
            "Reroute.010": ("NodeReroute", (593.01, -351.1), None, (("Input", "Remove Named Attribute", "Geometry"), )),
            "Reroute.011": ("NodeReroute", (1873.79, -202.89), None, (("Input", "Group.011", "Unique Knot"), )),
            "Reroute.012": ("NodeReroute", (3176.2, -313.29), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.013": ("NodeReroute", (2218.11, -394.48), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.014": ("NodeReroute", (1045.85, -320.36), None, (("Input", "Group.012", "Added Unique Knot Index"), )),
            "Reroute.015": ("NodeReroute", (3792.43, -399.88), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.016": ("NodeReroute", (1930.75, -344.39), None, (("Input", "Group.011", "Control Geom"), )),
            "Reroute.017": ("NodeReroute", (35.21, -104.76), "Frame.001", (("Input", "Store Named Attribute.001", "Geometry"), )),
            "Reroute.018": ("NodeReroute", (-441.4, -472.02), None, (("Input", "Group Input", "Knot Name"), )),
            "Reroute.019": ("NodeReroute", (691.49, -387.72), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.020": ("NodeReroute", (-445.54, -430.52), None, (("Input", "Group Input", "Clamped"), )),
            "Reroute.021": ("NodeReroute", (-445.54, -452.19), None, (("Input", "Group Input", "Cyclic"), )),
            "Reroute.022": ("NodeReroute", (69.72, -301.45), "Frame.001", (("Input", "Store Named Attribute", "Geometry"), )),
            "Reroute.023": ("NodeReroute", (1485.05, -301.89), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.024": ("NodeReroute", (63.71, -93.19), None, (("Input", "Remove Named Attribute", "Geometry"), )),
            "Reroute.025": ("NodeReroute", (2840.95, -345.43), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.026": ("NodeReroute", (3432.54, -460.13), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.027": ("NodeReroute", (681.61, -302.87), "Frame.005", (("Input", "Reroute.046", "Output"), )),
            "Reroute.028": ("NodeReroute", (2278.76, -331.83), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.029": ("NodeReroute", (502.23, -68.39), "Frame.007", (("Input", "Boolean Math.002", "Boolean"), )),
            "Reroute.030": ("NodeReroute", (35.21, -77.78), "Frame.007", (("Input", "Reroute.015", "Output"), )),
            "Reroute.031": ("NodeReroute", (1002.4, -448.56), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.032": ("NodeReroute", (2765.65, -312.32), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.033": ("NodeReroute", (994.52, -430.07), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.034": ("NodeReroute", (3089.66, -756.08), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.035": ("NodeReroute", (58.57, -127.79), "Frame.001", (("Input", "Reroute", "Output"), )),
            "Reroute.036": ("NodeReroute", (379.42, -41.06), "Frame.004", (("Input", "Reroute.046", "Output"), )),
            "Reroute.044": ("NodeReroute", (3433.25, -481.51), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.046": ("NodeReroute", (3174.11, 36.62), None, (("Input", "Group.011", "Knot Support"), )),
            "Reroute.050": ("NodeReroute", (35.21, -303.12), "Frame.005", (("Input", "Reroute.011", "Output"), )),
            "Reroute.053": ("NodeReroute", (1624.28, -395.94), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.054": ("NodeReroute", (44.61, -332.28), "Frame.005", (("Input", "Reroute.053", "Output"), )),
            "Reroute.055": ("NodeReroute", (4108.83, -374.32), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.057": ("NodeReroute", (-436.65, -519.15), None, (("Input", "Group Input", "Auto Knot Method"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (1068.52, -193.16), "Frame.005", (("Knot Name", "Reroute.026", "Output"), ("Knot support", "Reroute.027", "Output"), ("Multiplicity", "Sample Index.004", "Value"), ("Multiplicity Name", "Reroute.044", "Output"), ("Segment CP", "Separate Geometry.001", "Selection"), ("Unique Knot", "Sample Index.003", "Value"), )),
            "SP - Store Segment Knot.001": ("GeometryNodeGroup", (484.42, -66.54), "Frame.004", (("Knot Name", "Reroute.026", "Output"), ("Knot support", "Reroute.036", "Output"), ("Multiplicity", "Switch.001", "Output"), ("Multiplicity Name", "Reroute.044", "Output"), ("Segment CP", "Separate Geometry.001", "Inverted"), ("Unique Knot", "Switch", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (585.05, -64.65), "Frame", (("Geometry", "Reroute.016", "Output"), ("Index", "Index.002", "Index"), ("Value", "Integer Math.007", "Value"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (858.04, -219.43), "Frame.005", (("Geometry", "Reroute.027", "Output"), ("Index", "Integer Math.005", "Value"), ("Value", "Switch.004", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (854.37, -262.43), "Frame.005", (("Geometry", "Reroute.027", "Output"), ("Index", "Integer Math.005", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-682.96, -148.0), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1042.65, -70.2), "Frame.006", (("Geometry", "Reroute.025", "Output"), ("Selection", "Compare.004", "Result"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (704.92, -50.87), "Frame.004", (("Geometry", "SP - Store Segment Knot.001", "Segment CP"), ("Value", "Switch.006", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1311.23, -219.47), "Frame.005", (("Geometry", "SP - Store Segment Knot", "Segment CP"), ("Value", "Switch.006", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (239.96, -50.27), "Frame.004", (("Switch", "Compare.006", "Result"), ("True", "Map Range", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (242.49, -209.78), "Frame.004", (("Switch", "Compare.006", "Result"), ("True", "Reroute.002", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (128.73, -187.15), "Frame.001", (("False", "Reroute.022", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Reroute.017", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (130.54, -36.15), "Frame.001", (("False", "Reroute.017", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Reroute.022", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (658.95, -36.17), "Frame.005", (("False", "Map Range.001", "Result"), ("Switch", "Compare.007", "Result"), )),
            "Switch.005": ("GeometryNodeSwitch", (4891.3, -379.8), None, (("False", "Switch.002", "Output"), ("Switch", "Reroute.029", "Output"), ("True", "Switch.008", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (3421.09, -1043.86), None, (("Switch", "Compare.005", "Result"), ("True", "Reroute.023", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (247.92, -106.24), "Frame.007", (("False", "Compare.003", "Result"), ("Switch", "Reroute.035", "Output"), ("True", "Compare.002", "Result"), )),
            "Switch.008": ("GeometryNodeSwitch", (394.76, -199.07), "Frame.007", (("False", "Reroute.009", "Output"), ("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.009": ("GeometryNodeSwitch", (393.81, -153.48), "Frame.007", (("False", "Reroute.009", "Output"), ("Switch", "Switch.007", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (4891.3, -233.3), None, (("False", "Switch.003", "Output"), ("Switch", "Reroute.029", "Output"), ("True", "Switch.009", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (619.22, -194.84), None, (("Geometry", "Reroute.010", "Output"), )),
        }