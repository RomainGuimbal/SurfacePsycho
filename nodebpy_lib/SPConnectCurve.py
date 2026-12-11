from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPContinuitiesBezierIntern import SPContinuitiesBezierIntern
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPNormalizedContinuousBezier import SPNormalizedContinuousBezier
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.SPWireInfo import SPWireInfo


class SPConnectCurve(CustomGeometryGroup):
    _name = "SP - Connect Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_connect_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", optional_label=True)
        target_segment = tree.inputs.integer("Target Segment", 0, structure_type="SINGLE", force_non_field=True)
        switch_end_target_segment = tree.inputs.boolean("Switch End Target Segment", False)
        switch_end = tree.inputs.boolean("Switch End", False, structure_type="SINGLE", force_non_field=True)
        continuity = tree.inputs.menu("Continuity", "G3", description="Level of continuity", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        tension = tree.inputs.float("Tension", 0.5, min_value=0.0, max_value=10.0, structure_type="SINGLE", force_non_field=True)
        portion = tree.inputs.float("Portion", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("skip cond"):
            compare = g.Compare(a=g.ObjectInfo(target).o.scale, b=(0.0, 0.0, 0.0), epsilon=0.001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
            boolean_math = (compare.o.result & g.BooleanMath.l_not().props(hide=True)).props(hide=True)
        menu_switch = g.MenuSwitch.integer(continuity, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4}).props(label="Continuity Level Menu", width=160.0, hide=True)
        with g.Frame("target geom"):
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(target).o.geometry}).props(width=295.62)
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=g.Reroute(input=target_segment).props(width=19.0)).props(width=250.51)
        reroute = g.Reroute(input=menu_switch.o.output).props(width=19.0)
        with g.Frame("Self geom"):
            curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry).props(hide=True)).props(hide=True)
            sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": geometry}).props(width=224.0)
            sp_wire_info = SPWireInfo(**{"Is Closed": sp_is_wire_closed}).props(width=256.48)
            sample_index = g.SampleIndex.point.integer(curve_to_mesh, sp_wire_info.o.segment_count).props(hide=True)
            with g.Frame("First or last segment"):
                reroute_1 = g.Reroute(input=switch_end).props(width=19.0)
                switch = reroute_1.o.output.switch.integer(true=(sample_index.o.value - 1).props(hide=True))
            sp_isolate_segment = SPIsolateSegment(Wire=curve_to_mesh, **{"Segment index": sp_wire_info.o.segment_index, "Segment Count": sample_index, "Closed Wire": sp_is_wire_closed}, Segment=switch).props(width=241.64)
            reroute_2 = g.Reroute(input=sp_isolate_segment.o.segment).props(label="Changed segment", width=19.0)
            domain_size = g.DomainSize(reroute_2).props(width=122.92, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = (reroute.o.output + 2 - domain_size.o.point_count).props(hide=True).max(0).props(hide=True)
            sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=reroute_2, Iterations=integer_math).props(width=315.98)
        with g.Frame("Adjust index"):
            domain_size_1 = g.DomainSize(geometry).props(width=122.92, hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            index = g.Index()
            reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            evaluate_at_index = sp_wire_info.o.segment_index.edge.at((index.o.index - 1).max(0)).props(hide=True)
            evaluate_at_index_1 = sp_wire_info.o.segment_index.edge.at((index.o.index + 1).min(domain_size_1.o.edge_count - 1)).props(hide=True)
            math_1 = g.Math.subtract(evaluate_at_index_1, sp_wire_info.o.segment_index).props(width=100.0, hide=True)
            _switch_1 = reroute_3.o.output.switch.integer(g.Reroute(input=evaluate_at_index).props(label="First", width=19.0), g.Reroute(input=evaluate_at_index_1).props(label="Last", width=19.0))
            _switch_2 = reroute_3.o.output.switch.boolean(g.Compare.integer.equal(evaluate_at_index, 1).props(label="=1", width=100.0, hide=True), math_1)
        reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
        with g.Frame("Normalize : Broken"):
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            sp_normalized_continuous_bezier = SPNormalizedContinuousBezier(**{"Control Geom": sp_isolate_segment_from_flat_list.o.segment}, Parameter=portion, **{"Continuity level": reroute_5}, Tension=1.0, **{"Segment Info": sp_isolate_segment_from_flat_list.o.segment_info}).props(width=220.0)
            switch_3 = g.Compare.integer.not_equal(reroute_5, 0).o.result.switch.geometry(sp_isolate_segment_from_flat_list.o.segment, sp_normalized_continuous_bezier).props(mute=True)
        sp_continuities_bezier_intern = SPContinuitiesBezierIntern(Geometry=sp_raise_degree_bezier_segment, **{"Target segment": switch_3, "Switch Target End": switch_end_target_segment, "Switch End": switch_end, "Continuity Level": reroute_4}, Tension=tension, Portion=portion).props(width=284.3)
        with g.Frame():
            store_named_attribute = (sp_continuities_bezier_intern >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.not_equal(g.VertexNeighbors().o.vertex_count, 1), name="Endpoints")).props(width=140.0)
            merge_by_distance = g.MergeByDistance(geometry=g.JoinGeometry((sp_isolate_segment.o.inverted, store_named_attribute)), distance=0.00001)
            boolean_math.switch.geometry(merge_by_distance, geometry) >> geometry_1
        g.Frame("Auto closest end + switches").props(width=198.67, height=63.47)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (372.28, -163.95), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (212.32, -312.96), "Frame.001", ()),
            "Compare": ("FunctionNodeCompare", (206.89, -143.36), "Frame.011", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.002": ("FunctionNodeCompare", (212.02, -36.29), "Frame.001", (("A", "Object Info.001", "Scale"), )),
            "Compare.003": ("FunctionNodeCompare", (844.66, -391.24), "Frame.004", (("A", "Evaluate at Index.003", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (130.14, -60.44), "Frame", (("A", "Reroute.002", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (358.03, -373.92), "Frame.003", (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1413.57, -338.69), "Frame.003", (("Geometry", "Reroute.023", "Output"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (43.7, -338.31), "Frame.004", (("Geometry", "Group Input", "Geometry"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (587.42, -233.44), "Frame.004", (("Index", "Integer Math.005", "Value"), ("Value", "Group.016", "Segment Index"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (594.94, -271.87), "Frame.004", (("Index", "Integer Math.006", "Value"), ("Value", "Group.016", "Segment Index"), )),
            "Frame": ("NodeFrame", (-668.85, -375.32), None, ()),
            "Frame.001": ("NodeFrame", (478.06, 1028.15), None, ()),
            "Frame.002": ("NodeFrame", (-1730.95, -316.26), None, ()),
            "Frame.003": ("NodeFrame", (-2361.71, 533.56), None, ()),
            "Frame.004": ("NodeFrame", (-2203.41, 1076.33), None, ()),
            "Frame.006": ("NodeFrame", (657.0, -269.88), "Frame.003", ()),
            "Frame.008": ("NodeFrame", (-1075.07, -40.2), None, ()),
            "Frame.011": ("NodeFrame", (409.24, 509.82), None, ()),
            "Group": ("GeometryNodeGroup", (106.58, -271.07), "Frame", (("Continuity level", "Reroute.002", "Output"), ("Control Geom", "Group.018", "Segment"), ("Parameter", "Group Input", "Portion"), ("Segment Info", "Group.018", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-2811.36, -19.69), None, ()),
            "Group Output": ("NodeGroupOutput", (1599.09, 480.77), None, (("Geometry", "Switch.002", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1620.97, -302.0), "Frame.003", (("Geometry", "Reroute.023", "Output"), ("Iterations", "Integer Math.011", "Value"), )),
            "Group.011": ("GeometryNodeGroup", (482.14, -5.66), None, (("Continuity Level", "Reroute.001", "Output"), ("Geometry", "Group.001", "Geometry"), ("Portion", "Group Input", "Portion"), ("Switch End", "Group Input", "Switch End"), ("Switch Target End", "Group Input", "Switch End Target Segment"), ("Target segment", "Switch", "Output"), ("Tension", "Group Input", "Tension"), )),
            "Group.012": ("GeometryNodeGroup", (1059.9, -56.05), "Frame.003", (("Closed Wire", "SP - Is Wire Closed", "Is Closed"), ("Segment", "Switch.010", "Output"), ("Segment Count", "Sample Index", "Value"), ("Segment index", "Group.016", "Segment Index"), ("Wire", "Curve to Mesh", "Mesh"), )),
            "Group.014": ("GeometryNodeGroup", (226.64, -76.03), "Frame.002", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.016": ("GeometryNodeGroup", (295.28, -103.19), "Frame.003", (("Is Closed", "SP - Is Wire Closed", "Is Closed"), )),
            "Group.018": ("GeometryNodeGroup", (567.81, -151.86), "Frame.002", (("Segment", "Reroute.018", "Output"), ("Wires", "Group.014", "Prepared Wires"), )),
            "Index.007": ("GeometryNodeInputIndex", (30.15, -122.05), "Frame.004", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (29.92, -149.75), "Frame.006", (("Value", "Sample Index", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (207.22, -323.18), "Frame.004", (("Value", "Domain Size.003", "Edge Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (205.79, -175.84), "Frame.004", (("Value", "Index.007", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (209.62, -36.16), "Frame.004", (("Value", "Index.007", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (381.54, -42.95), "Frame.004", (("Value", "Integer Math.004", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (380.86, -184.47), "Frame.004", (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (1243.15, -347.72), "Frame.003", (("Value", "Reroute", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (1417.79, -394.42), "Frame.003", (("Value", "Integer Math.007", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (1407.76, -436.06), "Frame.003", (("Value", "Integer Math.010", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (580.36, -72.27), "Frame.011", (("Geometry", "Group.012", "Inverted"), ("Geometry", "Store Named Attribute", "Geometry"), )),
            "Math.022": ("ShaderNodeMath", (846.01, -429.63), "Frame.004", (("Value", "Evaluate at Index.004", "Value"), ("Value#1", "Group.016", "Segment Index"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-1976.15, -181.77), None, (("Menu", "Group Input", "Continuity"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (738.41, -66.63), "Frame.011", (("Geometry", "Join Geometry", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (358.39, -418.93), "Frame.003", (("Mesh", "Group Input", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (47.64, -64.87), "Frame.002", (("Object", "Group Input", "Target"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (30.16, -68.02), "Frame.001", (("Object", "Group Input.002", "Target"), )),
            "Reroute": ("NodeReroute", (-1461.74, -167.63), None, (("Input", "Menu Switch", "Output"), )),
            "Reroute.001": ("NodeReroute", (-669.51, -171.36), None, (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.21, -170.01), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.017": ("NodeReroute", (138.69, -99.82), "Frame.006", (("Input", "Group Input", "Switch End"), )),
            "Reroute.018": ("NodeReroute", (35.21, -308.85), "Frame.002", (("Input", "Group Input", "Target Segment"), )),
            "Reroute.023": ("NodeReroute", (1366.12, -91.91), "Frame.003", (("Input", "Group.012", "Segment"), )),
            "Reroute.032": ("NodeReroute", (828.16, -252.44), "Frame.004", (("Input", "Evaluate at Index.004", "Value"), )),
            "Reroute.033": ("NodeReroute", (852.61, -281.06), "Frame.004", (("Input", "Reroute.017", "Output"), )),
            "Reroute.034": ("NodeReroute", (828.89, -224.29), "Frame.004", (("Input", "Evaluate at Index.003", "Value"), )),
            "SP - Is Wire Closed": ("GeometryNodeGroup", (30.35, -206.6), "Frame.003", (("Wire Control Geom", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (611.65, -193.21), "Frame.003", (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Group.016", "Segment Count"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (398.01, -158.69), "Frame.011", (("Geometry", "Group.011", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (516.23, -35.96), "Frame", (("False", "Group.018", "Segment"), ("Switch", "Compare.004", "Result"), ("True", "Group", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (936.57, -30.06), "Frame.011", (("False", "Merge by Distance", "Geometry"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Group Input.002", "Geometry"), )),
            "Switch.010": ("GeometryNodeSwitch", (200.64, -36.26), "Frame.006", (("Switch", "Reroute.017", "Output"), ("True", "Integer Math", "Value"), )),
            "Switch.011": ("GeometryNodeSwitch", (965.25, -124.16), "Frame.004", (("False", "Reroute.034", "Output"), ("Switch", "Reroute.033", "Output"), ("True", "Reroute.032", "Output"), )),
            "Switch.013": ("GeometryNodeSwitch", (967.07, -305.39), "Frame.004", (("False", "Compare.003", "Result"), ("Switch", "Reroute.033", "Output"), ("True", "Math.022", "Value"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (29.93, -217.74), "Frame.011", ()),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.002",
                "location": (237.11, 912.5),
                "parent": None,
                "links": [
                    ("Geometry", "Switch.002", "True"),
                    ("Target", "Object Info.001", "Object"),
                ],
            },
        ]