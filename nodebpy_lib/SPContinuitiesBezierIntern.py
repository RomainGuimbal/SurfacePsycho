from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPGnBezierCP import SPGnBezierCP
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern
from nodebpy_lib.utils.SPG0BezierCP import SPG0BezierCP
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.index_utils.SPInvertIndex import SPInvertIndex


class SPContinuitiesBezierIntern(CustomGeometryGroup):
    _name = "SP - Continuities Bezier [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_continuities_bezier_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_segment = tree.inputs.geometry("Target segment")
        switch_target_end = tree.inputs.boolean("Switch Target End", False, structure_type="SINGLE", force_non_field=True)
        switch_end = tree.inputs.boolean("Switch End", False, structure_type="SINGLE", force_non_field=True)
        continuity_level = tree.inputs.integer("Continuity Level", 3, min_value=0, max_value=4)
        tension = tree.inputs.float("Tension", 0.5, min_value=0.0, max_value=3.0, structure_type="SINGLE", force_non_field=True)
        portion = tree.inputs.float("Portion", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Tension = 0 implies G0"):
            switch = g.Compare.float.equal(tension, 0.0, 0.0).props(hide=True).o.result.switch.integer(continuity_level).props(hide=True)
        with g.Frame("Count"):
            domain_size = g.DomainSize(geometry).props(width=122.92, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute = g.Reroute(input=domain_size.o.point_count).props(label="Initial Count", width=19.0)
        reroute_1 = g.Reroute(input=switch_target_end).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=switch_end).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=target_segment).props(width=19.0).o.output).props(width=19.0)
        domain_size_1 = g.DomainSize(reroute_3).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        with g.Frame("tension & portion"):
            with g.Frame("Handle Last endpoint"):
                reroute_4 = g.Reroute(input=portion).props(width=19.0)
                reroute_5 = g.Reroute(input=tension).props(width=19.0)
                reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                switch_1 = reroute_6.o.output.switch.float(reroute_4, 1.0 - reroute_4).props(width=100.0, hide=True)
                switch_2 = reroute_6.o.output.switch.float(reroute_5, 0.0 - reroute_5).props(width=100.0, hide=True)
            sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=reroute_3, **{"End 1": switch_2 + switch_1, "End 2": 1.0 - switch_1}).props(width=287.66)
        reroute_7 = g.Reroute(input=switch).props(width=19.0)
        with g.Frame("raise degree if not enough"):
            integer_math = reroute_7.o.output + 1
            integer_math_1 = (integer_math - domain_size_1.o.point_count).max(0)
            integer_math_2 = (integer_math - reroute).max(0)
        with g.Frame():
            reroute_8 = g.Reroute(input=integer_math_1).props(width=19.0)
            integer_math_3 = (reroute_8.o.output + domain_size_1.o.point_count).props(hide=True)
            sp_invert_index = SPInvertIndex(Enable=True, **{"Point Count": integer_math_3}, Index=g.Index()).props(width=151.95, hide=True)
            integer_math_4 = integer_math_3 - 1
            sample_index = (
                SPRaiseDegreeBezierSegment(Geometry=sp_trim_range_bezier_segment_intern, Iterations=reroute_8).props(width=295.77)
                >> g.SampleIndex.point.vector(value=g.Position(), index=sp_invert_index)
            )
        with g.Frame("new n, new index"):
            reroute_9 = g.Reroute(input=integer_math_2 + reroute).props(label="new Count", width=19.0)
            sp_invert_index_1 = SPInvertIndex(Enable=reroute_2, **{"Point Count": reroute_9}, Index=g.Index()).props(width=211.24)
            reroute_10 = g.Reroute(input=reroute_9.o.output - 1).props(label="Degree", width=19.0)
        sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=geometry, Iterations=integer_math_2).props(width=299.37)
        reroute_11 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=sp_invert_index_1.o.index).props(width=19.0)
        reroute_13 = g.Reroute(input=g.Reroute(input=reroute_10.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=g.Reroute(input=integer_math_4).props(width=19.0).o.output).props(width=19.0)
        boolean_math = g.Compare.float.equal(portion, 1.0, 0.0).o.result & g.Compare.integer.equal(g.Reroute(input=switch).props(label="TO FIX", width=19.0), 0)
        _boolean_math_1 = False ^ boolean_math
        reroute_15 = g.Reroute(input=sample_index.o.value).props(width=19.0)
        with g.Frame("G0"):
            sp_invert_index_2 = SPInvertIndex(Enable=reroute_2, **{"Point Count": reroute}, Index=g.Index()).props(width=145.86, hide=True)
            sp_g0_bezier_cp = SPG0BezierCP(Position=g.Position(), **{"Target Position": reroute_15}, Index=sp_invert_index_2).props(width=211.86)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        with g.Frame("G1, G2, G3, G4"):
            sp_gn_bezier_cp = SPGnBezierCP(Position=SPG0BezierCP(Position=g.Position(), **{"Target Position": reroute_16}, Index=reroute_12), **{"Target position": reroute_16}, Index=reroute_12, k=reroute_13, n=reroute_14, **{"Continuity Level": reroute_11}).props(width=194.04)
            switch_3 = (reroute_11 > 0).switch.vector(sp_g0_bezier_cp, sp_gn_bezier_cp)
        with g.Frame():
            sp_raise_degree_bezier_segment >> g.SetPosition(position=switch_3) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-1341.25, -651.02), None, (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-1176.9, -832.15), None, (("Boolean#1", "Boolean Math", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (425.4, -35.82), "Frame.005", (("A", "Reroute.003", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.17, -88.71), "Frame.001", (("A", "Group Input", "Tension"), )),
            "Compare.002": ("FunctionNodeCompare", (-1520.29, -743.87), None, (("A", "Reroute.014", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (-1524.84, -561.16), None, (("A", "Group Input", "Portion"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.14, -56.18), "Frame.006", (("Geometry", "Group Input", "Geometry"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (-401.82, -123.67), None, (("Geometry", "Reroute.001", "Output"), )),
            "Frame": ("NodeFrame", (30.18, -84.95), "Frame.002", ()),
            "Frame.001": ("NodeFrame", (-1804.24, -62.91), None, ()),
            "Frame.002": ("NodeFrame", (-875.19, -455.49), None, ()),
            "Frame.005": ("NodeFrame", (2012.29, 126.56), None, ()),
            "Frame.006": ("NodeFrame", (-749.65, 416.56), None, ()),
            "Frame.007": ("NodeFrame", (446.18, -415.18), None, ()),
            "Frame.009": ("NodeFrame", (-330.35, 780.92), None, ()),
            "Frame.010": ("NodeFrame", (364.24, 526.15), None, ()),
            "Frame.011": ("NodeFrame", (3022.94, 265.12), None, ()),
            "Frame.012": ("NodeFrame", (850.76, -30.67), None, ()),
            "Group Input": ("NodeGroupInput", (-2221.86, 45.15), None, ()),
            "Group Output": ("NodeGroupOutput", (248.84, -102.6), "Frame.011", (("Geometry", "Set Position.002", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (443.92, -36.2), "Frame.012", (("Index", "Group.006", "Index"), ("Position", "Position", "Position"), ("Target Position", "Reroute.011", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (417.21, -233.8), "Frame.005", (("Continuity Level", "Reroute.003", "Output"), ("Index", "Reroute.007", "Output"), ("Position", "Group.009", "Position"), ("Target position", "Reroute", "Output"), ("k", "Reroute.002", "Output"), ("n", "Reroute.005", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (2555.53, 270.13), None, (("Geometry", "Group Input", "Geometry"), ("Iterations", "Integer Math.004", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (266.58, -146.8), "Frame.012", (("Enable", "Reroute.015", "Output"), ("Index", "Index.004", "Index"), ("Point Count", "Reroute.012", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (518.2, -55.87), "Frame.010", (("Enable", "Reroute.015", "Output"), ("Index", "Index.005", "Index"), ("Point Count", "Reroute.008", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (267.5, -269.86), "Frame.007", (("Index", "Index.002", "Index"), ("Point Count", "Integer Math.007", "Value"), )),
            "Group.009": ("GeometryNodeGroup", (217.2, -471.52), "Frame.005", (("Index", "Reroute.007", "Output"), ("Position", "Position.002", "Position"), ("Target Position", "Reroute", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (704.15, -75.9), "Frame.002", (("End 1", "Math.005", "Value"), ("End 2", "Math.003", "Value"), ("Geometry", "Reroute.001", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (116.37, -61.97), "Frame.007", (("Geometry", "Group.010", "Geometry"), ("Iterations", "Reroute.010", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (82.06, -260.99), "Frame.007", ()),
            "Index.004": ("GeometryNodeInputIndex", (30.05, -128.27), "Frame.012", ()),
            "Index.005": ("GeometryNodeInputIndex", (316.34, -179.11), "Frame.010", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (29.98, -37.53), "Frame.009", (("Value", "Reroute.013", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (269.09, -180.26), "Frame.009", (("Value", "Integer Math", "Value"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (446.96, -175.28), "Frame.009", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (265.2, -40.88), "Frame.009", (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (443.08, -35.91), "Frame.009", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (29.95, -144.78), "Frame.010", (("Value", "Integer Math.004", "Value"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (319.36, -254.2), "Frame.010", (("Value", "Reroute.008", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (74.82, -214.6), "Frame.007", (("Value", "Reroute.010", "Output"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (286.5, -332.6), "Frame.007", (("Value", "Integer Math.007", "Value"), )),
            "Math.003": ("ShaderNodeMath", (485.51, -258.25), "Frame.002", (("Value#1", "Switch", "Output"), )),
            "Math.004": ("ShaderNodeMath", (74.16, -238.15), "Frame", (("Value#1", "Reroute.019", "Output"), )),
            "Math.005": ("ShaderNodeMath", (489.21, -102.98), "Frame.002", (("Value", "Switch.003", "Output"), ("Value#1", "Switch", "Output"), )),
            "Math.012": ("ShaderNodeMath", (75.62, -67.66), "Frame", (("Value#1", "Reroute.020", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (269.65, -67.55), "Frame.012", ()),
            "Position.001": ("GeometryNodeInputPosition", (265.64, -191.75), "Frame.007", ()),
            "Position.002": ("GeometryNodeInputPosition", (29.99, -610.28), "Frame.005", ()),
            "Reroute": ("NodeReroute", (1965.17, -381.75), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.001": ("NodeReroute", (-457.49, -251.57), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.002": ("NodeReroute", (1964.45, -430.0), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.003": ("NodeReroute", (2205.56, 40.36), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.004": ("NodeReroute", (1226.65, -470.9), None, (("Input", "Integer Math.008", "Value"), )),
            "Reroute.005": ("NodeReroute", (1964.45, -455.47), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.006": ("NodeReroute", (1228.7, -446.8), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.007": ("NodeReroute", (1964.45, -404.53), None, (("Input", "Group.007", "Index"), )),
            "Reroute.008": ("NodeReroute", (232.32, -181.98), "Frame.010", (("Input", "Integer Math.005", "Value"), )),
            "Reroute.009": ("NodeReroute", (491.44, -323.38), "Frame.010", (("Input", "Integer Math.006", "Value"), )),
            "Reroute.010": ("NodeReroute", (35.21, -167.99), "Frame.007", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.011": ("NodeReroute", (1237.46, -395.4), None, (("Input", "Sample Index.002", "Value"), )),
            "Reroute.012": ("NodeReroute", (206.34, -92.75), "Frame.006", (("Input", "Domain Size", "Point Count"), )),
            "Reroute.013": ("NodeReroute", (-1227.76, -50.33), None, (("Input", "Switch.002", "Output"), )),
            "Reroute.014": ("NodeReroute", (-1639.17, -877.72), None, (("Input", "Switch.002", "Output"), )),
            "Reroute.015": ("NodeReroute", (607.42, 23.27), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.016": ("NodeReroute", (-1227.76, 1.89), None, (("Input", "Group Input", "Switch Target End"), )),
            "Reroute.017": ("NodeReroute", (-1227.76, -24.22), None, (("Input", "Group Input", "Switch End"), )),
            "Reroute.018": ("NodeReroute", (-1227.76, 28.0), None, (("Input", "Group Input", "Target segment"), )),
            "Reroute.019": ("NodeReroute", (35.21, -224.05), "Frame", (("Input", "Group Input", "Portion"), )),
            "Reroute.020": ("NodeReroute", (37.45, -52.12), "Frame", (("Input", "Group Input", "Tension"), )),
            "Reroute.035": ("NodeReroute", (227.2, -42.29), "Frame", (("Input", "Reroute.016", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (445.06, -50.01), "Frame.007", (("Geometry", "Group.011", "Geometry"), ("Index", "Group.008", "Index"), ("Value", "Position.001", "Position"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (30.05, -49.95), "Frame.011", (("Geometry", "Group.005", "Geometry"), ("Position", "Switch.005", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (264.61, -211.52), "Frame", (("False", "Reroute.019", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Math.004", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (45.99, -44.93), "Frame.001", (("False", "Group Input", "Continuity Level"), ("Switch", "Compare.001", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (269.13, -45.3), "Frame", (("False", "Reroute.020", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Math.012", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (746.54, -95.85), "Frame.005", (("False", "Group.001", "Position"), ("Switch", "Compare", "Result"), ("True", "Group.002", "Position"), )),
        }