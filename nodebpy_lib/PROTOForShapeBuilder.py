from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentSegmentIntersection import SPSegmentSegmentIntersection
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class PROTOForShapeBuilder(CustomGeometryGroup):
    _name = "PROTO for shape builder"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.nodegroup", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire = tree.inputs.geometry("Wire")
        segment_index = tree.inputs.integer("Segment index", 0)
        segment_count = tree.inputs.integer("Segment Count", 0)
        closed = tree.inputs.boolean("Closed", False)
        wire_1 = tree.inputs.geometry("Wire")
        segment_index_1 = tree.inputs.integer("Segment index", 0)
        segment_count_1 = tree.inputs.integer("Segment Count", 0, structure_type="SINGLE", force_non_field=True)
        closed_1 = tree.inputs.boolean("Closed", False)
        geometry = tree.outputs.geometry("Geometry")
        geometry_001 = tree.outputs.geometry("Geometry.001")
        geometry_002 = tree.outputs.geometry("Geometry.002")
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=segment_count).props(width=19.0)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(reroute).props(hide=True))
        geometry_1 = for_each.generated_items.geometry(name="Geometry")
        geometry_001_1 = for_each.generated_items.geometry(name="Geometry.001")
        geometry_002_1 = for_each.generated_items.geometry(name="Geometry.002")
        output_1 = for_each.generated_items.geometry(name="Output")
        sp_isolate_segment = SPIsolateSegment(Wire=wire, **{"Segment index": segment_index, "Segment Count": reroute, "Closed Wire": closed}, Segment=for_each.index).props(width=230.0)
        reroute_1 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        _sp_crop_segment = SPCropSegment(Input=reroute_2, **{"End 2": 0.0}).props(width=350.78)
        _reroute_3 = g.Reroute().props(label="Should output a list of open wires", width=19.0)
        _reroute_4 = g.Reroute().props(label="Each wire joins 2 poles", width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Fallback Resolution": 0, "Segment Count": segment_count, "On Closed Wire": closed}).props(width=210.0)
        with g.Frame():
            reroute_5 = g.Reroute(input=segment_count_1).props(width=19.0)
            for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(reroute_5).props(hide=True))
            t1 = for_each_1.main_items.float(name="t1")
            intersects_in_range = for_each_1.main_items.boolean(name="Intersects In Range")
            for_each_1.generated_items.geometry(name="Geometry")
            sp_isolate_segment_1 = SPIsolateSegment(Wire=wire_1, **{"Segment index": segment_index_1, "Segment Count": reroute_5, "Closed Wire": closed_1}, Segment=for_each_1.index).props(width=230.0)
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": sp_isolate_segment_1.o.segment, "Fallback Resolution": 0, "Segment Count": segment_count_1, "On Closed Wire": closed_1}).props(width=210.0)
            sp_segment_segment_intersection = SPSegmentSegmentIntersection(**{"Segment 1": reroute_1, "Segment 2": sp_isolate_segment_1.o.segment, "Segment Info 1": sp_segment_info, "Segment Info 2": sp_segment_info_1}).props(width=234.88)
            sp_segment_segment_intersection >> t1.input
            sp_segment_segment_intersection.o.intersects_in_range >> intersects_in_range.input
        attribute_statistic = g.AttributeStatistic.point.float(for_each_1.output, intersects_in_range.output, t1.output).props(hide_outputs=["Mean", "Median", "Range", "Standard Deviation", "Variance"])
        sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=reroute_2, **{"End 1": attribute_statistic.o.min}).props(width=288.59)
        sp_trim_range_bezier_segment_intern_1 = SPTrimRangeBezierSegmentIntern(Geometry=reroute_2, **{"End 1": attribute_statistic.o.max, "End 2": (1.0 - attribute_statistic.o.min).props(hide=True)}).props(width=288.59)
        sp_trim_range_bezier_segment_intern_2 = SPTrimRangeBezierSegmentIntern(Geometry=reroute_2, **{"End 2": (1.0 - attribute_statistic.o.max).props(hide=True)}).props(width=288.59)
        reroute_6 = g.Reroute(input=intersects_in_range.output).props(width=19.0)
        attribute_statistic_1 = (g.Reroute(input=for_each_1.output).props(width=19.0) >> g.AttributeStatistic.point.float(selection=reroute_6, attribute=reroute_6)).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        compare = g.Compare.integer.equal(attribute_statistic_1.o.sum, 0)
        (
            compare.o.result.switch.geometry(sp_trim_range_bezier_segment_intern_1)
            >> geometry_1.input
        )
        (
            compare.o.result.switch.geometry(sp_trim_range_bezier_segment_intern)
            >> geometry_001_1.input
        )
        (
            compare.o.result.switch.geometry(sp_trim_range_bezier_segment_intern_2)
            >> geometry_002_1.input
        )
        compare.o.result.switch.geometry(true=reroute_2) >> output_1.input

        geometry_1.output >> geometry
        geometry_001_1.output >> geometry_001
        geometry_002_1.output >> geometry_002
        output_1.output >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1116.91, -113.57), None, (("Attribute", "For Each Geometry Element Output", "t1"), ("Geometry", "For Each Geometry Element Output", "Geometry"), ("Selection", "For Each Geometry Element Output", "Intersects In Range"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (1125.78, -394.43), None, (("Attribute", "Reroute.002", "Output"), ("Geometry", "Reroute.001", "Output"), ("Selection", "Reroute.002", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (1305.82, -411.96), None, (("A", "Attribute Statistic.001", "Sum"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (237.63, -263.71), "Frame", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-1110.68, -102.75), None, (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1650.59, -97.43), "Frame", (("Intersects In Range", "Group.012", "Intersects In Range"), ("t1", "Group.012", "t1"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (2528.52, -133.63), None, (("Geometry", "Switch", "Output"), ("Geometry.001", "Switch.001", "Output"), ("Geometry.002", "Switch.002", "Output"), ("Output", "Switch.003", "Output"), )),
            "Frame": ("NodeFrame", (-844.97, -154.18), None, ()),
            "Group Input": ("NodeGroupInput", (-1926.15, -345.42), None, ()),
            "Group Output": ("NodeGroupOutput", (2805.98, -204.77), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Geometry.001", "For Each Geometry Element Output.001", "Geometry.001"), ("Geometry.002", "For Each Geometry Element Output.001", "Geometry.002"), ("Output", "For Each Geometry Element Output.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1696.73, 407.76), None, (("Input", "Reroute.003", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (419.89, -50.42), "Frame", (("Closed Wire", "Group Input", "Closed#1"), ("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Reroute.005", "Output"), ("Segment index", "Group Input", "Segment index#1"), ("Wire", "Group Input", "Wire#1"), )),
            "Group.012": ("GeometryNodeGroup", (1048.48, -140.98), "Frame", (("Segment 1", "Reroute", "Output"), ("Segment 2", "Group.009", "Segment"), ("Segment Info 1", "SP - Segment Info.001", "Segment Info"), ("Segment Info 2", "SP - Segment Info.002", "Segment Info"), )),
            "Group.013": ("GeometryNodeGroup", (1637.0, 61.56), None, (("End 1", "Attribute Statistic", "Max"), ("End 2", "Math.001", "Value"), ("Geometry", "Reroute.003", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (-808.07, 143.17), None, (("Closed Wire", "Group Input", "Closed"), ("Segment", "For Each Geometry Element Input.001", "Index"), ("Segment Count", "Reroute.004", "Output"), ("Segment index", "Group Input", "Segment index"), ("Wire", "Group Input", "Wire"), )),
            "Group.015": ("GeometryNodeGroup", (1637.0, -122.7), None, (("End 1", "Attribute Statistic", "Min"), ("Geometry", "Reroute.003", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (1637.0, -304.67), None, (("End 2", "Math.002", "Value"), ("Geometry", "Reroute.003", "Output"), )),
            "Math.001": ("ShaderNodeMath", (1306.69, -210.12), None, (("Value#1", "Attribute Statistic", "Min"), )),
            "Math.002": ("ShaderNodeMath", (1312.93, -246.55), None, (("Value#1", "Attribute Statistic", "Max"), )),
            "Points": ("GeometryNodePoints", (67.19, -327.5), "Frame", (("Count", "Reroute.005", "Output"), )),
            "Points.001": ("GeometryNodePoints", (-1311.21, -158.52), None, (("Count", "Reroute.004", "Output"), )),
            "Reroute": ("NodeReroute", (45.58, -37.15), None, (("Input", "Group.014", "Segment"), )),
            "Reroute.001": ("NodeReroute", (1046.8, -461.09), None, (("Input", "For Each Geometry Element Output", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (1041.17, -494.69), None, (("Input", "For Each Geometry Element Output", "Intersects In Range"), )),
            "Reroute.003": ("NodeReroute", (1479.0, -41.81), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (-1343.38, -241.95), None, (("Input", "Group Input", "Segment Count"), )),
            "Reroute.005": ("NodeReroute", (35.21, -256.9), "Frame", (("Input", "Group Input", "Segment Count#1"), )),
            "Reroute.006": ("NodeReroute", (371.25, 152.6), None, ()),
            "Reroute.007": ("NodeReroute", (368.49, 111.75), None, ()),
            "SP - Segment Info.001": ("GeometryNodeGroup", (-315.01, 41.61), None, (("On Closed Wire", "Group Input", "Closed"), ("Segment CP", "Group.014", "Segment"), ("Segment Count", "Group Input", "Segment Count"), )),
            "SP - Segment Info.002": ("GeometryNodeGroup", (724.48, -288.36), "Frame", (("On Closed Wire", "Group Input", "Closed#1"), ("Segment CP", "Group.009", "Segment"), ("Segment Count", "Group Input", "Segment Count#1"), )),
            "Switch": ("GeometryNodeSwitch", (2077.04, 72.42), None, (("False", "Group.013", "Geometry"), ("Switch", "Compare.002", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (2075.41, -82.41), None, (("False", "Group.015", "Geometry"), ("Switch", "Compare.002", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (2075.41, -246.2), None, (("False", "Group.016", "Geometry"), ("Switch", "Compare.002", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (2076.22, -405.93), None, (("Switch", "Compare.002", "Result"), ("True", "Reroute.003", "Output"), )),
        }