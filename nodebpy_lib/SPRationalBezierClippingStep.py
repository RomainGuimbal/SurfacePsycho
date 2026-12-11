from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.HomogeneousPosition import HomogeneousPosition
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.SPHomogeneousClipping import SPHomogeneousClipping
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern
from nodebpy_lib.utils.math_utils.SPSignedDistanceFrom2dLine import SPSignedDistanceFrom2dLine


class SPRationalBezierClippingStep(CustomGeometryGroup):
    _name = "SP - Rational Bezier Clipping Step"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.rational_bezier_clipping_step", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        to_clip = tree.inputs.geometry("To Clip")
        which_clips = tree.inputs.geometry("Which Clips")
        rational = tree.inputs.boolean("Rational", False)
        clipped = tree.outputs.geometry("Clipped")
        min = tree.outputs.float("Min")
        max = tree.outputs.float("Max")
        no_clip = tree.outputs.boolean("No Clip")

        with g.Frame():
            reroute = g.Reroute(input=which_clips).props(width=19.0)
            with g.Frame("Ci"):
                homogeneous_position = HomogeneousPosition().props(width=223.57)
                domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                vector_math = homogeneous_position.o.vector.point.at().cross(homogeneous_position.o.vector.point.at((domain_size.o.point_count - 1).props(hide=True)))
                reroute_1 = g.Reroute(input=vector_math.x).props(label="a", width=19.0)
                math_1 = g.Reroute(input=homogeneous_position.o.cartesian_x).props(width=19.0).o.output * reroute_1
                reroute_2 = g.Reroute(input=vector_math.y).props(label="b", width=19.0)
                math_2 = g.Reroute(input=homogeneous_position.o.cartesian_y).props(width=19.0).o.output * reroute_2
                reroute_3 = g.Reroute(input=(0.0 - math_1).props(width=100.0, hide=True) - math_2).props(label="ci", width=19.0)
            reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
            with g.Frame("Lmin Lmax"):
                field_min_max = g.FieldMinAndMax.point.float(reroute_3)
                reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                reroute_6 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                combine_xyz = g.CombineXYZ(x=(0.0 - reroute_5).props(hide=True), y=(0.0 - reroute_6).props(hide=True), z=(0.0 - field_min_max.o.min).props(hide=True)).props(label="Lmin")
                sample_index = g.SampleIndex.point.vector(reroute_4, combine_xyz).props(hide=True)
                sample_index_1 = g.SampleIndex.point.vector(reroute_4, g.CombineXYZ(x=reroute_5, y=reroute_6, z=field_min_max.o.max).props(label="Lmax")).props(hide=True)
        reroute_7 = g.Reroute(input=to_clip).props(width=19.0)
        with g.Frame("Clip boths limits"):
            reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            sp_homogeneous_clipping = SPHomogeneousClipping(**{"To Clip CP": reroute_8, "Lmin/max": sample_index}).props(width=203.63)
            sp_homogeneous_clipping_1 = SPHomogeneousClipping(**{"To Clip CP": reroute_8, "Lmin/max": sample_index_1}).props(width=202.88)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        with g.Frame("Min max"):
            math_3 = sp_homogeneous_clipping.o.min.max(sp_homogeneous_clipping_1.o.min)
            math_4 = sp_homogeneous_clipping.o.max.min(sp_homogeneous_clipping_1.o.max)
        with g.Frame("No clip"):
            boolean_math = (sp_homogeneous_clipping.o.no_clip & sp_homogeneous_clipping_1.o.no_clip).props(hide=True)
            boolean_math_1 = (g.Compare.float.equal(math_3, 0.0, 0.0).props(hide=True).o.result & g.Compare.float.equal(math_4, 1.0, 0.0).props(hide=True)).props(hide=True)
            boolean_math_2 = (boolean_math_1 | boolean_math).props(hide=True)
        sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=reroute_9, **{"End 1": 1.0 - math_3, "End 2": math_4}, Rational=rational).props(width=289.35)
        with g.Frame("viewer"):
            reroute_10 = g.Reroute(input=reroute_7.o.output).props(width=19.0, mute=True)
            reroute_11 = g.Reroute(input=reroute_4.o.output).props(width=19.0, mute=True)
            with g.Frame("Fat line"):
                position = g.Position().props(mute=True)
                reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0, mute=True)
                domain_size_1 = g.DomainSize(reroute_12).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"], mute=True)
                sample_index_2 = g.SampleIndex.point.vector(reroute_12, position).props(mute=True)
                sample_index_3 = g.SampleIndex.point.vector(reroute_12, position, (domain_size_1.o.point_count - 1).props(hide=True, mute=True)).props(mute=True)
                sp_signed_distance_from_2d_line = SPSignedDistanceFrom2dLine(**{"Line Point 1": sample_index_2, "Line point 2": sample_index_3}, Point=g.Position().props(mute=True)).props(width=297.98, mute=True)
                attribute_statistic = g.AttributeStatistic.point.float(reroute_12, attribute=sp_signed_distance_from_2d_line).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Range", "Standard Deviation", "Variance"], mute=True)
                mesh_line = g.MeshLine.end_points(2, sample_index_2, sample_index_3).props(mute=True)
                vector_math_1 = g.VectorMath.cross_product((0.0, 0.0, 1.0), (sample_index_2.o.value - sample_index_3).props(mute=True)).props(mute=True)
                vector_math_2 = vector_math_1.o.vector.normalize().props(mute=True)
                transform_geometry = g.TransformGeometry(geometry=mesh_line, translation=(vector_math_2 * attribute_statistic.o.min).props(mute=True)).props(width=140.0, hide=True, mute=True)
                transform_geometry_1 = g.TransformGeometry(geometry=mesh_line, translation=(vector_math_2 * attribute_statistic.o.max).props(mute=True)).props(width=140.0, hide=True, mute=True)
                join_geometry = g.JoinGeometry((mesh_line, transform_geometry, transform_geometry_1)).props(mute=True)
            with g.Frame("Curves"):
                reroute_13 = g.Reroute(input=reroute_10.o.output).props(width=19.0, mute=True)
                reroute_14 = g.Reroute(input=reroute_11.o.output).props(width=19.0, mute=True)
                sp_evaluate_bezier_segment = SPEvaluateBezierSegment(**{"Control Geometry": reroute_14, "CP Count": domain_size_1.o.point_count}, Resolution=16).props(width=200.0, mute=True)
                sp_evaluate_bezier_segment_1 = SPEvaluateBezierSegment(**{"Control Geometry": reroute_13, "CP Count": g.DomainSize(reroute_13).props(hide=True, mute=True).o.point_count}, Resolution=16).props(width=200.0, mute=True)
                join_geometry_1 = g.JoinGeometry((reroute_13, reroute_14, sp_evaluate_bezier_segment, sp_evaluate_bezier_segment_1)).props(mute=True)
            with g.Frame("graph"):
                transform_geometry_2 = (g.Reroute(input=sp_homogeneous_clipping_1.o.viewer).props(width=19.0, mute=True) >> g.TransformGeometry(translation=(1.28, 0.0, 0.0))).props(width=140.0, hide=True, mute=True)
                join_strings = g.JoinStrings((g.String("Min : ").props(mute=True), math_3.to_string(3).props(mute=True))).props(mute=True)
                join_strings_1 = g.JoinStrings((g.String("Max : ").props(mute=True), math_4.to_string(3).props(mute=True))).props(mute=True)
                string_to_curves = g.StringToCurves(string=g.JoinStrings((join_strings, join_strings_1), delimiter="      ").props(mute=True), size=0.1, pivot_point="Bottom Left").props(width=190.0, mute=True)
                transform_geometry_3 = g.TransformGeometry(geometry=string_to_curves, translation=(0.0, -0.46, 0.0)).props(width=140.0, hide=True, mute=True)
                join_geometry_2 = g.JoinGeometry((transform_geometry_2, g.Reroute(input=sp_homogeneous_clipping.o.viewer).props(width=19.0, mute=True), transform_geometry_3)).props(mute=True)
                transform_geometry_4 = g.TransformGeometry(geometry=join_geometry_2, translation=(-0.98, -0.78, 0.0)).props(width=140.0, mute=True)
                join_geometry_3 = g.JoinGeometry((sp_trim_range_bezier_segment_intern, transform_geometry_4)).props(mute=True)
            _join_geometry_4 = g.JoinGeometry((join_geometry_3, join_geometry_1, join_geometry)).props(mute=True)
        with g.Frame("No more parametric res"):
            sp_evaluate_bezier_segment_2 = SPEvaluateBezierSegment(**{"Control Geometry": reroute_9}, Resolution=1, **{"Use Custom Evaluation Points": True, "Custom Evaluation Points": math_3}).props(width=264.33, hide=True)
            switch = g.Compare.float.equal(math_3, math_4, 0.0).props(hide=True).o.result.switch.geometry(sp_trim_range_bezier_segment_intern, sp_evaluate_bezier_segment_2)
        boolean_math_2.switch.geometry(switch, reroute_9) >> clipped

        math_3 >> min
        math_4 >> max
        boolean_math_2 >> no_clip

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1009.57, -60.14), "Frame.008", (("Attribute", "Group.003", "Signed distance"), ("Geometry", "Reroute.001", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (33.5, -132.46), "Frame.005", (("Boolean", "Group", "No Clip"), ("Boolean#1", "Group.002", "No Clip"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (196.5, -61.42), "Frame.005", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (383.66, -133.75), "Frame.005", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (423.05, -59.54), "Frame", (("X", "Math.001", "Value"), ("Y", "Math.002", "Value"), ("Z", "Math.008", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (413.97, -201.14), "Frame", (("X", "Reroute.021", "Output"), ("Y", "Reroute.022", "Output"), ("Z", "Field Min & Max", "Max"), )),
            "Compare": ("FunctionNodeCompare", (30.28, -44.9), "Frame.005", (("A", "Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (30.25, -79.03), "Frame.005", (("A", "Math.003", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (52.29, -44.83), "Frame.010", (("A", "Math", "Value"), ("B", "Math.003", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (292.48, -365.46), "Frame.001", (("Geometry", "Reroute.020", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (72.18, -404.37), "Frame.008", (("Geometry", "Reroute.001", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (384.39, -200.28), "Frame.006", (("Geometry", "Reroute.005", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (469.55, -104.22), "Frame.001", (("Value", "Group.001", "Vector"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (467.85, -275.46), "Frame.001", (("Index", "Integer Math", "Value"), ("Value", "Group.001", "Vector"), )),
            "Field Min & Max": ("GeometryNodeFieldMinAndMax", (30.4, -188.74), "Frame", (("Value", "Reroute.019", "Output"), )),
            "Frame": ("NodeFrame", (1781.47, -109.64), "Frame.002", ()),
            "Frame.001": ("NodeFrame", (30.18, -75.02), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (-3247.94, 29.53), None, ()),
            "Frame.003": ("NodeFrame", (-122.82, -466.34), None, ()),
            "Frame.004": ("NodeFrame", (438.35, -36.04), "Frame.003", ()),
            "Frame.005": ("NodeFrame", (363.18, -105.79), None, ()),
            "Frame.006": ("NodeFrame", (1263.56, -652.22), "Frame.003", ()),
            "Frame.007": ("NodeFrame", (-573.42, 264.21), None, ()),
            "Frame.008": ("NodeFrame", (30.18, -1079.51), "Frame.003", ()),
            "Frame.009": ("NodeFrame", (-176.29, 334.09), None, ()),
            "Frame.010": ("NodeFrame", (772.41, 430.5), None, ()),
            "Group": ("GeometryNodeGroup", (109.59, -35.86), "Frame.007", (("Lmin/max", "Sample Index.006", "Value"), ("To Clip CP", "Reroute.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-3638.38, 133.88), None, ()),
            "Group Output": ("NodeGroupOutput", (1736.1, -69.26), None, (("Clipped", "Switch", "Output"), ("Max", "Math.003", "Value"), ("Min", "Math", "Value"), ("No Clip", "Boolean Math.002", "Boolean"), )),
            "Group.001": ("GeometryNodeGroup", (30.13, -186.94), "Frame.001", ()),
            "Group.002": ("GeometryNodeGroup", (110.94, -265.45), "Frame.007", (("Lmin/max", "Sample Index.007", "Value"), ("To Clip CP", "Reroute.003", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (683.67, -255.07), "Frame.008", (("Line Point 1", "Sample Index", "Value"), ("Line point 2", "Sample Index.001", "Value"), ("Point", "Position.002", "Position"), )),
            "Group.005": ("GeometryNodeGroup", (30.29, -148.52), "Frame.010", (("Control Geometry", "Reroute.009", "Output"), ("Custom Evaluation Points", "Math", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (770.79, 187.4), None, (("End 1", "Math.022", "Value"), ("End 2", "Math.003", "Value"), ("Geometry", "Reroute.009", "Output"), ("Rational", "Group Input", "Rational"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (293.92, -402.9), "Frame.001", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (73.61, -441.81), "Frame.008", (("Value", "Domain Size.001", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1281.43, -36.11), "Frame.004", (("Geometry", "Group.006", "Geometry"), ("Geometry", "Transform Geometry.002", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2439.04, -651.68), "Frame.003", (("Geometry", "Join Geometry", "Geometry"), ("Geometry", "Join Geometry.003", "Geometry"), ("Geometry", "Join Geometry.004", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (879.93, -36.67), "Frame.004", (("Geometry", "Reroute", "Output"), ("Geometry", "Transform Geometry", "Geometry"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (2155.79, -149.35), "Frame.008", (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Transform Geometry.003", "Geometry"), ("Geometry", "Transform Geometry.004", "Geometry"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (835.02, -49.2), "Frame.006", (("Geometry", "Reroute.004", "Output"), ("Geometry", "Reroute.005", "Output"), ("Geometry", "SP - Evaluate Bezier Segment", "Meshed Bezier Segment"), ("Geometry", "SP - Evaluate Bezier Segment.001", "Meshed Bezier Segment"), )),
            "Join Strings": ("GeometryNodeStringJoin", (260.98, -137.25), "Frame.004", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (258.93, -346.25), "Frame.004", (("Strings", "String.001", "String"), ("Strings", "Value to String.001", "String"), )),
            "Join Strings.002": ("GeometryNodeStringJoin", (460.12, -186.68), "Frame.004", (("Strings", "Join Strings", "String"), ("Strings", "Join Strings.001", "String"), )),
            "Math": ("ShaderNodeMath", (31.92, -35.96), "Frame.009", (("Value", "Group", "Min"), ("Value#1", "Group.002", "Min"), )),
            "Math.001": ("ShaderNodeMath", (234.03, -39.84), "Frame", (("Value#1", "Reroute.021", "Output"), )),
            "Math.002": ("ShaderNodeMath", (233.45, -79.3), "Frame", (("Value#1", "Reroute.022", "Output"), )),
            "Math.003": ("ShaderNodeMath", (30.08, -273.41), "Frame.009", (("Value", "Group", "Max"), ("Value#1", "Group.002", "Max"), )),
            "Math.004": ("ShaderNodeMath", (1313.14, -71.52), "Frame.001", (("Value#1", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (1134.73, -35.93), "Frame.001", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.006": ("ShaderNodeMath", (1473.63, -196.99), "Frame.001", (("Value", "Math.004", "Value"), ("Value#1", "Math.007", "Value"), )),
            "Math.007": ("ShaderNodeMath", (1130.96, -210.34), "Frame.001", (("Value", "Reroute.018", "Output"), ("Value#1", "Reroute.017", "Output"), )),
            "Math.008": ("ShaderNodeMath", (231.65, -115.1), "Frame", (("Value#1", "Field Min & Max", "Min"), )),
            "Math.022": ("ShaderNodeMath", (574.36, 296.12), None, (("Value#1", "Math", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (1737.83, -36.27), "Frame.008", (("Offset", "Sample Index.001", "Value"), ("Start Location", "Sample Index", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (30.28, -255.19), "Frame.008", ()),
            "Position.002": ("GeometryNodeInputPosition", (495.35, -371.48), "Frame.008", ()),
            "Reroute": ("NodeReroute", (158.09, -64.04), "Frame.004", (("Input", "Group", "Viewer"), )),
            "Reroute.001": ("NodeReroute", (154.24, -109.58), "Frame.008", (("Input", "Reroute.002", "Output"), )),
            "Reroute.002": ("NodeReroute", (234.02, -729.96), "Frame.003", (("Input", "Reroute.016", "Output"), )),
            "Reroute.003": ("NodeReroute", (35.21, -132.88), "Frame.007", (("Input", "Reroute.006", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -83.54), "Frame.006", (("Input", "Reroute.002", "Output"), )),
            "Reroute.005": ("NodeReroute", (368.8, -41.06), "Frame.006", (("Input", "Reroute.008", "Output"), )),
            "Reroute.006": ("NodeReroute", (-996.8, 125.49), None, (("Input", "Group Input", "To Clip"), )),
            "Reroute.007": ("NodeReroute", (145.07, -94.69), "Frame.004", (("Input", "Group.002", "Viewer"), )),
            "Reroute.008": ("NodeReroute", (251.57, -685.9), "Frame.003", (("Input", "Reroute.006", "Output"), )),
            "Reroute.009": ("NodeReroute", (572.88, 7.32), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.015": ("NodeReroute", (1038.12, -127.71), "Frame.001", (("Input", "Separate XYZ", "X"), )),
            "Reroute.016": ("NodeReroute", (2314.85, -38.28), "Frame.002", (("Input", "Reroute.020", "Output"), )),
            "Reroute.017": ("NodeReroute", (1039.36, -157.75), "Frame.001", (("Input", "Separate XYZ", "Y"), )),
            "Reroute.018": ("NodeReroute", (967.66, -265.04), "Frame.001", (("Input", "Group.001", "cartesian Y"), )),
            "Reroute.019": ("NodeReroute", (1669.09, -230.25), "Frame.001", (("Input", "Math.006", "Value"), )),
            "Reroute.020": ("NodeReroute", (309.65, -35.21), "Frame.002", (("Input", "Group Input", "Which Clips"), )),
            "Reroute.021": ("NodeReroute", (139.41, -100.63), "Frame", (("Input", "Reroute.015", "Output"), )),
            "Reroute.022": ("NodeReroute", (143.03, -136.48), "Frame", (("Input", "Reroute.017", "Output"), )),
            "Reroute.026": ("NodeReroute", (961.85, -242.09), "Frame.001", (("Input", "Group.001", "cartesian X"), )),
            "SP - Evaluate Bezier Segment": ("GeometryNodeGroup", (158.37, -128.28), "Frame.006", (("CP Count", "Domain Size.001", "Point Count"), ("Control Geometry", "Reroute.004", "Output"), )),
            "SP - Evaluate Bezier Segment.001": ("GeometryNodeGroup", (561.42, -121.91), "Frame.006", (("CP Count", "Domain Size.002", "Point Count"), ("Control Geometry", "Reroute.005", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (273.86, -41.02), "Frame.008", (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (266.63, -271.39), "Frame.008", (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (601.3, -86.77), "Frame", (("Geometry", "Reroute.016", "Output"), ("Value", "Combine XYZ.001", "Vector"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (607.28, -246.79), "Frame", (("Geometry", "Reroute.016", "Output"), ("Value", "Combine XYZ.002", "Vector"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (828.12, -92.11), "Frame.001", (("Vector", "Vector Math.008", "Vector"), )),
            "String": ("FunctionNodeInputString", (32.22, -133.25), "Frame.004", ()),
            "String to Curves": ("GeometryNodeStringToCurves", (641.59, -127.1), "Frame.004", (("String", "Join Strings.002", "String"), )),
            "String.001": ("FunctionNodeInputString", (30.17, -342.26), "Frame.004", ()),
            "Switch": ("GeometryNodeSwitch", (1445.31, 62.5), None, (("False", "Switch.001", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.009", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (396.96, -54.35), "Frame.010", (("False", "Group.006", "Geometry"), ("Switch", "Compare.002", "Result"), ("True", "Group.005", "Meshed Bezier Segment"), )),
            "Transform Geometry": ("GeometryNodeTransform", (881.62, -112.77), "Frame.004", (("Geometry", "Reroute.007", "Output"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (884.61, -172.13), "Frame.004", (("Geometry", "String to Curves", "Curve Instances"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (1080.73, -56.29), "Frame.004", (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (1963.65, -200.35), "Frame.008", (("Geometry", "Mesh Line", "Mesh"), ("Translation", "Vector Math.003", "Vector"), )),
            "Transform Geometry.004": ("GeometryNodeTransform", (1961.41, -269.77), "Frame.008", (("Geometry", "Mesh Line", "Mesh"), ("Translation", "Vector Math.007", "Vector"), )),
            "Value to String": ("FunctionNodeValueToString", (33.9, -202.85), "Frame.004", (("Value", "Math", "Value"), )),
            "Value to String.001": ("FunctionNodeValueToString", (31.85, -411.85), "Frame.004", (("Value", "Math.003", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1226.77, -231.53), "Frame.008", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1393.09, -233.28), "Frame.008", (("Vector#1", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1565.53, -241.16), "Frame.008", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1735.35, -219.27), "Frame.008", (("Scale", "Attribute Statistic", "Min"), ("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1740.97, -352.58), "Frame.008", (("Scale", "Attribute Statistic", "Max"), ("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (659.6, -93.79), "Frame.001", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Evaluate at Index.001", "Value"), )),
        }