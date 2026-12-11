from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierBezierSegmentIntersection import SPBezierBezierSegmentIntersection
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPAre2DBoundingBoxIntersecting import SPAre2DBoundingBoxIntersecting
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.knot_and_param.SPSpanParamToNURBSParam import SPSpanParamToNURBSParam


class SPNURBSBezierSegmentIntersection(CustomGeometryGroup):
    _name = "SP - NURBS-Bezier Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_nurbs_bezier_segment_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        segment_info = tree.inputs.bundle("Segment Info")
        segment_info_1 = tree.inputs.bundle("Segment Info")
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        best_guess_curve_1 = tree.outputs.float("Best Guess Curve 1")
        best_guess_curve_2 = tree.outputs.float("Best Guess Curve 2")
        intersects_in_range = tree.outputs.boolean("Intersects In Range")

        sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": segment_1, "Segment Info": segment_info}).props(width=355.66)
        with g.Frame("Span ranges"):
            index = g.Index()
            separate_bundle = g.SeparateBundle(segment_info)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle.items.float("Knot", structure_type="FIELD")
            unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            map_range = (unique_knot.output.point.at(index.o.index + 1) - unique_knot.output).map_range(min_parameter.output, max_parameter.output, clamp=False)
            sample_index = g.SampleIndex.point.float(knot_support.output, map_range, index)
            accumulate_field = sample_index.o.value.instance.trailing()
        reroute = g.Reroute(input=segment_2).props(width=19.0)
        split_to_instances = g.SplitToInstances.edge(sp_nurbs_segment_to_bezier_segments_intern.o.bezier_chain, group_id=sp_nurbs_segment_to_bezier_segments_intern.o.segment_index)
        for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
        span_range = for_each.items.float(sample_index, "Span Range")
        span_accumulation = for_each.items.float(accumulate_field, "Span Accumulation")
        best_guess_curve_1_1 = for_each.main_items.float(name="Best Guess Curve 1")
        best_guess_curve_2_1 = for_each.main_items.float(name="Best Guess Curve 2")
        intersects_in_range_1 = for_each.main_items.boolean(name="Intersects In Range")
        realize_instances = g.RealizeInstances(for_each.input.o.element)
        sp_are_2d_bounding_box_intersecting = SPAre2DBoundingBoxIntersecting(_named_links=[("Geometry", realize_instances), ("Geometry", reroute)])
        sp_segment_info = SPSegmentInfo(**{"Segment CP": realize_instances, "On Closed Wire": SPIsWireClosed(**{"Wire Control Geom": segment_1})}).props(width=210.0)
        sp_bezier_bezier_segment_intersection = SPBezierBezierSegmentIntersection(**{"Segment 1": realize_instances, "Segment 2": reroute, "Segment Info 1": sp_segment_info, "Segment Info 2": segment_info_1}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=348.13)
        sp_span_param_to_nurbs_param = SPSpanParamToNURBSParam(**{"Segment Parameter": sp_bezier_bezier_segment_intersection.o.best_guess_curve_1, "Span Range": span_range.output}, Offset=span_accumulation.output, **{"Total Range": max_parameter.output - min_parameter.output}).props(width=267.04)
        switch = sp_are_2d_bounding_box_intersecting.o.intersects.switch.float(true=sp_span_param_to_nurbs_param)
        switch_1 = sp_are_2d_bounding_box_intersecting.o.intersects.switch.float(true=sp_bezier_bezier_segment_intersection.o.best_guess_curve_2)
        switch_2 = sp_are_2d_bounding_box_intersecting.o.intersects.switch.boolean(true=sp_bezier_bezier_segment_intersection.o.intersects_in_range)
        switch >> best_guess_curve_1_1.input
        switch_1 >> best_guess_curve_2_1.input
        switch_2 >> intersects_in_range_1.input
        attribute_statistic = g.AttributeStatistic.instance.float(for_each.output, intersects_in_range_1.output, intersects_in_range_1.output).props(hide=True, hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        attribute_statistic_1 = g.AttributeStatistic.instance.float(for_each.output, intersects_in_range_1.output, best_guess_curve_2_1.output).props(hide_outputs=["Mean", "Median", "Sum", "Max", "Range", "Standard Deviation", "Variance"])
        attribute_statistic_2 = g.AttributeStatistic.instance.float(for_each.output, intersects_in_range_1.output, best_guess_curve_1_1.output).props(hide_outputs=["Mean", "Median", "Sum", "Max", "Range", "Standard Deviation", "Variance"])

        attribute_statistic_2.o.min >> best_guess_curve_1
        attribute_statistic_1.o.min >> best_guess_curve_2
        attribute_statistic.o.sum >> intersects_in_range

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1334.56, -75.7), "Frame", (("Value", "Sample Index", "Value"), )),
            "Attribute Statistic.003": ("GeometryNodeAttributeStatistic", (712.04, -1321.94), None, (("Attribute", "For Each Geometry Element Output.002", "Intersects In Range"), ("Geometry", "For Each Geometry Element Output.002", "Geometry"), ("Selection", "For Each Geometry Element Output.002", "Intersects In Range"), )),
            "Attribute Statistic.004": ("GeometryNodeAttributeStatistic", (715.44, -1038.6), None, (("Attribute", "For Each Geometry Element Output.002", "Best Guess Curve 2"), ("Geometry", "For Each Geometry Element Output.002", "Geometry"), ("Selection", "For Each Geometry Element Output.002", "Intersects In Range"), )),
            "Attribute Statistic.005": ("GeometryNodeAttributeStatistic", (720.53, -835.03), None, (("Attribute", "For Each Geometry Element Output.002", "Best Guess Curve 1"), ("Geometry", "For Each Geometry Element Output.002", "Geometry"), ("Selection", "For Each Geometry Element Output.002", "Intersects In Range"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (492.22, -291.41), "Frame", (("Index", "Integer Math", "Value"), ("Value", "Separate Bundle.001", "Unique Knot"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (-1539.1, -914.73), None, (("Geometry", "Split to Instances", "Instances"), ("Span Accumulation", "Accumulate Field", "Trailing"), ("Span Range", "Sample Index", "Value"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (294.3, -1025.26), None, (("Best Guess Curve 1", "Switch", "Output"), ("Best Guess Curve 2", "Switch.001", "Output"), ("Intersects In Range", "Switch.002", "Output"), )),
            "Frame": ("NodeFrame", (-3298.76, -1285.38), None, ()),
            "Group Input": ("NodeGroupInput", (-3342.44, -986.4), None, ()),
            "Group Output": ("NodeGroupOutput", (982.08, -1070.8), None, (("Best Guess Curve 1", "Attribute Statistic.005", "Min"), ("Best Guess Curve 2", "Attribute Statistic.004", "Min"), ("Intersects In Range", "Attribute Statistic.003", "Sum"), )),
            "Group.006": ("GeometryNodeGroup", (-694.48, -1022.04), None, (("Iterations", "Group Input", "Iterations"), ("Segment 1", "Realize Instances", "Geometry"), ("Segment 2", "Reroute", "Output"), ("Segment Info 1", "SP - Segment Info.001", "Segment Info"), ("Segment Info 2", "Group Input", "Segment Info#1"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.007": ("GeometryNodeGroup", (-2211.02, -810.43), None, (("NURBS Segment", "Group Input", "Segment 1"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Index": ("GeometryNodeInputIndex", (30.02, -385.49), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (206.09, -324.87), "Frame", (("Value", "Index", "Index"), )),
            "Map Range": ("ShaderNodeMapRange", (911.92, -182.92), "Frame", (("From Max", "Separate Bundle.001", "Max Parameter"), ("From Min", "Separate Bundle.001", "Min Parameter"), ("Value", "Math", "Value"), )),
            "Math": ("ShaderNodeMath", (663.58, -313.67), "Frame", (("Value", "Evaluate at Index", "Value"), ("Value#1", "Separate Bundle.001", "Unique Knot"), )),
            "Math.001": ("ShaderNodeMath", (-527.99, -1549.19), None, (("Value", "Separate Bundle.001", "Max Parameter"), ("Value#1", "Separate Bundle.001", "Min Parameter"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (-1273.45, -956.78), None, (("Geometry", "For Each Geometry Element Input.002", "Element"), )),
            "Reroute": ("NodeReroute", (-1126.02, -1133.41), None, (("Input", "Group Input", "Segment 2"), )),
            "Reroute.012": ("GeometryNodeGroup", (-301.02, -855.04), None, (("Offset", "For Each Geometry Element Input.002", "Span Accumulation"), ("Segment Parameter", "Group.006", "Best Guess Curve 1"), ("Span Range", "For Each Geometry Element Input.002", "Span Range"), ("Total Range", "Math.001", "Value"), )),
            "SP - Are 2D Bounding Box Intersecting": ("GeometryNodeGroup", (-934.35, -812.86), None, (("Geometry", "Realize Instances", "Geometry"), ("Geometry#1", "Reroute", "Output"), )),
            "SP - Is Wire Closed": ("GeometryNodeGroup", (-1440.77, -1357.5), None, (("Wire Control Geom", "Group Input", "Segment 1"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (-1045.89, -1180.85), None, (("On Closed Wire", "SP - Is Wire Closed", "Is Closed"), ("Segment CP", "Realize Instances", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1147.91, -35.86), "Frame", (("Geometry", "Separate Bundle.001", "Knot Support"), ("Index", "Index", "Index"), ("Value", "Map Range", "Result"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (183.79, -138.76), "Frame", (("Bundle", "Group Input", "Segment Info"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-1788.26, -727.19), None, (("Geometry", "Group.007", "Bezier Chain"), ("Group ID", "Group.007", "Segment Index"), )),
            "Switch": ("GeometryNodeSwitch", (26.68, -733.99), None, (("Switch", "SP - Are 2D Bounding Box Intersecting", "Intersects"), ("True", "Reroute.012", "Wire Parameter"), )),
            "Switch.001": ("GeometryNodeSwitch", (26.68, -889.55), None, (("Switch", "SP - Are 2D Bounding Box Intersecting", "Intersects"), ("True", "Group.006", "Best Guess Curve 2"), )),
            "Switch.002": ("GeometryNodeSwitch", (26.68, -1045.11), None, (("Switch", "SP - Are 2D Bounding Box Intersecting", "Intersects"), ("True", "Group.006", "Intersects In Range"), )),
        }