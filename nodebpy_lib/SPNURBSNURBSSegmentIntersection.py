from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Argmin import Argmin
from nodebpy_lib.SPBezierBezierSegmentIntersection import SPBezierBezierSegmentIntersection
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsClosure import SPNURBSSegmentToBezierSegmentsClosure
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.utils.SPAre2DBoundingBoxIntersecting import SPAre2DBoundingBoxIntersecting
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.SPWireInfo import SPWireInfo


class SPNURBSNURBSSegmentIntersection(CustomGeometryGroup):
    _name = "SP - NURBS-NURBS Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_nurbs_nurbs_segment_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        _segment_info = tree.inputs.bundle("Segment Info")
        _segment_info_1 = tree.inputs.bundle("Segment Info")
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        best_guess_curve_1 = tree.outputs.float("Best Guess Curve 1")
        best_guess_curve_2 = tree.outputs.float("Best Guess Curve 2")
        intersects_in_range = tree.outputs.boolean("Intersects In Range")

        with g.Frame("ULTRA INNEFICIENT"):
            sp_nurbs_segment_to_bezier_segments_closure = SPNURBSSegmentToBezierSegmentsClosure().props(width=320.0)
            sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": segment_1}, Closure=sp_nurbs_segment_to_bezier_segments_closure).props(width=160.0, hide_inputs=["Fallback Resolution", "Clamped", "Auto Knot Method"])
            sp_segment_iterator_1 = SPSegmentIterator(**{"Wire Control Geom": segment_2}, Closure=sp_nurbs_segment_to_bezier_segments_closure).props(width=160.0, hide_inputs=["Fallback Resolution", "Clamped", "Auto Knot Method"])
            sp_nurbs_segment_to_bezier_segments_closure_1 = SPNURBSSegmentToBezierSegmentsClosure(**{"Output Type": "NURBS Form"}).props(width=320.0)
            sp_segment_iterator_2 = SPSegmentIterator(**{"Wire Control Geom": segment_1}, Closure=sp_nurbs_segment_to_bezier_segments_closure_1).props(width=160.0, hide_inputs=["Fallback Resolution", "Clamped", "Auto Knot Method"])
            sp_segment_iterator_3 = SPSegmentIterator(**{"Wire Control Geom": segment_2}, Closure=sp_nurbs_segment_to_bezier_segments_closure_1).props(width=160.0, hide_inputs=["Fallback Resolution", "Clamped", "Auto Knot Method"])
        sp_wire_info = SPWireInfo(**{"Is Closed": SPIsWireClosed(**{"Wire Control Geom": sp_segment_iterator})})
        sp_wire_info_1 = SPWireInfo(**{"Is Closed": SPIsWireClosed(**{"Wire Control Geom": sp_segment_iterator_1})})
        with g.Frame():
            with g.Frame():
                sample_index = g.SampleIndex.edge.integer(sp_segment_iterator, sp_wire_info.o.segment_index, g.DomainSize(sp_segment_iterator).o.edge_count - 1).props(hide=True)
                integer_math = (sample_index.o.value + 1).props(hide=True)
            with g.Frame():
                sample_index_1 = g.SampleIndex.edge.integer(sp_segment_iterator_1, sp_wire_info_1.o.segment_index, g.DomainSize(sp_segment_iterator_1).o.edge_count - 1).props(hide=True)
                _integer_math_1 = (sample_index_1.o.value + 1).props(hide=True)
        named_attribute = g.NamedAttribute.float("Knot")
        reroute = g.Reroute(input=g.Reroute(input=sp_segment_iterator_2.o.geometry).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=sp_segment_iterator_3.o.geometry).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=integer_math).props(width=19.0).o.output).props(width=19.0)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(reroute_2).props(hide=True))
        curve_1 = for_each.main_items.float(name="Curve 1")
        curve_2 = for_each.main_items.float(name="Curve 2")
        span_curve_1 = for_each.main_items.integer(name="Span Curve 1")
        span_curve_2 = for_each.main_items.integer(name="Span Curve 2")
        in_range = for_each.main_items.boolean(name="In Range")
        sp_isolate_segment = SPIsolateSegment(Wire=sp_segment_iterator, **{"Segment index": sp_wire_info.o.segment_index, "Segment Count": reroute_2}, Segment=for_each.index).props(width=230.0)
        sample_index_2 = (g.Reroute(input=sp_segment_iterator_1.o.geometry).props(width=19.0) >> g.SampleIndex.point.integer(value=sp_wire_info_1.o.segment_count)).props(hide=True)
        reroute_3 = g.Reroute(input=g.Reroute(input=sample_index_2.o.value).props(width=19.0).o.output).props(width=19.0)
        for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(reroute_3).props(hide=True))
        best_guess_curve_1_1 = for_each_1.main_items.float(name="Best Guess Curve 1")
        best_guess_curve_2_1 = for_each_1.main_items.float(name="Best Guess Curve 2")
        intersects_in_range_1 = for_each_1.main_items.boolean(name="Intersects In Range")
        span = for_each_1.main_items.integer(name="Span")
        sp_isolate_segment_1 = SPIsolateSegment(Wire=sp_segment_iterator_1, **{"Segment index": sp_wire_info_1.o.segment_index, "Segment Count": reroute_3}, Segment=for_each_1.index).props(width=230.0)
        sp_are_2d_bounding_box_intersecting = SPAre2DBoundingBoxIntersecting(_named_links=[("Geometry", sp_isolate_segment.o.segment), ("Geometry", sp_isolate_segment_1.o.segment)])
        sp_bezier_bezier_segment_intersection = SPBezierBezierSegmentIntersection(**{"Segment 1": sp_isolate_segment.o.segment, "Segment 2": sp_isolate_segment_1.o.segment, "Segment Info 1": SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment}).props(width=210.0), "Segment Info 2": SPSegmentInfo(**{"Segment CP": sp_isolate_segment_1.o.segment}).props(width=210.0)}, Iterations=g.Reroute(input=iterations).props(width=19.0), **{"Tolerance Exponent": g.Reroute(input=tolerance_exponent).props(width=19.0)}).props(width=348.13)
        switch = sp_are_2d_bounding_box_intersecting.o.intersects.switch.float(true=sp_bezier_bezier_segment_intersection.o.best_guess_curve_1).props(hide=True)
        switch_1 = sp_are_2d_bounding_box_intersecting.o.intersects.switch.float(true=sp_bezier_bezier_segment_intersection.o.best_guess_curve_2).props(hide=True)
        switch_2 = sp_are_2d_bounding_box_intersecting.o.intersects.switch.boolean(true=sp_bezier_bezier_segment_intersection.o.intersects_in_range).props(hide=True)
        switch >> best_guess_curve_1_1.input
        switch_1 >> best_guess_curve_2_1.input
        switch_2 >> intersects_in_range_1.input
        for_each_1.index >> span.input
        separate_geometry = (for_each_1.output >> g.SeparateGeometry.point(selection=intersects_in_range_1.output)).props(width=100.0, hide=True)
        domain_size = g.DomainSize(geometry=separate_geometry.o.selection, component="POINTCLOUD").props(width=100.0, hide=True)
        argmin = Argmin(Geometry=separate_geometry.o.selection, Attribute=best_guess_curve_1_1.output, **{"Point Count": domain_size.o.point_count})
        sample_index_3 = g.SampleIndex.point.float(separate_geometry.o.selection, best_guess_curve_2_1.output, argmin.o.argmin)
        argmin.o.value >> curve_1.input
        sample_index_3 >> curve_2.input
        for_each.index >> span_curve_1.input
        (
            g.SampleIndex.point.integer(separate_geometry.o.selection, span.output, argmin.o.argmin)
            >> span_curve_2.input
        )
        (domain_size.o.point_count > 0).props(hide=True) >> in_range.input
        separate_geometry_1 = (for_each.output >> g.SeparateGeometry.point(selection=in_range.output)).props(width=100.0, hide=True)
        domain_size_1 = g.DomainSize(geometry=separate_geometry_1.o.selection, component="POINTCLOUD").props(hide=True)
        with g.Frame("Min of min just to choose. Could be anything else"):
            argmin_1 = Argmin(Geometry=separate_geometry_1.o.selection, Attribute=curve_1.output, **{"Point Count": domain_size_1.o.point_count})
        domain_size_2 = g.DomainSize(geometry=separate_geometry_1.o.selection, component="POINTCLOUD").props(width=100.0, hide=True)
        (
            (domain_size_2.o.point_count > 0).props(width=100.0, hide=True)
            >> intersects_in_range
        )
        reroute_4 = g.Reroute(input=separate_geometry_1.o.selection).props(width=19.0)
        sample_index_4 = g.SampleIndex.point.integer(reroute_4, span_curve_1.output, argmin_1.o.argmin).props(hide=True)
        reroute_5 = g.Reroute(input=sample_index_4.o.value).props(width=19.0)
        sample_index_5 = g.SampleIndex.point.float(reroute, named_attribute.o.attribute, reroute_5).props(hide=True)
        sample_index_6 = g.SampleIndex.point.float(reroute, named_attribute.o.attribute, (reroute_5.o.output + 1).props(width=100.0, hide=True)).props(hide=True)
        (
            argmin_1.o.value.map_range(to_min=sample_index_5, to_max=sample_index_6, clamp=False)
            >> best_guess_curve_1
        )
        sample_index_7 = g.SampleIndex.point.integer(reroute_4, span_curve_2.output, argmin_1.o.argmin).props(hide=True)
        reroute_6 = g.Reroute(input=sample_index_7.o.value).props(width=19.0)
        sample_index_8 = g.SampleIndex.point.float(reroute_1, named_attribute.o.attribute, reroute_6).props(hide=True)
        sample_index_9 = g.SampleIndex.point.float(reroute_1, named_attribute.o.attribute, (reroute_6.o.output + 1).props(width=100.0, hide=True)).props(hide=True)
        (
            g.SampleIndex.point.float(reroute_4, curve_2.output, argmin_1.o.argmin).props(hide=True).o.value.map_range(to_min=sample_index_8, to_max=sample_index_9, clamp=False)
            >> best_guess_curve_2
        )
        viewer = g.Viewer()
        viewer.items.geometry(g.JoinGeometry((sp_isolate_segment.o.segment, sp_isolate_segment_1.o.segment)), "Geometry")
        viewer.items.boolean(sp_bezier_bezier_segment_intersection.o.intersects_in_range, "Intersects In Range")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Argmax.001": ("GeometryNodeGroup", (2483.47, -175.79), "Frame.008", (("Attribute", "For Each Geometry Element Output", "Best Guess Curve 1"), ("Geometry", "Separate Geometry", "Selection"), ("Point Count", "Domain Size.004", "Point Count"), )),
            "Argmax.002": ("GeometryNodeGroup", (30.03, -36.17), "Frame.002", (("Attribute", "For Each Geometry Element Output.001", "Curve 1"), ("Geometry", "Separate Geometry.001", "Selection"), ("Point Count", "Domain Size.002", "Point Count"), )),
            "Compare": ("FunctionNodeCompare", (2480.99, -382.31), "Frame.008", (("A", "Domain Size.004", "Point Count"), )),
            "Compare.001": ("FunctionNodeCompare", (3377.34, -1610.3), None, (("A", "Domain Size.005", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (29.94, -35.7), "Frame.010", (("Geometry", "Group.007", "Geometry"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (30.42, -50.44), "Frame.011", (("Geometry", "Group.008", "Geometry"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (2454.99, -1292.94), None, (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (2355.89, -380.4), "Frame.008", (("Geometry", "Separate Geometry", "Selection"), )),
            "Domain Size.005": ("GeometryNodeAttributeDomainSize", (3264.73, -1610.31), None, (("Geometry", "Separate Geometry.001", "Selection"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-593.9, -1501.76), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (308.23, -233.82), "Frame.008", (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1951.76, -339.3), "Frame.008", (("Best Guess Curve 1", "Switch", "Output"), ("Best Guess Curve 2", "Switch.001", "Output"), ("Intersects In Range", "Switch.002", "Output"), ("Span", "For Each Geometry Element Input", "Index"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (2869.72, -240.69), "Frame.008", (("Curve 1", "Argmax.001", "Value"), ("Curve 2", "Sample Index.010", "Value"), ("In Range", "Compare", "Result"), ("Span Curve 1", "For Each Geometry Element Input.001", "Index"), ("Span Curve 2", "Sample Index.011", "Value"), )),
            "Frame.001": ("NodeFrame", (-3362.82, -776.61), None, ()),
            "Frame.002": ("NodeFrame", (2439.0, -1037.61), None, ()),
            "Frame.003": ("NodeFrame", (3139.94, -1101.09), None, ()),
            "Frame.008": ("NodeFrame", (-1087.38, -1084.76), None, ()),
            "Frame.009": ("NodeFrame", (-2000.12, -1074.12), None, ()),
            "Frame.010": ("NodeFrame", (30.18, -30.18), "Frame.009", ()),
            "Frame.011": ("NodeFrame", (34.94, -342.0), "Frame.009", ()),
            "Group Input": ("NodeGroupInput", (-3578.2, -1660.96), None, ()),
            "Group Output": ("NodeGroupOutput", (4005.35, -1180.07), None, (("Best Guess Curve 1", "Map Range", "Result"), ("Best Guess Curve 2", "Map Range.001", "Result"), ("Intersects In Range", "Compare.001", "Result"), )),
            "Group.005": ("GeometryNodeGroup", (158.4, -1415.71), None, (("Iterations", "Reroute", "Output"), ("Segment 1", "Group.014", "Segment"), ("Segment 2", "Group.010", "Segment"), ("Segment Info 1", "SP - Segment Info", "Segment Info"), ("Segment Info 2", "SP - Segment Info.001", "Segment Info"), ("Tolerance Exponent", "Reroute.001", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (30.27, -496.6), "Frame.001", ()),
            "Group.007": ("GeometryNodeGroup", (451.21, -467.28), "Frame.001", (("Closure", "Group.006", "Closure"), ("Wire Control Geom", "Group Input", "Segment 1"), )),
            "Group.008": ("GeometryNodeGroup", (450.96, -646.09), "Frame.001", (("Closure", "Group.006", "Closure"), ("Wire Control Geom", "Group Input", "Segment 2"), )),
            "Group.010": ("GeometryNodeGroup", (683.21, -317.27), "Frame.008", (("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Reroute.006", "Output"), ("Segment index", "Group.018", "Segment Index"), ("Wire", "Group.008", "Geometry"), )),
            "Group.012": ("GeometryNodeGroup", (-2387.2, -1172.28), None, (("Is Closed", "Group.017", "Is Closed"), )),
            "Group.013": ("GeometryNodeGroup", (30.43, -106.83), "Frame.001", ()),
            "Group.014": ("GeometryNodeGroup", (676.23, -59.75), "Frame.008", (("Segment", "For Each Geometry Element Input.001", "Index"), ("Segment Count", "Reroute.003", "Output"), ("Segment index", "Group.012", "Segment Index"), ("Wire", "Group.007", "Geometry"), )),
            "Group.015": ("GeometryNodeGroup", (456.11, -35.82), "Frame.001", (("Closure", "Group.013", "Closure"), ("Wire Control Geom", "Group Input", "Segment 1"), )),
            "Group.016": ("GeometryNodeGroup", (453.23, -241.42), "Frame.001", (("Closure", "Group.013", "Closure"), ("Wire Control Geom", "Group Input", "Segment 2"), )),
            "Group.017": ("GeometryNodeGroup", (-2573.49, -1314.29), None, (("Wire Control Geom", "Group.007", "Geometry"), )),
            "Group.018": ("GeometryNodeGroup", (-2389.52, -1413.01), None, (("Is Closed", "Group.019", "Is Closed"), )),
            "Group.019": ("GeometryNodeGroup", (-2574.57, -1481.67), None, (("Wire Control Geom", "Group.008", "Geometry"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (61.6, -94.64), "Frame.003", (("Value", "Reroute.017", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (189.94, -55.7), "Frame.010", (("Value", "Domain Size", "Edge Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (525.96, -43.88), "Frame.010", (("Value", "Sample Index", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (187.48, -63.69), "Frame.011", (("Value", "Domain Size.001", "Edge Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (519.54, -59.45), "Frame.011", (("Value", "Sample Index.001", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (61.6, -223.91), "Frame.003", (("Value", "Reroute.014", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1166.76, -30.25), "Frame.008", (("Geometry", "Group.010", "Segment"), ("Geometry", "Group.014", "Segment"), )),
            "Map Range": ("ShaderNodeMapRange", (3689.45, -853.37), None, (("To Max", "Sample Index.007", "Value"), ("To Min", "Sample Index.006", "Value"), ("Value", "Argmax.002", "Value"), )),
            "Map Range.001": ("ShaderNodeMapRange", (3688.91, -1105.52), None, (("To Max", "Sample Index.009", "Value"), ("To Min", "Sample Index.008", "Value"), ("Value", "Sample Index.015", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.24, -284.33), "Frame.003", ()),
            "Points": ("GeometryNodePoints", (-755.58, -1626.23), None, (("Count", "Reroute.006", "Output"), )),
            "Points.001": ("GeometryNodePoints", (141.58, -311.11), "Frame.008", (("Count", "Reroute.003", "Output"), )),
            "Reroute": ("NodeReroute", (1.21, -1790.96), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.001": ("NodeReroute", (1.23, -1813.04), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.002": ("NodeReroute", (160.1, -667.49), "Frame.008", (("Input", "Sample Index.002", "Value"), )),
            "Reroute.003": ("NodeReroute", (69.46, -217.71), "Frame.008", (("Input", "Reroute.005", "Output"), )),
            "Reroute.004": ("NodeReroute", (3123.87, -862.66), None, (("Input", "Group.015", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (35.21, -72.99), "Frame.008", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.006": ("NodeReroute", (-778.76, -1578.67), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.007": ("NodeReroute", (-2478.09, -1737.31), None, (("Input", "Group.008", "Geometry"), )),
            "Reroute.008": ("NodeReroute", (2750.53, -1334.58), None, (("Input", "Separate Geometry.001", "Selection"), )),
            "Reroute.010": ("NodeReroute", (173.06, -43.93), "Frame.003", (("Input", "Reroute.004", "Output"), )),
            "Reroute.014": ("NodeReroute", (39.7, -196.1), "Frame.003", (("Input", "Sample Index.013", "Value"), )),
            "Reroute.015": ("NodeReroute", (173.06, -175.54), "Frame.003", (("Input", "Reroute.016", "Output"), )),
            "Reroute.016": ("NodeReroute", (3094.37, -998.53), None, (("Input", "Group.016", "Geometry"), )),
            "Reroute.017": ("NodeReroute", (40.35, -70.33), "Frame.003", (("Input", "Sample Index.012", "Value"), )),
            "SP - Are 2D Bounding Box Intersecting": ("GeometryNodeGroup", (999.02, -330.6), "Frame.008", (("Geometry", "Group.014", "Segment"), ("Geometry#1", "Group.010", "Segment"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (980.06, -159.32), "Frame.008", (("Segment CP", "Group.014", "Segment"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (980.06, -483.97), "Frame.008", (("Segment CP", "Group.010", "Segment"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (345.95, -39.45), "Frame.010", (("Geometry", "Group.007", "Geometry"), ("Index", "Integer Math.001", "Value"), ("Value", "Group.012", "Segment Index"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (352.6, -39.22), "Frame.011", (("Geometry", "Group.008", "Geometry"), ("Index", "Integer Math.003", "Value"), ("Value", "Group.018", "Segment Index"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-1962.8, -1743.3), None, (("Geometry", "Reroute.007", "Output"), ("Value", "Group.018", "Segment Count"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (200.45, -44.98), "Frame.003", (("Geometry", "Reroute.010", "Output"), ("Index", "Reroute.017", "Output"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (200.45, -91.02), "Frame.003", (("Geometry", "Reroute.010", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (200.45, -175.51), "Frame.003", (("Geometry", "Reroute.015", "Output"), ("Index", "Reroute.014", "Output"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (200.45, -219.76), "Frame.003", (("Geometry", "Reroute.015", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (2672.51, -299.41), "Frame.008", (("Geometry", "Separate Geometry", "Selection"), ("Index", "Argmax.001", "Argmin"), ("Value", "For Each Geometry Element Output", "Best Guess Curve 2"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (2670.25, -513.73), "Frame.008", (("Geometry", "Separate Geometry", "Selection"), ("Index", "Argmax.001", "Argmin"), ("Value", "For Each Geometry Element Output", "Span"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (2797.85, -1185.16), None, (("Geometry", "Reroute.008", "Output"), ("Index", "Argmax.002", "Argmin"), ("Value", "For Each Geometry Element Output.001", "Span Curve 1"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (2797.85, -1285.18), None, (("Geometry", "Reroute.008", "Output"), ("Index", "Argmax.002", "Argmin"), ("Value", "For Each Geometry Element Output.001", "Span Curve 2"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (2797.85, -1235.17), None, (("Geometry", "Reroute.008", "Output"), ("Index", "Argmax.002", "Argmin"), ("Value", "For Each Geometry Element Output.001", "Curve 2"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (2231.33, -447.32), "Frame.008", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Selection", "For Each Geometry Element Output", "Intersects In Range"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (2204.33, -1473.03), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry"), ("Selection", "For Each Geometry Element Output.001", "In Range"), )),
            "Switch": ("GeometryNodeSwitch", (1694.28, -419.87), "Frame.008", (("Switch", "SP - Are 2D Bounding Box Intersecting", "Intersects"), ("True", "Group.005", "Best Guess Curve 1"), )),
            "Switch.001": ("GeometryNodeSwitch", (1694.28, -465.03), "Frame.008", (("Switch", "SP - Are 2D Bounding Box Intersecting", "Intersects"), ("True", "Group.005", "Best Guess Curve 2"), )),
            "Switch.002": ("GeometryNodeSwitch", (1694.28, -511.79), "Frame.008", (("Switch", "SP - Are 2D Bounding Box Intersecting", "Intersects"), ("True", "Group.005", "Intersects In Range"), )),
            "Viewer": ("GeometryNodeViewer", (527.6, -1293.35), None, (("Geometry", "Join Geometry", "Geometry"), ("Intersects In Range", "Group.005", "Intersects In Range"), )),
        }