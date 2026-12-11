from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotInsertionOnExistingKnot import SPKnotInsertionOnExistingKnot
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPNURBSSegmentToBezierSegmentsIntern(CustomGeometryGroup):
    _name = "SP - NURBS Segment to Bezier segments [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_nurbs_segment_to_bezier_segments_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        nurbs_segment = tree.inputs.geometry("NURBS Segment")
        segment_info = tree.inputs.bundle("Segment Info")
        nurbs_form = tree.outputs.geometry("NURBS Form")
        bezier_chain = tree.outputs.geometry("Bezier Chain")
        segment_index = tree.outputs.integer("Segment Index", attribute_domain="EDGE")
        segment_count = tree.outputs.integer("Segment Count")

        curve_to_mesh = ((nurbs_segment >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        with g.Frame():
            switch = (compact_knot_length.output > g.Index()).switch.integer(true=degree.output - multiplicity.output.min(degree.output).props(hide=True))
            accumulate_field = g.AccumulateField.point.integer(switch > 0)
            sample_index = g.SampleIndex.point.integer(knot_support.output, switch.point.total()).props(hide=True)
        reroute = g.Reroute(input=g.Reroute(input=degree.output).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        g.Index().o.index // reroute_1 >> segment_index
        with g.Frame("Insertion"):
            reroute_2 = g.Reroute(input=knot_support.output).props(width=19.0)
            capture = g.CaptureAttribute.point(geometry=reroute_2)
            leading = capture.items.integer(accumulate_field.o.leading, "Leading")
            repeat_zone = g.RepeatZone(g.SampleIndex.point.integer(reroute_2, accumulate_field.o.total))
            geometry = repeat_zone.items.geometry(curve_to_mesh, "Geometry")
            knot = repeat_zone.items.float(unique_knot.output, "Knot")
            mult = repeat_zone.items.integer(multiplicity.output, "Mult")
            attribute_statistic = (capture.o.geometry >> g.AttributeStatistic.point.float(attribute=leading.output <= repeat_zone.iteration)).props(hide=True, hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            sp_knot_insertion_on_existing_knot = SPKnotInsertionOnExistingKnot(**{"Control Geom": geometry.current}, Degree=reroute, **{"Unique Knot": knot.current}, Multiplicity=mult.current, **{"Compact Knot Length": compact_knot_length.output}, Clamped=clamped.output, Cyclic=cyclic.output, **{"Added Unique Knot Index": attribute_statistic.o.sum}, Iteration=128).props(width=265.11)
            sp_knot_insertion_on_existing_knot >> geometry.next
            sp_knot_insertion_on_existing_knot.o.unique_knot >> knot.next
            sp_knot_insertion_on_existing_knot.o.multiplicity >> mult.next
        with g.Frame("Bezier Chain"):
            reroute_3 = g.Reroute(input=geometry.result).props(width=19.0)
            domain_size = g.DomainSize(reroute_3).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = g.Compare.integer.equal(g.Index(), (domain_size.o.point_count - 1).props(hide=True)).props(hide=True)
            boolean_math = (g.Compare.integer.equal(g.Index().o.index % reroute_1, 0).o.result | compare).props(hide=True)
            (
                (((g.RemoveNamedAttribute(geometry=reroute_3, name="Knot").props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Multiplicity")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Degree")).props(width=170.0, warning_propagation="NONE") >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=boolean_math)).props(width=140.0)
                >> bezier_chain
            )
        (
            ((sample_index.o.value + point_count.output).props(hide=True) - 1).props(hide=True).divide_ceiling(reroute_1)
            >> segment_count
        )
        (
            SPStoreSegmentKnot(**{"Segment CP": geometry.result, "Knot support": geometry.result, "Unique Knot": knot.result}, Multiplicity=mult.result).props(width=220.0)
            >> nurbs_form
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (557.5, -251.81), "Frame.002", (("Value", "Switch", "Output"), )),
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (719.39, -30.44), "Frame.002", (("Value", "Compare.005", "Result"), )),
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (747.41, -428.86), "Frame", (("Attribute", "Compare.006", "Result"), ("Geometry", "Capture Attribute", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (575.86, -271.52), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (127.48, -356.02), "Frame", (("Geometry", "Reroute.018", "Output"), ("Leading", "Accumulate Field.001", "Leading"), )),
            "Compare": ("FunctionNodeCompare", (410.48, -177.13), "Frame.001", (("A", "Integer Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (405.15, -338.23), "Frame.001", (("A", "Index.003", "Index"), ("B", "Integer Math.008", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (207.02, -54.86), "Frame.002", (("A", "Separate Bundle", "Compact Knot Length"), ("B", "Index.001", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (542.93, -79.4), "Frame.002", (("A", "Switch", "Output"), )),
            "Compare.006": ("FunctionNodeCompare", (562.45, -447.65), "Frame", (("A", "Capture Attribute", "Leading"), ("B", "Repeat Input.001", "Iteration"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (459.27, 195.16), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (240.39, -393.28), "Frame.001", (("Geometry", "Reroute.001", "Output"), )),
            "Frame": ("NodeFrame", (1718.1, 398.15), None, ()),
            "Frame.001": ("NodeFrame", (3319.17, 62.51), None, ()),
            "Frame.002": ("NodeFrame", (711.0, -516.18), None, ()),
            "Group Input": ("NodeGroupInput", (213.18, -209.03), None, ()),
            "Group Output": ("NodeGroupOutput", (4923.33, -99.64), None, (("Bezier Chain", "Store Named Attribute", "Geometry"), ("NURBS Form", "SP - Store Segment Knot", "Segment CP"), ("Segment Count", "Integer Math.009", "Value"), ("Segment Index", "Integer Math.006", "Value"), )),
            "Group.010": ("GeometryNodeGroup", (972.42, -35.89), "Frame", (("Added Unique Knot Index", "Attribute Statistic.002", "Sum"), ("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Control Geom", "Repeat Input.001", "Geometry"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Reroute", "Output"), ("Multiplicity", "Repeat Input.001", "Mult"), ("Unique Knot", "Repeat Input.001", "Knot"), )),
            "Index": ("GeometryNodeInputIndex", (71.17, -233.72), "Frame.001", ()),
            "Index.001": ("GeometryNodeInputIndex", (29.91, -135.32), "Frame.002", ()),
            "Index.002": ("GeometryNodeInputIndex", (3536.08, -571.04), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (238.85, -325.76), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (249.36, -190.83), "Frame.001", (("Value", "Index", "Index"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (32.82, -299.11), "Frame.002", (("Value", "Separate Bundle", "Multiplicity"), ("Value#1", "Separate Bundle", "Degree"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (203.88, -226.99), "Frame.002", (("Value", "Separate Bundle", "Degree"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (3714.39, -531.86), None, (("Value", "Index.002", "Index"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (2272.56, -797.11), None, (("Value", "Integer Math.010", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (408.4, -375.28), "Frame.001", (("Value", "Domain Size.002", "Point Count"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (3718.65, -669.41), None, (("Value", "Integer Math.007", "Value"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (2272.88, -757.61), None, (("Value", "Sample Index", "Value"), ("Value#1", "Separate Bundle", "Point Count"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (455.63, 249.44), None, (("Mesh", "Group Input", "NURBS Segment"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (95.39, -37.06), "Frame.001", (("Geometry", "Reroute.001", "Output"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (289.17, -35.92), "Frame.001", (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Remove Named Attribute.002": ("GeometryNodeRemoveAttribute", (483.54, -35.92), "Frame.001", (("Geometry", "Remove Named Attribute.001", "Geometry"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (340.04, -134.84), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), ("Iterations", "Sample Index.001", "Value"), ("Knot", "Separate Bundle", "Unique Knot"), ("Mult", "Separate Bundle", "Multiplicity"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1312.22, -152.31), "Frame", (("Geometry", "Group.010", "Control Geom"), ("Knot", "Group.010", "Unique Knot"), ("Mult", "Group.010", "Multiplicity"), )),
            "Reroute": ("NodeReroute", (2492.84, -669.7), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.001": ("NodeReroute", (35.21, -124.77), "Frame.001", (("Input", "Repeat Output.001", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (3304.74, -667.84), None, (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (2022.48, -681.34), None, (("Input", "Separate Bundle", "Degree"), )),
            "Reroute.018": ("NodeReroute", (35.21, -285.12), "Frame", (("Input", "Separate Bundle", "Knot Support"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (3488.78, 374.09), None, (("Knot support", "Repeat Output.001", "Geometry"), ("Multiplicity", "Repeat Output.001", "Mult"), ("Segment CP", "Repeat Output.001", "Geometry"), ("Unique Knot", "Repeat Output.001", "Knot"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (748.16, -265.74), "Frame.002", (("Geometry", "Separate Bundle", "Knot Support"), ("Value", "Accumulate Field", "Total"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (121.35, -147.56), "Frame", (("Geometry", "Reroute.018", "Output"), ("Value", "Accumulate Field.001", "Total"), )),
            "Separate Bundle": ("NodeSeparateBundle", (466.32, -35.63), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (746.93, -40.47), "Frame.001", (("Geometry", "Remove Named Attribute.002", "Geometry"), ("Value", "Boolean Math", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (376.58, -106.05), "Frame.002", (("Switch", "Compare.003", "Result"), ("True", "Integer Math.002", "Value"), )),
        }