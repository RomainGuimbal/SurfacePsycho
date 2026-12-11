from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBlendCurveIntern import SPBlendCurveIntern


class SPBlendSegmentPairsIntern(CustomGeometryGroup):
    _name = "SP - Blend Segment Pairs [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_blend_segment_pairs_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        input_1 = tree.inputs.integer("Input", 0)
        segment_instances = tree.inputs.geometry("Segment Instances")
        bundle = tree.inputs.bundle("Bundle")
        tension_offset = tree.inputs.float("Tension offset", 0.0)
        geometry = tree.outputs.geometry("Geometry", description="Result of joining generated geometries from each iteration")

        reroute = g.Reroute(input=g.Reroute(input=tension_offset).props(label="Tension offset at corner", width=19.0).o.output).props(width=19.0)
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
        reroute_2 = g.Reroute(input=influence.output).props(width=19.0)
        reroute_3 = g.Reroute(input=skip_influence_0.output).props(width=19.0)
        reroute_4 = g.Reroute(input=segment_count.output).props(width=19.0)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(reroute_4).props(width=100.0, hide=True))
        geometry_1 = for_each.generated_items.geometry(name="Geometry")
        reroute_5 = g.Reroute(input=for_each.index).props(width=19.0)
        with g.Frame("side 1"):
            reroute_6 = g.Reroute(input=segment_instances).props(width=19.0)
            separate_geometry = g.SeparateGeometry.instance(reroute_6, g.Compare.integer.equal(g.Index(), reroute_5).props(hide=True))
            realize_instances = g.RealizeInstances(geometry=separate_geometry.o.selection, realize_all=False, depth=1, realize_to_point_domain=True)
        reroute_7 = g.Reroute(input=g.Reroute(input=fillet.output).props(width=19.0).o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=g.Reroute(input=method.output).props(label="Method", width=19.0).o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=g.Reroute(input=reroute_4.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=g.Reroute(input=continuity_level.output).props(width=19.0).o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=g.Reroute(input=point_count.output).props(width=19.0).o.output).props(width=19.0)
        integer_math = ((for_each.index + 1).props(width=100.0, hide=True) % reroute_13).props(hide=True)
        integer_math_1 = (integer_math % reroute_10).props(hide=True)
        with g.Frame("side 2"):
            separate_geometry_1 = g.SeparateGeometry.instance(reroute_6, g.Compare.integer.equal(g.Index(), integer_math_1).props(hide=True))
            realize_instances_1 = g.RealizeInstances(geometry=separate_geometry_1.o.selection, realize_all=False, depth=1, realize_to_point_domain=True)
        reroute_14 = g.Reroute(input=integer_math).props(width=19.0)
        reroute_15 = g.Reroute(input=g.Reroute(input=wire.output).props(width=19.0).o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=g.Reroute(input=reroute_15.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Skip"):
            with g.Frame("Bezier only"):
                reroute_17 = g.Reroute(input=input_1).props(width=19.0)
                reroute_18 = g.Reroute(input=input).props(width=19.0)
                compare = g.Compare.integer.not_equal(g.SampleIndex.instance.integer(reroute_18, reroute_17, reroute_5).props(hide=True), 0)
                compare_1 = g.Compare.integer.not_equal(g.SampleIndex.instance.integer(reroute_18, reroute_17, integer_math_1).props(hide=True), 0)
                boolean_math = (compare.o.result | compare_1).props(width=100.0, hide=True)
            with g.Frame("0 Influence"):
                sample_index = g.SampleIndex.point.boolean(reroute_16, g.Compare.float.equal(reroute_2, 0.0, 0.0), reroute_14)
                boolean_math_1 = sample_index.o.value & (~reroute_3.o.output).props(hide=True)
            boolean_math_2 = (boolean_math | boolean_math_1).props(hide=True)
        reroute_19 = g.Reroute(input=g.Reroute(input=cp_length.output).props(label="Segment CP Length", width=19.0).o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        with g.Frame("Tension prepare"):
            math_1 = reroute_7.o.output * reroute_3.o.output.switch.float(influence.output, 1.0) * 2.0
        with g.Frame("Factor"):
            reroute_21 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            math_2 = (1.0 / (1.0 - math_1) - 1.0).props(hide=True)
            math_3 = (math_2 + reroute_21).props(hide=True)
            math_4 = (reroute_21.o.output + math_2).props(hide=True)
        with g.Frame("Distance"):
            reroute_22 = g.Reroute(input=reroute_20.o.output).props(label="Chain length (after trim)", width=19.0)
            sample_index_1 = g.SampleIndex.point.float(realize_instances, reroute_22).props(label="Chain length", hide=True)
            sample_index_2 = g.SampleIndex.point.float(realize_instances_1, reroute_22).props(label="Chain length", hide=True)
            math_5 = (math_1 + reroute_1).props(hide=True)
            math_6 = (math_5 / sample_index_2).props(hide=True)
            math_7 = (math_5 / sample_index_1).props(hide=True)
        with g.Frame("Tension method"):
            reroute_23 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            reroute_24 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            reroute_25 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            sample_index_3 = g.SampleIndex.point.float(reroute_25, g.IndexSwitch.float(reroute_23, (math_3, math_7, math_7)).props(width=203.48), reroute_24)
            sample_index_4 = g.SampleIndex.point.float(reroute_25, g.IndexSwitch.float(reroute_23, (math_4, math_6, math_6)).props(width=203.48), reroute_24)
        sp_blend_curve_intern = SPBlendCurveIntern(**{"Continuity End 1": reroute_12, "Continuity End 2": reroute_12}, _named_links=[("Target Segment", realize_instances), ("Switch Target End", True), ("Tension", sample_index_3), ("Target Segment", realize_instances_1), ("Tension", sample_index_4)]).props(width=348.75)
        boolean_math_2.switch.geometry(sp_blend_curve_intern) >> geometry_1.input
        viewer = g.Viewer()
        viewer.items.geometry(sp_blend_curve_intern, "Geometry")
        viewer.items.float(sample_index_4, "Value")

        geometry_1.output >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (408.78, -181.72), "Frame.003", (("Boolean", "Compare.018", "Result"), ("Boolean#1", "Compare.019", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (392.63, -177.05), "Frame.015", (("Boolean", "Reroute.008", "Output"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (756.75, -421.23), "Frame.004", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Boolean Math.008", "Boolean"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (406.38, -35.91), "Frame.015", (("Boolean", "Sample Index.012", "Value"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Compare.010": ("FunctionNodeCompare", (31.81, -155.47), "Frame.005", (("A", "Index", "Index"), ("B", "Reroute.012", "Output"), )),
            "Compare.013": ("FunctionNodeCompare", (30.22, -56.09), "Frame.015", (("A", "Reroute.003", "Output"), )),
            "Compare.016": ("FunctionNodeCompare", (31.39, -124.88), "Frame.022", (("A", "Index.001", "Index"), ("B", "Integer Math.005", "Value"), )),
            "Compare.018": ("FunctionNodeCompare", (246.79, -36.15), "Frame.003", (("A", "Sample Index.005", "Value"), )),
            "Compare.019": ("FunctionNodeCompare", (246.23, -194.58), "Frame.003", (("A", "Sample Index.006", "Value"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (-1194.85, 100.19), None, (("Geometry", "Points.002", "Points"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (2268.89, -21.85), None, (("Geometry", "Switch.009", "Output"), )),
            "Frame.003": ("NodeFrame", (51.58, -36.04), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (1073.12, 783.07), None, ()),
            "Frame.005": ("NodeFrame", (-81.53, 389.68), None, ()),
            "Frame.012": ("NodeFrame", (-1259.47, -404.96), None, ()),
            "Frame.015": ("NodeFrame", (30.18, -433.09), "Frame.004", ()),
            "Frame.016": ("NodeFrame", (957.52, -378.61), None, ()),
            "Frame.020": ("NodeFrame", (397.76, -851.21), None, ()),
            "Frame.021": ("NodeFrame", (-13.76, -504.49), None, ()),
            "Frame.022": ("NodeFrame", (-99.53, 99.04), None, ()),
            "Group Input": ("NodeGroupInput", (-2719.11, 448.5), None, ()),
            "Group Output": ("NodeGroupOutput", (2635.63, -74.6), None, (("Geometry", "For Each Geometry Element Output.002", "Geometry#1"), )),
            "Group.011": ("GeometryNodeGroup", (1652.59, -101.22), None, (("Continuity End 1", "Reroute.002", "Output"), ("Continuity End 2", "Reroute.002", "Output"), ("Target Segment", "Realize Instances", "Geometry"), ("Target Segment#1", "Realize Instances.001", "Geometry"), ("Tension", "Sample Index.013", "Value"), ("Tension#1", "Sample Index.014", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (30.44, -190.49), "Frame.005", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (130.03, -95.01), "Frame.016", (("0", "Math.032", "Value"), ("1", "Math.034", "Value"), ("2", "Math.034", "Value"), ("Index", "Reroute.005", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (128.31, -299.23), "Frame.016", (("0", "Math.042", "Value"), ("1", "Math.033", "Value"), ("2", "Math.033", "Value"), ("Index", "Reroute.005", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (30.32, -157.38), "Frame.022", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-1007.05, 19.04), None, (("Value", "For Each Geometry Element Input.002", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-757.3, -172.35), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Reroute.084", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-372.99, 76.56), None, (("Value", "Integer Math.004", "Value"), ("Value#1", "Reroute.072", "Output"), )),
            "Math.014": ("ShaderNodeMath", (196.53, -40.62), "Frame.021", (("Value#1", "Math.026", "Value"), )),
            "Math.026": ("ShaderNodeMath", (30.3, -35.92), "Frame.021", (("Value#1", "Math.028", "Value"), )),
            "Math.028": ("ShaderNodeMath", (377.75, -41.03), "Frame.012", (("Value", "Math.036", "Value"), )),
            "Math.032": ("ShaderNodeMath", (563.38, -71.64), "Frame.021", (("Value", "Math.041", "Value"), ("Value#1", "Reroute.063", "Output"), )),
            "Math.033": ("ShaderNodeMath", (294.74, -92.99), "Frame.020", (("Value", "Math.035", "Value"), ("Value#1", "Sample Index.008", "Value"), )),
            "Math.034": ("ShaderNodeMath", (294.04, -55.7), "Frame.020", (("Value", "Math.035", "Value"), ("Value#1", "Sample Index.011", "Value"), )),
            "Math.035": ("ShaderNodeMath", (100.12, -120.02), "Frame.020", (("Value", "Math.028", "Value"), ("Value#1", "Reroute.050", "Output"), )),
            "Math.036": ("ShaderNodeMath", (208.03, -42.2), "Frame.012", (("Value", "Reroute.049", "Output"), ("Value#1", "Switch.011", "Output"), )),
            "Math.041": ("ShaderNodeMath", (377.03, -137.51), "Frame.021", (("Value", "Math.014", "Value"), )),
            "Math.042": ("ShaderNodeMath", (562.3, -112.28), "Frame.021", (("Value", "Reroute.063", "Output"), ("Value#1", "Math.041", "Value"), )),
            "Points.002": ("GeometryNodePoints", (-1322.73, 8.76), None, (("Count", "Reroute.013", "Output"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (389.38, -89.52), "Frame.005", (("Geometry", "Separate Geometry.003", "Selection"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (415.76, -35.87), "Frame.022", (("Geometry", "Separate Geometry.005", "Selection"), )),
            "Reroute": ("NodeReroute", (84.62, -106.1), "Frame.005", (("Input", "Group Input", "Segment Instances"), )),
            "Reroute.001": ("NodeReroute", (-1780.63, 48.0), None, (("Input", "Separate Bundle.001", "CP Length"), )),
            "Reroute.002": ("NodeReroute", (1594.54, -348.62), None, (("Input", "Reroute.082", "Output"), )),
            "Reroute.003": ("NodeReroute", (-1780.44, -81.58), None, (("Input", "Separate Bundle.001", "Influence"), )),
            "Reroute.004": ("NodeReroute", (-1780.63, -46.69), None, (("Input", "Separate Bundle.001", "Fillet"), )),
            "Reroute.005": ("NodeReroute", (35.21, -87.74), "Frame.016", (("Input", "Reroute.066", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1770.61, -191.01), None, (("Input", "Separate Bundle.001", "Continuity Level"), )),
            "Reroute.008": ("NodeReroute", (-1780.63, -108.69), None, (("Input", "Separate Bundle.001", "Skip Influence 0"), )),
            "Reroute.011": ("NodeReroute", (-1780.63, 18.28), None, (("Input", "Separate Bundle.001", "Method"), )),
            "Reroute.012": ("NodeReroute", (-239.83, 98.59), None, (("Input", "For Each Geometry Element Input.002", "Index"), )),
            "Reroute.013": ("NodeReroute", (-1780.63, -18.65), None, (("Input", "Separate Bundle.001", "Segment Count"), )),
            "Reroute.015": ("NodeReroute", (-1780.63, 75.63), None, (("Input", "Separate Bundle.001", "Point Count"), )),
            "Reroute.032": ("NodeReroute", (-1770.61, -211.89), None, (("Input", "Group Input", "Tension offset"), )),
            "Reroute.045": ("NodeReroute", (35.21, -51.91), "Frame.020", (("Input", "Reroute.088", "Output"), )),
            "Reroute.047": ("NodeReroute", (-201.91, -193.66), None, (("Input", "Reroute.085", "Output"), )),
            "Reroute.049": ("NodeReroute", (-1561.51, -232.13), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.050": ("NodeReroute", (412.48, -332.98), None, (("Input", "Reroute.065", "Output"), )),
            "Reroute.051": ("NodeReroute", (362.25, -296.29), "Frame.016", (("Input", "Reroute.062", "Output"), )),
            "Reroute.052": ("NodeReroute", (-1341.26, -206.86), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.053": ("NodeReroute", (361.99, -258.73), "Frame.016", (("Input", "Reroute.054", "Output"), )),
            "Reroute.054": ("NodeReroute", (1061.46, -243.11), None, (("Input", "Reroute.047", "Output"), )),
            "Reroute.055": ("NodeReroute", (35.21, -219.21), "Frame.003", (("Input", "Group Input", "Input#1"), )),
            "Reroute.057": ("NodeReroute", (-1341.26, -189.78), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.062": ("NodeReroute", (1066.68, -267.68), None, (("Input", "Integer Math.004", "Value"), )),
            "Reroute.063": ("NodeReroute", (500.88, -97.63), "Frame.021", (("Input", "Reroute.050", "Output"), )),
            "Reroute.065": ("NodeReroute", (-1341.26, -241.02), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.066": ("NodeReroute", (832.94, -303.76), None, (("Input", "Reroute.057", "Output"), )),
            "Reroute.072": ("NodeReroute", (-620.6, -238.58), None, (("Input", "Reroute.052", "Output"), )),
            "Reroute.081": ("NodeReroute", (42.35, -204.9), "Frame.003", (("Input", "Group Input", "Input"), )),
            "Reroute.082": ("NodeReroute", (-1341.26, -223.94), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.084": ("NodeReroute", (-1341.26, -155.63), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.085": ("NodeReroute", (-1341.26, -138.55), None, (("Input", "Reroute.086", "Output"), )),
            "Reroute.086": ("NodeReroute", (-1778.13, 102.6), None, (("Input", "Separate Bundle.001", "Wire"), )),
            "Reroute.087": ("NodeReroute", (-1341.26, -172.7), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.088": ("NodeReroute", (389.53, -256.66), None, (("Input", "Reroute.087", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (79.82, -200.22), "Frame.003", (("Geometry", "Reroute.081", "Output"), ("Index", "Reroute.012", "Output"), ("Value", "Reroute.055", "Output"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (79.82, -247.47), "Frame.003", (("Geometry", "Reroute.081", "Output"), ("Index", "Integer Math.005", "Value"), ("Value", "Reroute.055", "Output"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (100.76, -82.46), "Frame.020", (("Geometry", "Realize Instances.001", "Geometry"), ("Value", "Reroute.045", "Output"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (100.38, -45.17), "Frame.020", (("Geometry", "Realize Instances", "Geometry"), ("Value", "Reroute.045", "Output"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (234.46, -59.58), "Frame.015", (("Geometry", "Reroute.054", "Output"), ("Index", "Reroute.062", "Output"), ("Value", "Compare.013", "Result"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (423.73, -55.9), "Frame.016", (("Geometry", "Reroute.053", "Output"), ("Index", "Reroute.051", "Output"), ("Value", "Index Switch", "Output"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (413.41, -273.5), "Frame.016", (("Geometry", "Reroute.053", "Output"), ("Index", "Reroute.051", "Output"), ("Value", "Index Switch.001", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-2273.04, 153.31), None, (("Bundle", "Group Input", "Bundle"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (202.32, -36.15), "Frame.005", (("Geometry", "Reroute", "Output"), ("Selection", "Compare.010", "Result"), )),
            "Separate Geometry.005": ("GeometryNodeSeparateGeometry", (235.02, -42.74), "Frame.022", (("Geometry", "Reroute", "Output"), ("Selection", "Compare.016", "Result"), )),
            "Switch.009": ("GeometryNodeSwitch", (2068.03, -136.14), None, (("False", "Group.011", "Geometry"), ("Switch", "Boolean Math.006", "Boolean"), )),
            "Switch.011": ("GeometryNodeSwitch", (30.17, -35.94), "Frame.012", (("False", "Separate Bundle.001", "Influence"), ("Switch", "Reroute.008", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (2022.75, -18.53), None, (("Geometry", "Group.011", "Geometry"), ("Value", "Sample Index.014", "Value"), )),
        }