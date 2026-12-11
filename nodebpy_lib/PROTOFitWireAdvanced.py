from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitSegment import SPFitSegment
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentType import SPSegmentType
from nodebpy_lib.utils.SPIsRational import SPIsRational
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.math_utils.SPSignedDistanceFrom2dLine import SPSignedDistanceFrom2dLine


class PROTOFitWireAdvanced(CustomGeometryGroup):
    _name = "PROTO Fit Wire Advanced"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_fit_wire_advanced_wip", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        parametrization = tree.inputs.menu("Parametrization", "Chord-length", optional_label=True)
        degree = tree.inputs.integer("Degree", 3, min_value=1, max_value=16)
        interpolate_fit = tree.inputs.boolean("Interpolate/Fit", False, structure_type="SINGLE", force_non_field=True)
        cp_count = tree.inputs.integer("CP Count", 0, min_value=0)
        auto_close = tree.inputs.boolean("Auto Close", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_prepare_wire = SPPrepareWire(Wire=geometry, **{"Auto Close": auto_close}).props(width=206.06)
        menu_switch = g.MenuSwitch.integer(parametrization, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3})
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire.o.segment_count).props(hide=True))
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        reroute = g.Reroute(input=degree).props(width=19.0)
        reroute_1 = g.Reroute(input=sp_prepare_wire.o.segment_count).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_prepare_wire.o.is_closed).props(width=19.0)
        reroute_3 = g.Reroute(input=sp_prepare_wire.o.clamped).props(width=19.0)
        reroute_4 = g.Reroute(input=g.Reroute(input=menu_switch.o.output).props(width=19.0).o.output).props(width=19.0)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=for_each.index).props(width=230.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed, "Auto Knot Method": menu_switch.o.output}).props(width=180.0)
        reroute_5 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        sp_segment_type = SPSegmentType(**{"Segment CP": reroute_5, "Segment Count": reroute_1}, Clamped=reroute_3, **{"Closed Wire": reroute_2, "Is Rational": SPIsRational(Geometry=reroute_5).props(width=180.0)}).props(width=226.91)
        separate_bundle = g.SeparateBundle(sp_segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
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
        with g.Frame("Strait lines"):
            position = g.Position()
            reroute_6 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_6, position)
            sample_index_1 = g.SampleIndex.point.vector(reroute_6, position, (point_count.output - 1).props(hide=True))
            mesh_line = g.MeshLine.end_points(2, sample_index, sample_index_1)
            sp_signed_distance_from_2d_line = SPSignedDistanceFrom2dLine(**{"Line Point 1": sample_index, "Line point 2": sample_index_1}, Point=position)
            attribute_statistic = g.AttributeStatistic.point.float(reroute_6, attribute=sp_signed_distance_from_2d_line)
            vector_math = sample_index.o.value.distance(sample_index_1)
            with g.Frame("Not too far from 0"):
                compare = attribute_statistic.o.standard_deviation * 2.0 / vector_math < g.Math.divide(1.0, 10.0)
            with g.Frame("Deviations from each side compensate"):
                compare_1 = abs(attribute_statistic.o.sum / vector_math) < 0.1
            boolean_math = compare_1 & compare
        integer_math = g.Reroute(input=cp_count).props(width=19.0).o.output.min(point_count.output).props(hide=True)
        _integer_math_1 = reroute.o.output.min((point_count.output - 1).props(hide=True)).props(hide=True)
        reroute_7 = g.Reroute(input=point_count.output).props(width=19.0)
        store_named_attribute = g.StoreNamedAttribute.point.integer(sp_isolate_segment.o.segment, name="Degree", value=reroute).props(width=140.0)
        sp_interpolate_segment = SPInterpolateSegment(CP=store_named_attribute, **{"Segment Info": sp_segment_info, "Parametrization Method": menu_switch.o.output}).props(width=217.19)
        store_named_attribute_1 = g.StoreNamedAttribute.point.integer(g.MeshLine(reroute_7).props(hide=True), name="Degree", value=sp_segment_type.o.degree.min(25))
        sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": store_named_attribute_1, "Fallback Resolution": (reroute_7.o.output - 1).props(hide=True), "Segment Count": reroute_1}, Clamped=reroute_3, **{"On Closed Wire": reroute_2, "Auto Knot Method": reroute_4}).props(width=180.0)
        sp_fit_segment = SPFitSegment(**{"Segment Samples": g.Reroute(input=reroute_5.o.output).props(width=19.0), "Auto Knot Method": reroute_4, "Segment Info": sp_segment_info_1}).props(width=200.0)
        with g.Frame("Pin ends"):
            index = g.Index()
            switch = g.Compare.integer.equal(index, 0).props(hide=True).o.result.switch.vector(g.Position(), sample_index)
            switch_1 = g.Compare.integer.equal(index, (integer_math - 1).props(hide=True)).o.result.switch.vector(switch, sample_index_1)
            set_position = sp_fit_segment >> g.SetPosition(position=switch_1)
        switch_2 = g.Switch.geometry(True, interpolate_fit.switch.geometry(sp_interpolate_segment, set_position), sp_isolate_segment.o.segment)
        boolean_math.switch.geometry(switch_2, mesh_line) >> geometry_2.input
        (
            g.StoreNamedAttribute.point.boolean(geometry_2.output, name="Endpoints", value=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1)).props(width=140.0)
            >> g.MergeByDistance(distance=0.000001)
            >> geometry_1
        )
        viewer = g.Viewer(1)
        viewer.items.geometry(name="Geometry")
        viewer.items.integer(name="Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (670.93, -52.98), "Frame.002", (("Attribute", "SP - Fit Wire.001", "Signed distance"), ("Geometry", "Reroute", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (1596.1, -147.89), "Frame.002", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Compare": ("FunctionNodeCompare", (3595.02, -580.37), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.001": ("FunctionNodeCompare", (387.52, -36.01), "Frame.003", (("A", "Math.004", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (210.08, -43.46), "Frame", (("A", "Index", "Index"), )),
            "Compare.003": ("FunctionNodeCompare", (403.35, -207.71), "Frame", (("A", "Index", "Index"), ("B", "Integer Math.001", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (358.54, -52.75), "Frame.004", (("A", "Math.003", "Value"), ("B", "Math.001", "Value"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-193.35, -426.18), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (3665.21, -364.51), None, (("Geometry", "Switch.001", "Output"), )),
            "Frame": ("NodeFrame", (1842.35, 49.27), None, ()),
            "Frame.002": ("NodeFrame", (924.35, -532.52), None, ()),
            "Frame.003": ("NodeFrame", (864.0, -36.04), "Frame.002", ()),
            "Frame.004": ("NodeFrame", (959.29, -304.98), "Frame.002", ()),
            "Group": ("GeometryNodeGroup", (575.46, -121.94), None, (("Auto Knot Method", "Menu Switch.001", "Output"), ("Clamped", "Group.002", "Clamped"), ("On Closed Wire", "Group.002", "Is Closed"), ("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Count", "Group.002", "Segment Count"), )),
            "Group Input": ("NodeGroupInput", (-845.93, 241.11), None, ()),
            "Group Output": ("NodeGroupOutput", (4254.28, -382.13), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (995.6, 800.24), None, (("Geometry", "Reroute.015", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-632.58, -117.17), None, (("Auto Close", "Group Input", "Auto Close"), ("Wire", "Group Input", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (1631.15, 385.15), None, (("CP", "Store Named Attribute", "Geometry"), ("Parametrization Method", "Menu Switch.001", "Output"), ("Segment Info", "Group", "Segment Info"), )),
            "Group.007": ("GeometryNodeGroup", (2327.0, 685.6), None, (("Auto Knot Method", "Reroute.014", "Output"), ("Segment Info", "Group.012", "Segment Info"), ("Segment Samples", "Reroute.007", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (1293.61, 916.07), None, (("Clamped", "Reroute.019", "Output"), ("Closed Wire", "Reroute.017", "Output"), ("Is Rational", "Group.001", "Is Rational"), ("Segment CP", "Reroute.015", "Output"), ("Segment Count", "Reroute.011", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (1989.16, 817.25), None, (("Auto Knot Method", "Reroute.014", "Output"), ("Clamped", "Reroute.019", "Output"), ("Fallback Resolution", "Integer Math.006", "Value"), ("On Closed Wire", "Reroute.017", "Output"), ("Segment CP", "Store Named Attribute.002", "Geometry"), ("Segment Count", "Reroute.011", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (29.94, -77.22), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (33.04, -435.8), "Frame.002", (("Value", "Separate Bundle.001", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (207.3, -89.82), "Frame", (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1497.92, 33.24), None, (("Value", "Reroute.003", "Output"), ("Value#1", "Separate Bundle.001", "Point Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1298.2, 42.93), None, (("Value", "Separate Bundle.001", "Point Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1496.26, 68.58), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (1594.57, 790.18), None, (("Value", "Group.009", "Degree"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (1818.47, 635.45), None, (("Value", "Reroute.006", "Output"), )),
            "Math": ("ShaderNodeMath", (30.42, -35.96), "Frame.004", (("Value", "Attribute Statistic", "Standard Deviation"), )),
            "Math.001": ("ShaderNodeMath", (182.55, -218.34), "Frame.004", ()),
            "Math.002": ("ShaderNodeMath", (29.99, -45.08), "Frame.003", (("Value", "Attribute Statistic", "Sum"), ("Value#1", "Vector Math", "Value"), )),
            "Math.003": ("ShaderNodeMath", (195.95, -61.69), "Frame.004", (("Value", "Math", "Value"), ("Value#1", "Vector Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (206.44, -53.54), "Frame.003", (("Value", "Math.002", "Value"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-87.44, 530.18), None, (("Menu", "Group Input", "Parametrization"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (4037.6, -362.76), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (1840.28, -206.74), "Frame.002", (("Offset", "Sample Index.001", "Value"), ("Start Location", "Sample Index", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (1591.34, 840.94), None, (("Count", "Reroute.006", "Output"), )),
            "Points": ("GeometryNodePoints", (-362.06, -486.01), None, (("Count", "Group.002", "Segment Count"), )),
            "Position": ("GeometryNodeInputPosition", (30.05, -330.83), "Frame.002", ()),
            "Position.001": ("GeometryNodeInputPosition", (41.07, -157.64), "Frame", ()),
            "Reroute": ("NodeReroute", (149.75, -147.9), "Frame.002", (("Input", "SP - Isolate segment", "Segment"), )),
            "Reroute.002": ("NodeReroute", (1282.04, 122.29), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.003": ("NodeReroute", (1282.04, 86.98), None, (("Input", "Group Input", "CP Count"), )),
            "Reroute.006": ("NodeReroute", (1521.88, 626.44), None, (("Input", "Separate Bundle.001", "Point Count"), )),
            "Reroute.007": ("NodeReroute", (2161.03, 963.82), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.011": ("NodeReroute", (1107.57, 644.59), None, (("Input", "Group.002", "Segment Count"), )),
            "Reroute.014": ("NodeReroute", (1887.84, 438.51), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.015": ("NodeReroute", (949.95, 944.2), None, (("Input", "SP - Isolate segment", "Segment"), )),
            "Reroute.017": ("NodeReroute", (1080.04, 581.91), None, (("Input", "Group.002", "Is Closed"), )),
            "Reroute.019": ("NodeReroute", (1082.79, 603.66), None, (("Input", "Group.002", "Clamped"), )),
            "Reroute.020": ("NodeReroute", (835.27, 445.81), None, (("Input", "Menu Switch.001", "Output"), )),
            "SP - Fit Wire.001": ("GeometryNodeGroup", (475.64, -290.34), "Frame.002", (("Line Point 1", "Sample Index", "Value"), ("Line point 2", "Sample Index.001", "Value"), ("Point", "Position", "Position"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (65.23, -341.76), None, (("Closed Wire", "Group.002", "Is Closed"), ("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Group.002", "Segment Count"), ("Segment index", "Group.002", "Segment Index"), ("Wire", "Group.002", "Wire"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (270.17, -111.09), "Frame.002", (("Geometry", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (250.9, -344.98), "Frame.002", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (796.96, -178.11), None, (("Bundle", "Group", "Segment Info"), )),
            "Set Position": ("GeometryNodeSetPosition", (802.36, -79.22), "Frame", (("Geometry", "Group.007", "Output"), ("Position", "Switch.002", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1412.17, 376.49), None, (("Geometry", "SP - Isolate segment", "Segment"), ("Value", "Reroute.002", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (3847.74, -355.39), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Value", "Compare", "Result"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1768.37, 862.17), None, (("Geometry", "Mesh Line.001", "Mesh"), ("Value", "Integer Math.005", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (421.14, -36.21), "Frame", (("False", "Position.001", "Position"), ("Switch", "Compare.002", "Result"), ("True", "Sample Index", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (3417.62, -453.35), None, (("False", "Switch.003", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Mesh Line", "Mesh"), )),
            "Switch.002": ("GeometryNodeSwitch", (602.49, -208.8), "Frame", (("False", "Switch", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Sample Index.001", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (3215.81, -284.05), None, (("False", "Switch.004", "Output"), ("True", "SP - Isolate segment", "Segment"), )),
            "Switch.004": ("GeometryNodeSwitch", (2992.02, 157.13), None, (("False", "Group.006", "Output"), ("Switch", "Group Input", "Interpolate/Fit"), ("True", "Set Position", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (478.47, -441.79), "Frame.002", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (3359.99, -666.36), None, ()),
            "Viewer": ("GeometryNodeViewer", (-305.99, -23.86), None, ()),
        }