from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReverseSegment import SPReverseSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPWireSegmentIntersection import SPWireSegmentIntersection
from nodebpy_lib.utils.SPCommonPointOf2Segments import SPCommonPointOf2Segments
from nodebpy_lib.utils.SPMergeToWireAndPreserveAttribute import SPMergeToWireAndPreserveAttribute


class SPCutWireWithSegment(CustomGeometryGroup):
    _name = "SP - Cut Wire with Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cutter = tree.inputs.geometry("Cutter", description="Geometry to remove attributes from")
        wire = tree.inputs.geometry("Wire")
        segment_index = tree.inputs.integer("Segment Index", 0)
        segment_count = tree.inputs.integer("Segment Count", 0)
        is_closed = tree.inputs.boolean("Is Closed", False)
        keep_other_side = tree.inputs.boolean("Keep Other Side", False, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -5, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        sp_wire_segment_intersection = SPWireSegmentIntersection(**{"Cutter Segment": cutter, "Cutted Wire": wire, "Segment index": segment_index, "Segment Count": segment_count, "Is Closed": is_closed}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=253.36)
        with g.Frame("Altered (no need to check both currently)"):
            sample_index = g.SampleIndex.instance.boolean(sp_wire_segment_intersection.o.cutter_fragments, g.NamedAttribute.boolean("Altered").o.attribute)
            sample_index_1 = g.SampleIndex.instance.boolean(sp_wire_segment_intersection.o.cutted_fragments, g.NamedAttribute.boolean("Altered").props(mute=True).o.attribute).props(mute=True)
            boolean_math = (sample_index.o.value | sample_index_1).props(mute=True)
        remove_named_attribute = g.RemoveNamedAttribute(geometry=sp_wire_segment_intersection.o.cutter_fragments, name="Altered")
        remove_named_attribute_1 = g.RemoveNamedAttribute(geometry=sp_wire_segment_intersection.o.cutted_fragments, name="Altered")
        reroute = g.Reroute(input=keep_other_side).props(width=9.5)
        with g.Frame("Select fragments"):
            named_attribute = g.NamedAttribute.boolean("IsReversed")
            separate_geometry = (
                g.Reroute(input=remove_named_attribute.o.geometry).props(width=9.5)
                >> g.SeparateGeometry.instance(selection=named_attribute.o.attribute)
            )
            realize_instances = g.RealizeInstances(geometry=separate_geometry.o.selection, realize_to_point_domain=True).props(hide=True)
            sp_reverse_segment = SPReverseSegment(Segment=realize_instances, **{"Segment Info": SPSegmentInfo(**{"Segment CP": realize_instances}).props(width=180.0, hide=True)}).props(width=246.71)
            separate_geometry_1 = (
                g.Reroute(input=remove_named_attribute_1.o.geometry).props(width=9.5)
                >> g.SeparateGeometry.instance(selection=named_attribute.o.attribute)
            )
            switch = reroute.o.output.switch.geometry(separate_geometry_1.o.inverted, separate_geometry_1.o.selection)
            sp_common_point_of_2_segments = SPCommonPointOf2Segments(**{"Segment 1": realize_instances, "Segment 2": g.RealizeInstances(switch), "Max Distance": 0.0001}).props(width=246.71, warning_propagation="NONE")
            boolean_math_1 = (g.Compare.integer.equal(sp_common_point_of_2_segments.o.index_on_segment_1, 0).o.result | g.Compare.integer.equal(sp_common_point_of_2_segments.o.index_on_segment_2, 0)).props(hide=True)
            switch_1 = boolean_math_1.switch.geometry(separate_geometry.o.selection, g.GeometryToInstance(sp_reverse_segment).props(hide=True))
            join_geometry = g.JoinGeometry((switch_1, switch))
        sp_merge_to_wire_and_preserve_attribute = SPMergeToWireAndPreserveAttribute(**{"Wire Fragments": join_geometry}).props(width=253.42)
        join_geometry_1 = g.JoinGeometry((remove_named_attribute, reroute.o.output.switch.geometry(true=remove_named_attribute_1)))
        (
            boolean_math.switch.geometry(g.RealizeInstances(join_geometry_1), sp_merge_to_wire_and_preserve_attribute)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1431.37, -270.51), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (432.79, -127.3), "Frame.001", (("Boolean", "Sample Index", "Value"), ("Boolean#1", "Sample Index.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (1233.43, -152.95), "Frame", (("A", "Group.004", "Index on Segment 1"), )),
            "Compare.001": ("FunctionNodeCompare", (1231.87, -332.64), "Frame", (("A", "Group.004", "Index on Segment 2"), )),
            "Frame": ("NodeFrame", (-552.18, 4.27), None, ()),
            "Frame.001": ("NodeFrame", (149.82, 914.86), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1209.94, -98.23), "Frame", (("Geometry", "Group.003", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (-1161.18, 128.09), None, (("Cutted Wire", "Group Input", "Wire"), ("Cutter Segment", "Group Input", "Cutter"), ("Is Closed", "Group Input", "Is Closed"), ("Iterations", "Group Input", "Iterations"), ("Segment Count", "Group Input", "Segment Count"), ("Segment index", "Group Input", "Segment Index"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group Input": ("NodeGroupInput", (-1429.62, -24.39), None, ()),
            "Group Output": ("NodeGroupOutput", (2524.62, -29.46), None, (("Geometry", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1560.09, -436.73), None, (("Wire Fragments", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (922.91, -36.16), "Frame", (("Segment", "Realize Instances.001", "Geometry"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Group.004": ("GeometryNodeGroup", (928.34, -226.02), "Frame", (("Segment 1", "Realize Instances.001", "Geometry"), ("Segment 2", "Realize Instances", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1870.23, -510.82), "Frame", (("Geometry", "Switch.001", "Output"), ("Geometry", "Switch.002", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (375.66, 278.45), None, (("Geometry", "Remove Named Attribute", "Geometry"), ("Geometry", "Switch.004", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (29.81, -403.43), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.29, -47.61), "Frame.001", ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (30.29, -273.4), "Frame.001", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (723.34, -336.22), "Frame", (("Geometry", "Switch.002", "Output"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (648.54, -117.34), "Frame", (("Geometry", "Separate Geometry", "Selection"), )),
            "Realize Instances.002": ("GeometryNodeRealizeInstances", (566.44, 261.67), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (-808.09, 77.31), None, (("Geometry", "Group", "Cutter Fragments"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (-812.12, -32.6), None, (("Geometry", "Group", "Cutted Fragments"), )),
            "Reroute": ("NodeReroute", (-889.71, -314.51), None, (("Input", "Group Input", "Keep Other Side"), )),
            "Reroute.002": ("NodeReroute", (170.63, -373.02), "Frame", (("Input", "Remove Named Attribute.001", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (183.65, -351.69), "Frame", (("Input", "Remove Named Attribute", "Geometry"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (673.3, -173.71), "Frame", (("Segment CP", "Realize Instances.001", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (221.19, -36.24), "Frame.001", (("Geometry", "Group", "Cutter Fragments"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (221.19, -262.03), "Frame.001", (("Geometry", "Group", "Cutted Fragments"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (262.02, -254.73), "Frame", (("Geometry", "Reroute.003", "Output"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate Geometry.006": ("GeometryNodeSeparateGeometry", (262.09, -434.72), "Frame", (("Geometry", "Reroute.002", "Output"), ("Selection", "Named Attribute", "Attribute"), )),
            "Switch": ("GeometryNodeSwitch", (2131.99, 225.0), None, (("False", "Realize Instances.002", "Geometry"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Group.001", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1651.51, -218.26), "Frame", (("False", "Separate Geometry", "Selection"), ("Switch", "Boolean Math", "Boolean"), ("True", "Geometry to Instance", "Instances"), )),
            "Switch.002": ("GeometryNodeSwitch", (502.44, -542.73), "Frame", (("False", "Separate Geometry.006", "Inverted"), ("Switch", "Reroute", "Output"), ("True", "Separate Geometry.006", "Selection"), )),
            "Switch.004": ("GeometryNodeSwitch", (198.88, 203.0), None, (("Switch", "Reroute", "Output"), ("True", "Remove Named Attribute.001", "Geometry"), )),
        }