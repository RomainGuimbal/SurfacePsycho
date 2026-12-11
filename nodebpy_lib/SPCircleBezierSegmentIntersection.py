import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.SPCircleInfo import SPCircleInfo
from nodebpy_lib.SPCropAtDistanceFromPoint import SPCropAtDistanceFromPoint
from nodebpy_lib.SPCropCircle import SPCropCircle
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.SPLineLineIntersection import SPLineLineIntersection
from nodebpy_lib.utils.SPIntersectsInRange import SPIntersectsInRange
from nodebpy_lib.utils.math_utils.SPAngleBetween2DVectors import SPAngleBetween2DVectors


class SPCircleBezierSegmentIntersection(CustomGeometryGroup):
    _name = "SP - Circle-Bezier Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_circle_bezier_segment_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        segment_info = tree.inputs.bundle("Segment Info")
        segment_info_1 = tree.inputs.bundle("Segment Info")
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        best_guess_curve_1 = tree.outputs.float("Best Guess Curve 1")
        best_guess_curve_2 = tree.outputs.float("Best Guess Curve 2")
        intersects_in_range = tree.outputs.boolean("Intersects In Range")

        _sp_line_line_intersection = SPLineLineIntersection().props(width=263.61, mute=True)
        _math_1 = g.Math.subtract(1.0, 6.28319, use_clamp=True)
        reroute = g.Reroute(input=segment_2).props(width=19.0)
        reroute_1 = g.Reroute(input=segment_1).props(width=19.0)
        _reroute_2 = g.Reroute().props(label="Only one intersection :/", width=19.0)
        sp_arc_info = SPArcInfo(Geometry=reroute_1)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.vector(sp_arc_info.o.center, "Center")
        combine_bundle.items.matrix(sp_arc_info.o.scaled_basis, "Scaled Basis")
        combine_bundle.items.float(sp_arc_info.o.start_angle, "Start Angle")
        sp_circle_info = SPCircleInfo(Input=reroute_1)
        sp_crop_at_distance_from_point = SPCropAtDistanceFromPoint(**{"Parameter Support": g.MeshLine(1).props(hide=True)}, Iterations=g.Reroute(input=iterations).props(width=19.0), **{"Tolerence Exponent": g.Reroute(input=tolerance_exponent).props(width=19.0), "Initial Guess": 0.5}, Origin=sp_circle_info.o.center, **{"Distance from Origin": sp_circle_info.o.raduis}, CP=reroute, **{"Segment Info": segment_info_1}).props(width=333.61)
        sp_evaluate_bezier_segment = SPEvaluateBezierSegment(**{"Control Geometry": reroute, "Use Custom Evaluation Points": True, "Custom Evaluation Points": sp_crop_at_distance_from_point.o.parameter}).props(width=198.65)
        sample_index = (
            sp_crop_at_distance_from_point
            >> g.SampleIndex.point.float(value=sp_crop_at_distance_from_point.o.parameter)
        )
        sample_index_1 = (
            sp_evaluate_bezier_segment
            >> g.SampleIndex.point.vector(value=sp_evaluate_bezier_segment.o.value)
        )
        with g.Frame("Is full circle"):
            separate_bundle = g.SeparateBundle(segment_info)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle.items.float("Knot", structure_type="FIELD")
            separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            compare = g.Compare.integer.equal(segment_type.output, 3)
        with g.Frame("Is bezier a line"):
            separate_bundle_1 = g.SeparateBundle(segment_info_1)
            separate_bundle_1.items.string("Type", structure_type="SINGLE")
            separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
            point_count = separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle_1.items.float("Knot", structure_type="FIELD")
            separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
            compare_1 = g.Compare.integer.equal(point_count.output, 2)
        reroute_3 = g.Reroute(input=compare_1.o.result).props(width=19.0)
        switch = reroute_3.o.output.switch.float(sample_index)
        switch_1 = compare.o.result.switch.float(g.Reroute(input=sp_arc_info.o.start_angle).props(width=19.0))
        switch_2 = compare.o.result.switch.float(g.Reroute(input=sp_arc_info.o.end_angle).props(width=19.0), math.tau)
        vector_math = sample_index_1.o.value - sp_circle_info.o.center
        _rotate_vector = vector_math.rotate(g.InvertRotation()).props(width=123.35)
        sp_angle_between_2d_vectors = SPAngleBetween2DVectors(_named_links=[("Vector", vector_math.transform(sp_circle_info.o.scaled_basis.invert())), ("Vector", (1.0, 0.0, 0.0))])
        reroute_4 = g.Reroute(input=sp_angle_between_2d_vectors.o.angle.map_range(switch_1, switch_2)).props(width=19.0)
        _sp_crop_circle = SPCropCircle(Geometry=reroute_1, **{"End 1": reroute_4})
        switch_3 = reroute_3.o.output.switch.float(reroute_4)
        (
            reroute_3.o.output.switch.boolean(SPIntersectsInRange(t1=switch_3, t2=switch).props(width=220.0))
            >> intersects_in_range
        )
        viewer = g.Viewer()
        viewer.items.boolean(reroute_3, "Value")

        switch_3 >> best_guess_curve_1
        switch >> best_guess_curve_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (-2650.74, -356.86), None, (("Center", "SP - Arc Info", "Center"), ("Scaled Basis", "SP - Arc Info", "Scaled Basis"), ("Start Angle", "SP - Arc Info", "Start Angle"), )),
            "Compare.001": ("FunctionNodeCompare", (197.37, -37.03), "Frame", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.003": ("FunctionNodeCompare", (212.48, -36.19), "Frame.001", (("A", "Separate Bundle.004", "Point Count"), )),
            "Frame": ("NodeFrame", (-2715.88, 41.86), None, ()),
            "Frame.001": ("NodeFrame", (-2704.24, 279.56), None, ()),
            "Group Input": ("NodeGroupInput", (-4012.55, -258.32), None, ()),
            "Group Output": ("NodeGroupOutput", (483.97, -375.9), None, (("Best Guess Curve 1", "Switch.002", "Output"), ("Best Guess Curve 2", "Switch", "Output"), ("Intersects In Range", "Switch.003", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-277.76, -358.89), None, (("t1", "Switch.002", "Output"), ("t2", "Switch", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (-2857.8, -1042.56), None, (("CP", "Reroute.001", "Output"), ("Distance from Origin", "SP - Circle Info", "Raduis"), ("Iterations", "Reroute.003", "Output"), ("Origin", "SP - Circle Info", "Center"), ("Parameter Support", "Mesh Line", "Mesh"), ("Segment Info", "Group Input", "Segment Info#1"), ("Tolerence Exponent", "Reroute.002", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (-1873.95, -1281.01), None, ()),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (-1957.35, -762.07), None, (("Matrix", "SP - Circle Info", "Scaled Basis"), )),
            "Invert Rotation": ("FunctionNodeInvertRotation", (-1957.73, -870.78), None, ()),
            "Map Range": ("ShaderNodeMapRange", (-1403.43, -638.15), None, (("From Max", "Switch.004", "Output"), ("From Min", "Switch.001", "Output"), ("Value", "SP - Angle between vectors.001", "Angle"), )),
            "Math": ("ShaderNodeMath", (-1188.21, -764.01), None, ()),
            "Mesh Line": ("GeometryNodeMeshLine", (-3041.14, -1118.99), None, ()),
            "Reroute": ("NodeReroute", (-1021.05, -167.16), None, (("Input", "Compare.003", "Result"), )),
            "Reroute.001": ("NodeReroute", (-2959.13, -1218.98), None, (("Input", "Group Input", "Segment 2"), )),
            "Reroute.002": ("NodeReroute", (-3303.04, -785.04), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.003": ("NodeReroute", (-3310.03, -761.53), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.004": ("NodeReroute", (-1177.35, -607.72), None, (("Input", "Map Range", "Result"), )),
            "Reroute.005": ("NodeReroute", (-3153.21, -486.1), None, (("Input", "Group Input", "Segment 1"), )),
            "Reroute.007": ("NodeReroute", (-2799.24, -314.65), None, (("Input", "SP - Arc Info", "Start Angle"), )),
            "Reroute.008": ("NodeReroute", (-2802.41, -335.47), None, (("Input", "SP - Arc Info", "End Angle"), )),
            "Reroute.009": ("NodeReroute", (-1971.99, -1007.9), None, ()),
            "Rotate Vector": ("FunctionNodeRotateVector", (-1782.61, -818.35), None, (("Rotation", "Invert Rotation", "Rotation"), ("Vector", "Vector Math", "Vector"), )),
            "SP - Angle between vectors.001": ("GeometryNodeGroup", (-1626.76, -737.13), None, (("Vector", "Transform Point", "Vector"), )),
            "SP - Arc Info": ("GeometryNodeGroup", (-3003.32, -175.97), None, (("Geometry", "Reroute.005", "Output"), )),
            "SP - Circle Info": ("GeometryNodeGroup", (-3094.14, -573.25), None, (("Input", "Reroute.005", "Output"), )),
            "SP - Crop Circle": ("GeometryNodeGroup", (-1001.99, -640.31), None, (("End 1", "Reroute.004", "Output"), ("Geometry", "Reroute.005", "Output"), )),
            "SP - Evaluate Segment": ("GeometryNodeGroup", (-2422.67, -917.16), None, (("Control Geometry", "Reroute.001", "Output"), ("Custom Evaluation Points", "Group.008", "Parameter"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-2400.16, -1174.79), None, (("Geometry", "Group.008", "Points"), ("Value", "Group.008", "Parameter"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-2197.79, -920.26), None, (("Geometry", "SP - Evaluate Segment", "Meshed Bezier Segment"), ("Value", "SP - Evaluate Segment", "Value"), )),
            "Separate Bundle": ("NodeSeparateBundle", (29.91, -36.26), "Frame", (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (30.39, -90.57), "Frame.001", (("Bundle", "Group Input", "Segment Info#1"), )),
            "Switch": ("GeometryNodeSwitch", (-701.32, -836.96), None, (("False", "Sample Index.001", "Value"), ("Switch", "Reroute", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (-1954.65, -147.93), None, (("False", "Reroute.007", "Output"), ("Switch", "Compare.001", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (-718.01, -570.71), None, (("False", "Reroute.004", "Output"), ("Switch", "Reroute", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (123.7, -214.31), None, (("False", "Group.002", "Boolean"), ("Switch", "Reroute", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (-1954.06, -301.19), None, (("False", "Reroute.008", "Output"), ("Switch", "Compare.001", "Result"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (-1792.86, -664.07), None, (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-1962.38, -624.77), None, (("Vector", "Sample Index.002", "Value"), ("Vector#1", "SP - Circle Info", "Center"), )),
            "Viewer": ("GeometryNodeViewer", (-841.0, -459.76), None, (("Value", "Reroute", "Output"), )),
        }