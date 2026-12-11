from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPWireInfo import SPWireInfo


class SPSegmentIndexFlatList(CustomGeometryGroup):
    _name = "SP - Segment Index Flat List"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_segment_index_flat_list", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wires = tree.inputs.geometry("Wires", description="Geometry to split into instances")
        realized_wires = tree.outputs.geometry("Realized Wires", description="Result of joining generated geometries from each iteration")
        wire_index = tree.outputs.integer("Wire Index")
        segment_index = tree.outputs.integer("Segment Index", attribute_domain="EDGE")
        wires_instances = tree.outputs.geometry("Wires Instances", description="The original input geometry with potentially new attributes that are output by the zone")
        is_closed = tree.outputs.boolean("Is Closed", description="Attribute on the geometry above")
        segment_count = tree.outputs.integer("Segment Count", description="Attribute on the geometry above")
        unclamped_periodic = tree.outputs.boolean("Unclamped periodic", description="Attribute on the geometry above")
        total_segment_count = tree.outputs.integer("Total Segment Count")

        with g.Frame("Wire iterator"):
            for_each = g.ForEachGeometryElementZone.instance(geometry=wires)
            is_closed_1 = for_each.main_items.boolean(name="Is Closed")
            segment_count_1 = for_each.main_items.integer(name="Segment Count")
            unclamped_periodic_1 = for_each.main_items.boolean(name="Unclamped periodic")
            geometry = for_each.generated_items.geometry(name="Geometry")
            wire_index_1 = for_each.generated_items.integer(name="Wire Index", domain="EDGE")
            segment_index_1 = for_each.generated_items.integer(name="Segment Index", domain="EDGE")
            realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, depth=1, realize_to_point_domain=True)
            sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": realize_instances}).props(width=224.0)
            sp_wire_info = SPWireInfo(**{"Is Closed": sp_is_wire_closed}).props(width=301.69)
            sample_index = g.SampleIndex.point.integer(realize_instances, sp_wire_info.o.segment_count).props(width=104.34, hide=True)
            sample_index_1 = g.SampleIndex.point.boolean(realize_instances, sp_wire_info.o.unclamped_periodic).props(width=104.34, hide=True)
            sp_is_wire_closed >> is_closed_1.input
            sample_index >> segment_count_1.input
            sample_index_1 >> unclamped_periodic_1.input
            realize_instances >> geometry.input
            for_each.index >> wire_index_1.input
            sp_wire_info >> segment_index_1.input
        with g.Frame("Segment Index"):
            with g.Frame("Per wire offset"):
                sample_index_2 = g.SampleIndex.instance.integer(for_each.output, segment_count_1.output.instance.trailing(), g.Index())
            sample_index_3 = g.SampleIndex.edge.integer(geometry.output, sample_index_2, wire_index_1.output).props(label="Transfer to edge domain", width=172.35)
            (
                (sample_index_3.o.value + segment_index_1.output).props(width=100.0, hide=True)
                >> segment_index
            )
        accumulate_field = segment_count_1.output.instance.total().props(hide=True, hide_inputs=["Group ID"], hide_outputs=["Leading", "Trailing"])
        sample_index_4 = g.SampleIndex.instance.integer(for_each.output, accumulate_field).props(hide=True)

        geometry.output >> realized_wires
        wire_index_1.output >> wire_index
        for_each.output >> wires_instances
        is_closed_1.output >> is_closed
        segment_count_1.output >> segment_count
        unclamped_periodic_1.output >> unclamped_periodic
        sample_index_4 >> total_segment_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (980.06, -495.72), None, (("Value", "For Each Geometry Element Output", "Segment Count"), )),
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (34.16, -51.07), "Frame", (("Value", "For Each Geometry Element Output", "Segment Count"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (30.06, -56.06), "Frame.007", (("Geometry", "Group Input", "Wires"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1136.46, -65.46), "Frame.007", (("Geometry", "Realize Instances.001", "Geometry"), ("Is Closed", "SP - Is Wire Closed", "Is Closed"), ("Segment Count", "Sample Index.004", "Value"), ("Segment Index", "Group.008", "Segment Index"), ("Unclamped periodic", "Sample Index.007", "Value"), ("Wire Index", "For Each Geometry Element Input", "Index"), )),
            "Frame": ("NodeFrame", (30.18, -36.04), "Frame.018", ()),
            "Frame.007": ("NodeFrame", (-910.06, -49.2), None, ()),
            "Frame.018": ("NodeFrame", (612.0, 291.25), None, ()),
            "Group Input": ("NodeGroupInput", (-1142.55, -175.8), None, ()),
            "Group Output": ("NodeGroupOutput", (1659.79, -258.15), None, (("Is Closed", "For Each Geometry Element Output", "Is Closed"), ("Realized Wires", "For Each Geometry Element Output", "Geometry#1"), ("Segment Count", "For Each Geometry Element Output", "Segment Count"), ("Segment Index", "Integer Math", "Value"), ("Total Segment Count", "Sample Index", "Value"), ("Unclamped periodic", "For Each Geometry Element Output", "Unclamped periodic"), ("Wire Index", "For Each Geometry Element Output", "Wire Index"), ("Wires Instances", "For Each Geometry Element Output", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (615.97, -231.0), "Frame.007", (("Is Closed", "SP - Is Wire Closed", "Is Closed"), )),
            "Index.001": ("GeometryNodeInputIndex", (30.14, -259.54), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (702.91, -291.58), "Frame.018", (("Value", "Sample Index.005", "Value"), ("Value#1", "For Each Geometry Element Output", "Segment Index"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (197.73, -160.56), "Frame.007", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "SP - Is Wire Closed": ("GeometryNodeGroup", (371.79, -248.51), "Frame.007", (("Wire Control Geom", "Realize Instances.001", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (984.11, -456.39), None, (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Value", "Accumulate Field", "Total"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (991.92, -127.05), "Frame.007", (("Geometry", "Realize Instances.001", "Geometry"), ("Value", "Group.008", "Segment Count"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (495.36, -98.28), "Frame.018", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Index", "For Each Geometry Element Output", "Wire Index"), ("Value", "Sample Index.006", "Value"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (247.49, -36.2), "Frame", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Index.001", "Index"), ("Value", "Accumulate Field.001", "Trailing"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (989.5, -174.9), "Frame.007", (("Geometry", "Realize Instances.001", "Geometry"), ("Value", "Group.008", "Unclamped periodic"), )),
        }