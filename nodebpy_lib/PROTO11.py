from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection
from nodebpy_lib.utils.SPCommonPointOf2Segments import SPCommonPointOf2Segments
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class PROTO11(CustomGeometryGroup):
    _name = "PROTO 11"
    _tree_properties = {"default_group_node_width": 110, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=259.48)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}).props(width=259.48)
        with g.Frame():
            duplicate_elements = sp_isolate_segment >> g.DuplicateElements.edge(amount=4)
            merge_by_distance = (
                duplicate_elements
                >> g.SetPosition(offset=g.VectorMath.multiply(duplicate_elements.o.duplicate_index, (0.53, 0.0, 0.0)).o.vector)
                >> g.MergeByDistance()
            )
            separate_geometry = g.SeparateGeometry.point(merge_by_distance, g.Compare.integer.equal(duplicate_elements.o.duplicate_index, 0))
            reroute = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
            separate_geometry_1 = g.SeparateGeometry.point(merge_by_distance, g.Compare.integer.equal(duplicate_elements.o.duplicate_index, 1))
            reroute_1 = g.Reroute(input=separate_geometry_1.o.selection).props(width=19.0)
            separate_geometry_2 = g.SeparateGeometry.point(merge_by_distance, g.Compare.integer.equal(duplicate_elements.o.duplicate_index, 2))
            sp_switch_curve_direction = SPSwitchCurveDirection(Geometry=separate_geometry_2.o.selection).props(width=262.71)
            separate_geometry_3 = g.SeparateGeometry.point(merge_by_distance, g.Compare.integer.equal(duplicate_elements.o.duplicate_index, 3))
            sp_switch_curve_direction_1 = SPSwitchCurveDirection(Geometry=separate_geometry_3.o.selection).props(width=262.71)
        with g.Frame():
            duplicate_elements_1 = g.DuplicateElements.edge(sp_isolate_segment.o.inverted, amount=4)
            merge_by_distance_1 = (
                duplicate_elements_1
                >> g.SetPosition(offset=g.VectorMath.multiply(duplicate_elements_1.o.duplicate_index, (0.53, 0.0, 0.0)).o.vector)
                >> g.MergeByDistance()
            )
            separate_geometry_4 = g.SeparateGeometry.point(merge_by_distance_1, g.Compare.integer.equal(duplicate_elements_1.o.duplicate_index, 0))
            reroute_2 = g.Reroute(input=g.Reroute(input=separate_geometry_4.o.selection).props(width=19.0).o.output).props(width=19.0)
            separate_geometry_5 = g.SeparateGeometry.point(merge_by_distance_1, g.Compare.integer.equal(duplicate_elements_1.o.duplicate_index, 1))
            reroute_3 = g.Reroute(input=SPSwitchCurveDirection(Geometry=separate_geometry_5.o.selection).props(width=262.71).o.geometry).props(width=19.0)
            separate_geometry_6 = g.SeparateGeometry.point(merge_by_distance_1, g.Compare.integer.equal(duplicate_elements_1.o.duplicate_index, 2))
            reroute_4 = g.Reroute(input=g.Reroute(input=separate_geometry_6.o.selection).props(width=19.0).o.output).props(width=19.0)
            separate_geometry_7 = g.SeparateGeometry.point(merge_by_distance_1, g.Compare.integer.equal(duplicate_elements_1.o.duplicate_index, 3))
            reroute_5 = g.Reroute(input=SPSwitchCurveDirection(Geometry=separate_geometry_7.o.selection).props(width=262.71).o.geometry).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        with g.Frame("Case 1"):
            position = g.Position()
            reroute_7 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            sp_common_point_of_2_segments = SPCommonPointOf2Segments(**{"Segment 1": reroute_7, "Segment 2": reroute_8}).props(width=262.71)
            sample_index = g.SampleIndex.point.vector(reroute_7, position, sp_common_point_of_2_segments.o.index_on_segment_1).props(hide=True)
            points = g.Points(position=sample_index, radius=0.02)
            sample_index_1 = g.SampleIndex.point.vector(reroute_8, position, sp_common_point_of_2_segments.o.index_on_segment_2).props(hide=True)
            points_1 = g.Points(position=sample_index_1, radius=0.02)
        reroute_9 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        with g.Frame():
            position_1 = g.Position()
            reroute_11 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            sp_common_point_of_2_segments_1 = SPCommonPointOf2Segments(**{"Segment 1": reroute_11, "Segment 2": reroute_12}).props(width=262.71)
            sample_index_2 = g.SampleIndex.point.vector(reroute_11, position_1, sp_common_point_of_2_segments_1.o.index_on_segment_1).props(hide=True)
            points_2 = g.Points(position=sample_index_2, radius=0.02)
            sample_index_3 = g.SampleIndex.point.vector(reroute_12, position_1, sp_common_point_of_2_segments_1.o.index_on_segment_2).props(hide=True)
            points_3 = g.Points(position=sample_index_3, radius=0.02)
        reroute_13 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        with g.Frame():
            position_2 = g.Position()
            reroute_16 = g.Reroute(input=sp_switch_curve_direction.o.geometry).props(width=19.0)
            reroute_17 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            sp_common_point_of_2_segments_2 = SPCommonPointOf2Segments(**{"Segment 1": reroute_16, "Segment 2": reroute_17}).props(width=262.71)
            sample_index_4 = g.SampleIndex.point.vector(reroute_16, position_2, sp_common_point_of_2_segments_2.o.index_on_segment_1).props(hide=True)
            points_4 = g.Points(position=sample_index_4, radius=0.02)
            sample_index_5 = g.SampleIndex.point.vector(reroute_17, position_2, sp_common_point_of_2_segments_2.o.index_on_segment_2).props(hide=True)
            points_5 = g.Points(position=sample_index_5, radius=0.02)
        reroute_18 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        with g.Frame():
            position_3 = g.Position()
            reroute_19 = g.Reroute(input=sp_switch_curve_direction_1.o.geometry).props(width=19.0)
            reroute_20 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
            sp_common_point_of_2_segments_3 = SPCommonPointOf2Segments(**{"Segment 1": reroute_19, "Segment 2": reroute_20}).props(width=262.71)
            sample_index_6 = g.SampleIndex.point.vector(reroute_19, position_3, sp_common_point_of_2_segments_3.o.index_on_segment_1).props(hide=True)
            points_6 = g.Points(position=sample_index_6, radius=0.02)
            sample_index_7 = g.SampleIndex.point.vector(reroute_20, position_3, sp_common_point_of_2_segments_3.o.index_on_segment_2).props(hide=True)
            points_7 = g.Points(position=sample_index_7, radius=0.02)
        reroute_21 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        with g.Frame():
            sp_curve_meshing = SPCurveMeshing(Geometry=g.MergeByDistance(g.JoinGeometry((reroute, reroute_9)))).props(width=262.71)
            sp_curve_meshing_1 = SPCurveMeshing(Geometry=g.MergeByDistance(g.JoinGeometry((reroute_1, reroute_13)))).props(width=262.71)
            sp_curve_meshing_2 = SPCurveMeshing(Geometry=g.MergeByDistance(g.JoinGeometry((sp_switch_curve_direction, reroute_14)))).props(width=262.71)
            sp_curve_meshing_3 = SPCurveMeshing(Geometry=g.MergeByDistance(g.JoinGeometry((sp_switch_curve_direction_1, reroute_21)))).props(width=262.71)
        join_geometry = g.JoinGeometry((sp_curve_meshing, sp_curve_meshing_1, sp_curve_meshing_2, sp_curve_meshing_3, points, points_1, points_2, points_3, points_4, points_5, points_6, points_7))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (774.67, -52.82), "Frame", (("A", "Duplicate Elements", "Duplicate Index"), )),
            "Compare.001": ("FunctionNodeCompare", (774.67, -209.09), "Frame", (("A", "Duplicate Elements", "Duplicate Index"), )),
            "Compare.002": ("FunctionNodeCompare", (774.67, -365.36), "Frame", (("A", "Duplicate Elements", "Duplicate Index"), )),
            "Compare.003": ("FunctionNodeCompare", (774.67, -521.09), "Frame", (("A", "Duplicate Elements", "Duplicate Index"), )),
            "Compare.004": ("FunctionNodeCompare", (783.87, -55.05), "Frame.001", (("A", "Duplicate Elements.001", "Duplicate Index"), )),
            "Compare.005": ("FunctionNodeCompare", (783.87, -209.77), "Frame.001", (("A", "Duplicate Elements.001", "Duplicate Index"), )),
            "Compare.006": ("FunctionNodeCompare", (783.87, -364.48), "Frame.001", (("A", "Duplicate Elements.001", "Duplicate Index"), )),
            "Compare.007": ("FunctionNodeCompare", (783.87, -519.2), "Frame.001", (("A", "Duplicate Elements.001", "Duplicate Index"), )),
            "Duplicate Elements": ("GeometryNodeDuplicateElements", (30.31, -102.12), "Frame", (("Geometry", "Group.007", "Segment"), )),
            "Duplicate Elements.001": ("GeometryNodeDuplicateElements", (30.01, -98.22), "Frame.001", (("Geometry", "Group.007", "Inverted"), )),
            "Frame": ("NodeFrame", (298.06, 394.82), None, ()),
            "Frame.001": ("NodeFrame", (220.24, -389.24), None, ()),
            "Frame.002": ("NodeFrame", (2510.95, 255.09), None, ()),
            "Frame.003": ("NodeFrame", (2505.78, -187.0), None, ()),
            "Frame.004": ("NodeFrame", (2530.79, -639.12), None, ()),
            "Frame.005": ("NodeFrame", (2528.11, -1070.06), None, ()),
            "Frame.006": ("NodeFrame", (2609.47, 1291.53), None, ()),
            "Group": ("GeometryNodeGroup", (122.72, -56.2), "Frame.002", (("Segment 1", "Reroute.005", "Output"), ("Segment 2", "Reroute.006", "Output"), )),
            "Group Input": ("NodeGroupInput", (-822.82, -337.75), None, ()),
            "Group Output": ("NodeGroupOutput", (3946.02, 268.77), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1204.19, -353.02), "Frame", (("Geometry", "Separate Geometry.003", "Selection"), )),
            "Group.002": ("GeometryNodeGroup", (1214.56, -519.32), "Frame", (("Geometry", "Separate Geometry.004", "Selection"), )),
            "Group.003": ("GeometryNodeGroup", (1207.65, -228.79), "Frame.001", (("Geometry", "Separate Geometry.006", "Selection"), )),
            "Group.004": ("GeometryNodeGroup", (1207.65, -556.55), "Frame.001", (("Geometry", "Separate Geometry.008", "Selection"), )),
            "Group.005": ("GeometryNodeGroup", (117.21, -50.07), "Frame.003", (("Segment 1", "Reroute.007", "Output"), ("Segment 2", "Reroute.009", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (-605.69, -212.16), None, (("Wire", "Group Input", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (-258.06, -177.47), None, (("Closed Wire", "Group.006", "Is Closed"), ("Segment Count", "Group.006", "Segment Count"), ("Segment index", "Group.006", "Segment Index"), ("Wire", "Group.006", "Wire"), )),
            "Group.008": ("GeometryNodeGroup", (386.11, -70.32), "Frame.006", (("Geometry", "Merge by Distance.002", "Geometry"), )),
            "Group.009": ("GeometryNodeGroup", (92.2, -50.1), "Frame.004", (("Segment 1", "Reroute.012", "Output"), ("Segment 2", "Reroute.013", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (94.88, -57.74), "Frame.005", (("Segment 1", "Reroute.010", "Output"), ("Segment 2", "Reroute.011", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (384.85, -277.56), "Frame.006", (("Geometry", "Merge by Distance.003", "Geometry"), )),
            "Group.012": ("GeometryNodeGroup", (382.68, -475.2), "Frame.006", (("Geometry", "Merge by Distance.004", "Geometry"), )),
            "Group.013": ("GeometryNodeGroup", (381.42, -682.44), "Frame.006", (("Geometry", "Merge by Distance.005", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3698.2, 221.88), None, (("Geometry", "Group.008", "Geometry"), ("Geometry", "Group.011", "Geometry"), ("Geometry", "Group.012", "Geometry"), ("Geometry", "Group.013", "Geometry"), ("Geometry", "Points", "Points"), ("Geometry", "Points.001", "Points"), ("Geometry", "Points.002", "Points"), ("Geometry", "Points.003", "Points"), ("Geometry", "Points.004", "Points"), ("Geometry", "Points.005", "Points"), ("Geometry", "Points.006", "Points"), ("Geometry", "Points.007", "Points"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (34.9, -175.92), "Frame.006", (("Geometry", "Reroute.004", "Output"), ("Geometry", "Reroute.019", "Output"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (33.64, -383.16), "Frame.006", (("Geometry", "Reroute.002", "Output"), ("Geometry", "Reroute.024", "Output"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (31.47, -580.8), "Frame.006", (("Geometry", "Group.001", "Geometry"), ("Geometry", "Reroute.021", "Output"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (30.21, -788.04), "Frame.006", (("Geometry", "Group.002", "Geometry"), ("Geometry", "Reroute.025", "Output"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (584.65, -180.71), "Frame", (("Geometry", "Set Position", "Geometry"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (580.89, -179.47), "Frame.001", (("Geometry", "Set Position.001", "Geometry"), )),
            "Merge by Distance.002": ("GeometryNodeMergeByDistance", (199.85, -162.87), "Frame.006", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Merge by Distance.003": ("GeometryNodeMergeByDistance", (198.6, -370.1), "Frame.006", (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Merge by Distance.004": ("GeometryNodeMergeByDistance", (196.42, -567.75), "Frame.006", (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Merge by Distance.005": ("GeometryNodeMergeByDistance", (195.17, -774.98), "Frame.006", (("Geometry", "Join Geometry.004", "Geometry"), )),
            "Points": ("GeometryNodePoints", (654.13, -82.12), "Frame.002", (("Position", "Sample Index", "Value"), )),
            "Points.001": ("GeometryNodePoints", (645.63, -75.12), "Frame.003", (("Position", "Sample Index.001", "Value"), )),
            "Points.002": ("GeometryNodePoints", (630.07, -76.64), "Frame.004", (("Position", "Sample Index.002", "Value"), )),
            "Points.003": ("GeometryNodePoints", (611.89, -49.94), "Frame.005", (("Position", "Sample Index.003", "Value"), )),
            "Points.004": ("GeometryNodePoints", (649.76, -221.12), "Frame.002", (("Position", "Sample Index.004", "Value"), )),
            "Points.005": ("GeometryNodePoints", (652.07, -224.08), "Frame.003", (("Position", "Sample Index.005", "Value"), )),
            "Points.006": ("GeometryNodePoints", (618.69, -201.34), "Frame.005", (("Position", "Sample Index.006", "Value"), )),
            "Points.007": ("GeometryNodePoints", (627.52, -215.28), "Frame.004", (("Position", "Sample Index.007", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (238.16, -328.37), "Frame.002", ()),
            "Position.001": ("GeometryNodeInputPosition", (160.68, -315.51), "Frame.003", ()),
            "Position.002": ("GeometryNodeInputPosition", (174.59, -309.27), "Frame.004", ()),
            "Position.003": ("GeometryNodeInputPosition", (176.03, -244.1), "Frame.005", ()),
            "Reroute.002": ("NodeReroute", (1462.66, -246.55), "Frame", (("Input", "Separate Geometry.002", "Selection"), )),
            "Reroute.003": ("NodeReroute", (1479.63, -97.47), "Frame.001", (("Input", "Separate Geometry.005", "Selection"), )),
            "Reroute.004": ("NodeReroute", (1462.66, -85.3), "Frame", (("Input", "Separate Geometry.001", "Selection"), )),
            "Reroute.005": ("NodeReroute", (35.21, -251.41), "Frame.002", (("Input", "Reroute.004", "Output"), )),
            "Reroute.006": ("NodeReroute", (44.32, -308.27), "Frame.002", (("Input", "Reroute.018", "Output"), )),
            "Reroute.007": ("NodeReroute", (35.21, -235.13), "Frame.003", (("Input", "Reroute.002", "Output"), )),
            "Reroute.008": ("NodeReroute", (1479.63, -436.36), "Frame.001", (("Input", "Separate Geometry.007", "Selection"), )),
            "Reroute.009": ("NodeReroute", (47.9, -267.02), "Frame.003", (("Input", "Reroute.020", "Output"), )),
            "Reroute.010": ("NodeReroute", (37.07, -228.9), "Frame.005", (("Input", "Group.002", "Geometry"), )),
            "Reroute.011": ("NodeReroute", (35.21, -258.95), "Frame.005", (("Input", "Reroute.022", "Output"), )),
            "Reroute.012": ("NodeReroute", (35.21, -235.93), "Frame.004", (("Input", "Group.001", "Geometry"), )),
            "Reroute.013": ("NodeReroute", (48.67, -278.09), "Frame.004", (("Input", "Reroute.023", "Output"), )),
            "Reroute.014": ("NodeReroute", (1614.38, -254.9), "Frame.001", (("Input", "Group.004", "Geometry"), )),
            "Reroute.015": ("NodeReroute", (1614.38, -223.62), "Frame.001", (("Input", "Reroute.008", "Output"), )),
            "Reroute.016": ("NodeReroute", (1614.38, -161.07), "Frame.001", (("Input", "Reroute.003", "Output"), )),
            "Reroute.017": ("NodeReroute", (1614.38, -192.35), "Frame.001", (("Input", "Group.003", "Geometry"), )),
            "Reroute.018": ("NodeReroute", (2381.14, -407.83), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.019": ("NodeReroute", (2468.41, 684.82), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.020": ("NodeReroute", (2381.14, -431.09), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.021": ("NodeReroute", (2485.44, 636.6), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.022": ("NodeReroute", (2381.14, -477.59), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.023": ("NodeReroute", (2381.14, -454.34), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.024": ("NodeReroute", (2476.92, 660.71), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.025": ("NodeReroute", (2493.96, 612.49), None, (("Input", "Reroute.014", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (446.86, -246.75), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Index", "Group", "Index on Segment 1"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (462.24, -222.39), "Frame.003", (("Geometry", "Reroute.007", "Output"), ("Index", "Group.005", "Index on Segment 1"), ("Value", "Position.001", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (438.13, -234.88), "Frame.004", (("Geometry", "Reroute.012", "Output"), ("Index", "Group.009", "Index on Segment 1"), ("Value", "Position.002", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (430.44, -198.11), "Frame.005", (("Geometry", "Reroute.010", "Output"), ("Index", "Group.010", "Index on Segment 1"), ("Value", "Position.003", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (450.99, -303.28), "Frame.002", (("Geometry", "Reroute.006", "Output"), ("Index", "Group", "Index on Segment 2"), ("Value", "Position", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (463.65, -277.25), "Frame.003", (("Geometry", "Reroute.009", "Output"), ("Index", "Group.005", "Index on Segment 2"), ("Value", "Position.001", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (434.12, -265.23), "Frame.005", (("Geometry", "Reroute.011", "Output"), ("Index", "Group.010", "Index on Segment 2"), ("Value", "Position.003", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (433.02, -291.01), "Frame.004", (("Geometry", "Reroute.013", "Output"), ("Index", "Group.009", "Index on Segment 2"), ("Value", "Position.002", "Position"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1021.05, -50.24), "Frame", (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (1021.05, -223.1), "Frame", (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (1021.05, -398.72), "Frame", (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Compare.002", "Result"), )),
            "Separate Geometry.004": ("GeometryNodeSeparateGeometry", (1021.05, -560.55), "Frame", (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Compare.003", "Result"), )),
            "Separate Geometry.005": ("GeometryNodeSeparateGeometry", (1024.28, -50.41), "Frame.001", (("Geometry", "Merge by Distance.001", "Geometry"), ("Selection", "Compare.004", "Result"), )),
            "Separate Geometry.006": ("GeometryNodeSeparateGeometry", (1027.96, -223.27), "Frame.001", (("Geometry", "Merge by Distance.001", "Geometry"), ("Selection", "Compare.005", "Result"), )),
            "Separate Geometry.007": ("GeometryNodeSeparateGeometry", (1033.48, -398.89), "Frame.001", (("Geometry", "Merge by Distance.001", "Geometry"), ("Selection", "Compare.006", "Result"), )),
            "Separate Geometry.008": ("GeometryNodeSeparateGeometry", (1036.23, -560.72), "Frame.001", (("Geometry", "Merge by Distance.001", "Geometry"), ("Selection", "Compare.007", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (415.03, -180.6), "Frame", (("Geometry", "Duplicate Elements", "Geometry"), ("Offset", "Vector Math", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (414.73, -176.7), "Frame.001", (("Geometry", "Duplicate Elements.001", "Geometry"), ("Offset", "Vector Math.001", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (225.44, -199.71), "Frame", (("Vector", "Duplicate Elements", "Duplicate Index"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (225.14, -195.81), "Frame.001", (("Vector", "Duplicate Elements.001", "Duplicate Index"), )),
        }