from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class SPGridFromSegments(CustomGeometryGroup):
    _name = "SP - Grid From Segments"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cvs_segment_1 = tree.inputs.geometry("CVs Segment 1", description="Geometry to sample a value on")
        invert_1 = tree.inputs.boolean("Invert 1", False, structure_type="SINGLE", force_non_field=True)
        cvs_segment_2 = tree.inputs.geometry("CVs Segment 2", description="Geometry to sample a value on")
        invert_2 = tree.inputs.boolean("Invert 2", False, structure_type="SINGLE", force_non_field=True)
        cvs_segment_3 = tree.inputs.geometry("CVs Segment 3", description="Geometry to sample a value on")
        invert_3 = tree.inputs.boolean("Invert 3", False, structure_type="SINGLE", force_non_field=True)
        cvs_segment_4 = tree.inputs.geometry("CVs Segment 4", description="Geometry to sample a value on")
        invert_4 = tree.inputs.boolean("Invert 4", False, structure_type="SINGLE", force_non_field=True)
        cvs_segment_5 = tree.inputs.geometry("CVs Segment 5", description="Geometry to sample a value on")
        invert_5 = tree.inputs.boolean("Invert 5", False, structure_type="SINGLE", force_non_field=True)
        cvs_segment_6 = tree.inputs.geometry("CVs Segment 6", description="Geometry to sample a value on")
        invert_6 = tree.inputs.boolean("Invert 6", False, structure_type="SINGLE", force_non_field=True)
        cvs_segment_7 = tree.inputs.geometry("CVs Segment 7", description="Geometry to sample a value on")
        invert_7 = tree.inputs.boolean("Invert 7", False, structure_type="SINGLE", force_non_field=True)
        cvs_segment_8 = tree.inputs.geometry("CVs Segment 8", description="Geometry to sample a value on")
        invert_8 = tree.inputs.boolean("Invert 8", False, structure_type="SINGLE", force_non_field=True)
        grid = tree.outputs.geometry("Grid")
        u_count = tree.outputs.integer("U Count")
        v_count = tree.outputs.integer("V Count")

        domain_size = g.DomainSize(cvs_segment_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        domain_size_1 = g.DomainSize(cvs_segment_3).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        domain_size_2 = g.DomainSize(cvs_segment_4).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        domain_size_3 = g.DomainSize(cvs_segment_5).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        domain_size_4 = g.DomainSize(cvs_segment_6).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        domain_size_5 = g.DomainSize(cvs_segment_7).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        domain_size_6 = g.DomainSize(cvs_segment_8).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        with g.Frame("Hey x)"):
            for_each = g.ForEachGeometryElementZone()
            for_each.generated_items.geometry(name="Geometry")
        index = g.Index()
        position = g.Position()
        reroute = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        reroute_1 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        with g.Frame():
            switch = invert_2.switch.integer(index, ((reroute_1.o.output - 1).props(hide=True) - index).props(hide=True)).props(hide=True)
            sample_index = g.SampleIndex.point.vector(cvs_segment_2, position, (switch % reroute_1).props(hide=True)).props(hide=True)
        with g.Frame():
            switch_1 = invert_1.switch.integer(index, ((reroute_1.o.output - 1).props(hide=True) - index).props(hide=True)).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(cvs_segment_1, position, switch_1).props(hide=True)
        with g.Frame():
            switch_2 = invert_3.switch.integer(index, ((reroute_1.o.output - 1).props(hide=True) - index).props(hide=True)).props(hide=True)
            sample_index_2 = g.SampleIndex.point.vector(cvs_segment_3, position, (switch_2 % reroute_1).props(hide=True)).props(hide=True)
        with g.Frame():
            switch_3 = invert_4.switch.integer(index, ((reroute_1.o.output - 1).props(hide=True) - index).props(hide=True)).props(hide=True)
            sample_index_3 = g.SampleIndex.point.vector(cvs_segment_4, position, (switch_3 % reroute_1).props(hide=True)).props(hide=True)
        with g.Frame():
            switch_4 = invert_5.switch.integer(index, ((reroute_1.o.output - 1).props(hide=True) - index).props(hide=True)).props(hide=True)
            sample_index_4 = g.SampleIndex.point.vector(cvs_segment_5, position, (switch_4 % reroute_1).props(hide=True)).props(hide=True)
        with g.Frame():
            switch_5 = invert_6.switch.integer(index, ((reroute_1.o.output - 1).props(hide=True) - index).props(hide=True)).props(hide=True)
            sample_index_5 = g.SampleIndex.point.vector(cvs_segment_6, position, (switch_5 % reroute_1).props(hide=True)).props(hide=True)
        with g.Frame():
            switch_6 = invert_7.switch.integer(index, ((reroute_1.o.output - 1).props(hide=True) - index).props(hide=True)).props(hide=True)
            sample_index_6 = g.SampleIndex.point.vector(cvs_segment_7, position, (switch_6 % reroute_1).props(hide=True)).props(hide=True)
        with g.Frame():
            switch_7 = invert_8.switch.integer(index, ((reroute_1.o.output - 1).props(hide=True) - index).props(hide=True)).props(hide=True)
            sample_index_7 = g.SampleIndex.point.vector(cvs_segment_8, position, (switch_7 % reroute_1).props(hide=True)).props(hide=True)
        switch_8 = g.Compare.integer.not_equal(domain_size_1.o.point_count, 0).props(hide=True).o.result.switch.integer(2, 3)
        switch_9 = g.Compare.integer.not_equal(domain_size_2.o.point_count, 0).props(hide=True).o.result.switch.integer(switch_8, 4)
        switch_10 = g.Compare.integer.not_equal(domain_size_3.o.point_count, 0).props(hide=True).o.result.switch.integer(switch_9, 5)
        switch_11 = g.Compare.integer.not_equal(domain_size_4.o.point_count, 0).props(hide=True).o.result.switch.integer(switch_10, 6)
        switch_12 = g.Compare.integer.not_equal(domain_size_5.o.point_count, 0).props(hide=True).o.result.switch.integer(switch_11, 7)
        switch_13 = g.Compare.integer.not_equal(domain_size_6.o.point_count, 0).props(hide=True).o.result.switch.integer(switch_12, 8)
        reroute_2 = g.Reroute(input=switch_13).props(width=19.0)
        index_switch = g.IndexSwitch.vector((g.Index().o.index // domain_size.o.point_count).props(hide=True), (sample_index_1, sample_index, sample_index_2, sample_index_3, sample_index_4, sample_index_5, sample_index_6, sample_index_7))
        (
            SPGridMesh(**{"U Count": reroute, "V Count": reroute_2})
            >> g.SetPosition(position=index_switch)
            >> grid
        )

        reroute >> u_count
        reroute_2 >> v_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (-369.2, 900.3), None, (("A", "Domain Size.002", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (-369.2, 865.94), None, (("A", "Domain Size.003", "Point Count"), )),
            "Compare.003": ("FunctionNodeCompare", (-369.2, 831.57), None, (("A", "Domain Size.004", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (-369.2, 797.21), None, (("A", "Domain Size.005", "Point Count"), )),
            "Compare.005": ("FunctionNodeCompare", (-369.2, 762.84), None, (("A", "Domain Size.006", "Point Count"), )),
            "Compare.006": ("FunctionNodeCompare", (-369.2, 728.48), None, (("A", "Domain Size.007", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-714.52, 373.77), None, (("Geometry", "Group Input", "CVs Segment 1"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-714.52, 308.61), None, (("Geometry", "Group Input", "CVs Segment 3"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (-714.52, 276.03), None, (("Geometry", "Group Input", "CVs Segment 4"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (-714.52, 243.45), None, (("Geometry", "Group Input", "CVs Segment 5"), )),
            "Domain Size.005": ("GeometryNodeAttributeDomainSize", (-714.52, 210.87), None, (("Geometry", "Group Input", "CVs Segment 6"), )),
            "Domain Size.006": ("GeometryNodeAttributeDomainSize", (-714.52, 178.3), None, (("Geometry", "Group Input", "CVs Segment 7"), )),
            "Domain Size.007": ("GeometryNodeAttributeDomainSize", (-714.52, 145.72), None, (("Geometry", "Group Input", "CVs Segment 8"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (30.36, -56.26), "Frame.008", ()),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (319.41, -59.13), "Frame.008", ()),
            "Frame": ("NodeFrame", (-171.53, -170.95), None, ()),
            "Frame.001": ("NodeFrame", (-178.94, -332.42), None, ()),
            "Frame.002": ("NodeFrame", (-169.41, -498.12), None, ()),
            "Frame.003": ("NodeFrame", (-142.41, -667.54), None, ()),
            "Frame.004": ("NodeFrame", (-154.06, 12.23), None, ()),
            "Frame.005": ("NodeFrame", (-140.82, -840.12), None, ()),
            "Frame.006": ("NodeFrame", (-131.29, -1011.65), None, ()),
            "Frame.007": ("NodeFrame", (-114.35, -1193.24), None, ()),
            "Frame.008": ("NodeFrame", (681.88, -332.96), None, ()),
            "Group Input": ("NodeGroupInput", (-995.8, 158.14), None, ()),
            "Group Output": ("NodeGroupOutput", (1099.0, 154.8), None, (("Grid", "Set Position.001", "Geometry"), ("U Count", "Reroute.001", "Output"), ("V Count", "Reroute", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (636.04, 58.89), None, (("0", "Sample Index.005", "Value"), ("1", "Sample Index.006", "Value"), ("2", "Sample Index.007", "Value"), ("3", "Sample Index.008", "Value"), ("4", "Sample Index.009", "Value"), ("5", "Sample Index.010", "Value"), ("6", "Sample Index.011", "Value"), ("7", "Sample Index.012", "Value"), ("Index", "Integer Math.004", "Value"), )),
            "Index.002": ("GeometryNodeInputIndex", (311.68, 181.37), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (-724.47, -895.71), None, ()),
            "Integer Math.004": ("FunctionNodeIntegerMath", (308.59, 105.76), None, (("Value", "Index.002", "Index"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (204.08, -81.56), "Frame", (("Value", "Switch", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (32.82, -98.72), "Frame", (("Value", "Integer Math.007", "Value"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (30.21, -60.12), "Frame", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (32.98, -97.12), "Frame.004", (("Value", "Integer Math.009", "Value"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (30.37, -58.52), "Frame.004", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (203.99, -81.53), "Frame.001", (("Value", "Switch.002", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (32.73, -98.69), "Frame.001", (("Value", "Integer Math.012", "Value"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (30.12, -60.09), "Frame.001", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (203.81, -81.4), "Frame.002", (("Value", "Switch.003", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (32.56, -98.56), "Frame.002", (("Value", "Integer Math.015", "Value"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (29.94, -59.96), "Frame.002", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (204.02, -81.59), "Frame.003", (("Value", "Switch.004", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (32.76, -98.75), "Frame.003", (("Value", "Integer Math.018", "Value"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (30.15, -60.15), "Frame.003", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (204.07, -83.46), "Frame.005", (("Value", "Switch.011", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (32.81, -100.61), "Frame.005", (("Value", "Integer Math.021", "Value"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (30.2, -62.02), "Frame.005", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (204.31, -81.67), "Frame.006", (("Value", "Switch.012", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (33.05, -98.83), "Frame.006", (("Value", "Integer Math.024", "Value"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (30.44, -60.23), "Frame.006", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.025": ("FunctionNodeIntegerMath", (204.11, -81.34), "Frame.007", (("Value", "Switch.013", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.026": ("FunctionNodeIntegerMath", (32.85, -98.49), "Frame.007", (("Value", "Integer Math.027", "Value"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.027": ("FunctionNodeIntegerMath", (30.23, -59.9), "Frame.007", (("Value", "Reroute.005", "Output"), )),
            "Position.004": ("GeometryNodeInputPosition", (-737.09, -787.12), None, ()),
            "Reroute": ("NodeReroute", (533.76, 198.52), None, (("Input", "Switch.010", "Output"), )),
            "Reroute.001": ("NodeReroute", (540.84, 225.02), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.005": ("NodeReroute", (-314.2, -51.28), None, (("Input", "Domain Size", "Point Count"), )),
            "SP - Raise or Lower Degree Bezier Patch.002": ("GeometryNodeGroup", (623.06, 311.38), None, (("U Count", "Reroute.001", "Output"), ("V Count", "Reroute", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (404.12, -39.02), "Frame.004", (("Geometry", "Group Input", "CVs Segment 1"), ("Index", "Switch.001", "Output"), ("Value", "Position.004", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (415.62, -75.87), "Frame", (("Geometry", "Group Input", "CVs Segment 2"), ("Index", "Integer Math.005", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (417.23, -58.44), "Frame.001", (("Geometry", "Group Input", "CVs Segment 3"), ("Index", "Integer Math.010", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (408.2, -71.35), "Frame.002", (("Geometry", "Group Input", "CVs Segment 4"), ("Index", "Integer Math.013", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (389.17, -64.15), "Frame.003", (("Geometry", "Group Input", "CVs Segment 5"), ("Index", "Integer Math.016", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (385.55, -39.13), "Frame.005", (("Geometry", "Group Input", "CVs Segment 6"), ("Index", "Integer Math.019", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (395.57, -59.34), "Frame.006", (("Geometry", "Group Input", "CVs Segment 7"), ("Index", "Integer Math.022", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (394.14, -66.33), "Frame.007", (("Geometry", "Group Input", "CVs Segment 8"), ("Index", "Integer Math.025", "Value"), ("Value", "Position.004", "Position"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (846.3, 222.84), None, (("Geometry", "SP - Raise or Lower Degree Bezier Patch.002", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (197.56, -39.29), "Frame", (("False", "Index.003", "Index"), ("Switch", "Group Input", "Invert 2"), ("True", "Integer Math.006", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (196.75, -66.71), "Frame.004", (("False", "Index.003", "Index"), ("Switch", "Group Input", "Invert 1"), ("True", "Integer Math.008", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (197.47, -39.26), "Frame.001", (("False", "Index.003", "Index"), ("Switch", "Group Input", "Invert 3"), ("True", "Integer Math.011", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (197.3, -39.13), "Frame.002", (("False", "Index.003", "Index"), ("Switch", "Group Input", "Invert 4"), ("True", "Integer Math.014", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (197.5, -39.32), "Frame.003", (("False", "Index.003", "Index"), ("Switch", "Group Input", "Invert 5"), ("True", "Integer Math.017", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (-146.75, 1264.87), None, (("Switch", "Compare.001", "Result"), )),
            "Switch.006": ("GeometryNodeSwitch", (-146.75, 1110.84), None, (("False", "Switch.005", "Output"), ("Switch", "Compare.002", "Result"), )),
            "Switch.007": ("GeometryNodeSwitch", (-146.75, 956.81), None, (("False", "Switch.006", "Output"), ("Switch", "Compare.003", "Result"), )),
            "Switch.008": ("GeometryNodeSwitch", (-146.75, 802.78), None, (("False", "Switch.007", "Output"), ("Switch", "Compare.004", "Result"), )),
            "Switch.009": ("GeometryNodeSwitch", (-146.75, 648.74), None, (("False", "Switch.008", "Output"), ("Switch", "Compare.005", "Result"), )),
            "Switch.010": ("GeometryNodeSwitch", (-146.75, 494.71), None, (("False", "Switch.009", "Output"), ("Switch", "Compare.006", "Result"), )),
            "Switch.011": ("GeometryNodeSwitch", (197.55, -41.19), "Frame.005", (("False", "Index.003", "Index"), ("Switch", "Group Input", "Invert 6"), ("True", "Integer Math.020", "Value"), )),
            "Switch.012": ("GeometryNodeSwitch", (197.8, -39.4), "Frame.006", (("False", "Index.003", "Index"), ("Switch", "Group Input", "Invert 7"), ("True", "Integer Math.023", "Value"), )),
            "Switch.013": ("GeometryNodeSwitch", (197.59, -39.07), "Frame.007", (("False", "Index.003", "Index"), ("Switch", "Group Input", "Invert 8"), ("True", "Integer Math.026", "Value"), )),
        }