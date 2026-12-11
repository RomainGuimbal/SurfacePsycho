from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierBezierSegmentIntersection import SPBezierBezierSegmentIntersection
from nodebpy_lib.SPBezierLineSegmentIntersection import SPBezierLineSegmentIntersection
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPAre2DBoundingBoxIntersecting import SPAre2DBoundingBoxIntersecting
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.knot_and_param.SPSegmentParamToWireParam import SPSegmentParamToWireParam


class SPNURBSLineSegmentIntersection(CustomGeometryGroup):
    _name = "SP - NURBS-Line Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_nurbs_bezier_segment_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        nurbs_segment_info = tree.inputs.bundle("NURBS Segment Info")
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        best_guess_curve_1 = tree.outputs.float("Best Guess Curve 1")
        best_guess_curve_2 = tree.outputs.float("Best Guess Curve 2")
        intersects_in_range = tree.outputs.boolean("Intersects In Range")

        boolean = g.Boolean()
        sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": segment_1, "Segment Info": nurbs_segment_info}).props(width=355.66)
        sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": sp_nurbs_segment_to_bezier_segments_intern.o.bezier_chain})
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(sp_nurbs_segment_to_bezier_segments_intern.o.segment_count).props(hide=True))
        best_guess_curve_1_1 = for_each.main_items.float(name="Best Guess Curve 1")
        best_guess_curve_2_1 = for_each.main_items.float(name="Best Guess Curve 2")
        intersects_in_range_1 = for_each.main_items.boolean(name="Intersects In Range")
        sp_isolate_segment = SPIsolateSegment(Wire=sp_nurbs_segment_to_bezier_segments_intern.o.bezier_chain, **{"Segment index": sp_nurbs_segment_to_bezier_segments_intern.o.segment_index, "Segment Count": sp_nurbs_segment_to_bezier_segments_intern.o.segment_count, "Closed Wire": sp_is_wire_closed}, Segment=for_each.index).props(width=230.0)
        reroute = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        reroute_1 = g.Reroute(input=segment_2).props(width=19.0)
        sp_are_2d_bounding_box_intersecting = SPAre2DBoundingBoxIntersecting(_named_links=[("Geometry", sp_isolate_segment.o.segment), ("Geometry", reroute_1)]).props(width=292.69)
        reroute_2 = g.Reroute(input=sp_are_2d_bounding_box_intersecting.o.intersects).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment}).props(width=210.0)
        sp_bezier_bezier_segment_intersection = SPBezierBezierSegmentIntersection(**{"Segment 1": reroute, "Segment 2": reroute_1, "Segment Info 1": sp_segment_info}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=348.13)
        with g.Frame("Fails in some cases. To investigate"):
            sp_bezier_line_segment_intersection = SPBezierLineSegmentIntersection(**{"Segment 1": reroute, "Segment 2": reroute_1, "Bezier Segment Info": sp_segment_info}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=348.13)
        switch = boolean.o.boolean.switch.float(sp_bezier_bezier_segment_intersection.o.best_guess_curve_1, sp_bezier_line_segment_intersection.o.best_guess_curve_1)
        sp_segment_param_to_wire_param = SPSegmentParamToWireParam(**{"Segment Parameter": switch, "Segment Count": sp_nurbs_segment_to_bezier_segments_intern.o.segment_count}, Segment=for_each.index).props(width=220.0)
        switch_1 = boolean.o.boolean.switch.float(sp_bezier_bezier_segment_intersection.o.best_guess_curve_2, sp_bezier_line_segment_intersection.o.best_guess_curve_2)
        switch_2 = boolean.o.boolean.switch.boolean(sp_bezier_bezier_segment_intersection.o.intersects_in_range, sp_bezier_line_segment_intersection.o.intersects_in_range)
        with g.Frame("BBox skip"):
            switch_3 = reroute_2.o.output.switch.float(true=sp_segment_param_to_wire_param)
            switch_4 = reroute_2.o.output.switch.float(true=switch_1)
            switch_5 = reroute_2.o.output.switch.boolean(true=switch_2)
        switch_3 >> best_guess_curve_1_1.input
        switch_4 >> best_guess_curve_2_1.input
        switch_5 >> intersects_in_range_1.input
        attribute_statistic = g.AttributeStatistic.point.float(for_each.output, intersects_in_range_1.output, intersects_in_range_1.output).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        attribute_statistic_1 = g.AttributeStatistic.point.float(for_each.output, intersects_in_range_1.output, best_guess_curve_2_1.output)
        attribute_statistic_2 = g.AttributeStatistic.point.float(for_each.output, intersects_in_range_1.output, best_guess_curve_1_1.output)

        attribute_statistic_2.o.min >> best_guess_curve_1
        attribute_statistic_1.o.min >> best_guess_curve_2
        attribute_statistic.o.sum >> intersects_in_range

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (755.28, -542.5), None, (("Attribute", "For Each Geometry Element Output.001", "Intersects In Range"), ("Geometry", "For Each Geometry Element Output.001", "Geometry"), ("Selection", "For Each Geometry Element Output.001", "Intersects In Range"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (735.16, -1092.82), None, (("Attribute", "For Each Geometry Element Output.001", "Best Guess Curve 2"), ("Geometry", "For Each Geometry Element Output.001", "Geometry"), ("Selection", "For Each Geometry Element Output.001", "Intersects In Range"), )),
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (740.25, -755.43), None, (("Attribute", "For Each Geometry Element Output.001", "Best Guess Curve 1"), ("Geometry", "For Each Geometry Element Output.001", "Geometry"), ("Selection", "For Each Geometry Element Output.001", "Intersects In Range"), )),
            "Boolean": ("FunctionNodeInputBool", (-558.15, -1505.84), None, ()),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-1596.23, -889.23), None, (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (445.8, -862.04), None, (("Best Guess Curve 1", "Switch", "Output"), ("Best Guess Curve 2", "Switch.001", "Output"), ("Intersects In Range", "Switch.002", "Output"), )),
            "Frame": ("NodeFrame", (200.12, -562.73), None, ()),
            "Frame.001": ("NodeFrame", (-814.24, -1182.14), None, ()),
            "Group Input": ("NodeGroupInput", (-2578.79, -1141.17), None, ()),
            "Group Output": ("NodeGroupOutput", (1154.16, -899.69), None, (("Best Guess Curve 1", "Attribute Statistic.002", "Min"), ("Best Guess Curve 2", "Attribute Statistic.001", "Min"), ("Intersects In Range", "Attribute Statistic", "Sum"), )),
            "Group.005": ("GeometryNodeGroup", (-780.06, -910.55), None, (("Iterations", "Group Input", "Iterations"), ("Segment 1", "Reroute", "Output"), ("Segment 2", "Reroute.001", "Output"), ("Segment Info 1", "SP - Segment Info", "Segment Info"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.006": ("GeometryNodeGroup", (30.23, -35.83), "Frame.001", (("Bezier Segment Info", "SP - Segment Info", "Segment Info"), ("Iterations", "Group Input", "Iterations"), ("Segment 1", "Reroute", "Output"), ("Segment 2", "Reroute.001", "Output"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.007": ("GeometryNodeGroup", (-2299.39, -773.69), None, (("NURBS Segment", "Group Input", "Segment 1"), ("Segment Info", "Group Input", "NURBS Segment Info"), )),
            "Group.010": ("GeometryNodeGroup", (-929.02, -590.51), None, (("Geometry", "Group.014", "Segment"), ("Geometry#1", "Reroute.001", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (-1386.64, -699.17), None, (("Closed Wire", "Group.017", "Is Closed"), ("Segment", "For Each Geometry Element Input.001", "Index"), ("Segment Count", "Group.007", "Segment Count"), ("Segment index", "Group.007", "Segment Index"), ("Wire", "Group.007", "Bezier Chain"), )),
            "Group.017": ("GeometryNodeGroup", (-1672.99, -703.34), None, (("Wire Control Geom", "Group.007", "Bezier Chain"), )),
            "Points.001": ("GeometryNodePoints", (-1802.15, -964.4), None, (("Count", "Group.007", "Segment Count"), )),
            "Reroute": ("NodeReroute", (-881.99, -799.31), None, (("Input", "Group.014", "Segment"), )),
            "Reroute.001": ("NodeReroute", (-1111.84, -1023.71), None, (("Input", "Group Input", "Segment 2"), )),
            "Reroute.002": ("NodeReroute", (157.04, -661.58), None, (("Input", "Group.010", "Intersects"), )),
            "Reroute.005": ("GeometryNodeGroup", (-109.77, -719.95), None, (("Segment", "For Each Geometry Element Input.001", "Index"), ("Segment Count", "Group.007", "Segment Count"), ("Segment Parameter", "Switch.003", "Output"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (-1099.06, -839.5), None, (("Segment CP", "Group.014", "Segment"), )),
            "Switch": ("GeometryNodeSwitch", (30.42, -36.06), "Frame", (("Switch", "Reroute.002", "Output"), ("True", "Reroute.005", "Wire Parameter"), )),
            "Switch.001": ("GeometryNodeSwitch", (34.95, -188.86), "Frame", (("Switch", "Reroute.002", "Output"), ("True", "Switch.004", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (30.82, -338.64), "Frame", (("Switch", "Reroute.002", "Output"), ("True", "Switch.005", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (-292.85, -969.07), None, (("False", "Group.005", "Best Guess Curve 1"), ("Switch", "Boolean", "Boolean"), ("True", "Group.006", "Best Guess Curve 1"), )),
            "Switch.004": ("GeometryNodeSwitch", (-287.77, -1127.26), None, (("False", "Group.005", "Best Guess Curve 2"), ("Switch", "Boolean", "Boolean"), ("True", "Group.006", "Best Guess Curve 2"), )),
            "Switch.005": ("GeometryNodeSwitch", (-293.26, -1283.64), None, (("False", "Group.005", "Intersects In Range"), ("Switch", "Boolean", "Boolean"), ("True", "Group.006", "Intersects In Range"), )),
        }