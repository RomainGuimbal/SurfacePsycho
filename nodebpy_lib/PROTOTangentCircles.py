from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ParabolaFrom3Samples import ParabolaFrom3Samples
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentType import SPSegmentType
from nodebpy_lib.utils.SPIsRational import SPIsRational
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine
from nodebpy_lib.utils.math_utils.SPPlanePlaneIntersection import SPPlanePlaneIntersection


class PROTOTangentCircles(CustomGeometryGroup):
    _name = "PROTO tangent circles"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.proto_tangent_circles", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        input = tree.inputs.boolean("Input", False)
        auto_close = tree.inputs.boolean("Auto Close", False)
        mesh = tree.outputs.geometry("Mesh")

        index = g.Index()
        mesh_island = g.MeshIsland()
        capture = g.CaptureAttribute.edge(geometry=geometry)
        output = capture.items.boolean(g.Reroute(input=input).props(label="selection", width=19.0), "Output")
        with g.Frame():
            _reroute = g.Reroute().props(label="0 Bezier", width=19.0)
            _reroute_1 = g.Reroute().props(label="1 Nurbs", width=19.0)
            _reroute_2 = g.Reroute().props(label="2 Circle Arc", width=19.0)
            _reroute_3 = g.Reroute().props(label="3 Circle", width=19.0)
            _reroute_4 = g.Reroute().props(label="4 Ellipse Arc", width=19.0)
            _reroute_5 = g.Reroute().props(label="5 Ellipse", width=19.0)
        points = g.Points(g.SampleIndex.point.integer(geometry, mesh_island.o.island_count).props(hide=True)).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        mesh_1 = for_each.generated_items.geometry(name="Mesh")
        with g.Frame("Isolate wire"):
            separate_geometry = (
                capture.o.geometry
                >> g.SeparateGeometry.point(selection=g.Compare.integer.equal(for_each.index, mesh_island.o.island_index).props(hide=True))
            )
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection, **{"Auto Close": auto_close}).props(width=259.48)
        with g.Frame("Find edge index"):
            reroute_6 = g.Reroute(input=output.output).props(width=19.0)
            evaluate_on_domain = g.IntegerMath.multiply(sp_prepare_wire.o.segment_index, reroute_6).o.value.edge.evaluate()
            attribute_statistic = g.AttributeStatistic.edge.float(sp_prepare_wire, reroute_6, evaluate_on_domain).props(hide_outputs=["Median", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=attribute_statistic.o.mean).props(width=259.48)
        with g.Frame("Neigbor segments tangents"):
            integer_math = g.IntegerMath(value=attribute_statistic.o.mean, value_001=1)
            sp_isolate_segment_1 = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=integer_math).props(width=259.48)
            integer_math_1 = g.IntegerMath.subtract(attribute_statistic.o.mean, 1)
            sp_isolate_segment_2 = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=integer_math_1).props(width=259.48)
            integer_math_2 = sp_prepare_wire.o.segment_count - 1
            _compare = g.Compare.integer.equal(integer_math_2, integer_math).props(hide=True)
            _compare_1 = g.Compare.integer.equal(integer_math_2, integer_math_1).props(hide=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment_1.o.inverted, "On Closed Wire": sp_prepare_wire.o.clamped}).props(width=210.0)
        sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": sp_isolate_segment_1.o.segment, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed}).props(width=226.91)
        sp_segment_info_2 = SPSegmentInfo(**{"Segment CP": sp_isolate_segment_2.o.segment, "On Closed Wire": sp_prepare_wire.o.is_closed}).props(width=210.0)
        repeat_zone = g.RepeatZone(g.Integer(10))
        geometry_1 = repeat_zone.items.geometry(sp_isolate_segment.o.segment, "Geometry")
        x_b_2a = repeat_zone.items.float(name="x = -b/2a")
        y_min = repeat_zone.items.float(name="y = Min")
        line_point = repeat_zone.items.vector(name="Line Point")
        line_direction = repeat_zone.items.vector(name="Line Direction")
        reroute_7 = g.Reroute(input=sp_prepare_wire.o.wire).props(width=19.0)
        reroute_8 = g.Reroute(input=sp_isolate_segment.o.point_indices_in_curve).props(width=19.0)
        reroute_9 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        reroute_10 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        sp_segment_type = SPSegmentType(**{"Segment CP": reroute_10, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"Closed Wire": sp_prepare_wire.o.is_closed, "Is Rational": SPIsRational(Geometry=reroute_10).props(width=259.48)}).props(width=226.91)
        compare_2 = g.Compare.integer.equal(index, g.SampleIndex.point.integer(reroute_9, reroute_8, 1))
        boolean_math = g.Compare.integer.equal(index, g.SampleIndex.point.integer(reroute_9, reroute_8)).o.result | compare_2
        compare_3 = g.Compare.integer.equal(index, g.SampleIndex.point.integer(reroute_9, reroute_8, 2).props(mute=True)).props(mute=True)
        value = g.Value(0.29)
        with g.Frame():
            reroute_11 = g.Reroute(input=value.o.value).props(width=19.0)
            math_1 = ((reroute_11.o.output * (g.Index().o.index - 1)).props(hide=True) + x_b_2a.current).props(hide=True)
            math_2 = 1.0 - math_1
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        with g.Frame("Sample x"):
            reroute_13 = g.Reroute(input=x_b_2a.current).props(width=19.0)
            reroute_14 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            math_3 = -1.0 * reroute_14 + reroute_13
            math_4 = 0.0 * reroute_14 + reroute_13
            math_5 = 1.0 * reroute_14 + reroute_13
        reroute_15 = g.Reroute(input=math_1).props(width=19.0)
        with g.Frame():
            reroute_16 = g.Reroute(input=sp_isolate_segment_1.o.segment).props(width=19.0)
            reroute_17 = g.Reroute(input=sp_isolate_segment_2.o.segment).props(width=19.0)
            sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": reroute_17, "Parameter Support": reroute_17}, Parameter=math_2, **{"Segment Info": sp_segment_info_2}).props(width=259.48)
            sp_segment_derivatives_1 = SPSegmentDerivatives(**{"Control Geom": reroute_16, "Parameter Support": reroute_16}, Parameter=reroute_15, **{"Segment Info": sp_segment_info}).props(width=259.48)
            sp_plane_plane_intersection = SPPlanePlaneIntersection(_named_links=[("Point", sp_segment_derivatives_1.o.position), ("Normal", sp_segment_derivatives_1.o.velocity), ("Point", sp_segment_derivatives.o.position), ("Normal", sp_segment_derivatives.o.velocity)]).props(width=242.43)
            sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": sp_segment_derivatives_1.o.position}, Point=sp_plane_plane_intersection.o.line_point, Direction=sp_plane_plane_intersection.o.line_direction)
            sp_nearest_point_on_line_1 = SPNearestPointOnLine(Point=sp_plane_plane_intersection.o.line_point, Direction=sp_plane_plane_intersection.o.line_direction)
        with g.Frame("Samples y"):
            reroute_18 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
            reroute_19 = g.Reroute(input=sp_nearest_point_on_line.o.distance / sp_nearest_point_on_line_1.o.distance - 1.0).props(width=19.0)
            sample_index = g.SampleIndex.point.float(reroute_18, reroute_19)
            sample_index_1 = g.SampleIndex.point.float(reroute_18, reroute_19, 1)
            sample_index_2 = g.SampleIndex.point.float(reroute_18, reroute_19, 2)
        parabola_from_3_samples = ParabolaFrom3Samples(x1=math_3, x2=math_4, x3=math_5, y1=sample_index, y2=sample_index_1, y3=sample_index_2).props(width=259.48)
        capture_1 = g.CaptureAttribute.point(geometry=geometry_1.current)
        x_b_2a_1 = capture_1.items.float(parabola_from_3_samples.o.x_b_2a, "x = -b/2a")
        capture_1.o.geometry >> geometry_1.next
        x_b_2a_1.output >> x_b_2a.next
        parabola_from_3_samples.o.y_min >> y_min.next
        sp_plane_plane_intersection >> line_point.next
        sp_plane_plane_intersection.o.line_direction >> line_direction.next
        with g.Frame():
            position = g.Position()
            sp_nearest_point_on_line_2 = SPNearestPointOnLine(**{"Position to Project": position}, Point=line_point.result, Direction=line_direction.result)
            reroute_20 = g.Reroute(input=sp_nearest_point_on_line_2.o.projected_position).props(label="Center", width=19.0)
            vector_math = ((position.o.position - reroute_20).props(hide=True).normalize().props(hide=True) * g.Reroute(input=y_min.result).props(label="radius", width=19.0)).props(hide=True)
            sample_index_3 = g.SampleIndex.point.vector(geometry_1.result, (vector_math + reroute_20).props(hide=True), g.Index())
        with g.Frame("wrong too. All points of neigbors should change"):
            sample_index_4 = (
                SPCropSegment(Input=sp_isolate_segment_1.o.segment, **{"End 1": 1.0 - g.SampleIndex.point.float(geometry_1.result, x_b_2a.result), "Segment Info": sp_segment_info_1})
                >> g.SampleIndex.point.vector(value=g.Position())
            )
        set_position = g.SetPosition(geometry=reroute_7, selection=(boolean_math | compare_3).props(mute=True), position=compare_2.o.result.switch.vector(sample_index_4, sample_index_3))
        switch = g.Compare.integer.equal(sp_segment_type.o.segment_type, 2).o.result.switch.geometry(reroute_7, set_position)
        switch >> mesh_1.input
        _warning = g.Warning(message="Will fail if less than 3 points on 1 neigbor segment").props(width=337.25)

        mesh_1.output >> mesh

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (513.61, -35.98), "Frame.002", (("Attribute", "Evaluate on Domain", "Value"), ("Geometry", "Group.003", "Wire"), ("Selection", "Reroute.002", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (3845.41, 317.39), None, (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (3839.18, 114.2), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Compare.008", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-2316.15, 137.06), None, (("Geometry", "Group Input", "Geometry"), ("Output", "Reroute", "Output"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (2523.05, -1101.62), None, (("Geometry", "Repeat Input", "Geometry"), ("x = -b/2a", "Group.010", "x = -b/2a"), )),
            "Compare.002": ("FunctionNodeCompare", (3673.11, 452.33), None, (("A", "Index.001", "Index"), ("B", "Sample Index", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (4435.52, 513.08), None, (("A", "Group.019", "Segment Type"), )),
            "Compare.004": ("FunctionNodeCompare", (30.35, -39.92), "Frame.001", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island.003", "Island Index"), )),
            "Compare.005": ("FunctionNodeCompare", (76.35, -288.61), "Frame.003", (("A", "Integer Math.005", "Value"), ("B", "Integer Math.001", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (88.85, -620.05), "Frame.003", (("A", "Integer Math.005", "Value"), ("B", "Integer Math.002", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (3665.33, 256.15), None, (("A", "Index.001", "Index"), ("B", "Sample Index.008", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (3659.1, 52.95), None, (("A", "Index.001", "Index"), ("B", "Sample Index.009", "Value"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (332.33, -172.52), "Frame.002", (("Value", "Integer Math", "Value"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-2218.1, 407.66), None, (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (4803.98, 479.79), None, (("Mesh", "Switch", "Output"), )),
            "Frame": ("NodeFrame", (1384.41, -438.32), None, ()),
            "Frame.001": ("NodeFrame", (-2038.76, 428.12), None, ()),
            "Frame.002": ("NodeFrame", (-1725.25, 87.39), None, ()),
            "Frame.003": ("NodeFrame", (-926.47, 64.62), None, ()),
            "Frame.004": ("NodeFrame", (2974.24, -289.55), None, ()),
            "Frame.005": ("NodeFrame", (1549.51, 160.45), None, ()),
            "Frame.006": ("NodeFrame", (2954.65, -769.76), None, ()),
            "Frame.007": ("NodeFrame", (417.68, -333.53), None, ()),
            "Frame.008": ("NodeFrame", (-397.06, -681.56), None, ()),
            "Frame.010": ("NodeFrame", (1973.31, 4325.43), None, ()),
            "Group": ("GeometryNodeGroup", (767.16, -30.33), "Frame.007", (("Direction", "Group.012", "Line Direction"), ("Point", "Group.012", "Line Point"), ("Position to Project", "Group.014", "Position"), )),
            "Group Input": ("NodeGroupInput", (-2730.15, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (5071.53, 421.98), None, (("Mesh", "For Each Geometry Element Output", "Mesh"), )),
            "Group.001": ("GeometryNodeGroup", (770.14, -246.95), "Frame.007", (("Direction", "Group.012", "Line Direction"), ("Point", "Group.012", "Line Point"), )),
            "Group.002": ("GeometryNodeGroup", (134.23, -446.11), None, (("On Closed Wire", "Group.003", "Clamped"), ("Segment CP", "Group.005", "Inverted"), )),
            "Group.003": ("GeometryNodeGroup", (-1790.35, 424.3), None, (("Auto Close", "Group Input", "Auto Close"), ("Wire", "Separate Geometry.003", "Selection"), )),
            "Group.004": ("GeometryNodeGroup", (-762.15, 378.04), None, (("Closed Wire", "Group.003", "Is Closed"), ("Segment", "Attribute Statistic", "Mean"), ("Segment Count", "Group.003", "Segment Count"), ("Segment index", "Group.003", "Segment Index"), ("Wire", "Group.003", "Wire"), )),
            "Group.005": ("GeometryNodeGroup", (278.13, -35.87), "Frame.003", (("Closed Wire", "Group.003", "Is Closed"), ("Segment", "Integer Math.001", "Value"), ("Segment Count", "Group.003", "Segment Count"), ("Segment index", "Group.003", "Segment Index"), ("Wire", "Group.003", "Wire"), )),
            "Group.006": ("GeometryNodeGroup", (259.06, -365.02), "Frame.003", (("Closed Wire", "Group.003", "Is Closed"), ("Segment", "Integer Math.002", "Value"), ("Segment Count", "Group.003", "Segment Count"), ("Segment index", "Group.003", "Segment Index"), ("Wire", "Group.003", "Wire"), )),
            "Group.007": ("GeometryNodeGroup", (118.85, 207.15), None, (("Geometry", "Reroute.022", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (196.49, -80.26), "Frame.006", (("Direction", "Repeat Output", "Line Direction"), ("Point", "Repeat Output", "Line Point"), ("Position to Project", "Position.001", "Position"), )),
            "Group.010": ("GeometryNodeGroup", (2149.36, -411.42), None, (("x1", "Math.007", "Value"), ("x2", "Math.008", "Value"), ("x3", "Math.009", "Value"), ("y1", "Sample Index.002", "Value"), ("y2", "Sample Index.006", "Value"), ("y3", "Sample Index.007", "Value"), )),
            "Group.011": ("GeometryNodeGroup", (370.13, -36.14), "Frame.004", (("End 1", "Math.011", "Value"), ("Input", "Group.005", "Segment"), ("Segment Info", "Group.025", "Segment Info"), )),
            "Group.012": ("GeometryNodeGroup", (417.4, -164.15), "Frame.007", (("Normal", "Group.014", "Velocity"), ("Normal#1", "Group.015", "Velocity"), ("Point", "Group.014", "Position"), ("Point#1", "Group.015", "Position"), )),
            "Group.013": ("GeometryNodeGroup", (-183.5, -515.31), None, (("On Closed Wire", "Group.003", "Is Closed"), ("Segment CP", "Group.006", "Segment"), )),
            "Group.014": ("GeometryNodeGroup", (59.09, -56.75), "Frame.007", (("Control Geom", "Reroute.013", "Output"), ("Parameter", "Reroute.019", "Output"), ("Parameter Support", "Reroute.013", "Output"), ("Segment Info", "Group.002", "Segment Info"), )),
            "Group.015": ("GeometryNodeGroup", (57.03, -375.03), "Frame.007", (("Control Geom", "Reroute.015", "Output"), ("Parameter", "Math.003", "Value"), ("Parameter Support", "Reroute.015", "Output"), ("Segment Info", "Group.013", "Segment Info"), )),
            "Group.019": ("GeometryNodeGroup", (483.54, 442.01), None, (("Clamped", "Group.003", "Clamped"), ("Closed Wire", "Group.003", "Is Closed"), ("Is Rational", "Group.007", "Is Rational"), ("Segment CP", "Reroute.022", "Output"), ("Segment Count", "Group.003", "Segment Count"), )),
            "Group.025": ("GeometryNodeGroup", (464.4, 101.15), None, (("Clamped", "Group.003", "Clamped"), ("On Closed Wire", "Group.003", "Is Closed"), ("Segment CP", "Group.005", "Segment"), ("Segment Count", "Group.003", "Segment Count"), )),
            "Index": ("GeometryNodeInputIndex", (30.26, -78.98), "Frame.008", ()),
            "Index.001": ("GeometryNodeInputIndex", (3492.34, 435.11), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (624.27, -207.71), "Frame.006", ()),
            "Integer": ("FunctionNodeInputInt", (-1188.59, -862.66), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (150.81, -165.95), "Frame.002", (("Value", "Group.003", "Segment Index"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.29, -150.32), "Frame.003", (("Value", "Attribute Statistic", "Mean"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (32.18, -481.13), "Frame.003", (("Value", "Attribute Statistic", "Mean"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (192.04, -37.08), "Frame.008", (("Value", "Index", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (50.43, -340.82), "Frame.003", (("Value", "Group.003", "Segment Count"), )),
            "Math": ("ShaderNodeMath", (30.13, -223.98), "Frame", (("Value", "Group", "Distance"), ("Value#1", "Group.001", "Distance"), )),
            "Math.001": ("ShaderNodeMath", (378.16, -71.12), "Frame.008", (("Value", "Math.002", "Value"), ("Value#1", "Repeat Input", "x = -b/2a"), )),
            "Math.002": ("ShaderNodeMath", (376.71, -33.99), "Frame.008", (("Value", "Reroute.008", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (544.43, -81.49), "Frame.008", (("Value#1", "Math.001", "Value"), )),
            "Math.004": ("ShaderNodeMath", (88.51, -36.3), "Frame.005", (("Value#1", "Reroute.003", "Output"), )),
            "Math.005": ("ShaderNodeMath", (85.62, -189.52), "Frame.005", (("Value#1", "Reroute.003", "Output"), )),
            "Math.006": ("ShaderNodeMath", (84.8, -341.68), "Frame.005", (("Value#1", "Reroute.003", "Output"), )),
            "Math.007": ("ShaderNodeMath", (301.27, -39.09), "Frame.005", (("Value", "Math.004", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.008": ("ShaderNodeMath", (297.85, -197.69), "Frame.005", (("Value", "Math.005", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.009": ("ShaderNodeMath", (292.15, -359.72), "Frame.005", (("Value", "Math.006", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.010": ("ShaderNodeMath", (191.65, -204.92), "Frame", (("Value", "Math", "Value"), )),
            "Math.011": ("ShaderNodeMath", (200.18, -167.92), "Frame.004", (("Value#1", "Sample Index.004", "Value"), )),
            "Mesh Island.003": ("GeometryNodeInputMeshIsland", (-2416.35, 544.66), None, ()),
            "Points.003": ("GeometryNodePoints", (-2432.7, 392.34), None, (("Count", "Sample Index.003", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (372.09, -295.77), "Frame.004", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.07, -32.06), "Frame.006", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-283.74, -1050.26), None, (("Geometry", "Group.004", "Segment"), ("Iterations", "Integer", "Integer"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (2720.96, -861.64), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Line Direction", "Group.012", "Line Direction"), ("Line Point", "Group.012", "Line Point"), ("x = -b/2a", "Capture Attribute.001", "x = -b/2a"), ("y = Min", "Group.010", "y = Min"), )),
            "Reroute": ("NodeReroute", (-2530.15, -38.74), None, (("Input", "Group Input", "Input"), )),
            "Reroute.001": ("NodeReroute", (412.28, -221.74), "Frame.006", (("Input", "Repeat Output", "y = Min"), )),
            "Reroute.002": ("NodeReroute", (35.21, -150.68), "Frame.002", (("Input", "Capture Attribute", "Output"), )),
            "Reroute.003": ("NodeReroute", (35.21, -289.25), "Frame.005", (("Input", "Reroute.009", "Output"), )),
            "Reroute.004": ("NodeReroute", (360.94, -162.43), "Frame", (("Input", "Group.004", "Segment"), )),
            "Reroute.005": ("NodeReroute", (404.09, -114.4), "Frame.006", (("Input", "Group.009", "Projected Position"), )),
            "Reroute.006": ("NodeReroute", (258.69, -534.92), "Frame.005", (("Input", "Repeat Input", "x = -b/2a"), )),
            "Reroute.007": ("NodeReroute", (4003.95, 337.94), None, (("Input", "Group.003", "Wire"), )),
            "Reroute.008": ("NodeReroute", (118.95, -50.45), "Frame.008", (("Input", "Value", "Value"), )),
            "Reroute.009": ("NodeReroute", (130.63, -150.21), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.010": ("NodeReroute", (371.82, -344.22), "Frame", (("Input", "Math.010", "Value"), )),
            "Reroute.011": ("NodeReroute", (3399.68, 214.7), None, (("Input", "Group.004", "Point Indices in Curve"), )),
            "Reroute.012": ("NodeReroute", (3400.44, 239.74), None, (("Input", "Group.004", "Segment"), )),
            "Reroute.013": ("NodeReroute", (35.21, -236.21), "Frame.007", (("Input", "Group.005", "Segment"), )),
            "Reroute.014": ("NodeReroute", (36.14, -35.21), "Frame.010", ()),
            "Reroute.015": ("NodeReroute", (38.45, -546.38), "Frame.007", (("Input", "Group.006", "Segment"), )),
            "Reroute.016": ("NodeReroute", (36.14, -71.33), "Frame.010", ()),
            "Reroute.017": ("NodeReroute", (36.14, -106.8), "Frame.010", ()),
            "Reroute.018": ("NodeReroute", (36.14, -144.46), "Frame.010", ()),
            "Reroute.019": ("NodeReroute", (358.34, -616.74), None, (("Input", "Math.001", "Value"), )),
            "Reroute.020": ("NodeReroute", (35.21, -181.75), "Frame.010", ()),
            "Reroute.021": ("NodeReroute", (35.21, -219.4), "Frame.010", ()),
            "Reroute.022": ("NodeReroute", (51.65, 311.37), None, (("Input", "Group.004", "Segment"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (3501.05, 361.47), None, (("Geometry", "Reroute.012", "Output"), ("Value", "Reroute.011", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (864.36, -30.26), "Frame.006", (("Geometry", "Repeat Output", "Geometry"), ("Index", "Index.002", "Index"), ("Value", "Vector Math.005", "Vector"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (426.55, -36.06), "Frame", (("Geometry", "Reroute.004", "Output"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-2431.9, 426.74), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Mesh Island.003", "Island Count"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (30.27, -177.97), "Frame.004", (("Geometry", "Repeat Output", "Geometry"), ("Value", "Repeat Output", "x = -b/2a"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (590.82, -66.85), "Frame.004", (("Geometry", "Group.011", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (430.71, -237.96), "Frame", (("Geometry", "Reroute.004", "Output"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (425.51, -444.02), "Frame", (("Geometry", "Reroute.004", "Output"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (3493.27, 165.29), None, (("Geometry", "Reroute.012", "Output"), ("Value", "Reroute.011", "Output"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (3487.04, -37.91), None, (("Geometry", "Reroute.012", "Output"), ("Value", "Reroute.011", "Output"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (42.29, -174.3), "Frame.001", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Compare.004", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (4220.85, 266.68), None, (("Geometry", "Reroute.007", "Output"), ("Position", "Switch.001", "Output"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (4635.38, 449.0), None, (("False", "Reroute.007", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Set Position", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (3983.09, -228.61), None, (("False", "Sample Index.005", "Value"), ("Switch", "Compare.007", "Result"), ("True", "Sample Index.001", "Value"), )),
            "Value": ("ShaderNodeValue", (-1195.56, -750.03), None, ()),
            "Vector Math.002": ("ShaderNodeVectorMath", (465.08, -142.21), "Frame.006", (("Scale", "Reroute.001", "Output"), ("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (464.55, -103.21), "Frame.006", (("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (458.02, -62.61), "Frame.006", (("Vector", "Position.001", "Position"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (624.1, -166.14), "Frame.006", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Reroute.005", "Output"), )),
            "Warning": ("GeometryNodeWarning", (887.29, 23.26), None, ()),
        }