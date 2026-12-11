from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPAutoSelectSegmentFieldOnInstances import SPAutoSelectSegmentFieldOnInstances


class SPAutoSelectSideFromMeshed(CustomGeometryGroup):
    _name = "SP - Auto Select Side from Meshed"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_auto_select_side_from_meshed", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target = tree.inputs.geometry("Target")
        self = tree.inputs.geometry("Self")
        auto = tree.inputs.boolean("Auto", False, structure_type="SINGLE", force_non_field=True)
        taget_segment_manual = tree.inputs.integer("Taget Segment Manual", 0, structure_type="SINGLE", force_non_field=True)
        side_manual = tree.inputs.integer("Side Manual", 0, structure_type="SINGLE", force_non_field=True)
        taget_segment = tree.outputs.integer("Taget Segment")
        value = tree.outputs.integer("Value")

        with g.Frame("Mean positions"):
            split_to_instances = (
                self
                >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
                >> g.SplitToInstances.edge(group_id=g.NamedAttribute.integer("segment_id").o.attribute)
            )
            for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
            mean = for_each.main_items.vector(name="Mean")
            for_each.generated_items.geometry(name="Geometry")
            attribute_statistic = g.AttributeStatistic.point.vector(g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True), attribute=g.Position())
            attribute_statistic >> mean.input
        reroute = g.Reroute(input=auto).props(width=9.5)
        sp_auto_select_segment_field_on_instances = SPAutoSelectSegmentFieldOnInstances(Auto=True, **{"Target Geometry": target}, Support=for_each.output, **{"Sample Position": mean.output}).props(width=255.43)
        with g.Frame("Arg Min"):
            reroute_1 = g.Reroute(input=for_each.output).props(width=9.5)
            capture = g.CaptureAttribute.instance(geometry=reroute_1)
            index = capture.items.integer(g.Index(), "Index")
            integer_math = (g.DomainSize(geometry=reroute_1, component="INSTANCES").o.instance_count - 1).props(hide=True)
            sort_elements = (
                capture.o.geometry
                >> g.SortElements.instance(sort_weight=1.0 / sp_auto_select_segment_field_on_instances.o.distance)
            )
            sample_index = g.SampleIndex.instance.integer(sort_elements, index.output, integer_math)
        reroute_2 = g.Reroute(input=sample_index.o.value).props(width=9.5)
        sample_index_1 = g.SampleIndex.instance.integer(sort_elements, sp_auto_select_segment_field_on_instances.o.segment_index, sample_index)
        reroute_3 = g.Reroute(input=sample_index_1.o.value).props(width=9.5)
        with g.Frame("Info"):
            reroute_4 = g.Reroute(input=reroute.o.output).props(width=9.5)
            with g.Frame():
                join_strings = g.JoinStrings((g.String("Target segment has index"), reroute_3.o.output.to_string()), delimiter=" ")
                _warning = g.Warning.info(reroute_4, join_strings)
            with g.Frame():
                join_strings_1 = g.JoinStrings((g.String("Self Side has index"), reroute_2.o.output.to_string()), delimiter=" ")
                _warning_1 = g.Warning.info(reroute_4, join_strings_1)
        with g.Frame("Skip"):
            (
                reroute.o.output.switch.integer(taget_segment_manual, reroute_3)
                >> taget_segment
            )
            reroute.o.output.switch.integer(side_manual, reroute_2) >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1380.88, -35.78), "Frame", (("Attribute", "Position", "Position"), ("Geometry", "Realize Instances", "Geometry"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (257.73, -36.07), "Frame.001", (("Geometry", "Reroute.022", "Output"), ("Index", "Index.003", "Index"), )),
            "Compare.008": ("FunctionNodeCompare", (210.88, -157.84), "Frame", (("A", "Edge Neighbors.001", "Face Count"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (251.84, -344.04), "Frame.001", (("Geometry", "Reroute.022", "Output"), )),
            "Edge Neighbors.001": ("GeometryNodeInputMeshEdgeNeighbors", (30.07, -212.92), "Frame", ()),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (934.48, -253.01), "Frame", (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1572.67, -190.33), "Frame", (("Mean", "Attribute Statistic", "Mean"), )),
            "Frame": ("NodeFrame", (-1685.12, -161.96), None, ()),
            "Frame.001": ("NodeFrame", (866.62, -204.32), None, ()),
            "Frame.005": ("NodeFrame", (30.18, -285.92), "Frame.010", ()),
            "Frame.006": ("NodeFrame", (34.41, -36.04), "Frame.010", ()),
            "Frame.009": ("NodeFrame", (3491.47, 119.68), None, ()),
            "Frame.010": ("NodeFrame", (3078.0, 752.33), None, ()),
            "Group Input": ("NodeGroupInput", (-1942.3, 166.47), None, ()),
            "Group Output": ("NodeGroupOutput", (3996.64, 95.23), None, (("Taget Segment", "Switch", "Output"), ("Value", "Switch.001", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (90.21, -173.77), "Frame.001", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (542.69, -298.76), "Frame.001", (("Value", "Domain Size.001", "Instance Count"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (211.3, -52.06), "Frame.006", (("Strings", "String.001", "String"), ("Strings", "Value to String", "String"), )),
            "Join Strings.002": ("GeometryNodeStringJoin", (211.32, -52.21), "Frame.005", (("Strings", "String.002", "String"), ("Strings", "Value to String.001", "String"), )),
            "Math.002": ("ShaderNodeMath", (248.93, -165.72), "Frame.001", (("Value#1", "SP - Auto Segment Selector.004", "Distance"), )),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (405.49, -304.09), "Frame", ()),
            "Position": ("GeometryNodeInputPosition", (1182.43, -342.99), "Frame", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (1185.99, -202.97), "Frame", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute": ("NodeReroute", (2740.94, 71.76), None, (("Input", "Group Input", "Auto"), )),
            "Reroute.007": ("NodeReroute", (2825.06, -53.42), None, (("Input", "Sample Index.002", "Value"), )),
            "Reroute.009": ("NodeReroute", (2878.76, -233.77), None, (("Input", "Sample Index.001", "Value"), )),
            "Reroute.022": ("NodeReroute", (35.21, -149.32), "Frame.001", (("Input", "For Each Geometry Element Output", "Geometry"), )),
            "Reroute.023": ("NodeReroute", (372.92, -530.05), "Frame.010", (("Input", "Reroute", "Output"), )),
            "SP - Auto Segment Selector.004": ("GeometryNodeGroup", (551.7, -703.4), None, (("Sample Position", "For Each Geometry Element Output", "Mean"), ("Support", "For Each Geometry Element Output", "Geometry"), ("Target Geometry", "Group Input", "Target"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (790.94, -68.78), "Frame.001", (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math.002", "Value"), ("Value", "Capture Attribute", "Index"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (2106.21, -601.73), None, (("Geometry", "Sort Elements", "Geometry"), ("Index", "Sample Index.001", "Value"), ("Value", "SP - Auto Segment Selector.004", "Segment Index"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (415.94, -133.43), "Frame", (("Geometry", "Group Input", "Self"), ("Selection", "Compare.008", "Result"), )),
            "Sort Elements": ("GeometryNodeSortElements", (525.54, -61.57), "Frame.001", (("Geometry", "Capture Attribute", "Geometry"), ("Sort Weight", "Math.002", "Value"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (646.77, -166.99), "Frame", (("Geometry", "Separate Geometry.001", "Selection"), ("Group ID", "Named Attribute.003", "Attribute"), )),
            "String.001": ("FunctionNodeInputString", (31.62, -152.31), "Frame.006", ()),
            "String.002": ("FunctionNodeInputString", (31.63, -152.46), "Frame.005", ()),
            "Switch": ("GeometryNodeSwitch", (36.3, -36.53), "Frame.009", (("False", "Group Input", "Taget Segment Manual"), ("Switch", "Reroute", "Output"), ("True", "Reroute.007", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (30.26, -212.24), "Frame.009", (("False", "Group Input", "Side Manual"), ("Switch", "Reroute", "Output"), ("True", "Reroute.009", "Output"), )),
            "Value to String": ("FunctionNodeValueToString", (30.21, -30.2), "Frame.006", (("Value", "Reroute.007", "Output"), )),
            "Value to String.001": ("FunctionNodeValueToString", (30.22, -30.35), "Frame.005", (("Value", "Reroute.009", "Output"), )),
            "Warning.001": ("GeometryNodeWarning", (387.81, -80.57), "Frame.006", (("Message", "Join Strings.001", "String"), ("Show", "Reroute.023", "Output"), )),
            "Warning.002": ("GeometryNodeWarning", (387.82, -80.71), "Frame.005", (("Message", "Join Strings.002", "String"), ("Show", "Reroute.023", "Output"), )),
        }