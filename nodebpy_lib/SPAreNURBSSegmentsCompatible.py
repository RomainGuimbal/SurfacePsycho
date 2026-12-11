from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPAreNURBSSegmentsCompatible(CustomGeometryGroup):
    _name = "SP - Are NURBS Segments Compatible"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.bundle("Input")
        input_1 = tree.inputs.bundle("Input")
        boolean = tree.outputs.boolean("Boolean")

        separate_bundle = g.SeparateBundle(input)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="SINGLE")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="SINGLE")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="SINGLE")
        compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        separate_bundle_1 = g.SeparateBundle(input_1)
        separate_bundle_1.items.string("Type", structure_type="SINGLE")
        segment_type_1 = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
        point_count_1 = separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        degree_1 = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
        knot_support_1 = separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle_1.items.float("Knot", structure_type="SINGLE")
        unique_knot_1 = separate_bundle_1.items.float("Unique Knot", structure_type="SINGLE")
        multiplicity_1 = separate_bundle_1.items.integer("Multiplicity", structure_type="SINGLE")
        compact_knot_length_1 = separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
        clamped_1 = separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
        cyclic_1 = separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
        with g.Frame("Knot compare"):
            compare = (g.Index() < compact_knot_length.output).props(hide=True)
            reroute = g.Reroute(input=knot_support.output).props(width=19.0)
            compare_1 = unique_knot.output == g.SampleIndex.point.float(knot_support_1.output, unique_knot_1.output, g.Index())
            attribute_statistic = g.AttributeStatistic.point.float(reroute, compare, compare_1).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            compare_2 = g.Compare.integer.equal(attribute_statistic.o.sum, compact_knot_length.output).props(hide=True)
            compare_3 = g.Compare.integer.equal(multiplicity.output, g.SampleIndex.point.integer(knot_support_1.output, multiplicity_1.output, g.Index()))
            attribute_statistic_1 = g.AttributeStatistic.point.float(reroute, compare, compare_3).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            compare_4 = g.Compare.integer.equal(attribute_statistic_1.o.sum, compact_knot_length.output).props(hide=True)
            boolean_math = (compare_2.o.result & compare_4).props(hide=True)
        with g.Frame("Type is Bezier or NURBS"):
            boolean_math_1 = ((segment_type.output <= 1).props(hide=True) & (segment_type_1.output <= 1).props(hide=True)).props(width=100.0, hide=True)
        with g.Frame("Cyclic Clamped"):
            boolean_math_2 = (g.BooleanMath.equal(clamped.output, clamped_1.output).o.boolean & g.BooleanMath.equal(cyclic.output, cyclic_1.output)).props(hide=True)
        with g.Frame("Degree and Count"):
            boolean_math_3 = (g.Compare.integer.equal(degree.output, degree_1.output).props(hide=True).o.result & g.Compare.integer.equal(point_count.output, point_count_1.output).props(hide=True)).props(hide=True)
        compare_5 = g.Compare.integer.equal(compact_knot_length.output, compact_knot_length_1.output).props(hide=True)
        boolean_math_4 = ((boolean_math_1 & boolean_math_3).props(hide=True) & (compare_5.o.result & boolean_math).props(hide=True)).props(hide=True)
        (
            (boolean_math_4 & g.Reroute(input=boolean_math_2).props(width=19.0)).props(hide=True)
            >> boolean
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (643.18, -35.92), "Frame.002", (("Attribute", "Compare.004", "Result"), ("Geometry", "Reroute", "Output"), ("Selection", "Compare.009", "Result"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (640.89, -412.64), "Frame.002", (("Attribute", "Compare.005", "Result"), ("Geometry", "Reroute", "Output"), ("Selection", "Compare.009", "Result"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (191.35, -57.96), "Frame", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1911.56, 388.19), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (199.04, -52.77), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1911.32, 347.09), None, (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (978.91, -384.9), "Frame.002", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (2076.99, 371.67), None, (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (33.17, -35.86), "Frame.003", (("Boolean", "Separate Bundle", "Clamped"), ("Boolean#1", "Separate Bundle.001", "Clamped"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (30.25, -165.82), "Frame.003", (("Boolean", "Separate Bundle", "Cyclic"), ("Boolean#1", "Separate Bundle.001", "Cyclic"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (224.41, -137.34), "Frame.003", (("Boolean", "Boolean Math.006", "Boolean"), ("Boolean#1", "Boolean Math.007", "Boolean"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (2241.9, 356.58), None, (("Boolean", "Boolean Math.005", "Boolean"), ("Boolean#1", "Reroute.001", "Output"), )),
            "Compare": ("FunctionNodeCompare", (30.56, -74.23), "Frame", (("A", "Separate Bundle.001", "Segment Type"), )),
            "Compare.001": ("FunctionNodeCompare", (30.17, -40.12), "Frame", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.002": ("FunctionNodeCompare", (30.65, -40.21), "Frame.001", (("A", "Separate Bundle", "Degree"), ("B", "Separate Bundle.001", "Degree"), )),
            "Compare.003": ("FunctionNodeCompare", (29.98, -80.06), "Frame.001", (("A", "Separate Bundle", "Point Count"), ("B", "Separate Bundle.001", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (389.44, -198.97), "Frame.002", (("A", "Separate Bundle", "Unique Knot"), ("B", "Sample Index", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (382.33, -419.33), "Frame.002", (("A", "Separate Bundle", "Multiplicity"), ("B", "Sample Index.001", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (807.87, -285.77), "Frame.002", (("A", "Attribute Statistic", "Sum"), ("B", "Separate Bundle", "Compact Knot Length"), )),
            "Compare.007": ("FunctionNodeCompare", (805.27, -470.98), "Frame.002", (("A", "Attribute Statistic.001", "Sum"), ("B", "Separate Bundle", "Compact Knot Length"), )),
            "Compare.008": ("FunctionNodeCompare", (686.89, 333.27), None, (("A", "Separate Bundle", "Compact Knot Length"), ("B", "Separate Bundle.001", "Compact Knot Length"), )),
            "Compare.009": ("FunctionNodeCompare", (388.46, -152.89), "Frame.002", (("A", "Index.002", "Index"), ("B", "Separate Bundle", "Compact Knot Length"), )),
            "Frame": ("NodeFrame", (600.35, 703.94), None, ()),
            "Frame.001": ("NodeFrame", (620.47, 522.35), None, ()),
            "Frame.002": ("NodeFrame", (536.82, 195.92), None, ()),
            "Frame.003": ("NodeFrame", (486.0, -472.73), None, ()),
            "Group Input": ("NodeGroupInput", (-201.64, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2410.51, 399.03), None, (("Boolean", "Boolean Math.009", "Boolean"), )),
            "Index": ("GeometryNodeInputIndex", (36.37, -353.2), "Frame.002", ()),
            "Index.001": ("GeometryNodeInputIndex", (30.29, -557.84), "Frame.002", ()),
            "Index.002": ("GeometryNodeInputIndex", (221.16, -103.4), "Frame.002", ()),
            "Reroute": ("NodeReroute", (576.0, -140.21), "Frame.002", (("Input", "Separate Bundle", "Knot Support"), )),
            "Reroute.001": ("NodeReroute", (1777.0, -581.49), None, (("Input", "Boolean Math.008", "Boolean"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (208.1, -185.72), "Frame.002", (("Geometry", "Separate Bundle.001", "Knot Support"), ("Index", "Index", "Index"), ("Value", "Separate Bundle.001", "Unique Knot"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (202.02, -390.35), "Frame.002", (("Geometry", "Separate Bundle.001", "Knot Support"), ("Index", "Index.001", "Index"), ("Value", "Separate Bundle.001", "Multiplicity"), )),
            "Separate Bundle": ("NodeSeparateBundle", (85.77, 413.93), None, (("Bundle", "Group Input", "Input"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (87.08, -28.34), None, (("Bundle", "Group Input", "Input#1"), )),
        }