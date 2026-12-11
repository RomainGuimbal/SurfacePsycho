from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern
from nodebpy_lib.ViewerBezierClipping import ViewerBezierClipping
from nodebpy_lib.utils.math_utils.SPIntersectEdgeAndHorizontalLines import SPIntersectEdgeAndHorizontalLines
from nodebpy_lib.utils.math_utils.SPSignedDistanceFrom2dLine import SPSignedDistanceFrom2dLine


class SPBezierClippingIntern(CustomGeometryGroup):
    _name = "SP - Bezier Clipping [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.bezier_clipping", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        to_clip = tree.inputs.geometry("To Clip")
        which_clips = tree.inputs.geometry("Which Clips")
        clipped = tree.outputs.geometry("Clipped")
        no_intersection = tree.outputs.boolean("No Intersection")
        min = tree.outputs.float("Min")
        max = tree.outputs.float("Max")

        domain_size = g.DomainSize(which_clips).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        position = g.Position()
        reroute = g.Reroute(input=to_clip).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        _sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=reroute_1, **{"End 1": 0.20850623}).props(width=289.35)
        reroute_2 = g.Reroute(input=g.Reroute(input=which_clips).props(width=19.0).o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(which_clips, position)
        sample_index_1 = g.SampleIndex.point.vector(which_clips, position, (domain_size.o.point_count - 1).props(hide=True))
        with g.Frame():
            sp_signed_distance_from_2d_line = SPSignedDistanceFrom2dLine(**{"Line Point 1": sample_index, "Line point 2": sample_index_1}, Point=g.Position()).props(width=289.18)
            set_position = g.SetPosition(geometry=reroute, position=g.CombineXYZ(x=g.Index(), y=sp_signed_distance_from_2d_line).props(hide_inputs=["Z"]))
            convex_hull = g.ConvexHull(set_position)
        with g.Frame("Fat line bounds"):
            sp_signed_distance_from_2d_line_1 = SPSignedDistanceFrom2dLine(**{"Line Point 1": sample_index, "Line point 2": sample_index_1}, Point=g.Position()).props(width=297.98)
            attribute_statistic = g.AttributeStatistic.point.float(which_clips, attribute=sp_signed_distance_from_2d_line_1).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Range", "Standard Deviation", "Variance"])
        with g.Frame("out of fat line bounds "):
            attribute_statistic_1 = g.AttributeStatistic.point.float(selection=sp_signed_distance_from_2d_line).props(hide_inputs=["Geometry", "Attribute"], hide_outputs=["Mean", "Median", "Sum", "Range", "Standard Deviation", "Variance"])
            boolean_math = ((attribute_statistic_1.o.max >= attribute_statistic.o.min) & (attribute_statistic_1.o.min <= attribute_statistic.o.max)).props(hide=True)
            boolean_math_1 = (~boolean_math).props(hide=True)
        attribute_statistic_2 = g.AttributeStatistic.point.float(reroute, attribute=sp_signed_distance_from_2d_line).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Range", "Standard Deviation", "Variance"])
        reroute_3 = g.Reroute(input=boolean_math_1).props(width=19.0)
        reroute_4 = g.Reroute(input=attribute_statistic.o.min.max(attribute_statistic_2.o.min)).props(width=19.0)
        reroute_5 = g.Reroute(input=attribute_statistic_2.o.max.min(attribute_statistic.o.max)).props(width=19.0)
        with g.Frame("intersecting range"):
            edge_vertices = g.EdgeVertices()
            domain_size_1 = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = (domain_size_1.o.point_count - 1).props(hide=True)
            reroute_6 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_7 = g.Reroute(input=integer_math).props(width=19.0)
            sp_intersect_edge_and_horizontal_lines = SPIntersectEdgeAndHorizontalLines(**{"Y (Line height)": reroute_4, "X max": integer_math}, _named_links=[("Edge Point", edge_vertices.o.position_1), ("Edge Point", edge_vertices.o.position_2)]).props(width=276.89)
            sp_intersect_edge_and_horizontal_lines_1 = SPIntersectEdgeAndHorizontalLines(**{"Y (Line height)": reroute_5, "X max": integer_math}, _named_links=[("Edge Point", edge_vertices.o.position_1), ("Edge Point", edge_vertices.o.position_2)]).props(width=265.04)
            reroute_8 = g.Reroute(input=convex_hull.o.convex_hull).props(width=19.0)
            attribute_statistic_3 = g.AttributeStatistic.edge.float(reroute_8, sp_intersect_edge_and_horizontal_lines.o.intersects, sp_intersect_edge_and_horizontal_lines.o.x_sol).props(hide_outputs=["Mean", "Median", "Sum", "Range", "Standard Deviation", "Variance"])
            attribute_statistic_4 = g.AttributeStatistic.edge.float(reroute_8, sp_intersect_edge_and_horizontal_lines_1.o.intersects, sp_intersect_edge_and_horizontal_lines_1.o.x_sol).props(hide_outputs=["Mean", "Median", "Sum", "Range", "Standard Deviation", "Variance"])
            attribute_statistic_5 = g.AttributeStatistic.edge.float(reroute_8, attribute=sp_intersect_edge_and_horizontal_lines_1.o.intersects).props(hide=True, hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            attribute_statistic_6 = g.AttributeStatistic.edge.float(reroute_8, attribute=sp_intersect_edge_and_horizontal_lines.o.intersects).props(hide=True, hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            compare = (attribute_statistic_5.o.sum <= 0.0).props(hide=True)
            compare_1 = (attribute_statistic_6.o.sum <= 0.0).props(hide=True)
            switch = compare.switch.float(attribute_statistic_4.o.min, reroute_6).props(label="No intersection case")
            switch_1 = compare_1.switch.float(attribute_statistic_3.o.min, reroute_6).props(label="No intersection case")
            math_1 = g.Math.divide(switch_1.min(switch), reroute_7, use_clamp=True)
            switch_2 = compare.switch.float(attribute_statistic_4.o.max, reroute_6).props(label="No intersection case", mute=True)
            switch_3 = compare_1.switch.float(attribute_statistic_3.o.max, reroute_6).props(label="No intersection case", mute=True)
            math_2 = g.Math.divide(switch_3.max(switch_2), reroute_7, use_clamp=True)
        reroute_9 = g.Reroute(input=convex_hull.o.convex_hull).props(width=19.0)
        viewer_bezier_clipping = ViewerBezierClipping(_named_links=[("Input", reroute_9), ("Value", sp_intersect_edge_and_horizontal_lines.o.p_sol), ("Value", sp_intersect_edge_and_horizontal_lines.o.intersects), ("Value", sp_intersect_edge_and_horizontal_lines.o.x_sol), ("Input", reroute_4), ("Input", integer_math)])
        viewer_bezier_clipping_1 = ViewerBezierClipping(_named_links=[("Input", reroute_9), ("Value", sp_intersect_edge_and_horizontal_lines_1.o.p_sol), ("Value", sp_intersect_edge_and_horizontal_lines_1.o.intersects), ("Value", sp_intersect_edge_and_horizontal_lines_1.o.x_sol), ("Input", reroute_5), ("Input", integer_math)])
        _join_geometry = g.JoinGeometry((viewer_bezier_clipping, viewer_bezier_clipping_1))
        clamp = math_1.o.value.clamp()
        clamp_1 = math_2.o.value.clamp()
        sp_trim_range_bezier_segment_intern_1 = SPTrimRangeBezierSegmentIntern(Geometry=reroute_1, **{"End 1": 1.0 - clamp, "End 2": clamp_1}).props(width=289.35)
        _join_geometry_1 = g.JoinGeometry((sp_trim_range_bezier_segment_intern_1, reroute_2))
        (
            reroute_3.o.output.switch.geometry(sp_trim_range_bezier_segment_intern_1, reroute_1)
            >> clipped
        )

        reroute_3 >> no_intersection
        clamp >> min
        clamp_1 >> max

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (548.04, -35.87), "Frame.008", (("Attribute", "Group", "Signed distance"), ("Geometry", "Group Input", "Which Clips"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (762.7, -167.95), "Frame.009", (("Attribute", "Group.003", "X sol"), ("Geometry", "Reroute.007", "Output"), ("Selection", "Group.003", "Intersects"), )),
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (770.25, -404.11), "Frame.009", (("Attribute", "Group.004", "X sol"), ("Geometry", "Reroute.007", "Output"), ("Selection", "Group.004", "Intersects"), )),
            "Attribute Statistic.003": ("GeometryNodeAttributeStatistic", (30.34, -77.17), "Frame.004", (("Selection", "Group.001", "Signed distance"), )),
            "Attribute Statistic.004": ("GeometryNodeAttributeStatistic", (766.21, -639.74), "Frame.009", (("Attribute", "Group.004", "Intersects"), ("Geometry", "Reroute.007", "Output"), )),
            "Attribute Statistic.005": ("GeometryNodeAttributeStatistic", (762.2, -113.44), "Frame.009", (("Attribute", "Group.003", "Intersects"), ("Geometry", "Reroute.007", "Output"), )),
            "Attribute Statistic.006": ("GeometryNodeAttributeStatistic", (-485.53, 728.53), None, (("Attribute", "Group.001", "Signed distance"), ("Geometry", "Reroute.001", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (404.87, -122.3), "Frame.004", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (414.11, -157.64), "Frame.004", (("Boolean", "Boolean Math", "Boolean"), )),
            "Clamp": ("ShaderNodeClamp", (1520.4, 670.88), None, (("Value", "Math.021", "Value"), )),
            "Clamp.001": ("ShaderNodeClamp", (1520.32, 496.17), None, (("Value", "Math.020", "Value"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (540.52, -64.16), "Frame.005", (("X", "Index", "Index"), ("Y", "Group.001", "Signed distance"), )),
            "Compare": ("FunctionNodeCompare", (220.88, -36.0), "Frame.004", (("A", "Attribute Statistic.003", "Max"), ("B", "Attribute Statistic", "Min"), )),
            "Compare.001": ("FunctionNodeCompare", (221.52, -193.01), "Frame.004", (("A", "Attribute Statistic.003", "Min"), ("B", "Attribute Statistic", "Max"), )),
            "Compare.004": ("FunctionNodeCompare", (764.43, -680.38), "Frame.009", (("A", "Attribute Statistic.004", "Sum"), )),
            "Compare.005": ("FunctionNodeCompare", (760.0, -74.26), "Frame.009", (("A", "Attribute Statistic.005", "Sum"), )),
            "Convex Hull": ("GeometryNodeConvexHull", (893.51, -79.67), "Frame.005", (("Geometry", "Set Position", "Geometry"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-1402.88, -323.38), None, (("Geometry", "Group Input", "Which Clips"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (31.68, -640.99), "Frame.009", (("Geometry", "Reroute.001", "Output"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (89.16, -285.8), "Frame.009", ()),
            "Frame.004": ("NodeFrame", (247.24, 66.21), None, ()),
            "Frame.005": ("NodeFrame", (-1144.06, 535.76), None, ()),
            "Frame.008": ("NodeFrame", (-945.0, 32.86), None, ()),
            "Frame.009": ("NodeFrame", (-5.82, 885.21), None, ()),
            "Group": ("GeometryNodeGroup", (218.35, -185.35), "Frame.008", (("Line Point 1", "Sample Index", "Value"), ("Line point 2", "Sample Index.001", "Value"), ("Point", "Position.002", "Position"), )),
            "Group Input": ("NodeGroupInput", (-1539.5, 138.53), None, ()),
            "Group Output": ("NodeGroupOutput", (3049.74, 373.58), None, (("Clipped", "Switch", "Output"), ("Max", "Clamp.001", "Result"), ("Min", "Clamp", "Result"), ("No Intersection", "Reroute", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (210.88, -94.64), "Frame.005", (("Line Point 1", "Sample Index", "Value"), ("Line point 2", "Sample Index.001", "Value"), ("Point", "Position.001", "Position"), )),
            "Group.002": ("GeometryNodeGroup", (766.05, 1501.99), None, (("Input", "Reroute.011", "Output"), ("Input#1", "Reroute.004", "Output"), ("Input#2", "Integer Math.001", "Value"), ("Value", "Group.003", "P sol"), ("Value#1", "Group.003", "Intersects"), ("Value#2", "Group.003", "X sol"), )),
            "Group.003": ("GeometryNodeGroup", (336.71, -197.0), "Frame.009", (("Edge Point", "Edge Vertices", "Position 1"), ("Edge Point#1", "Edge Vertices", "Position 2"), ("X max", "Integer Math.001", "Value"), ("Y (Line height)", "Reroute.004", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (330.52, -503.33), "Frame.009", (("Edge Point", "Edge Vertices", "Position 1"), ("Edge Point#1", "Edge Vertices", "Position 2"), ("X max", "Integer Math.001", "Value"), ("Y (Line height)", "Reroute.009", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (765.8, 1195.72), None, (("Input", "Reroute.011", "Output"), ("Input#1", "Reroute.009", "Output"), ("Input#2", "Integer Math.001", "Value"), ("Value", "Group.004", "P sol"), ("Value#1", "Group.004", "Intersects"), ("Value#2", "Group.004", "X sol"), )),
            "Group.006": ("GeometryNodeGroup", (2244.59, 729.95), None, (("End 1", "Math.022", "Value"), ("End 2", "Clamp.001", "Result"), ("Geometry", "Reroute.002", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (2261.52, 904.36), None, (("Geometry", "Reroute.002", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (359.55, -30.06), "Frame.005", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1401.45, -360.82), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.12, -600.52), "Frame.009", (("Value", "Domain Size.001", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2795.85, 502.85), None, (("Geometry", "Group.006", "Geometry"), ("Geometry", "Reroute.008", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (967.71, 1321.34), None, (("Geometry", "Group.002", "Geometry"), ("Geometry", "Group.005", "Geometry"), )),
            "Math.001": ("ShaderNodeMath", (-187.62, -53.99), None, (("Value", "Attribute Statistic.006", "Max"), ("Value#1", "Attribute Statistic", "Max"), )),
            "Math.002": ("ShaderNodeMath", (-188.65, 100.7), None, (("Value", "Attribute Statistic", "Min"), ("Value#1", "Attribute Statistic.006", "Min"), )),
            "Math.018": ("ShaderNodeMath", (1150.36, -214.91), "Frame.009", (("Value", "Switch.004", "Output"), ("Value#1", "Switch.003", "Output"), )),
            "Math.019": ("ShaderNodeMath", (1142.99, -383.01), "Frame.009", (("Value", "Switch.006", "Output"), ("Value#1", "Switch.005", "Output"), )),
            "Math.020": ("ShaderNodeMath", (1329.02, -401.16), "Frame.009", (("Value", "Math.019", "Value"), ("Value#1", "Reroute.012", "Output"), )),
            "Math.021": ("ShaderNodeMath", (1326.74, -228.78), "Frame.009", (("Value", "Math.018", "Value"), ("Value#1", "Reroute.012", "Output"), )),
            "Math.022": ("ShaderNodeMath", (1859.01, 840.71), None, (("Value#1", "Clamp", "Result"), )),
            "Position": ("GeometryNodeInputPosition", (-1444.78, -174.2), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (30.39, -181.85), "Frame.005", ()),
            "Position.002": ("GeometryNodeInputPosition", (30.03, -301.76), "Frame.008", ()),
            "Reroute": ("NodeReroute", (2701.46, 145.61), None, (("Input", "Boolean Math.009", "Boolean"), )),
            "Reroute.001": ("NodeReroute", (-631.85, 111.1), None, (("Input", "Group Input", "To Clip"), )),
            "Reroute.002": ("NodeReroute", (1875.83, 108.05), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.003": ("NodeReroute", (910.69, -364.48), "Frame.009", (("Input", "Integer Math.001", "Value"), )),
            "Reroute.004": ("NodeReroute", (-32.58, 124.42), None, (("Input", "Math.002", "Value"), )),
            "Reroute.007": ("NodeReroute", (666.61, -461.04), "Frame.009", (("Input", "Convex Hull", "Convex Hull"), )),
            "Reroute.008": ("NodeReroute", (2680.44, 450.04), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.009": ("NodeReroute", (-15.24, -68.57), None, (("Input", "Math.001", "Value"), )),
            "Reroute.010": ("NodeReroute", (1741.6, 365.09), None, (("Input", "Group Input", "Which Clips"), )),
            "Reroute.011": ("NodeReroute", (616.64, 1207.47), None, (("Input", "Convex Hull", "Convex Hull"), )),
            "Reroute.012": ("NodeReroute", (1274.5, -607.89), "Frame.009", (("Input", "Integer Math.001", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1201.2, 39.97), None, (("Geometry", "Group Input", "Which Clips"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-1208.43, -190.4), None, (("Geometry", "Group Input", "Which Clips"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (723.43, -45.68), "Frame.005", (("Geometry", "Reroute.001", "Output"), ("Position", "Combine XYZ", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (2807.84, 203.59), None, (("False", "Group.006", "Geometry"), ("Switch", "Reroute", "Output"), ("True", "Reroute.002", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (968.78, -351.65), "Frame.009", (("False", "Attribute Statistic.002", "Min"), ("Switch", "Compare.004", "Result"), ("True", "Reroute.003", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (968.33, -36.28), "Frame.009", (("False", "Attribute Statistic.001", "Min"), ("Switch", "Compare.005", "Result"), ("True", "Reroute.003", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (970.99, -506.2), "Frame.009", (("False", "Attribute Statistic.002", "Max"), ("Switch", "Compare.004", "Result"), ("True", "Reroute.003", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (966.5, -189.21), "Frame.009", (("False", "Attribute Statistic.001", "Max"), ("Switch", "Compare.005", "Result"), ("True", "Reroute.003", "Output"), )),
        }