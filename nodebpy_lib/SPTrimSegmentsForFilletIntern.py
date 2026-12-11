from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropAtDistanceFromPoint import SPCropAtDistanceFromPoint
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection


class SPTrimSegmentsForFilletIntern(CustomGeometryGroup):
    _name = "SP - Trim Segments For Fillet [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_trim_segments_for_fillet_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_index = tree.inputs.integer("Segment Index", 0, hide_value=True)
        closed_wire = tree.inputs.boolean("Closed Wire", False)
        bundle = tree.inputs.bundle("Bundle")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry", description="The original input geometry with potentially new attributes that are output by the zone")
        segment_type = tree.outputs.integer("Segment Type", description="Attribute on the geometry above")
        instances = tree.outputs.geometry("Instances", description="Result of joining generated geometries from each iteration")

        _index = g.Index()
        reroute = g.Reroute(input=closed_wire).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(bundle)
        wire = separate_bundle.items.geometry("Wire")
        point_count = separate_bundle.items.integer("Point Count")
        cp_length = separate_bundle.items.float("CP Length")
        method = separate_bundle.items.integer("Method")
        segment_count = separate_bundle.items.integer("Segment Count")
        fillet = separate_bundle.items.float("Fillet")
        continuity_level = separate_bundle.items.integer("Continuity Level")
        influence = separate_bundle.items.float("Influence")
        skip_influence_0 = separate_bundle.items.boolean("Skip Influence 0")
        reroute_2 = g.Reroute(input=method.output).props(width=19.0)
        reroute_3 = g.Reroute(input=fillet.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=influence.output).props(width=19.0)
        reroute_6 = g.Reroute(input=cp_length.output).props(width=19.0)
        reroute_7 = g.Reroute(input=skip_influence_0.output).props(width=19.0)
        reroute_8 = g.Reroute(input=point_count.output).props(width=19.0)
        reroute_9 = g.Reroute(input=segment_count.output).props(width=19.0)
        reroute_10 = g.Reroute(input=wire.output).props(width=19.0)
        for_each = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.edge(reroute_10, group_id=segment_index).o.instances)
        segment_type_1 = for_each.main_items.integer(name="Segment Type")
        instances_1 = for_each.generated_items.geometry(name="Instances")
        with g.Frame():
            compare = g.Compare.integer.equal(for_each.index, (reroute_9.o.output - 1).props(width=100.0, hide=True))
            realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)
            switch = (compare.o.result & reroute).props(hide=True).switch.geometry(realize_instances, SPSwitchCurveDirection(Geometry=realize_instances).props(width=209.6))
        reroute_11 = g.Reroute(input=for_each.input.o.element).props(width=19.0)
        reroute_12 = g.Reroute(input=switch).props(width=19.0)
        with g.Frame():
            mesh_line = g.MeshLine(1).props(width=100.0, hide=True)
            position = g.Position()
            reroute_13 = g.Reroute(input=iterations).props(width=19.0)
            reroute_14 = g.Reroute(input=tolerence_exponent).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute_16, "Fallback Resolution": 0, "Segment Count": g.Reroute(input=segment_count.output).props(width=19.0), "On Closed Wire": g.Reroute(input=reroute_1.o.output).props(width=19.0)}).props(width=210.0)
            sp_crop_at_distance_from_point = SPCropAtDistanceFromPoint(**{"Parameter Support": mesh_line}, Iterations=reroute_13, **{"Tolerence Exponent": reroute_14, "Initial Guess": 0.05}, Origin=g.SampleIndex.point.vector(reroute_16, position).props(hide=True), **{"Distance from Origin": reroute_15}, CP=reroute_16, **{"Segment Info": sp_segment_info}).props(width=283.83)
            sample_index = g.SampleIndex.point.vector(reroute_16, position, g.DomainSize(reroute_16).props(hide=True).o.edge_count).props(hide=True)
            sp_crop_at_distance_from_point_1 = SPCropAtDistanceFromPoint(**{"Parameter Support": mesh_line}, Iterations=reroute_13, **{"Tolerence Exponent": reroute_14, "Initial Guess": 0.95}, Origin=sample_index, **{"Distance from Origin": reroute_15}, CP=reroute_16, **{"Segment Info": sp_segment_info}).props(width=283.83)
            sample_index_1 = (
                sp_crop_at_distance_from_point
                >> g.SampleIndex.point.float(value=sp_crop_at_distance_from_point.o.parameter)
            )
            sample_index_2 = (
                sp_crop_at_distance_from_point_1
                >> g.SampleIndex.point.float(value=sp_crop_at_distance_from_point_1.o.parameter)
            )
            math_1 = (1.0 - sample_index_2).props(hide=True)
        with g.Frame():
            reroute_17 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            reroute_18 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            reroute_20 = g.Reroute(input=for_each.index).props(width=19.0)
            sample_index_3 = g.SampleIndex.point.float(reroute_19, reroute_17, ((reroute_20.o.output + 1).props(hide=True) % reroute_8).props(hide=True))
            sample_index_4 = g.SampleIndex.point.float(reroute_12, reroute_6).props(hide=True)
            math_2 = (reroute_4.o.output / sample_index_4).props(hide=True)
            switch_1 = reroute_18.o.output.switch.float(g.SampleIndex.point.float(reroute_19, reroute_17, reroute_20), 1.0)
            math_3 = (switch_1 * g.IndexSwitch.float(reroute_2, (reroute_4, math_2, sample_index_1)).props(width=216.65)).props(hide=True)
            math_4 = (1.0 - math_3).props(hide=True)
            math_5 = (reroute_18.o.output.switch.float(sample_index_3, 1.0) * g.IndexSwitch.float(reroute_2, (reroute_4, math_2, math_1)).props(width=216.65)).props(hide=True)
            math_6 = (1.0 - math_5).props(hide=True)
        with g.Frame():
            reroute_21 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": reroute_21, "Fallback Resolution": 0, "Segment Count": reroute_9, "On Closed Wire": reroute_1}).props(width=200.75)
            separate_bundle_1 = g.SeparateBundle(sp_segment_info_1)
            separate_bundle_1.items.string("Type", structure_type="SINGLE")
            segment_type_2 = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle_1.items.float("Knot", structure_type="FIELD")
            separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
            sp_crop_segment = SPCropSegment(Input=reroute_21, **{"End 1": math_4, "End 2": math_6, "Segment Info": sp_segment_info_1}).props(width=218.76)
            geometry_to_instance = g.GeometryToInstance(sp_crop_segment)
        with g.Frame("Skip"):
            switch_2 = g.Compare.integer.equal(segment_type_2.output, 0).o.result.switch.geometry(reroute_11, geometry_to_instance)
        segment_type_2.output >> segment_type_1.input
        switch_2 >> instances_1.input
        with g.Frame():
            attribute_statistic = g.AttributeStatistic.instance.float(for_each.output, attribute=segment_type_1.output).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            _warning = g.Warning(show=(attribute_statistic.o.sum > 0.0) & (continuity_level.output > 1), message="Non-Bezier segments not fully supported").props(width=266.88)
        viewer = g.Viewer()
        viewer.items.geometry(switch, "Output")
        viewer.items.float(sample_index_4, "Value")

        for_each.output >> geometry
        segment_type_1.output >> segment_type
        instances_1.output >> instances

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (30.25, -30.21), "Frame", (("Attribute", "For Each Geometry Element Output.001", "Segment Type"), ("Geometry", "For Each Geometry Element Output.001", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (399.38, -240.59), "Frame.003", (("Boolean", "Compare.020", "Result"), ("Boolean#1", "Reroute.014", "Output"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (363.63, -64.7), "Frame", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare.001": ("FunctionNodeCompare", (198.92, -201.33), "Frame", (("A", "Separate Bundle", "Continuity Level"), )),
            "Compare.003": ("FunctionNodeCompare", (198.89, -45.26), "Frame", (("A", "Attribute Statistic.002", "Sum"), )),
            "Compare.014": ("FunctionNodeCompare", (29.94, -36.17), "Frame.002", (("A", "Separate Bundle.002", "Segment Type"), )),
            "Compare.020": ("FunctionNodeCompare", (178.91, -165.07), "Frame.003", (("A", "For Each Geometry Element Input.001", "Index"), ("B", "Integer Math.003", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (130.71, -366.86), "Frame.004", (("Geometry", "Reroute.006", "Output"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-2729.02, 35.49), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1840.99, -39.28), None, (("Instances", "Switch.002", "Output"), ("Segment Type", "Separate Bundle.002", "Segment Type"), )),
            "Frame": ("NodeFrame", (2055.71, -439.94), None, ()),
            "Frame.001": ("NodeFrame", (615.34, -71.47), None, ()),
            "Frame.002": ("NodeFrame", (1301.82, 720.56), None, ()),
            "Frame.003": ("NodeFrame", (-2531.65, 57.18), None, ()),
            "Frame.004": ("NodeFrame", (-1518.41, -883.59), None, ()),
            "Frame.006": ("NodeFrame", (-814.76, 496.59), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (752.78, -66.2), "Frame.001", (("Geometry", "Group.010", "Output"), )),
            "Group": ("GeometryNodeGroup", (385.74, -115.74), "Frame.003", (("Geometry", "Realize Instances.003", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-3589.85, -344.53), None, ()),
            "Group Output": ("NodeGroupOutput", (3111.35, -20.25), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry"), ("Instances", "For Each Geometry Element Output.001", "Instances"), ("Segment Type", "For Each Geometry Element Output.001", "Segment Type"), )),
            "Group.003": ("GeometryNodeGroup", (632.34, -30.07), "Frame.004", (("CP", "Reroute.006", "Output"), ("Distance from Origin", "Reroute.008", "Output"), ("Iterations", "Reroute.003", "Output"), ("Origin", "Sample Index", "Value"), ("Parameter Support", "Mesh Line", "Mesh"), ("Segment Info", "Group.005", "Segment Info"), ("Tolerence Exponent", "Reroute.004", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (643.3, -462.33), "Frame.004", (("CP", "Reroute.006", "Output"), ("Distance from Origin", "Reroute.008", "Output"), ("Iterations", "Reroute.003", "Output"), ("Origin", "Sample Index.001", "Value"), ("Parameter Support", "Mesh Line", "Mesh"), ("Segment Info", "Group.005", "Segment Info"), ("Tolerence Exponent", "Reroute.004", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (288.46, -448.87), "Frame.004", (("On Closed Wire", "Reroute.007", "Output"), ("Segment CP", "Reroute.006", "Output"), ("Segment Count", "Reroute.017", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (86.55, -39.03), "Frame.001", (("On Closed Wire", "Reroute", "Output"), ("Segment CP", "Reroute.080", "Output"), ("Segment Count", "Reroute.035", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (465.06, -90.87), "Frame.001", (("End 1", "Math.009", "Value"), ("End 2", "Math.024", "Value"), ("Input", "Reroute.080", "Output"), ("Segment Info", "Group.009", "Segment Info"), )),
            "Index": ("GeometryNodeInputIndex", (2188.19, 202.99), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (686.42, -465.28), "Frame.006", (("0", "Reroute.011", "Output"), ("1", "Math.018", "Value"), ("2", "Sample Index.005", "Value"), ("Index", "Reroute.002", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (680.72, -664.86), "Frame.006", (("0", "Reroute.011", "Output"), ("1", "Math.018", "Value"), ("2", "Math.002", "Value"), ("Index", "Reroute.002", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (302.98, -344.65), "Frame.006", (("Value", "Reroute.021", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (302.91, -386.27), "Frame.006", (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.016", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (30.09, -252.76), "Frame.003", (("Value", "Reroute.035", "Output"), )),
            "Math.002": ("ShaderNodeMath", (1164.03, -383.89), "Frame.004", (("Value#1", "Sample Index.006", "Value"), )),
            "Math.009": ("ShaderNodeMath", (1143.17, -454.97), "Frame.006", (("Value#1", "Math.015", "Value"), )),
            "Math.011": ("ShaderNodeMath", (987.24, -494.64), "Frame.006", (("Value", "Switch.006", "Output"), ("Value#1", "Index Switch.001", "Output"), )),
            "Math.015": ("ShaderNodeMath", (988.47, -454.72), "Frame.006", (("Value", "Switch.005", "Output"), ("Value#1", "Index Switch", "Output"), )),
            "Math.018": ("ShaderNodeMath", (429.68, -720.95), "Frame.006", (("Value", "Reroute.011", "Output"), ("Value#1", "Sample Index.004", "Value"), )),
            "Math.024": ("ShaderNodeMath", (1141.38, -494.64), "Frame.006", (("Value#1", "Math.011", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (453.66, -64.91), "Frame.004", ()),
            "Position": ("GeometryNodeInputPosition", (141.31, -258.3), "Frame.004", ()),
            "Realize Instances.003": ("GeometryNodeRealizeInstances", (178.55, -45.56), "Frame.003", (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (-2128.73, -431.49), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.001": ("NodeReroute", (-2033.46, 524.99), None, (("Input", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute.002": ("NodeReroute", (-736.39, -708.2), None, (("Input", "Separate Bundle", "Method"), )),
            "Reroute.003": ("NodeReroute", (460.06, -150.7), "Frame.004", (("Input", "Group Input", "Iterations"), )),
            "Reroute.004": ("NodeReroute", (450.06, -170.39), "Frame.004", (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.005": ("NodeReroute", (517.7, -386.25), "Frame.006", (("Input", "Reroute.012", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -348.92), "Frame.004", (("Input", "Reroute.010", "Output"), )),
            "Reroute.007": ("NodeReroute", (153.77, -643.96), "Frame.004", (("Input", "Reroute", "Output"), )),
            "Reroute.008": ("NodeReroute", (540.91, -227.71), "Frame.004", (("Input", "Reroute.009", "Output"), )),
            "Reroute.009": ("NodeReroute", (-1051.75, -730.44), None, (("Input", "Separate Bundle", "Fillet"), )),
            "Reroute.010": ("NodeReroute", (-1481.19, -144.06), None, (("Input", "Switch.003", "Output"), )),
            "Reroute.011": ("NodeReroute", (-715.59, -730.0), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.012": ("NodeReroute", (-1846.45, -786.9), None, (("Input", "Separate Bundle", "Influence"), )),
            "Reroute.013": ("NodeReroute", (-1795.44, -680.05), None, (("Input", "Separate Bundle", "CP Length"), )),
            "Reroute.014": ("NodeReroute", (-2463.13, -413.28), None, (("Input", "Group Input", "Closed Wire"), )),
            "Reroute.015": ("NodeReroute", (-894.43, -815.29), None, (("Input", "Separate Bundle", "Skip Influence 0"), )),
            "Reroute.016": ("NodeReroute", (-1797.13, -661.23), None, (("Input", "Separate Bundle", "Point Count"), )),
            "Reroute.017": ("NodeReroute", (173.35, -598.45), "Frame.004", (("Input", "Separate Bundle", "Segment Count"), )),
            "Reroute.018": ("NodeReroute", (719.29, -234.3), "Frame.006", (("Input", "Reroute.015", "Output"), )),
            "Reroute.020": ("NodeReroute", (492.01, -209.68), "Frame.006", (("Input", "Reroute.083", "Output"), )),
            "Reroute.021": ("NodeReroute", (215.4, -308.73), "Frame.006", (("Input", "For Each Geometry Element Input.001", "Index"), )),
            "Reroute.035": ("NodeReroute", (-2629.34, -362.55), None, (("Input", "Separate Bundle", "Segment Count"), )),
            "Reroute.080": ("NodeReroute", (35.21, -77.92), "Frame.001", (("Input", "Reroute.010", "Output"), )),
            "Reroute.083": ("NodeReroute", (-2930.35, 66.75), None, (("Input", "Separate Bundle", "Wire"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (320.78, -253.97), "Frame.004", (("Geometry", "Reroute.006", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (319.77, -317.4), "Frame.004", (("Geometry", "Reroute.006", "Output"), ("Index", "Domain Size", "Edge Count"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (565.43, -30.05), "Frame.006", (("Geometry", "Reroute.020", "Output"), ("Index", "Reroute.021", "Output"), ("Value", "Reroute.005", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (563.78, -251.1), "Frame.006", (("Geometry", "Reroute.020", "Output"), ("Index", "Integer Math.002", "Value"), ("Value", "Reroute.005", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (30.36, -701.86), "Frame.006", (("Geometry", "Reroute.010", "Output"), ("Value", "Reroute.013", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (941.43, -57.79), "Frame.004", (("Geometry", "Group.003", "Points"), ("Value", "Group.003", "Parameter"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (980.51, -412.61), "Frame.004", (("Geometry", "Group.004", "Points"), ("Value", "Group.004", "Parameter"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-3287.7, -600.33), None, (("Bundle", "Group Input", "Bundle"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (310.77, -30.06), "Frame.001", (("Bundle", "Group.009", "Segment Info"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-2897.33, 21.08), None, (("Geometry", "Reroute.083", "Output"), ("Group ID", "Group Input", "Segment Index"), )),
            "Switch.002": ("GeometryNodeSwitch", (228.78, -78.42), "Frame.002", (("False", "Reroute.001", "Output"), ("Switch", "Compare.014", "Result"), ("True", "Geometry to Instance", "Instances"), )),
            "Switch.003": ("GeometryNodeSwitch", (701.87, -30.19), "Frame.003", (("False", "Realize Instances.003", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (760.87, -39.81), "Frame.006", (("False", "Sample Index.002", "Value"), ("Switch", "Reroute.018", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (767.68, -257.64), "Frame.006", (("False", "Sample Index.003", "Value"), ("Switch", "Reroute.018", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (-623.41, -72.48), None, (("Output", "Switch.003", "Output"), ("Value", "Sample Index.004", "Value"), )),
            "Warning": ("GeometryNodeWarning", (591.37, -61.03), "Frame", (("Show", "Boolean Math.007", "Boolean"), )),
        }