from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierClippingSingleIntersection import SPBezierClippingSingleIntersection
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern


class SPBezierSegmentClipping(CustomGeometryGroup):
    _name = "SP - Bezier Segment Clipping"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_bezier_segment_clipping", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        to_crop = tree.inputs.geometry("To Crop")
        target_segment = tree.inputs.geometry("Target Segment")
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        switch_side = tree.inputs.boolean("Switch Side", False)
        geometry = tree.outputs.geometry("Geometry")

        remove_named_attribute = g.RemoveNamedAttribute(geometry=to_crop, pattern_mode="Wildcard", name="*").props(width=170.0, warning_propagation="NONE")
        remove_named_attribute_1 = g.RemoveNamedAttribute(geometry=target_segment, pattern_mode="Wildcard", name="*").props(width=170.0, warning_propagation="NONE")
        sp_bezier_clipping_single_intersection = SPBezierClippingSingleIntersection(**{"Curve 1": remove_named_attribute, "Curve 2": remove_named_attribute_1}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=302.78)
        _join_geometry = g.JoinGeometry((sp_bezier_clipping_single_intersection.o.curve_1, sp_bezier_clipping_single_intersection.o.curve_2))
        with g.Frame():
            mix = g.Mix.float(0.5, sp_bezier_clipping_single_intersection.o.curve_1_min, sp_bezier_clipping_single_intersection.o.curve_1_max)
            reroute = g.Reroute(input=mix.o.result_float).props(label="Best Guess on Curve 1", width=18.0)
        with g.Frame():
            mix_1 = g.Mix.float(0.5, sp_bezier_clipping_single_intersection.o.curve_2_min, sp_bezier_clipping_single_intersection.o.curve_2_max)
            _reroute_1 = g.Reroute(input=mix_1.o.result_float).props(label="Best Guess on Curve 2", width=18.0)
        reroute_2 = g.Reroute(input=remove_named_attribute_1.o.geometry).props(width=18.0)
        reroute_3 = g.Reroute(input=remove_named_attribute.o.geometry).props(width=18.0)
        with g.Frame():
            reroute_4 = g.Reroute(input=switch_side).props(width=18.0)
            reroute_5 = g.Reroute(input=remove_named_attribute.o.geometry).props(width=18.0)
            _sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=reroute_5, **{"End 2": 0.8983402}).props(width=289.35)
            reroute_6 = g.Reroute(input=reroute.o.output).props(width=18.0)
            sp_trim_range_bezier_segment_intern_1 = SPTrimRangeBezierSegmentIntern(Geometry=reroute_5, **{"End 1": reroute_4.o.output.switch.float(1.0, 1.0 - reroute_6), "End 2": reroute_4.o.output.switch.float(reroute_6, 1.0)}).props(width=289.35)
        reroute_7 = g.Reroute(input=sp_bezier_clipping_single_intersection.o.achieved_tolerance).props(width=18.0)
        _reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=18.0)
        reroute_9 = g.Reroute(input=sp_bezier_clipping_single_intersection.o.curve_1).props(width=18.0)
        join_geometry_1 = g.JoinGeometry((reroute_9, g.Reroute(input=sp_bezier_clipping_single_intersection.o.curve_2).props(width=18.0)))
        reroute_10 = g.Reroute(input=sp_bezier_clipping_single_intersection.o.curve_1_range).props(width=18.0)
        reroute_11 = g.Reroute(input=sp_bezier_clipping_single_intersection.o.curve_2_range).props(width=18.0)
        with g.Frame("Fails to reduce either by at least 20%"):
            boolean_math = (reroute_10 > 0.8) | (reroute_11 > 0.8)
        compare = reroute_10 > reroute_11
        _switch = g.Reroute(input=sp_bezier_clipping_single_intersection.o.intersects).props(width=18.0).o.output.switch.geometry(true=reroute_7.o.output.switch.geometry(join_geometry_1))
        switch_1 = g.Reroute(input=boolean_math).props(width=18.0).o.output.switch.geometry(g.Reroute(input=sp_trim_range_bezier_segment_intern_1.o.geometry).props(width=18.0))
        _switch_2 = g.Switch.geometry()
        switch_3 = g.Switch.float(false=0.06)
        join_geometry_2 = g.JoinGeometry((g.MeshToPoints(mesh=reroute_9, radius=switch_3), g.MeshToPoints(mesh=reroute_9, radius=switch_3)))
        (
            (g.JoinGeometry((switch_1, join_geometry_2)) >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="*")).props(width=170.0, warning_propagation="NONE")
            >> geometry
        )
        switch_4 = compare.switch.geometry(reroute_2, reroute_3)
        sp_trim_range_bezier_segment_intern_2 = SPTrimRangeBezierSegmentIntern(Geometry=switch_4, **{"End 1": 0.5}).props(width=289.35)
        switch_5 = compare.switch.geometry(reroute_3, reroute_2)
        _sp_bezier_clipping_single_intersection_1 = SPBezierClippingSingleIntersection(**{"Curve 1": switch_5, "Curve 2": SPTrimRangeBezierSegmentIntern(Geometry=switch_4, **{"End 2": 0.5}).props(width=289.35)}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=302.78)
        reroute_12 = g.Reroute(input=switch_5).props(width=18.0)
        _sp_bezier_clipping_single_intersection_2 = SPBezierClippingSingleIntersection(**{"Curve 1": reroute_12, "Curve 2": sp_trim_range_bezier_segment_intern_2}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=302.78)
        _join_geometry_3 = g.JoinGeometry((sp_trim_range_bezier_segment_intern_2, reroute_12))
        viewer = g.Viewer()
        viewer.items.geometry(sp_bezier_clipping_single_intersection.o.curve_1, "Geometry")
        viewer.items.boolean(sp_bezier_clipping_single_intersection.o.achieved_tolerance, "Value")
        _warning = g.Warning.warning(~sp_bezier_clipping_single_intersection.o.achieved_tolerance, "Tolerance Not Achieved")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-1488.5, -61.42), None, (("Boolean", "Group.001", "Achieved tolerance"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (226.8, -94.19), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (30.34, -36.05), "Frame.001", (("A", "Reroute.035", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.34, -193.44), "Frame.001", (("A", "Reroute.038", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (-790.79, -284.67), None, (("A", "Reroute.035", "Output"), ("B", "Reroute.038", "Output"), )),
            "Frame.001": ("NodeFrame", (-433.12, 72.87), None, ()),
            "Frame.006": ("NodeFrame", (-660.56, -1027.07), None, ()),
            "Frame.007": ("NodeFrame", (-1189.4, -1181.58), None, ()),
            "Frame.008": ("NodeFrame", (-1185.49, -1421.58), None, ()),
            "Group Input": ("NodeGroupInput", (-2860.29, -474.57), None, ()),
            "Group Output": ("NodeGroupOutput", (1769.14, 215.94), None, (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-2142.13, -86.04), None, (("Curve 1", "Remove Named Attribute.001", "Geometry"), ("Curve 2", "Remove Named Attribute.002", "Geometry"), ("Iterations", "Group Input", "Iterations"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.002": ("GeometryNodeGroup", (172.89, -180.47), None, (("Curve 1", "Switch.012", "Output"), ("Curve 2", "Group.007", "Geometry"), ("Iterations", "Group Input", "Iterations"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.003": ("GeometryNodeGroup", (174.4, -551.38), None, (("Curve 1", "Reroute.003", "Output"), ("Curve 2", "Group.009", "Geometry"), ("Iterations", "Group Input", "Iterations"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.006": ("GeometryNodeGroup", (486.79, -50.1), "Frame.006", (("End 1", "Switch.005", "Output"), ("End 2", "Switch.006", "Output"), ("Geometry", "Reroute.031", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (-323.85, -324.01), None, (("Geometry", "Switch.011", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (516.1, -493.94), "Frame.006", (("Geometry", "Reroute.031", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (-325.82, -482.09), None, (("Geometry", "Switch.011", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (-654.24, 503.8), None, (("Geometry", "Mesh to Points", "Points"), ("Geometry", "Mesh to Points.001", "Points"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1306.48, 161.92), None, (("Geometry", "Join Geometry", "Geometry"), ("Geometry", "Switch", "Output"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (151.96, 244.33), None, (("Geometry", "Reroute.006", "Output"), ("Geometry", "Reroute.029", "Output"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (649.63, -554.12), None, (("Geometry", "Group.009", "Geometry"), ("Geometry", "Reroute.003", "Output"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (-1538.77, -337.25), None, (("Geometry", "Group.001", "Curve 1"), ("Geometry", "Group.001", "Curve 2"), )),
            "Math.002": ("ShaderNodeMath", (78.08, -73.43), "Frame.006", (("Value#1", "Reroute.033", "Output"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (-864.96, 666.56), None, (("Mesh", "Reroute.029", "Output"), ("Radius", "Switch.008", "Output"), )),
            "Mesh to Points.001": ("GeometryNodeMeshToPoints", (-868.43, 483.89), None, (("Mesh", "Reroute.029", "Output"), ("Radius", "Switch.008", "Output"), )),
            "Mix": ("ShaderNodeMix", (30.12, -30.11), "Frame.007", (("A", "Group.001", "Curve 1 Min"), ("B", "Group.001", "Curve 1 Max"), )),
            "Mix.001": ("ShaderNodeMix", (30.11, -30.36), "Frame.008", (("A", "Group.001", "Curve 2 Min"), ("B", "Group.001", "Curve 2 Max"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (1519.46, 197.74), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (-2459.5, -491.68), None, (("Geometry", "Group Input", "To Crop"), )),
            "Remove Named Attribute.002": ("GeometryNodeRemoveAttribute", (-2459.5, -610.15), None, (("Geometry", "Group Input", "Target Segment"), )),
            "Reroute": ("NodeReroute", (-670.18, -589.35), None, (("Input", "Remove Named Attribute.002", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (-668.65, -540.31), None, (("Input", "Remove Named Attribute.001", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (187.52, -273.8), "Frame.006", (("Input", "Group Input", "Switch Side"), )),
            "Reroute.003": ("NodeReroute", (43.18, -805.22), None, (("Input", "Switch.012", "Output"), )),
            "Reroute.004": ("NodeReroute", (-1196.24, 363.04), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.005": ("NodeReroute", (822.97, -187.59), None, (("Input", "Boolean Math.003", "Boolean"), )),
            "Reroute.006": ("NodeReroute", (-1432.22, 209.12), None, (("Input", "Group.001", "Curve 2"), )),
            "Reroute.007": ("NodeReroute", (728.9, -1018.23), None, (("Input", "Group.006", "Geometry"), )),
            "Reroute.009": ("NodeReroute", (-1283.69, 83.19), None, (("Input", "Group.001", "Achieved tolerance"), )),
            "Reroute.011": ("NodeReroute", (247.18, -62.85), "Frame.007", (("Input", "Mix", "Result"), )),
            "Reroute.012": ("NodeReroute", (247.17, -63.1), "Frame.008", (("Input", "Mix.001", "Result"), )),
            "Reroute.029": ("NodeReroute", (-1436.96, 229.87), None, (("Input", "Group.001", "Curve 1"), )),
            "Reroute.030": ("NodeReroute", (-1292.5, 118.04), None, (("Input", "Group.001", "Intersects"), )),
            "Reroute.031": ("NodeReroute", (439.14, -88.05), "Frame.006", (("Input", "Remove Named Attribute.001", "Geometry"), )),
            "Reroute.033": ("NodeReroute", (35.16, -272.19), "Frame.006", (("Input", "Reroute.011", "Output"), )),
            "Reroute.035": ("NodeReroute", (-895.55, -217.68), None, (("Input", "Group.001", "Curve 1 Range"), )),
            "Reroute.038": ("NodeReroute", (-910.51, -239.02), None, (("Input", "Group.001", "Curve 2 Range"), )),
            "Switch": ("GeometryNodeSwitch", (1023.2, -132.35), None, (("False", "Reroute.007", "Output"), ("Switch", "Reroute.005", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (742.91, 267.84), None, (("Switch", "Reroute.030", "Output"), ("True", "Switch.004", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (541.74, 170.51), None, (("False", "Join Geometry.002", "Geometry"), ("Switch", "Reroute.009", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (273.52, -113.42), "Frame.006", (("Switch", "Reroute.002", "Output"), ("True", "Math.002", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (271.16, -274.11), "Frame.006", (("False", "Reroute.033", "Output"), ("Switch", "Reroute.002", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (1314.72, 527.88), None, ()),
            "Switch.008": ("GeometryNodeSwitch", (-1161.96, 658.09), None, ()),
            "Switch.011": ("GeometryNodeSwitch", (-584.55, -439.89), None, (("False", "Reroute", "Output"), ("Switch", "Compare.002", "Result"), ("True", "Reroute.001", "Output"), )),
            "Switch.012": ("GeometryNodeSwitch", (-582.54, -680.64), None, (("False", "Reroute.001", "Output"), ("Switch", "Compare.002", "Result"), ("True", "Reroute", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (-1289.38, -286.07), None, (("Geometry", "Group.001", "Curve 1"), ("Value", "Group.001", "Achieved tolerance"), )),
            "Warning": ("GeometryNodeWarning", (-1317.91, -58.07), None, (("Show", "Boolean Math", "Boolean"), )),
        }