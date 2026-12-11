from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDNearestPointsOnSegment1 import OLDNearestPointsOnSegment1
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class OLDNearestPointOnCurve(CustomGeometryGroup):
    _name = "OLD Nearest Point on Curve "
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_nearest_point_on_curve_old", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry")
        segment_index = tree.inputs.integer("Segment index", 0)
        segment_count = tree.inputs.integer("Segment Count", 1, min_value=0)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", 0)
        target = tree.inputs.vector("Target", (0.0, 0.0, 0.0))
        factor = tree.outputs.float("Factor")
        position = tree.outputs.vector("Position")
        segment = tree.outputs.integer("Segment")
        segment_factor = tree.outputs.float("Segment Factor")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance")
        target_distance = tree.outputs.float("Target Distance")

        points = g.Points(count=segment_count, position=target, radius=0.05)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        factor_1 = for_each.main_items.float(name="Factor")
        output = for_each.main_items.vector(name="Output")
        achieved_tolerance_1 = for_each.main_items.boolean(name="Achieved Tolerance")
        sp_isolate_segment = SPIsolateSegment(Wire=control_geometry, **{"Segment index": segment_index, "Segment Count": segment_count}, Segment=for_each.index).props(width=216.57)
        with g.Frame("Initial guess from mesh"):
            sp_evaluate_bezier_segment = SPEvaluateBezierSegment(**{"Control Geometry": sp_isolate_segment.o.segment}, Resolution=16).props(width=255.91)
            domain_size = g.DomainSize(sp_evaluate_bezier_segment).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            curve_length = g.CurveLength(g.MeshToCurve(sp_evaluate_bezier_segment))
            math_1 = g.SampleIndex.point.integer(points, g.SampleNearest.point(sp_evaluate_bezier_segment)).o.value / (domain_size.o.point_count - 1)
        reroute = g.Reroute(input=target).props(width=19.0)
        reroute_1 = g.Reroute(input=tolerence_exponent).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        with g.Frame("Iteration repartition"):
            reroute_3 = g.Reroute(input=iterations).props(width=19.0)
            value = g.Value(0.4).props(label="high means more 2nd pass")
            float_to_integer = g.FloatToInteger(float=(reroute_3.o.output * value).props(hide=True), rounding_mode="FLOOR").props(hide=True)
            float_to_integer_1 = g.FloatToInteger(float=(reroute_3.o.output * (1.0 - value).props(hide=True)).props(hide=True), rounding_mode="CEILING").props(hide=True)
        reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        old_nearest_points_on_segment_1 = OLDNearestPointsOnSegment1(Iterations=float_to_integer_1, CP=reroute_2, Target=reroute, **{"Tolerence Exponent": reroute_1, "Initial Parameter Guess": math_1}, Damping=-0.2 / curve_length).props(width=283.83)
        old_nearest_points_on_segment_1_1 = OLDNearestPointsOnSegment1(Iterations=float_to_integer, CP=reroute_4, Target=reroute, **{"Tolerence Exponent": reroute_1, "Initial Parameter Guess": old_nearest_points_on_segment_1.o.factor}, Damping=-0.5 * curve_length).props(width=279.86)
        switch = old_nearest_points_on_segment_1.o.achieved_tolerance.switch.vector(old_nearest_points_on_segment_1_1.o.position, old_nearest_points_on_segment_1.o.position).props(hide=True)
        switch_1 = old_nearest_points_on_segment_1.o.achieved_tolerance.switch.float(old_nearest_points_on_segment_1_1.o.factor, old_nearest_points_on_segment_1.o.factor).props(hide=True)
        switch_2 = old_nearest_points_on_segment_1.o.achieved_tolerance.switch.boolean(old_nearest_points_on_segment_1_1.o.achieved_tolerance, old_nearest_points_on_segment_1.o.achieved_tolerance).props(hide=True)
        g.SampleIndex.point.float(reroute_5, switch_1).props(hide=True) >> factor_1.input
        g.SampleIndex.point.vector(reroute_5, switch).props(hide=True) >> output.input
        (
            g.SampleIndex.point.boolean(reroute_5, switch_2).props(hide=True)
            >> achieved_tolerance_1.input
        )
        capture = g.CaptureAttribute.point(geometry=for_each.output)
        index = capture.items.integer(g.Index(), "Index")
        sample_index = g.SampleIndex.point.integer(capture.o.geometry, index.output)
        vector_math = output.output.distance(reroute)
        with g.Frame("Infinite distance for not-found case"):
            boolean_math = ((factor_1.output < 0.0).props(hide=True) | (factor_1.output > 1.0).props(hide=True)).props(width=100.0, hide=True)
            boolean_math_1 = (boolean_math & g.Compare.float.equal(vector_math, 0.0, 0.0).props(hide=True)).props(width=100.0, hide=True)
            reroute_6 = g.Reroute(input=vector_math).props(width=19.0)
            math_2 = (reroute_6.o.output + 340_282_350_000_000_000_000_000_000_000_000_000_000.0 * boolean_math_1).props(hide=True)
        reroute_7 = g.Reroute(input=g.SortElements.point(capture.o.geometry, sort_weight=math_2).o.geometry).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.float(reroute_7, factor_1.output)
        (sample_index.o.value + sample_index_1) / segment_count >> factor
        sample_index_2 = g.SampleIndex.point.vector(reroute_7, output.output)
        sample_index_3 = g.SampleIndex.point.boolean(reroute_7, achieved_tolerance_1.output)
        sample_index_4 = g.SampleIndex.point.float(reroute_7, reroute_6)

        sample_index_2 >> position
        sample_index >> segment
        sample_index_1 >> segment_factor
        sample_index_3 >> achieved_tolerance
        sample_index_4 >> target_distance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (203.2, -134.06), "Frame", (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (196.75, -93.21), "Frame", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (2190.2, 227.38), None, (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Index", "Index"), )),
            "Compare": ("FunctionNodeCompare", (30.04, -156.11), "Frame", (("A", "Vector Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (33.5, -78.11), "Frame", (("A", "For Each Geometry Element Output", "Factor"), )),
            "Compare.002": ("FunctionNodeCompare", (31.47, -117.08), "Frame", (("A", "For Each Geometry Element Output", "Factor"), )),
            "Curve Length": ("GeometryNodeCurveLength", (184.77, -318.71), "Frame.001", (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (376.99, -285.11), "Frame.001", (("Geometry", "Group.004", "Meshed Bezier Segment"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (533.58, -117.48), "Frame.002", (("Float", "Math", "Value"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (532.56, -78.03), "Frame.002", (("Float", "Math.004", "Value"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-1194.73, -32.38), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1564.42, 4.4), None, (("Achieved Tolerance", "Sample Index.008", "Value"), ("Factor", "Sample Index.006", "Value"), ("Output", "Sample Index.007", "Value"), )),
            "Frame": ("NodeFrame", (2095.94, -142.59), None, ()),
            "Frame.001": ("NodeFrame", (-582.88, 473.33), None, ()),
            "Frame.002": ("NodeFrame", (-795.18, -169.91), None, ()),
            "Group": ("GeometryNodeGroup", (-1024.94, 97.7), None, (("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Group Input", "Segment Count"), ("Segment index", "Group Input", "Segment index"), ("Wire", "Group Input", "Control Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1712.75, -144.5), None, ()),
            "Group Output": ("NodeGroupOutput", (3822.32, 20.11), None, (("Achieved Tolerance", "Sample Index.002", "Value"), ("Factor", "Math.008", "Value"), ("Position", "Sample Index.001", "Value"), ("Segment", "Sample Index.005", "Value"), ("Segment Factor", "Sample Index", "Value"), ("Target Distance", "Sample Index.004", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (408.09, -6.02), None, (("CP", "Reroute.003", "Output"), ("Damping", "Math.006", "Value"), ("Initial Parameter Guess", "Math.002", "Value"), ("Iterations", "Float to Integer", "Integer"), ("Target", "Reroute.001", "Output"), ("Tolerence Exponent", "Reroute.002", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (43.15, -36.12), "Frame.001", (("Control Geometry", "Group", "Segment"), )),
            "Group.005": ("GeometryNodeGroup", (761.41, 244.65), None, (("CP", "Reroute.006", "Output"), ("Damping", "Math.009", "Value"), ("Initial Parameter Guess", "Group.003", "Factor"), ("Iterations", "Float to Integer.001", "Integer"), ("Target", "Reroute.001", "Output"), ("Tolerence Exponent", "Reroute.002", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1961.81, 113.26), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (541.17, -276.8), "Frame.001", (("Value", "Domain Size.001", "Point Count"), )),
            "Math": ("ShaderNodeMath", (380.33, -117.69), "Frame.002", (("Value", "Reroute.005", "Output"), ("Value#1", "Math.005", "Value"), )),
            "Math.001": ("ShaderNodeMath", (316.82, -87.08), "Frame", (("Value#1", "Boolean Math", "Boolean"), )),
            "Math.002": ("ShaderNodeMath", (734.53, -122.3), "Frame.001", (("Value", "Sample Index.003", "Value"), ("Value#1", "Integer Math", "Value"), )),
            "Math.003": ("ShaderNodeMath", (518.44, -41.38), "Frame", (("Value", "Reroute.004", "Output"), ("Value#1", "Math.001", "Value"), )),
            "Math.004": ("ShaderNodeMath", (377.55, -77.35), "Frame.002", (("Value", "Reroute.005", "Output"), ("Value#1", "Value", "Value"), )),
            "Math.005": ("ShaderNodeMath", (190.43, -102.96), "Frame.002", (("Value#1", "Value", "Value"), )),
            "Math.006": ("ShaderNodeMath", (205.76, -205.51), None, (("Value#1", "Curve Length", "Length"), )),
            "Math.007": ("ShaderNodeMath", (3464.05, -286.23), None, (("Value", "Sample Index.005", "Value"), ("Value#1", "Sample Index", "Value"), )),
            "Math.008": ("ShaderNodeMath", (3625.74, -338.19), None, (("Value", "Math.007", "Value"), ("Value#1", "Group Input", "Segment Count"), )),
            "Math.009": ("ShaderNodeMath", (425.0, 237.09), None, (("Value#1", "Curve Length", "Length"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (30.25, -319.31), "Frame.001", (("Mesh", "Group.004", "Meshed Bezier Segment"), )),
            "Points": ("GeometryNodePoints", (-1398.52, 60.52), None, (("Count", "Group Input", "Segment Count"), ("Position", "Group Input", "Target"), )),
            "Reroute": ("NodeReroute", (3007.03, 96.2), None, (("Input", "Sort Elements", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (117.38, -323.01), None, (("Input", "Group Input", "Target"), )),
            "Reroute.002": ("NodeReroute", (83.55, -211.66), None, (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.003": ("NodeReroute", (-220.92, -68.58), None, (("Input", "Group", "Segment"), )),
            "Reroute.004": ("NodeReroute", (391.35, -41.06), "Frame", (("Input", "Vector Math", "Value"), )),
            "Reroute.005": ("NodeReroute", (221.54, -176.84), "Frame.002", (("Input", "Group Input", "Iterations"), )),
            "Reroute.006": ("NodeReroute", (638.34, 131.87), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.007": ("NodeReroute", (1253.56, 148.97), None, (("Input", "Reroute.006", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (3109.21, 220.5), None, (("Geometry", "Reroute", "Output"), ("Value", "For Each Geometry Element Output", "Factor"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (3107.44, 17.36), None, (("Geometry", "Reroute", "Output"), ("Value", "For Each Geometry Element Output", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (3106.84, -188.74), None, (("Geometry", "Reroute", "Output"), ("Value", "For Each Geometry Element Output", "Achieved Tolerance"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (553.01, -47.24), "Frame.001", (("Geometry", "Points", "Points"), ("Value", "Sample Nearest.001", "Index"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (3107.39, -394.12), None, (("Geometry", "Reroute", "Output"), ("Value", "Reroute.004", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (3116.87, 434.67), None, (("Geometry", "Capture Attribute", "Geometry"), ("Value", "Capture Attribute", "Index"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1387.92, 9.11), None, (("Geometry", "Reroute.007", "Output"), ("Value", "Switch.001", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (1383.51, -34.24), None, (("Geometry", "Reroute.007", "Output"), ("Value", "Switch", "Output"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (1379.84, -78.32), None, (("Geometry", "Reroute.007", "Output"), ("Value", "Switch.002", "Output"), )),
            "Sample Nearest.001": ("GeometryNodeSampleNearest", (363.3, -99.02), "Frame.001", (("Geometry", "Group.004", "Meshed Bezier Segment"), )),
            "Sort Elements": ("GeometryNodeSortElements", (2724.31, 144.62), None, (("Geometry", "Capture Attribute", "Geometry"), ("Sort Weight", "Math.003", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (1187.56, -113.65), None, (("False", "Group.005", "Position"), ("Switch", "Group.003", "Achieved Tolerance"), ("True", "Group.003", "Position"), )),
            "Switch.001": ("GeometryNodeSwitch", (1188.2, -66.38), None, (("False", "Group.005", "Factor"), ("Switch", "Group.003", "Achieved Tolerance"), ("True", "Group.003", "Factor"), )),
            "Switch.002": ("GeometryNodeSwitch", (1186.12, -158.27), None, (("False", "Group.005", "Achieved Tolerance"), ("Switch", "Group.003", "Achieved Tolerance"), ("True", "Group.003", "Achieved Tolerance"), )),
            "Value": ("ShaderNodeValue", (30.22, -36.21), "Frame.002", ()),
            "Vector Math": ("ShaderNodeVectorMath", (1865.71, -239.57), None, (("Vector", "For Each Geometry Element Output", "Output"), ("Vector#1", "Reroute.001", "Output"), )),
        }