from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReIndexClampedCyclicSegment import SPReIndexClampedCyclicSegment
from nodebpy_lib.SPReverseSegment import SPReverseSegment
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.utils.SPAutoCloseWire import SPAutoCloseWire
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPMergeToWireAndPreserveAttribute import SPMergeToWireAndPreserveAttribute
from nodebpy_lib.utils.SPWireInfo import SPWireInfo


class SPPrepareWire(CustomGeometryGroup):
    _name = "SP - Prepare Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_prepare_wire", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire = tree.inputs.geometry("Wire")
        auto_close = tree.inputs.boolean("Auto Close", False)
        unclamped_single_segment = tree.inputs.boolean("Unclamped single segment", False, structure_type="SINGLE", force_non_field=True)
        wire_1 = tree.outputs.geometry("Wire")
        segment_index = tree.outputs.integer("Segment Index", attribute_domain="EDGE")
        segment_count = tree.outputs.integer("Segment Count")
        index_of_first_point = tree.outputs.integer("Index of first point")
        clamped = tree.outputs.boolean("Clamped")
        is_closed = tree.outputs.boolean("Is Closed")
        is_endpoint = tree.outputs.boolean("Is Endpoint")

        with g.Frame("TODO Arrange segments head to tail with knot preservation"):
            closure_zone = g.ClosureZone()
            closure_zone.inputs.integer("Index")
            segment = closure_zone.inputs.geometry("Segment")
            segment_info = closure_zone.inputs.bundle("Segment Info")
            closure_zone.inputs.integer("Segment Count")
            geometry = closure_zone.outputs.geometry("Geometry")
            sp_reverse_segment = SPReverseSegment(Segment=segment.output, **{"Segment Info": segment_info.output}).props(width=324.02, mute=True)
            switch = g.Reroute().props(width=19.0).o.output.switch.geometry(segment.output, sp_reverse_segment).props(mute=True)
            switch >> geometry.input
            sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": wire}, Closure=closure_zone.closure).props(width=160.0, mute=True)
            _sp_merge_to_wire_and_preserve_attribute = SPMergeToWireAndPreserveAttribute(**{"Wire Fragments": sp_segment_iterator}, Distance=0.00001).props(width=324.02, mute=True)
        with g.Frame("Is closed single segment (but open  control geom)"):
            sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": wire}).props(width=224.21)
            compare = g.Compare.integer.equal(g.NamedAttribute.integer("Type").o.attribute, 5)
            compare_1 = g.Compare.integer.equal(g.NamedAttribute.integer("Type").o.attribute, 3)
            reroute = g.Reroute(input=auto_close).props(width=19.0)
            boolean_math = (reroute.o.output & (~sp_is_wire_closed.o.is_closed).props(width=100.0, hide=True)).props(hide=True)
            reroute_1 = g.Reroute(input=wire).props(width=19.0)
            domain_size = g.DomainSize(reroute_1)
            boolean_math_1 = ((domain_size.o.point_count > 3) & boolean_math).props(hide=True)
            boolean_math_2 = (g.Compare.integer.equal(domain_size.o.point_count, 3).o.result | g.Compare.integer.equal(domain_size.o.point_count, 2)).props(hide=True)
            compare_2 = g.Compare.integer.equal(domain_size.o.point_count, domain_size.o.edge_count).props(hide=True)
            boolean_math_3 = (compare_2.o.result & (reroute.o.output | sp_is_wire_closed).props(hide=True)).props(hide=True)
            boolean_math_4 = g.SampleIndex.point.boolean(reroute_1, compare_1).o.value | g.SampleIndex.point.boolean(reroute_1, compare_1, 1)
            boolean_math_5 = g.SampleIndex.point.boolean(reroute_1, compare).o.value | g.SampleIndex.point.boolean(reroute_1, compare, 1)
            boolean_math_6 = boolean_math_5 & g.Compare.integer.equal(domain_size.o.point_count, 3) | boolean_math_4 & boolean_math_2
            reroute_2 = g.Reroute(input=boolean_math_6).props(label="is full circle or ellipse", width=19.0)
        index = g.Index()
        with g.Frame("Too many wires error"):
            _warning = g.Warning(show=g.SampleIndex.point.boolean(wire, g.MeshIsland().o.island_count > 1), message="Multiple wires provided").props(width=164.58)
        boolean_math_7 = (~g.Reroute(input=unclamped_single_segment).props(width=19.0).o.output).props(width=100.0, hide=True)
        reroute_3 = g.Reroute(input=boolean_math_3).props(label="is closed", width=19.0)
        sp_wire_info = SPWireInfo(**{"Is Closed": reroute_3}).props(width=266.8)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        (
            g.Reroute(input=reroute_4.o.output).props(label="is closed", width=19.0)
            >> is_closed
        )
        reroute_5 = g.Reroute(input=wire).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        switch_1 = (boolean_math_1 & (~reroute_2.o.output).props(hide=True)).props(hide=True).switch.geometry(g.CurveToMesh(g.MeshToCurve(reroute_5).props(hide=True)).props(hide=True), SPAutoCloseWire(Wires=reroute_5).props(width=221.8))
        reroute_7 = g.Reroute(input=switch_1).props(width=19.0)
        domain_size_1 = g.DomainSize(reroute_7).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sample_index = g.SampleIndex.point.integer(reroute_7, sp_wire_info.o.segment_count).props(hide=True)
        sample_index_1 = g.SampleIndex.point.boolean(reroute_7, sp_wire_info.o.unclamped_periodic).props(hide=True)
        boolean_math_8 = (~sample_index_1.o.value).props(width=100.0, hide=True)
        (boolean_math_8 & boolean_math_7).props(width=100.0, hide=True) >> clamped
        boolean_math_9 = (g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output | (sample_index_1.o.value & reroute_6).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        sample_index_2 = g.SampleIndex.point.integer(reroute_7, sp_wire_info.o.index_of_first_point).props(hide=True)
        sp_re_index_clamped_cyclic_segment = SPReIndexClampedCyclicSegment(Enable=(reroute_6.o.output & boolean_math_8).props(width=100.0, hide=True), Mesh=reroute_7, **{"Index of First Point": sample_index_2}).props(width=290.11)
        sample_index_3 = g.SampleIndex.edge.integer(sp_re_index_clamped_cyclic_segment, sp_wire_info.o.segment_index, index).props(hide=True)
        sample_index_4 = g.SampleIndex.point.boolean(sp_re_index_clamped_cyclic_segment, sp_wire_info.o.is_endpoint, index).props(hide=True)
        switch_2 = boolean_math_9.switch.integer((sample_index_2.o.value % domain_size_1.o.point_count).props(hide=True)).props(hide=True)
        viewer = g.Viewer()
        viewer.items.integer(switch_2, "Output")

        sp_re_index_clamped_cyclic_segment >> wire_1
        sample_index_3 >> segment_index
        sample_index >> segment_count
        switch_2 >> index_of_first_point
        sample_index_4 >> is_endpoint

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (790.76, -1366.2), "Frame", (("Boolean", "Reroute.004", "Output"), ("Boolean#1", "Group.016", "Is Closed"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (796.44, -1408.78), "Frame", (("Boolean", "Reroute.004", "Output"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (752.91, -1449.92), "Frame", (("Boolean", "Group.016", "Is Closed"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1023.22, -1226.87), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (1015.6, -1188.85), "Frame", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (-25.38, -446.03), None, (("Boolean", "Boolean Math.008", "Boolean"), ("Boolean#1", "Boolean Math.014", "Boolean"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (-29.93, -378.75), None, (("Boolean", "Sample Index.004", "Value"), ("Boolean#1", "Reroute.010", "Output"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (677.04, -592.29), "Frame", (("Boolean", "Sample Index", "Value"), ("Boolean#1", "Sample Index.001", "Value"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (-155.86, -422.32), None, (("Boolean", "Sample Index.004", "Value"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (854.88, -544.53), "Frame", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Boolean Math.017", "Boolean"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (-1272.9, -209.4), None, (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Boolean Math.015", "Boolean"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (907.67, -171.45), "Frame", (("Boolean", "Boolean Math.013", "Boolean"), ("Boolean#1", "Compare.006", "Result"), )),
            "Boolean Math.012": ("FunctionNodeBooleanMath", (1103.39, -371.94), "Frame", (("Boolean", "Boolean Math.011", "Boolean"), ("Boolean#1", "Boolean Math.009", "Boolean"), )),
            "Boolean Math.013": ("FunctionNodeBooleanMath", (720.78, -134.57), "Frame", (("Boolean", "Sample Index.002", "Value"), ("Boolean#1", "Sample Index.007", "Value"), )),
            "Boolean Math.014": ("FunctionNodeBooleanMath", (-156.24, -469.08), None, (("Boolean", "Reroute.003", "Output"), )),
            "Boolean Math.015": ("FunctionNodeBooleanMath", (-1266.11, -170.9), None, (("Boolean", "Reroute.005", "Output"), )),
            "Boolean Math.016": ("FunctionNodeBooleanMath", (239.72, -371.84), None, (("Boolean", "Reroute.008", "Output"), ("Boolean#1", "Boolean Math.006", "Boolean"), )),
            "Boolean Math.017": ("FunctionNodeBooleanMath", (852.86, -838.1), "Frame", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.018": ("FunctionNodeBooleanMath", (-32.54, -329.19), None, (("Boolean", "Reroute.010", "Output"), ("Boolean#1", "Boolean Math.008", "Boolean"), )),
            "Closure Input": ("NodeClosureInput", (30.4, -123.42), "Frame.001", ()),
            "Closure Output": ("NodeClosureOutput", (704.25, -141.89), "Frame.001", (("Geometry", "Switch.001", "Output"), )),
            "Compare": ("FunctionNodeCompare", (674.37, -1188.11), "Frame", (("A", "Domain Size.001", "Point Count"), )),
            "Compare.001": ("FunctionNodeCompare", (681.1, -731.71), "Frame", (("A", "Domain Size.001", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (681.72, -884.97), "Frame", (("A", "Domain Size.001", "Point Count"), )),
            "Compare.003": ("FunctionNodeCompare", (677.96, -1152.11), "Frame", (("A", "Domain Size.001", "Point Count"), ("B", "Domain Size.001", "Edge Count"), )),
            "Compare.004": ("FunctionNodeCompare", (191.39, -102.06), "Frame.002", (("A", "Mesh Island", "Island Count"), )),
            "Compare.006": ("FunctionNodeCompare", (718.7, -284.19), "Frame", (("A", "Domain Size.001", "Point Count"), )),
            "Compare.007": ("FunctionNodeCompare", (262.58, -224.84), "Frame", (("A", "Named Attribute.002", "Attribute"), )),
            "Compare.009": ("FunctionNodeCompare", (192.54, -658.36), "Frame", (("A", "Named Attribute.003", "Attribute"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-1128.27, -403.8), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-355.62, -104.75), None, (("Geometry", "Reroute.006", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (396.82, -1074.99), "Frame", (("Geometry", "Reroute.007", "Output"), )),
            "Frame": ("NodeFrame", (-2488.76, 1542.09), None, ()),
            "Frame.001": ("NodeFrame", (-2921.29, -464.79), None, ()),
            "Frame.002": ("NodeFrame", (-1007.47, -533.73), None, ()),
            "Group Input": ("NodeGroupInput", (-2605.2, -25.43), None, ()),
            "Group Output": ("NodeGroupOutput", (1141.49, -357.88), None, (("Clamped", "Boolean Math.005", "Boolean"), ("Index of first point", "Switch.002", "Output"), ("Is Closed", "Reroute.001", "Output"), ("Is Endpoint", "Sample Index.008", "Value"), ("Segment Count", "Sample Index.003", "Value"), ("Segment Index", "Sample Index.006", "Value"), ("Wire", "Group.005", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (-1083.98, -213.72), None, (("Wires", "Reroute.009", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (254.04, -103.24), None, (("Enable", "Boolean Math.018", "Boolean"), ("Index of First Point", "Sample Index.005", "Value"), ("Mesh", "Reroute.006", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (-824.52, 131.63), None, (("Is Closed", "Reroute.002", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (491.1, -1416.01), "Frame", (("Wire Control Geom", "Group Input", "Wire"), )),
            "Index": ("GeometryNodeInputIndex", (535.58, 32.41), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-85.41, -278.0), None, (("Value", "Sample Index.005", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (29.95, -136.49), "Frame.002", ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-1133.43, -362.74), None, (("Mesh", "Reroute.009", "Output"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (92.53, -234.73), "Frame", ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (30.36, -675.47), "Frame", ()),
            "Reroute": ("NodeReroute", (-452.57, -400.1), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (-275.47, -525.02), None, (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (-906.95, -61.24), None, (("Input", "Boolean Math.004", "Boolean"), )),
            "Reroute.003": ("NodeReroute", (-1119.85, -492.09), None, (("Input", "Group Input", "Unclamped single segment"), )),
            "Reroute.004": ("NodeReroute", (708.71, -1391.02), "Frame", (("Input", "Group Input", "Auto Close"), )),
            "Reroute.005": ("NodeReroute", (1183.38, -1118.48), "Frame", (("Input", "Boolean Math.012", "Boolean"), )),
            "Reroute.006": ("NodeReroute", (-460.82, -135.4), None, (("Input", "Switch", "Output"), )),
            "Reroute.007": ("NodeReroute", (349.09, -989.74), "Frame", (("Input", "Group Input", "Wire"), )),
            "Reroute.008": ("NodeReroute", (-211.32, 238.91), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.009": ("NodeReroute", (-1338.62, -284.01), None, (("Input", "Group Input", "Wire"), )),
            "Reroute.010": ("NodeReroute", (-122.79, -396.48), None, (("Input", "Reroute", "Output"), )),
            "Reroute.011": ("NodeReroute", (306.69, -115.72), "Frame.001", ()),
            "SP - Segment Iterator": ("GeometryNodeGroup", (866.66, -60.75), "Frame.001", (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Group Input", "Wire"), )),
            "SP - Segment Iterator.002": ("GeometryNodeGroup", (1061.01, -36.02), "Frame.001", (("Wire Fragments", "SP - Segment Iterator", "Geometry"), )),
            "SP - Segment Iterator.003": ("GeometryNodeGroup", (191.82, -201.56), "Frame.001", (("Segment", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (494.37, -499.68), "Frame", (("Geometry", "Reroute.007", "Output"), ("Value", "Compare.009", "Result"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (494.69, -700.78), "Frame", (("Geometry", "Reroute.007", "Output"), ("Value", "Compare.009", "Result"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (466.42, -55.95), "Frame", (("Geometry", "Reroute.007", "Output"), ("Value", "Compare.007", "Result"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-355.62, -155.1), None, (("Geometry", "Reroute.006", "Output"), ("Value", "Group.013", "Segment Count"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-355.62, -269.42), None, (("Geometry", "Reroute.006", "Output"), ("Value", "Group.013", "Unclamped periodic"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-355.62, -212.26), None, (("Geometry", "Reroute.006", "Output"), ("Value", "Group.013", "Index of First Point"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (779.91, -73.03), None, (("Geometry", "Group.005", "Geometry"), ("Index", "Index", "Index"), ("Value", "Group.013", "Segment Index"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (465.01, -262.04), "Frame", (("Geometry", "Reroute.007", "Output"), ("Value", "Compare.007", "Result"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (777.89, -126.91), None, (("Geometry", "Group.005", "Geometry"), ("Index", "Index", "Index"), ("Value", "Group.013", "Is Endpoint"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (380.69, -56.18), "Frame.002", (("Geometry", "Group Input", "Wire"), ("Value", "Compare.004", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (-794.17, -271.03), None, (("False", "Curve to Mesh", "Mesh"), ("Switch", "Boolean Math.010", "Boolean"), ("True", "Group.003", "Wires"), )),
            "Switch.001": ("GeometryNodeSwitch", (544.94, -90.6), "Frame.001", (("False", "Closure Input", "Segment"), ("Switch", "Reroute.011", "Output"), ("True", "SP - Segment Iterator.003", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (243.09, -413.58), None, (("False", "Integer Math", "Value"), ("Switch", "Boolean Math.016", "Boolean"), )),
            "Viewer": ("GeometryNodeViewer", (621.04, -239.74), None, (("Output", "Switch.002", "Output"), )),
            "Warning": ("GeometryNodeWarning", (563.45, -108.91), "Frame.002", (("Show", "Sample Index.009", "Value"), )),
        }