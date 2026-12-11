from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPWireSegmentsCountsNotAccurate(CustomGeometryGroup):
    _name = "SP - Wire Segments Counts Not accurate"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_wire_segments_counts_not_accurate", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment_count = tree.inputs.integer("Segment Count", 0)
        point_count = tree.inputs.integer("Point Count", 0)
        segment_index = tree.inputs.integer("Segment index", 0)
        cp_count = tree.outputs.integer("CP Count")

        with g.Frame("CP Count"):
            repeat_zone = g.RepeatZone(segment_count + 1)
            repeat_zone.items.geometry(name="Geometry")
            cp_count_1 = repeat_zone.items.integer(name="CP Count")
            reroute = g.Reroute(input=repeat_zone.iteration).props(width=19.0)
            reroute_1 = g.Reroute(input=segment_index).props(width=19.0)
            compare = g.Compare.integer.equal(reroute_1.o.output.point.at(((g.Index().o.index - 1) % point_count).props(hide=True)), reroute).props(hide=True)
            boolean_math = (g.Compare.integer.equal(reroute_1, reroute).props(hide=True).o.result | compare).props(hide=True)
            sample_index = g.SampleIndex.point.integer(geometry, g.AccumulateField.point.integer(boolean_math).o.total)
            switch = g.Compare.integer.equal(g.Index(), repeat_zone.iteration).o.result.switch.integer(cp_count_1.current, sample_index)
            switch >> cp_count_1.next

        cp_count_1.result >> cp_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.003": ("GeometryNodeAccumulateField", (1153.95, -398.07), "Frame.012", (("Value", "Boolean Math", "Boolean"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (943.37, -406.38), "Frame.012", (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Compare.010", "Result"), )),
            "Compare.008": ("FunctionNodeCompare", (779.6, -386.54), "Frame.012", (("A", "Reroute.017", "Output"), ("B", "Reroute.015", "Output"), )),
            "Compare.010": ("FunctionNodeCompare", (780.57, -429.93), "Frame.012", (("A", "Evaluate at Index.004", "Value"), ("B", "Reroute.015", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (1636.5, -59.99), "Frame.012", (("A", "Index.002", "Index"), ("B", "Repeat Input.002", "Iteration"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (577.8, -467.38), "Frame.012", (("Index", "Integer Math.001", "Value"), ("Value", "Reroute.017", "Output"), )),
            "Frame.012": ("NodeFrame", (-986.82, 311.33), None, ()),
            "Group Input": ("NodeGroupInput", (-1236.84, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1256.24, 145.26), None, (("CP Count", "Repeat Output.002", "CP Count"), )),
            "Index": ("GeometryNodeInputIndex", (29.93, -545.32), "Frame.012", ()),
            "Index.002": ("GeometryNodeInputIndex", (1435.22, -107.14), "Frame.012", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (198.08, -502.24), "Frame.012", (("Value", "Index", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (378.36, -564.91), "Frame.012", (("Value", "Integer Math", "Value"), ("Value#1", "Group Input", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (267.29, -189.86), "Frame.012", (("Value", "Group Input", "Segment Count"), )),
            "Repeat Input.002": ("GeometryNodeRepeatInput", (480.06, -145.34), "Frame.012", (("Iterations", "Integer Math.002", "Value"), )),
            "Repeat Output.002": ("GeometryNodeRepeatOutput", (2016.47, -56.39), "Frame.012", (("CP Count", "Switch.007", "Output"), )),
            "Reroute.015": ("NodeReroute", (710.82, -437.94), "Frame.012", (("Input", "Repeat Input.002", "Iteration"), )),
            "Reroute.017": ("NodeReroute", (479.63, -398.14), "Frame.012", (("Input", "Group Input", "Segment index"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (1447.59, -219.54), "Frame.012", (("Geometry", "Group Input", "Geometry"), ("Value", "Accumulate Field.003", "Total"), )),
            "Switch.007": ("GeometryNodeSwitch", (1815.22, -125.01), "Frame.012", (("False", "Repeat Input.002", "CP Count"), ("Switch", "Compare.011", "Result"), ("True", "Sample Index.008", "Value"), )),
        }