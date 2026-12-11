from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitSegment import SPFitSegment
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentType import SPSegmentType
from nodebpy_lib.utils.SPIsRational import SPIsRational
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPFitWire(CustomGeometryGroup):
    _name = "SP - Fit Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        sampled_wire = tree.inputs.geometry("Sampled Wire")
        control_point_count = tree.inputs.integer("Control Point Count", 3, min_value=2, max_value=1000)
        clamped = tree.inputs.boolean("Clamped", True)
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0)
        wire = tree.outputs.geometry("Wire")

        sp_prepare_wire = SPPrepareWire(Wire=sampled_wire).props(width=180.0)
        reroute = g.Reroute(input=control_point_count).props(width=19.0)
        reroute_1 = g.Reroute(input=auto_knot_method).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=sp_prepare_wire.o.is_closed).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=clamped).props(width=19.0).o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.integer(sp_prepare_wire, sp_prepare_wire.o.segment_count)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(sample_index).props(hide=True))
        geometry = for_each.generated_items.geometry(name="Geometry")
        reroute_4 = g.Reroute(input=sample_index.o.value).props(width=19.0)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": reroute_4, "Closed Wire": reroute_2}, Segment=for_each.index).props(width=239.13)
        reroute_5 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        sp_segment_type = SPSegmentType(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Count": reroute_6}, Clamped=reroute_3, **{"Closed Wire": reroute_2, "Is Rational": SPIsRational(Geometry=sp_isolate_segment.o.segment).props(width=180.0)}).props(width=226.91)
        sample_index_1 = g.SampleIndex.point.integer(reroute_5, g.NamedAttribute.integer("Type").o.attribute)
        boolean_math = g.Compare.integer.equal(sample_index_1, 2).o.result | g.Compare.integer.equal(sample_index_1, 3)
        store_named_attribute = g.StoreNamedAttribute.point.integer(g.MeshLine(reroute).props(hide=True), name="Degree", value=sp_segment_type.o.degree.min(25))
        sp_segment_info = SPSegmentInfo(**{"Segment CP": store_named_attribute, "Fallback Resolution": (reroute.o.output - 1).props(hide=True), "Segment Count": reroute_6}, Clamped=reroute_3, **{"On Closed Wire": reroute_2, "Auto Knot Method": reroute_1}).props(width=180.0)
        switch = boolean_math.switch.bundle(sp_segment_info, g.StoreBundleItem.integer(sp_segment_info, "Segment Type", sample_index_1))
        sp_fit_segment = SPFitSegment(**{"Segment Samples": g.Reroute(input=reroute_5.o.output).props(width=19.0), "Auto Knot Method": reroute_1, "Segment Info": switch}).props(width=200.0)
        sp_fit_segment >> geometry.input
        (
            g.StoreNamedAttribute.point.boolean(geometry.output, g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), "Endpoints", True).props(width=140.0)
            >> g.MergeByDistance(distance=0.00001)
            >> wire
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1121.24, -394.61), None, (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Compare": ("FunctionNodeCompare", (1829.52, -207.92), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.001": ("FunctionNodeCompare", (892.67, -406.02), None, (("A", "Sample Index", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (891.54, -555.75), None, (("A", "Sample Index", "Value"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-856.48, 47.36), None, (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1792.32, -10.42), None, (("Geometry", "Group.003", "Output"), )),
            "Group": ("GeometryNodeGroup", (-226.98, 127.13), None, (("Geometry", "Group.008", "Segment"), )),
            "Group Input": ("NodeGroupInput", (-2002.5, -204.74), None, ()),
            "Group Output": ("NodeGroupOutput", (2385.13, -72.07), None, (("Wire", "Merge by Distance", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (-1661.07, 127.18), None, (("Wire", "Group Input", "Sampled Wire"), )),
            "Group.003": ("GeometryNodeGroup", (1532.87, -24.19), None, (("Auto Knot Method", "Reroute.005", "Output"), ("Segment Info", "Switch", "Output"), ("Segment Samples", "Reroute.006", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (69.72, 206.27), None, (("Clamped", "Reroute.010", "Output"), ("Closed Wire", "Reroute.008", "Output"), ("Is Rational", "Group", "Is Rational"), ("Segment CP", "Group.008", "Segment"), ("Segment Count", "Reroute.007", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (-567.19, 299.45), None, (("Closed Wire", "Reroute.008", "Output"), ("Segment", "For Each Geometry Element Input.001", "Index"), ("Segment Count", "Reroute.001", "Output"), ("Segment index", "Group.002", "Segment Index"), ("Wire", "Group.002", "Wire"), )),
            "Group.012": ("GeometryNodeGroup", (765.28, 107.46), None, (("Auto Knot Method", "Reroute.005", "Output"), ("Clamped", "Reroute.010", "Output"), ("Fallback Resolution", "Integer Math.001", "Value"), ("On Closed Wire", "Reroute.008", "Output"), ("Segment CP", "Store Named Attribute.001", "Geometry"), ("Segment Count", "Reroute.007", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (363.52, 101.17), None, (("Value", "Group.004", "Degree"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (594.58, -74.34), None, (("Value", "Reroute.002", "Output"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2209.78, -50.77), None, (("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (360.29, 151.92), None, (("Count", "Reroute.002", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (470.22, -441.03), None, ()),
            "Points.001": ("GeometryNodePoints", (-1030.25, -47.18), None, (("Count", "Sample Index.003", "Value"), )),
            "Reroute": ("NodeReroute", (-1308.18, -209.09), None, (("Input", "Group.002", "Is Closed"), )),
            "Reroute.001": ("NodeReroute", (-714.93, 86.8), None, (("Input", "Sample Index.003", "Value"), )),
            "Reroute.002": ("NodeReroute", (224.09, -249.4), None, (("Input", "Group Input", "Control Point Count"), )),
            "Reroute.003": ("NodeReroute", (-685.21, -273.2), None, (("Input", "Group Input", "Clamped"), )),
            "Reroute.004": ("NodeReroute", (582.52, 258.32), None, (("Input", "Group.008", "Segment"), )),
            "Reroute.005": ("NodeReroute", (663.95, -271.29), None, (("Input", "Group Input", "Auto Knot Method"), )),
            "Reroute.006": ("NodeReroute", (965.27, 261.07), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.007": ("NodeReroute", (-109.76, -66.52), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.008": ("NodeReroute", (-661.93, -188.55), None, (("Input", "Reroute", "Output"), )),
            "Reroute.010": ("NodeReroute", (-631.14, -163.37), None, (("Input", "Reroute.003", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (663.74, -373.38), None, (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-1262.66, 20.72), None, (("Geometry", "Group.002", "Wire"), ("Value", "Group.002", "Segment Count"), )),
            "Store Bundle Item": ("NodeStoreBundleItem", (1114.29, -251.28), None, (("Bundle", "Group.012", "Segment Info"), ("Item", "Sample Index", "Value"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (537.32, 173.16), None, (("Geometry", "Mesh Line", "Mesh"), ("Value", "Integer Math", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (2027.53, -52.3), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Selection", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (1336.1, -195.63), None, (("False", "Group.012", "Segment Info"), ("Switch", "Boolean Math", "Boolean"), ("True", "Store Bundle Item", "Bundle"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (1650.27, -256.5), None, ()),
        }