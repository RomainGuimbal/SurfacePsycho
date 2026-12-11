from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReverseSegment import SPReverseSegment
from nodebpy_lib.SPSegmentIndexFlatList import SPSegmentIndexFlatList
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPWiresAttributesToWireAndSegmentAttributes import SPWiresAttributesToWireAndSegmentAttributes


class SPIsolateSegmentFromFlatList(CustomGeometryGroup):
    _name = "SP - Isolate Segment from Flat List"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_isolate_segment_from_flat_list", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wires = tree.inputs.geometry("Wires")
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        segment_1 = tree.outputs.geometry("Segment")
        inverted = tree.outputs.geometry("Inverted")
        point_indices_in_curve = tree.outputs.integer("Point Indices in Curve")
        wire_of_segment = tree.outputs.integer("Wire of Segment")
        segment_info = tree.outputs.bundle("Segment Info")

        sp_segment_index_flat_list = SPSegmentIndexFlatList(Wires=wires).props(width=200.0)
        capture = g.CaptureAttribute.point(geometry=sp_segment_index_flat_list.o.realized_wires)
        index = capture.items.integer(g.Index(), "Index")
        wire_index = capture.items.integer(sp_segment_index_flat_list.o.wire_index, "Wire Index")
        with g.Frame("Separate"):
            integer_math = segment % sp_segment_index_flat_list.o.total_segment_count
            compare = g.Compare.integer.equal(sp_segment_index_flat_list.o.segment_index, integer_math).props(hide=True)
            separate_geometry = (
                capture.o.geometry
                >> g.SeparateGeometry.edge(selection=compare)
            )
        reroute = g.Reroute(input=index.output).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_segment_index_flat_list.o.wires_instances).props(width=19.0)
        reroute_3 = g.Reroute(input=sp_segment_index_flat_list.o.segment_count).props(width=19.0)
        g.Reroute(input=separate_geometry.o.inverted).props(width=19.0) >> inverted
        sample_index = g.SampleIndex.point.integer(separate_geometry.o.selection, wire_index.output).props(hide=True)
        reroute_4 = g.Reroute(input=sample_index.o.value).props(label="Wire of segment", width=19.0)
        sp_wires_attributes_to_wire_and_segment_attributes = SPWiresAttributesToWireAndSegmentAttributes(**{"Wires Instances": reroute_2, "Is Closed": g.Reroute(input=sp_segment_index_flat_list.o.is_closed).props(width=19.0), "Segment Count": reroute_3, "Unclamped periodic": g.Reroute(input=sp_segment_index_flat_list.o.unclamped_periodic).props(width=19.0), "Wire of segment": reroute_4}).props(width=300.0)
        reroute_5 = g.Reroute(input=sp_wires_attributes_to_wire_and_segment_attributes.o.wire_segment_count).props(width=19.0)
        reroute_6 = g.Reroute(input=sp_wires_attributes_to_wire_and_segment_attributes.o.clamped).props(width=19.0)
        reroute_7 = g.Reroute(input=sp_wires_attributes_to_wire_and_segment_attributes.o.closed_wire).props(width=19.0)
        with g.Frame("Flip last segment (if several)"):
            reroute_8 = g.Reroute(input=sp_wires_attributes_to_wire_and_segment_attributes.o.wire_segment_count).props(width=19.0)
            sample_index_1 = g.SampleIndex.instance.integer(reroute_2, reroute_3.o.output.instance.trailing().props(hide=True), reroute_4).props(label="Passed segments", hide=True)
            compare_1 = g.Compare.integer.equal((reroute_8.o.output - 1).props(width=100.0, hide=True), (integer_math - sample_index_1).props(width=100.0, hide=True)).props(hide=True)
            boolean_math = ((compare_1.o.result & (reroute_8 > 1).props(hide=True)).props(hide=True) & reroute_7).props(hide=True)
        with g.Frame("Fix last segment issue"):
            reroute_9 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
            domain_size = g.DomainSize(reroute_9).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            get_attribute_names = g.GetAttributeNames(reroute_9)
            filter_list = g.FilterList.string(get_attribute_names, g.Compare.string.equal("Position", get_attribute_names))
            transfer_attributes = (
                ((g.MeshToCurve(reroute_9).props(hide=True) >> g.ReverseCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
                >> g.TransferAttributes(source=reroute_9, source_point_id=((g.Index().o.index - 1).props(hide=True) % domain_size.o.point_count).props(hide=True), attribute_names=filter_list.o.inverted)
            )
            switch = boolean_math.switch.geometry(reroute_9, transfer_attributes)
        with g.Frame():
            domain_size_1 = g.DomainSize(switch).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            evaluate_at_index = reroute_1.o.output.point.at(domain_size_1.o.point_count - 1 - g.Index())
        reroute_10 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=boolean_math).props(width=19.0)
        reroute_13 = g.Reroute(input=switch).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute_13, "Segment Count": reroute_5}, Clamped=reroute_6, **{"On Closed Wire": reroute_10}).props(hide=True)
        sp_reverse_segment = SPReverseSegment(Segment=reroute_13, **{"Segment Info": sp_segment_info}).props(width=160.0)
        switch_1 = reroute_11.o.output.switch.geometry(reroute_14, reroute_12.o.output.switch.geometry(reroute_14, sp_reverse_segment))
        (
            SPSegmentInfo(**{"Segment CP": switch_1, "Segment Count": reroute_5}, Clamped=reroute_6, **{"On Closed Wire": reroute_11})
            >> segment_info
        )
        (
            reroute_11.o.output.switch.integer(reroute, reroute_12.o.output.switch.integer(reroute_1, evaluate_at_index)).props(hide=True)
            >> point_indices_in_curve
        )

        switch_1 >> segment_1
        reroute_4 >> wire_of_segment

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (29.95, -85.47), "Frame.002", (("Value", "Reroute.023", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (816.3, -76.99), "Frame.002", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (813.98, -115.2), "Frame.002", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Reroute.017", "Output"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1432.57, -345.36), None, (("Geometry", "Group", "Realized Wires"), ("Index", "Index", "Index"), ("Wire Index", "Group", "Wire Index"), )),
            "Compare": ("FunctionNodeCompare", (290.53, -547.41), "Frame.004", (("B", "Get Attribute Names.001", "Names"), )),
            "Compare.002": ("FunctionNodeCompare", (213.73, -169.53), "Frame", (("A", "Group", "Segment Index"), ("B", "Integer Math.001", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (626.3, -75.7), "Frame.002", (("A", "Integer Math.003", "Value"), ("B", "Integer Math.006", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (626.3, -112.79), "Frame.002", (("A", "Reroute.004", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (81.1, -223.26), "Frame.004", (("Curve", "Reverse Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.34, -95.69), "Frame.001", (("Geometry", "Switch.001", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (272.86, -350.0), "Frame.004", (("Geometry", "Reroute.001", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (564.99, -30.07), "Frame.001", (("Index", "Integer Math.002", "Value"), ("Value", "Reroute.003", "Output"), )),
            "Filter List": ("GeometryNodeFilterList", (508.88, -430.24), "Frame.004", (("List", "Get Attribute Names.001", "Names"), ("Selection", "Compare", "Result"), )),
            "Frame": ("NodeFrame", (1276.94, -544.32), None, ()),
            "Frame.001": ("NodeFrame", (3690.53, -705.18), None, ()),
            "Frame.002": ("NodeFrame", (2311.94, -198.18), None, ()),
            "Frame.004": ("NodeFrame", (2534.33, -705.02), None, ()),
            "Get Attribute Names.001": ("GeometryNodeGetAttributeNames", (97.71, -495.3), "Frame.004", (("Geometry", "Reroute.001", "Output"), )),
            "Group": ("GeometryNodeGroup", (884.14, -81.1), None, (("Wires", "Group Input", "Wires"), )),
            "Group Input": ("NodeGroupInput", (579.43, -354.03), None, ()),
            "Group Output": ("NodeGroupOutput", (5533.84, -387.16), None, (("Inverted", "Reroute.008", "Output"), ("Point Indices in Curve", "Switch.004", "Output"), ("Segment", "Switch.002", "Output"), ("Segment Info", "SP - Reverse Segment.002", "Segment Info"), ("Wire of Segment", "Reroute.013", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (2235.82, 62.59), None, (("Is Closed", "Reroute.020", "Output"), ("Segment Count", "Reroute.023", "Output"), ("Unclamped periodic", "Reroute.022", "Output"), ("Wire of segment", "Reroute.013", "Output"), ("Wires Instances", "Reroute.021", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1260.63, -387.58), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (187.68, -248.85), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (267.08, -271.26), "Frame.004", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (190.17, -108.4), "Frame.001", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.2, -165.77), "Frame", (("Value", "Group Input", "Segment"), ("Value#1", "Group", "Total Segment Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (374.83, -130.98), "Frame.001", (("Value", "Integer Math", "Value"), ("Value#1", "Index.001", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (482.33, -39.81), "Frame.002", (("Value", "Reroute.004", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (454.0, -312.66), "Frame.004", (("Value", "Index.002", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (456.6, -355.09), "Frame.004", (("Value", "Integer Math.004", "Value"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (482.33, -77.57), "Frame.002", (("Value", "Integer Math.001", "Value"), ("Value#1", "Sample Index.006", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (72.73, -120.87), "Frame.004", (("Mesh", "Reroute.001", "Output"), )),
            "Reroute": ("NodeReroute", (3906.9, -437.19), None, (("Input", "Capture Attribute", "Index"), )),
            "Reroute.001": ("NodeReroute", (35.21, -41.06), "Frame.004", (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.002": ("NodeReroute", (4325.61, -234.58), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.003": ("NodeReroute", (4093.64, -625.76), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (435.29, -123.48), "Frame.002", (("Input", "Group.001", "Wire Segment Count"), )),
            "Reroute.005": ("NodeReroute", (4455.11, -276.01), None, (("Input", "Boolean Math.002", "Boolean"), )),
            "Reroute.006": ("NodeReroute", (3988.08, -232.3), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.007": ("NodeReroute", (3636.29, 16.49), None, (("Input", "Group.001", "Wire Segment Count"), )),
            "Reroute.008": ("NodeReroute", (5218.47, -674.38), None, (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.012": ("NodeReroute", (4630.25, -37.48), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.013": ("NodeReroute", (2055.96, -480.57), None, (("Input", "Sample Index.002", "Value"), )),
            "Reroute.014": ("NodeReroute", (3637.41, -4.99), None, (("Input", "Group.001", "Clamped"), )),
            "Reroute.015": ("NodeReroute", (3638.53, -26.46), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.017": ("NodeReroute", (2987.26, -21.59), None, (("Input", "Group.001", "Closed Wire"), )),
            "Reroute.020": ("NodeReroute", (1938.16, -209.39), None, (("Input", "Group", "Is Closed"), )),
            "Reroute.021": ("NodeReroute", (1938.79, -183.9), None, (("Input", "Group", "Wires Instances"), )),
            "Reroute.022": ("NodeReroute", (1934.53, -256.8), None, (("Input", "Group", "Unclamped periodic"), )),
            "Reroute.023": ("NodeReroute", (1936.45, -235.64), None, (("Input", "Group", "Segment Count"), )),
            "Reverse Curve": ("GeometryNodeReverseCurve", (76.76, -165.82), "Frame.004", (("Curve", "Mesh to Curve", "Curve"), )),
            "SP - Reverse Segment": ("GeometryNodeGroup", (4214.74, -306.54), None, (("Segment", "Reroute.006", "Output"), ("Segment Info", "SP - Reverse Segment.001", "Segment Info"), )),
            "SP - Reverse Segment.001": ("GeometryNodeGroup", (4024.04, -380.99), None, (("Clamped", "Reroute.014", "Output"), ("On Closed Wire", "Reroute.015", "Output"), ("Segment CP", "Reroute.006", "Output"), ("Segment Count", "Reroute.007", "Output"), )),
            "SP - Reverse Segment.002": ("GeometryNodeGroup", (4960.87, 193.68), None, (("Clamped", "Reroute.014", "Output"), ("On Closed Wire", "Reroute.012", "Output"), ("Segment CP", "Switch.002", "Output"), ("Segment Count", "Reroute.007", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1861.24, -469.87), None, (("Geometry", "Separate Geometry", "Selection"), ("Value", "Capture Attribute", "Wire Index"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (210.61, -81.47), "Frame.002", (("Geometry", "Reroute.021", "Output"), ("Index", "Reroute.013", "Output"), ("Value", "Accumulate Field", "Trailing"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (383.91, -55.88), "Frame", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Compare.002", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (4508.62, -517.5), None, (("False", "Reroute.003", "Output"), ("Switch", "Reroute.005", "Output"), ("True", "Evaluate at Index", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (884.78, -85.32), "Frame.004", (("False", "Reroute.001", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Transfer Attributes", "Target"), )),
            "Switch.002": ("GeometryNodeSwitch", (4725.76, -130.24), None, (("False", "Reroute.002", "Output"), ("Switch", "Reroute.012", "Output"), ("True", "Switch.003", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (4499.3, -243.52), None, (("False", "Reroute.002", "Output"), ("Switch", "Reroute.005", "Output"), ("True", "SP - Reverse Segment", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (4752.43, -434.86), None, (("False", "Reroute", "Output"), ("Switch", "Reroute.012", "Output"), ("True", "Switch", "Output"), )),
            "Transfer Attributes": ("GeometryNodeTransferAttributes", (695.25, -218.38), "Frame.004", (("Attribute Names", "Filter List", "Inverted"), ("Source", "Reroute.001", "Output"), ("Source Point ID", "Integer Math.005", "Value"), ("Target", "Curve to Mesh", "Mesh"), )),
        }