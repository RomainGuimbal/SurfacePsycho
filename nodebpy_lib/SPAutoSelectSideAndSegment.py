from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPAutoSelectSegment import SPAutoSelectSegment
from nodebpy_lib.utils.SPGridCornersPosition import SPGridCornersPosition
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPAutoSelectSideAndSegment(CustomGeometryGroup):
    _name = "SP - Auto Select Side and Segment"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_auto_select_side_and_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target = tree.inputs.geometry("Target")
        self = tree.inputs.geometry("Self")
        auto = tree.inputs.boolean("Auto", False, structure_type="SINGLE", force_non_field=True)
        taget_segment_manual = tree.inputs.integer("Taget Segment Manual", 0, structure_type="SINGLE", force_non_field=True)
        side_manual = tree.inputs.integer("Side Manual", 0, structure_type="SINGLE", force_non_field=True)
        invert = tree.inputs.boolean("Invert", False, structure_type="SINGLE", force_non_field=True)
        target_segment = tree.outputs.integer("Target Segment")
        self_segment = tree.outputs.integer("Self Segment")
        invert_1 = tree.outputs.boolean("Invert")

        reroute = g.Reroute(input=auto).props(width=19.0)
        with g.Frame("Self Corners"):
            reroute_1 = g.Reroute(input=self).props(width=19.0)
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_1}).props(width=254.48)
            sp_grid_corners_position = SPGridCornersPosition(CP=reroute_1, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=225.65)
        reroute_2 = g.Reroute(input=invert).props(width=19.0)
        g.Reroute(input=reroute_2.o.output).props(width=19.0) >> invert_1
        reroute_3 = g.Reroute(input=g.SeparateComponents(target).props(width=140.0).o.mesh).props(width=19.0)
        with g.Frame("Closest edge"):
            reroute_4 = g.Reroute(input=sp_grid_corners_position.o.corner_0).props(width=19.0)
            reroute_5 = g.Reroute(input=sp_grid_corners_position.o.corner_1).props(width=19.0)
            mix = g.Mix.vector(0.5, reroute_4, reroute_5).props(hide=True)
            reroute_6 = g.Reroute(input=sp_grid_corners_position.o.corner_2).props(width=19.0)
            mix_1 = g.Mix.vector(0.5, reroute_5, reroute_6).props(hide=True)
            reroute_7 = g.Reroute(input=sp_grid_corners_position.o.corner_3).props(width=19.0)
            mix_2 = g.Mix.vector(0.5, reroute_6, reroute_7).props(hide=True)
            mix_3 = g.Mix.vector(0.5, reroute_7, reroute_4).props(hide=True)
            reroute_8 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            with g.Frame("Target edge closest to self edge"):
                sp_auto_select_segment = SPAutoSelectSegment(Auto=True, **{"Target Geometry": reroute_8, "Sample Position": mix.o.result_vector})
                sp_auto_select_segment_1 = SPAutoSelectSegment(Auto=True, **{"Target Geometry": reroute_8, "Sample Position": mix_1.o.result_vector})
                sp_auto_select_segment_2 = SPAutoSelectSegment(Auto=True, **{"Target Geometry": reroute_8, "Sample Position": mix_2.o.result_vector})
                sp_auto_select_segment_3 = SPAutoSelectSegment(Auto=True, **{"Target Geometry": reroute_8, "Sample Position": mix_3.o.result_vector})
            compare = sp_auto_select_segment.o.distance > sp_auto_select_segment_1.o.distance
            compare_1 = g.Compare(a=compare, b=sp_auto_select_segment_2.o.distance)
            integer_math = g.IntegerMath(value=g.IntegerMath(value=compare, value_001=compare_1).props(hide=True), value_001=g.Compare(a=compare_1, b=sp_auto_select_segment_3.o.distance)).props(hide=True)
            index_switch = g.IndexSwitch.integer(integer_math, (sp_auto_select_segment.o.segment_index, sp_auto_select_segment_1.o.segment_index, sp_auto_select_segment_2.o.segment_index, sp_auto_select_segment_3.o.segment_index))
            reroute_9 = g.Reroute(input=integer_math.o.value).props(label="Self edge", width=19.0)
            reroute_10 = g.Reroute(input=index_switch.o.output).props(label="Target edge", width=19.0)
        reroute_11 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        with g.Frame("Invert CANNOT WORK, no info on trim controur edges indices"):
            named_attribute = g.NamedAttribute.integer("segment_id")
            position = g.Position()
            reroute_12 = g.Reroute(input=sp_grid_corners_position.o.corner_1).props(width=19.0)
            reroute_13 = g.Reroute(input=sp_grid_corners_position.o.corner_3).props(width=19.0)
            reroute_14 = g.Reroute(input=sp_grid_corners_position.o.corner_0).props(width=19.0)
            reroute_15 = g.Reroute(input=sp_grid_corners_position.o.corner_2).props(width=19.0)
            _compare_2 = (reroute_9 < 2).props(label="Curve to mesh correction")
            reroute_16 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            index_switch_1 = g.IndexSwitch.vector(reroute_16, (reroute_14, reroute_12, reroute_15, reroute_13))
            _points = g.Points(position=index_switch_1)
            reroute_17 = g.Reroute(input=index_switch_1.o.output).props(width=19.0)
            reroute_18 = g.Reroute(input=g.IndexSwitch.vector(reroute_16, (reroute_12, reroute_15, reroute_13, reroute_14)).o.output).props(width=19.0)
            boolean_math = (g.Compare.integer.equal(reroute_10, named_attribute.o.attribute).o.result & g.Compare.integer.equal(g.EdgeNeighbors(), 1)).props(hide=True)
            separate_geometry = (
                reroute_11
                >> g.SeparateGeometry.edge(selection=boolean_math)
            )
            domain_size = g.DomainSize(separate_geometry.o.selection).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_19 = g.Reroute(input=g.MeshToCurve(separate_geometry.o.selection).o.curve).props(width=19.0)
            reroute_20 = g.Reroute(input=g.SampleIndex.point.vector(reroute_19, position, domain_size.o.point_count - 1).o.value).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_19, position)
            _points_1 = g.Points(position=sample_index)
            reroute_21 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            math_1 = (reroute_21.o.output.distance(reroute_17).props(hide=True) + reroute_20.o.output.distance(reroute_18).props(hide=True)).props(hide=True)
            math_2 = (reroute_20.o.output.distance(reroute_17).props(hide=True) + reroute_21.o.output.distance(reroute_18).props(hide=True)).props(hide=True)
            compare_3 = math_1 < math_2
            switch = g.Switch.boolean(false=compare_3, true=~compare_3)
        reroute_22 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        with g.Frame("Skip"):
            (
                reroute.o.output.switch.integer(taget_segment_manual, reroute_23)
                >> target_segment
            )
            reroute.o.output.switch.integer(side_manual, reroute_22) >> self_segment
        with g.Frame("Invert"):
            reroute_24 = g.Reroute(input=(reroute.o.output & switch).props(hide=True)).props(width=19.0)
            switch_1 = reroute_2.o.output.switch.boolean(reroute_24, ~reroute_24.o.output)
        with g.Frame("Info"):
            reroute_25 = g.Reroute(input=reroute.o.output).props(width=19.0)
            with g.Frame():
                join_strings = g.JoinStrings((g.String("Target segment has index"), reroute_23.o.output.to_string()), delimiter=" ")
                _warning = g.Warning.info(reroute_25, join_strings)
            with g.Frame():
                join_strings_1 = g.JoinStrings((g.String("Self Side has index"), reroute_22.o.output.to_string()), delimiter=" ")
                _warning_1 = g.Warning.info(reroute_25, join_strings_1)
            with g.Frame():
                switch_2 = switch_1.switch.string(g.String("Regular").props(mute=True), g.String("Inverted").props(mute=True)).props(mute=True)
                _warning_2 = g.Warning.info(reroute_25, switch_2).props(mute=True)
        _reroute_26 = g.Reroute(input=switch_1).props(width=19.0)
        viewer = g.Viewer()
        viewer.items.geometry(reroute_3, "Mesh")
        viewer.items.integer(named_attribute.o.attribute, "Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (399.82, -375.54), "Frame.003", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (2008.38, -649.5), "Frame.003", (("Boolean", "Compare.006", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (30.1, -145.23), "Frame.008", (("Boolean", "Reroute", "Output"), ("Boolean#1", "Switch.002", "Output"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (334.27, -157.76), "Frame.008", (("Boolean", "Reroute.025", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (583.01, -183.64), "Frame.007", (("A", "SP - Auto Segment Selector", "Distance"), ("B", "SP - Auto Segment Selector.001", "Distance"), )),
            "Compare.002": ("FunctionNodeCompare", (745.45, -293.38), "Frame.007", (("A", "Compare.001", "Result"), ("B", "SP - Auto Segment Selector.002", "Distance"), )),
            "Compare.003": ("FunctionNodeCompare", (909.98, -393.1), "Frame.007", (("A", "Compare.002", "Result"), ("B", "SP - Auto Segment Selector.003", "Distance"), )),
            "Compare.004": ("FunctionNodeCompare", (209.9, -295.97), "Frame.003", (("A", "Reroute.021", "Output"), ("B", "Named Attribute.002", "Attribute"), )),
            "Compare.005": ("FunctionNodeCompare", (212.48, -453.1), "Frame.003", (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.006": ("FunctionNodeCompare", (1824.29, -601.01), "Frame.003", (("A", "Math", "Value"), ("B", "Math.001", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (1983.78, -245.68), "Frame.003", (("A", "Reroute.011", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (612.17, -408.42), "Frame.003", (("Geometry", "Separate Geometry", "Selection"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (31.66, -508.17), "Frame.003", ()),
            "Frame": ("NodeFrame", (-2435.7, -958.2), None, ()),
            "Frame.002": ("NodeFrame", (369.88, -36.04), "Frame.007", ()),
            "Frame.003": ("NodeFrame", (184.24, -193.73), None, ()),
            "Frame.005": ("NodeFrame", (30.18, -286.45), "Frame.010", ()),
            "Frame.006": ("NodeFrame", (34.41, -36.04), "Frame.010", ()),
            "Frame.007": ("NodeFrame", (-1641.0, -88.87), None, ()),
            "Frame.008": ("NodeFrame", (2839.76, -368.44), None, ()),
            "Frame.009": ("NodeFrame", (3491.47, 119.15), None, ()),
            "Frame.010": ("NodeFrame", (3079.06, 1067.86), None, ()),
            "Frame.011": ("NodeFrame", (40.24, -546.92), "Frame.010", ()),
            "Group Input": ("NodeGroupInput", (-2764.91, 212.19), None, ()),
            "Group Output": ("NodeGroupOutput", (3996.64, 95.23), None, (("Invert", "Reroute.024", "Output"), ("Self Segment", "Switch.001", "Output"), ("Target Segment", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (331.86, -35.94), "Frame", (("CP", "Reroute.016", "Output"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Group.003": ("GeometryNodeGroup", (46.94, -194.75), "Frame", (("Mesh Grid", "Reroute.016", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1284.77, -50.73), "Frame.007", (("0", "SP - Auto Segment Selector", "Segment Index"), ("1", "SP - Auto Segment Selector.001", "Segment Index"), ("2", "SP - Auto Segment Selector.002", "Segment Index"), ("3", "SP - Auto Segment Selector.003", "Segment Index"), ("Index", "Integer Math.001", "Value"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (730.95, -655.96), "Frame.003", (("0", "Reroute.014", "Output"), ("1", "Reroute.012", "Output"), ("2", "Reroute.015", "Output"), ("3", "Reroute.013", "Output"), ("Index", "Reroute.008", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (725.59, -886.3), "Frame.003", (("0", "Reroute.012", "Output"), ("1", "Reroute.015", "Output"), ("2", "Reroute.013", "Output"), ("3", "Reroute.014", "Output"), ("Index", "Reroute.008", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (909.91, -267.82), "Frame.007", (("Value", "Compare.001", "Result"), ("Value#1", "Compare.002", "Result"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1094.58, -344.48), "Frame.007", (("Value", "Integer Math", "Value"), ("Value#1", "Compare.003", "Result"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (820.93, -365.61), "Frame.003", (("Value", "Domain Size", "Point Count"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (211.51, -52.27), "Frame.006", (("Strings", "String.001", "String"), ("Strings", "Value to String", "String"), )),
            "Join Strings.002": ("GeometryNodeStringJoin", (211.52, -51.88), "Frame.005", (("Strings", "String.002", "String"), ("Strings", "Value to String.001", "String"), )),
            "Math": ("ShaderNodeMath", (1626.2, -600.17), "Frame.003", (("Value", "Vector Math", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (1623.1, -781.98), "Frame.003", (("Value", "Vector Math.002", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (608.95, -253.26), "Frame.003", (("Mesh", "Separate Geometry", "Selection"), )),
            "Mix": ("ShaderNodeMix", (114.17, -509.39), "Frame.007", (("A#1", "Reroute.017", "Output"), ("B#1", "Reroute.018", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (114.17, -606.07), "Frame.007", (("A#1", "Reroute.019", "Output"), ("B#1", "Reroute.020", "Output"), )),
            "Mix.002": ("ShaderNodeMix", (114.17, -557.73), "Frame.007", (("A#1", "Reroute.018", "Output"), ("B#1", "Reroute.019", "Output"), )),
            "Mix.003": ("ShaderNodeMix", (114.17, -654.41), "Frame.007", (("A#1", "Reroute.020", "Output"), ("B#1", "Reroute.017", "Output"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (30.04, -371.6), "Frame.003", ()),
            "Points": ("GeometryNodePoints", (1532.18, -36.23), "Frame.003", (("Position", "Sample Index.009", "Value"), )),
            "Points.001": ("GeometryNodePoints", (1543.6, -232.63), "Frame.003", (("Position", "Index Switch.001", "Output"), )),
            "Position.002": ("GeometryNodeInputPosition", (824.65, -300.17), "Frame.003", ()),
            "Reroute": ("NodeReroute", (2740.94, 71.76), None, (("Input", "Group Input", "Auto"), )),
            "Reroute.001": ("NodeReroute", (299.85, -334.53), "Frame.007", (("Input", "Reroute.022", "Output"), )),
            "Reroute.002": ("NodeReroute", (1322.42, -628.08), "Frame.003", (("Input", "Index Switch.001", "Output"), )),
            "Reroute.003": ("NodeReroute", (966.76, -287.5), "Frame.003", (("Input", "Mesh to Curve", "Curve"), )),
            "Reroute.004": ("NodeReroute", (1401.14, -593.18), "Frame.003", (("Input", "Sample Index.009", "Value"), )),
            "Reroute.005": ("NodeReroute", (1347.44, -807.25), "Frame.003", (("Input", "Index Switch.002", "Output"), )),
            "Reroute.006": ("NodeReroute", (1405.92, -684.09), "Frame.003", (("Input", "Sample Index.008", "Value"), )),
            "Reroute.007": ("NodeReroute", (2825.06, -53.42), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.008": ("NodeReroute", (605.13, -766.17), "Frame.003", (("Input", "Reroute.011", "Output"), )),
            "Reroute.009": ("NodeReroute", (2878.76, -233.77), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.010": ("NodeReroute", (201.73, 137.23), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.011": ("NodeReroute", (1452.81, -361.94), "Frame.007", (("Input", "Integer Math.001", "Value"), )),
            "Reroute.012": ("NodeReroute", (562.17, -872.16), "Frame.003", (("Input", "Group.002", "Corner 1"), )),
            "Reroute.013": ("NodeReroute", (562.17, -938.16), "Frame.003", (("Input", "Group.002", "Corner 3"), )),
            "Reroute.014": ("NodeReroute", (562.17, -839.16), "Frame.003", (("Input", "Group.002", "Corner 0"), )),
            "Reroute.015": ("NodeReroute", (562.17, -905.16), "Frame.003", (("Input", "Group.002", "Corner 2"), )),
            "Reroute.016": ("NodeReroute", (35.21, -187.47), "Frame", (("Input", "Group Input", "Self"), )),
            "Reroute.017": ("NodeReroute", (35.21, -565.7), "Frame.007", (("Input", "Group.002", "Corner 0"), )),
            "Reroute.018": ("NodeReroute", (35.21, -598.7), "Frame.007", (("Input", "Group.002", "Corner 1"), )),
            "Reroute.019": ("NodeReroute", (35.21, -631.7), "Frame.007", (("Input", "Group.002", "Corner 2"), )),
            "Reroute.020": ("NodeReroute", (35.21, -664.7), "Frame.007", (("Input", "Group.002", "Corner 3"), )),
            "Reroute.021": ("NodeReroute", (1468.4, -86.67), "Frame.007", (("Input", "Index Switch", "Output"), )),
            "Reroute.022": ("NodeReroute", (-2308.81, 170.53), None, (("Input", "Separate Components", "Mesh"), )),
            "Reroute.023": ("NodeReroute", (373.12, -530.26), "Frame.010", (("Input", "Reroute", "Output"), )),
            "Reroute.024": ("NodeReroute", (3715.69, -362.89), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.025": ("NodeReroute", (263.32, -154.52), "Frame.008", (("Input", "Boolean Math.004", "Boolean"), )),
            "Reroute.026": ("NodeReroute", (3631.36, -401.59), None, (("Input", "Switch.004", "Output"), )),
            "Reroute.027": ("NodeReroute", (2727.89, -34.03), None, (("Input", "Group Input", "Invert"), )),
            "SP - Auto Segment Selector": ("GeometryNodeGroup", (30.35, -36.05), "Frame.002", (("Sample Position", "Mix", "Result#1"), ("Target Geometry", "Reroute.001", "Output"), )),
            "SP - Auto Segment Selector.001": ("GeometryNodeGroup", (30.35, -244.79), "Frame.002", (("Sample Position", "Mix.002", "Result#1"), ("Target Geometry", "Reroute.001", "Output"), )),
            "SP - Auto Segment Selector.002": ("GeometryNodeGroup", (30.35, -451.58), "Frame.002", (("Sample Position", "Mix.001", "Result#1"), ("Target Geometry", "Reroute.001", "Output"), )),
            "SP - Auto Segment Selector.003": ("GeometryNodeGroup", (30.35, -663.1), "Frame.002", (("Sample Position", "Mix.003", "Result#1"), ("Target Geometry", "Reroute.001", "Output"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (1039.91, -253.27), "Frame.003", (("Geometry", "Reroute.003", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Position.002", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (1037.06, -43.89), "Frame.003", (("Geometry", "Reroute.003", "Output"), ("Value", "Position.002", "Position"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-2584.34, 343.48), None, (("Geometry", "Group Input", "Target"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (405.79, -207.51), "Frame.003", (("Geometry", "Reroute.010", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
            "String.001": ("FunctionNodeInputString", (31.82, -152.52), "Frame.006", ()),
            "String.002": ("FunctionNodeInputString", (31.84, -152.13), "Frame.005", ()),
            "String.003": ("FunctionNodeInputString", (36.1, -115.61), "Frame.011", ()),
            "String.004": ("FunctionNodeInputString", (30.27, -55.15), "Frame.011", ()),
            "Switch": ("GeometryNodeSwitch", (36.3, -36.0), "Frame.009", (("False", "Group Input", "Taget Segment Manual"), ("Switch", "Reroute", "Output"), ("True", "Reroute.007", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (30.26, -211.71), "Frame.009", (("False", "Group Input", "Side Manual"), ("Switch", "Reroute", "Output"), ("True", "Reroute.009", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (2183.17, -531.75), "Frame.003", (("False", "Compare.006", "Result"), ("True", "Boolean Math.001", "Boolean"), )),
            "Switch.003": ("GeometryNodeSwitch", (231.19, -30.21), "Frame.011", (("False", "String.004", "String"), ("Switch", "Switch.004", "Output"), ("True", "String.003", "String"), )),
            "Switch.004": ("GeometryNodeSwitch", (495.84, -36.11), "Frame.008", (("False", "Reroute.025", "Output"), ("Switch", "Reroute.027", "Output"), ("True", "Boolean Math.005", "Boolean"), )),
            "Value to String": ("FunctionNodeValueToString", (30.41, -30.41), "Frame.006", (("Value", "Reroute.007", "Output"), )),
            "Value to String.001": ("FunctionNodeValueToString", (30.42, -30.02), "Frame.005", (("Value", "Reroute.009", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1454.27, -583.96), "Frame.003", (("Vector", "Reroute.004", "Output"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1454.27, -623.52), "Frame.003", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1457.15, -740.67), "Frame.003", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1457.15, -780.22), "Frame.003", (("Vector", "Reroute.004", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (-2282.6, 297.85), None, (("Mesh", "Reroute.022", "Output"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Warning.001": ("GeometryNodeWarning", (388.01, -80.77), "Frame.006", (("Message", "Join Strings.001", "String"), ("Show", "Reroute.023", "Output"), )),
            "Warning.002": ("GeometryNodeWarning", (388.02, -80.39), "Frame.005", (("Message", "Join Strings.002", "String"), ("Show", "Reroute.023", "Output"), )),
            "Warning.003": ("GeometryNodeWarning", (416.06, -52.21), "Frame.011", (("Message", "Switch.003", "Output"), ("Show", "Reroute.023", "Output"), )),
        }