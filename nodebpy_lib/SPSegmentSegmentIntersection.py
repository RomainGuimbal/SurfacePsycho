from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierBezierSegmentIntersection import SPBezierBezierSegmentIntersection
from nodebpy_lib.SPBezierLineSegmentIntersection import SPBezierLineSegmentIntersection
from nodebpy_lib.SPCircleBezierSegmentIntersection import SPCircleBezierSegmentIntersection
from nodebpy_lib.SPLineLineSegmentIntersection import SPLineLineSegmentIntersection
from nodebpy_lib.SPNURBSBezierSegmentIntersection import SPNURBSBezierSegmentIntersection
from nodebpy_lib.SPNURBSLineSegmentIntersection import SPNURBSLineSegmentIntersection
from nodebpy_lib.SPNURBSNURBSSegmentIntersection import SPNURBSNURBSSegmentIntersection
from nodebpy_lib.utils.SPAre2DBoundingBoxIntersecting import SPAre2DBoundingBoxIntersecting
from nodebpy_lib.utils.SPIsLineSegment import SPIsLineSegment


class SPSegmentSegmentIntersection(CustomGeometryGroup):
    _name = "SP - Segment-Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_segment_segment_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        segment_info_1 = tree.inputs.bundle("Segment Info 1")
        segment_info_2 = tree.inputs.bundle("Segment Info 2")
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -6, structure_type="SINGLE", force_non_field=True)
        t1 = tree.outputs.float("t1")
        t2 = tree.outputs.float("t2")
        intersects_in_range = tree.outputs.boolean("Intersects In Range")

        sp_are_2d_bounding_box_intersecting = SPAre2DBoundingBoxIntersecting(_named_links=[("Geometry", segment_1), ("Geometry", segment_2)]).props(width=292.69)
        reroute = g.Reroute(input=segment_2).props(width=19.0)
        reroute_1 = g.Reroute(input=segment_1).props(width=19.0)
        with g.Frame("-1,-1 Line-Line"):
            sp_line_line_segment_intersection = SPLineLineSegmentIntersection(Seg1=reroute_1, Seg2=reroute).props(width=300.0)
            combine_bundle = g.CombineBundle(define_signature=True)
            combine_bundle.items.float(sp_line_line_segment_intersection.o.t1, "Best Guess Curve 1")
            combine_bundle.items.float(sp_line_line_segment_intersection.o.t2, "Best Guess Curve 2")
            combine_bundle.items.boolean(sp_line_line_segment_intersection.o.boolean, "Intersects In Range")
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=iterations).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=segment_info_1).props(width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=segment_info_2).props(width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=g.Reroute(input=tolerance_exponent).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("-1,0 Line-Bezier"):
            sp_bezier_line_segment_intersection = SPBezierLineSegmentIntersection(**{"Segment 1": g.Reroute(input=reroute_2.o.output).props(width=19.0), "Segment 2": g.Reroute(input=reroute_7.o.output).props(width=19.0), "Bezier Segment Info": reroute_6}, Iterations=reroute_3, **{"Tolerance Exponent": reroute_8}).props(width=300.0)
            combine_bundle_1 = g.CombineBundle()
            combine_bundle_1.items.float(sp_bezier_line_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 1")
            combine_bundle_1.items.float(sp_bezier_line_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 2")
            combine_bundle_1.items.boolean(sp_bezier_line_segment_intersection.o.intersects_in_range, "Intersects In Range")
        reroute_9 = g.Reroute(input=segment_info_1).props(width=19.0)
        reroute_10 = g.Reroute(input=segment_info_2).props(width=19.0)
        reroute_11 = g.Reroute(input=sp_are_2d_bounding_box_intersecting.o.intersects).props(width=19.0)
        _reroute_12 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        with g.Frame("Case"):
            reroute_13 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            boolean_math = (~SPIsLineSegment(**{"Segment Info": reroute_13}).props(width=160.0).o.boolean).props(hide=True)
            reroute_14 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            boolean_math_1 = (~SPIsLineSegment(**{"Segment Info": reroute_14}).props(width=160.0).o.boolean).props(hide=True)
            separate_bundle = g.SeparateBundle(reroute_14)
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
            separate_bundle_1 = g.SeparateBundle(reroute_13)
            separate_bundle_1.items.string("Type", structure_type="SINGLE")
            segment_type_1 = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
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
            integer_math = g.IntegerMath(value=segment_type_1.output, value_001=boolean_math).o.value * 5 + g.IntegerMath(value=segment_type.output, value_001=boolean_math_1)
        _reroute_15 = g.Reroute(input=g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        _reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        _reroute_19 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=segment_1).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=tolerance_exponent).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_25.o.output).props(width=19.0)
        reroute_27 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=reroute_28.o.output).props(width=19.0)
        reroute_30 = g.Reroute(input=iterations).props(width=19.0)
        reroute_31 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
        reroute_32 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
        reroute_33 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
        reroute_34 = g.Reroute(input=reroute_33.o.output).props(width=19.0)
        reroute_35 = g.Reroute(input=g.Reroute(input=segment_info_2).props(width=19.0).o.output).props(width=19.0)
        reroute_36 = g.Reroute(input=reroute_35.o.output).props(width=19.0)
        reroute_37 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
        reroute_38 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
        reroute_39 = g.Reroute(input=segment_info_1).props(width=19.0)
        reroute_40 = g.Reroute(input=reroute_39.o.output).props(width=19.0)
        reroute_41 = g.Reroute(input=reroute_40.o.output).props(width=19.0)
        reroute_42 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
        reroute_43 = g.Reroute(input=reroute_42.o.output).props(width=19.0)
        reroute_44 = g.Reroute(input=segment_2).props(width=19.0)
        with g.Frame("1,-1 NURBS-Line"):
            sp_nurbs_line_segment_intersection = SPNURBSLineSegmentIntersection(**{"Segment 1": reroute_20, "Segment 2": reroute_44, "NURBS Segment Info": reroute_39}, Iterations=reroute_30, **{"Tolerance Exponent": reroute_25}).props(width=301.51)
            combine_bundle_2 = g.CombineBundle()
            combine_bundle_2.items.float(sp_nurbs_line_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 1")
            combine_bundle_2.items.float(sp_nurbs_line_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 2")
            combine_bundle_2.items.boolean(sp_nurbs_line_segment_intersection.o.intersects_in_range, "Intersects In Range")
        reroute_45 = g.Reroute(input=reroute_44.o.output).props(width=19.0)
        with g.Frame("1,0 NURBS-Bezier"):
            sp_nurbs_bezier_segment_intersection = SPNURBSBezierSegmentIntersection(**{"Segment 1": reroute_21, "Segment 2": reroute_45}, Iterations=reroute_31, **{"Tolerance Exponent": reroute_26}, _named_links=[("Segment Info", reroute_40), ("Segment Info", reroute_35)]).props(width=301.51)
            combine_bundle_3 = g.CombineBundle()
            combine_bundle_3.items.float(sp_nurbs_bezier_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 1")
            combine_bundle_3.items.float(sp_nurbs_bezier_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 2")
            combine_bundle_3.items.boolean(sp_nurbs_bezier_segment_intersection.o.intersects_in_range, "Intersects In Range")
        reroute_46 = g.Reroute(input=reroute_45.o.output).props(width=19.0)
        with g.Frame("1,1 NURBS-NURBS"):
            sp_nurbs_nurbs_segment_intersection = SPNURBSNURBSSegmentIntersection(**{"Segment 1": reroute_22, "Segment 2": reroute_46}, Iterations=reroute_32, **{"Tolerance Exponent": reroute_27}, _named_links=[("Segment Info", reroute_41), ("Segment Info", reroute_36)]).props(width=301.51)
            combine_bundle_4 = g.CombineBundle()
            combine_bundle_4.items.float(sp_nurbs_nurbs_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 1")
            combine_bundle_4.items.float(sp_nurbs_nurbs_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 2")
            combine_bundle_4.items.boolean(sp_nurbs_nurbs_segment_intersection.o.intersects_in_range, "Intersects In Range")
        reroute_47 = g.Reroute(input=reroute_46.o.output).props(width=19.0)
        with g.Frame("1,2 NURBS-Circle"):
            sp_bezier_bezier_segment_intersection = SPBezierBezierSegmentIntersection(**{"Segment 1": g.Reroute(input=reroute_47.o.output).props(width=19.0), "Segment 2": g.Reroute(input=reroute_23.o.output).props(width=19.0), "Segment Info 1": g.Reroute(input=reroute_37.o.output).props(width=19.0), "Segment Info 2": g.Reroute(input=reroute_42.o.output).props(width=19.0)}, Iterations=reroute_33, **{"Tolerance Exponent": reroute_28}).props(width=301.51, mute=True)
            combine_bundle_5 = g.CombineBundle()
            combine_bundle_5.items.float(sp_bezier_bezier_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 1")
            combine_bundle_5.items.float(sp_bezier_bezier_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 2")
            combine_bundle_5.items.boolean(sp_bezier_bezier_segment_intersection.o.intersects_in_range, "Intersects In Range")
        reroute_48 = g.Reroute(input=reroute_47.o.output).props(width=19.0)
        with g.Frame("1,1 NURBS-Ellipse"):
            sp_bezier_bezier_segment_intersection_1 = SPBezierBezierSegmentIntersection(**{"Segment 1": g.Reroute(input=reroute_48.o.output).props(width=19.0), "Segment 2": g.Reroute(input=reroute_24.o.output).props(width=19.0), "Segment Info 1": g.Reroute(input=reroute_38.o.output).props(width=19.0), "Segment Info 2": g.Reroute(input=reroute_43.o.output).props(width=19.0)}, Iterations=reroute_34, **{"Tolerance Exponent": reroute_29}).props(width=301.51, mute=True)
            combine_bundle_6 = g.CombineBundle()
            combine_bundle_6.items.float(sp_bezier_bezier_segment_intersection_1.o.best_guess_curve_1, "Best Guess Curve 1")
            combine_bundle_6.items.float(sp_bezier_bezier_segment_intersection_1.o.best_guess_curve_2, "Best Guess Curve 2")
            combine_bundle_6.items.boolean(sp_bezier_bezier_segment_intersection_1.o.intersects_in_range, "Intersects In Range")
        reroute_49 = g.Reroute(input=g.Reroute(input=segment_1).props(width=19.0).o.output).props(width=19.0)
        reroute_50 = g.Reroute(input=g.Reroute(input=tolerance_exponent).props(width=19.0).o.output).props(width=19.0)
        reroute_51 = g.Reroute(input=g.Reroute(input=iterations).props(width=19.0).o.output).props(width=19.0)
        reroute_52 = g.Reroute(input=g.Reroute(input=segment_info_2).props(width=19.0).o.output).props(width=19.0)
        reroute_53 = g.Reroute(input=g.Reroute(input=segment_info_1).props(width=19.0).o.output).props(width=19.0)
        reroute_54 = g.Reroute(input=g.Reroute(input=segment_2).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("2,0 Circle-Bezier"):
            sp_circle_bezier_segment_intersection = SPCircleBezierSegmentIntersection(**{"Segment 1": reroute_49, "Segment 2": reroute_54}, Iterations=reroute_51, **{"Tolerance Exponent": reroute_50}, _named_links=[("Segment Info", reroute_53), ("Segment Info", reroute_52)]).props(width=301.51)
            combine_bundle_7 = g.CombineBundle()
            combine_bundle_7.items.float(sp_circle_bezier_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 1")
            combine_bundle_7.items.float(sp_circle_bezier_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 2")
            combine_bundle_7.items.boolean(sp_circle_bezier_segment_intersection.o.intersects_in_range, "Intersects In Range")
        reroute_55 = g.Reroute(input=segment_1).props(width=19.0)
        reroute_56 = g.Reroute(input=reroute_55.o.output).props(width=19.0)
        reroute_57 = g.Reroute(input=reroute_56.o.output).props(width=19.0)
        reroute_58 = g.Reroute(input=reroute_57.o.output).props(width=19.0)
        reroute_59 = g.Reroute(input=reroute_58.o.output).props(width=19.0)
        reroute_60 = g.Reroute(input=tolerance_exponent).props(width=19.0)
        reroute_61 = g.Reroute(input=reroute_60.o.output).props(width=19.0)
        reroute_62 = g.Reroute(input=reroute_61.o.output).props(width=19.0)
        reroute_63 = g.Reroute(input=reroute_62.o.output).props(width=19.0)
        reroute_64 = g.Reroute(input=reroute_63.o.output).props(width=19.0)
        reroute_65 = g.Reroute(input=iterations).props(width=19.0)
        reroute_66 = g.Reroute(input=reroute_65.o.output).props(width=19.0)
        reroute_67 = g.Reroute(input=reroute_66.o.output).props(width=19.0)
        reroute_68 = g.Reroute(input=reroute_67.o.output).props(width=19.0)
        reroute_69 = g.Reroute(input=reroute_68.o.output).props(width=19.0)
        reroute_70 = g.Reroute(input=g.Reroute(input=segment_info_2).props(width=19.0).o.output).props(width=19.0)
        reroute_71 = g.Reroute(input=reroute_70.o.output).props(width=19.0)
        reroute_72 = g.Reroute(input=reroute_71.o.output).props(width=19.0)
        reroute_73 = g.Reroute(input=reroute_72.o.output).props(width=19.0)
        reroute_74 = g.Reroute(input=segment_info_1).props(width=19.0)
        reroute_75 = g.Reroute(input=reroute_74.o.output).props(width=19.0)
        reroute_76 = g.Reroute(input=reroute_75.o.output).props(width=19.0)
        reroute_77 = g.Reroute(input=reroute_76.o.output).props(width=19.0)
        reroute_78 = g.Reroute(input=reroute_77.o.output).props(width=19.0)
        reroute_79 = g.Reroute(input=segment_2).props(width=19.0)
        with g.Frame("0,-1 Bezier-Line"):
            sp_bezier_line_segment_intersection_1 = SPBezierLineSegmentIntersection(**{"Segment 1": reroute_55, "Segment 2": reroute_79, "Bezier Segment Info": reroute_74}, Iterations=reroute_65, **{"Tolerance Exponent": reroute_60}).props(width=300.0)
            combine_bundle_8 = g.CombineBundle()
            combine_bundle_8.items.float(sp_bezier_line_segment_intersection_1.o.best_guess_curve_1, "Best Guess Curve 1")
            combine_bundle_8.items.float(sp_bezier_line_segment_intersection_1.o.best_guess_curve_2, "Best Guess Curve 2")
            combine_bundle_8.items.boolean(sp_bezier_line_segment_intersection_1.o.intersects_in_range, "Intersects In Range")
        reroute_80 = g.Reroute(input=reroute_79.o.output).props(width=19.0)
        with g.Frame("0,0 Bezier-Bezier"):
            sp_bezier_bezier_segment_intersection_2 = SPBezierBezierSegmentIntersection(**{"Segment 1": reroute_56, "Segment 2": reroute_80, "Segment Info 1": reroute_75, "Segment Info 2": reroute_70}, Iterations=reroute_66, **{"Tolerance Exponent": reroute_61}).props(width=300.0)
            combine_bundle_9 = g.CombineBundle()
            combine_bundle_9.items.float(sp_bezier_bezier_segment_intersection_2.o.best_guess_curve_1, "Best Guess Curve 1")
            combine_bundle_9.items.float(sp_bezier_bezier_segment_intersection_2.o.best_guess_curve_2, "Best Guess Curve 2")
            combine_bundle_9.items.boolean(sp_bezier_bezier_segment_intersection_2.o.intersects_in_range, "Intersects In Range")
        reroute_81 = g.Reroute(input=reroute_80.o.output).props(width=19.0)
        with g.Frame("0,1 Bezier-NURBS"):
            sp_nurbs_bezier_segment_intersection_1 = SPNURBSBezierSegmentIntersection(**{"Segment 1": g.Reroute(input=reroute_81.o.output).props(width=19.0), "Segment 2": g.Reroute(input=reroute_57.o.output).props(width=19.0)}, Iterations=reroute_67, **{"Tolerance Exponent": reroute_62}, _named_links=[("Segment Info", g.Reroute(input=reroute_71.o.output).props(width=19.0)), ("Segment Info", g.Reroute(input=reroute_76.o.output).props(width=19.0))]).props(width=301.51)
            reroute_82 = g.Reroute(input=sp_nurbs_bezier_segment_intersection_1.o.best_guess_curve_2).props(width=19.0)
            reroute_83 = g.Reroute(input=sp_nurbs_bezier_segment_intersection_1.o.best_guess_curve_1).props(width=19.0)
            combine_bundle_10 = g.CombineBundle()
            combine_bundle_10.items.float(reroute_82, "Best Guess Curve 1")
            combine_bundle_10.items.float(reroute_83, "Best Guess Curve 2")
            combine_bundle_10.items.boolean(sp_nurbs_bezier_segment_intersection_1.o.intersects_in_range, "Intersects In Range")
        reroute_84 = g.Reroute(input=reroute_81.o.output).props(width=19.0)
        with g.Frame("0,2 Bezier-Circle"):
            sp_circle_bezier_segment_intersection_1 = SPCircleBezierSegmentIntersection(**{"Segment 1": g.Reroute(input=reroute_84.o.output).props(width=19.0), "Segment 2": g.Reroute(input=reroute_58.o.output).props(width=19.0)}, Iterations=reroute_68, **{"Tolerance Exponent": reroute_63}, _named_links=[("Segment Info", g.Reroute(input=reroute_72.o.output).props(width=19.0)), ("Segment Info", g.Reroute(input=reroute_77.o.output).props(width=19.0))]).props(width=301.51)
            reroute_85 = g.Reroute(input=sp_circle_bezier_segment_intersection_1.o.best_guess_curve_1).props(width=19.0)
            reroute_86 = g.Reroute(input=sp_circle_bezier_segment_intersection_1.o.best_guess_curve_2).props(width=19.0)
            combine_bundle_11 = g.CombineBundle()
            combine_bundle_11.items.float(reroute_86, "Best Guess Curve 1")
            combine_bundle_11.items.float(reroute_85, "Best Guess Curve 2")
            combine_bundle_11.items.boolean(sp_circle_bezier_segment_intersection_1.o.intersects_in_range, "Intersects In Range")
        reroute_87 = g.Reroute(input=reroute_84.o.output).props(width=19.0)
        with g.Frame("0,3 Bezier-Ellipse"):
            sp_bezier_bezier_segment_intersection_3 = SPBezierBezierSegmentIntersection(**{"Segment 1": g.Reroute(input=reroute_87.o.output).props(width=19.0), "Segment 2": g.Reroute(input=reroute_59.o.output).props(width=19.0), "Segment Info 1": g.Reroute(input=reroute_73.o.output).props(width=19.0), "Segment Info 2": g.Reroute(input=reroute_78.o.output).props(width=19.0)}, Iterations=reroute_69, **{"Tolerance Exponent": reroute_64}).props(width=301.51, mute=True)
            reroute_88 = g.Reroute(input=sp_bezier_bezier_segment_intersection_3.o.best_guess_curve_2).props(width=19.0)
            reroute_89 = g.Reroute(input=sp_bezier_bezier_segment_intersection_3.o.best_guess_curve_1).props(width=19.0)
            combine_bundle_12 = g.CombineBundle(define_signature=True)
            combine_bundle_12.items.float(reroute_88, "Best Guess Curve 1")
            combine_bundle_12.items.float(reroute_89, "Best Guess Curve 2")
            combine_bundle_12.items.boolean(sp_bezier_bezier_segment_intersection_3.o.intersects_in_range, "Intersects In Range")
        reroute_90 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_91 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        with g.Frame("-1,1 Line-NURBS"):
            sp_nurbs_line_segment_intersection_1 = SPNURBSLineSegmentIntersection(**{"Segment 1": g.Reroute(input=reroute_16.o.output).props(width=19.0), "Segment 2": g.Reroute(input=reroute_90.o.output).props(width=19.0), "NURBS Segment Info": reroute_91}, Iterations=reroute_4, **{"Tolerance Exponent": reroute_18}).props(width=301.51)
            combine_bundle_13 = g.CombineBundle()
            combine_bundle_13.items.float(sp_nurbs_line_segment_intersection_1.o.best_guess_curve_2, "Best Guess Curve 1")
            combine_bundle_13.items.float(sp_nurbs_line_segment_intersection_1.o.best_guess_curve_1, "Best Guess Curve 2")
            combine_bundle_13.items.boolean(sp_nurbs_line_segment_intersection_1.o.intersects_in_range, "Intersects In Range")
        _reroute_92 = g.Reroute(input=combine_bundle_7.o.bundle).props(width=19.0)
        reroute_93 = g.Reroute(input=g.Reroute(input=combine_bundle_9.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_94 = g.Reroute(input=g.Reroute(input=combine_bundle_10.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_95 = g.Reroute(input=g.Reroute(input=combine_bundle_11.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_96 = g.Reroute(input=g.Reroute(input=combine_bundle_12.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_97 = g.Reroute(input=g.Reroute(input=combine_bundle_8.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_98 = g.Reroute(input=g.Reroute(input=combine_bundle_1.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_99 = g.Reroute(input=g.Reroute(input=combine_bundle_13.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_100 = g.Reroute(input=g.Reroute().props(width=19.0).o.output).props(width=19.0)
        reroute_101 = g.Reroute(input=g.Reroute().props(width=19.0).o.output).props(width=19.0)
        reroute_102 = g.Reroute(input=g.Reroute(input=combine_bundle.o.bundle).props(width=19.0).o.output).props(width=19.0)
        _reroute_103 = g.Reroute(input=reroute_90.o.output).props(width=19.0)
        _reroute_104 = g.Reroute(input=reroute_91.o.output).props(width=19.0)
        reroute_105 = g.Reroute(input=g.Reroute(input=combine_bundle_3.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_106 = g.Reroute(input=g.Reroute(input=combine_bundle_4.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_107 = g.Reroute(input=g.Reroute(input=combine_bundle_5.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_108 = g.Reroute(input=g.Reroute(input=combine_bundle_6.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_109 = g.Reroute(input=g.Reroute(input=combine_bundle_2.o.bundle).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            reroute_110 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            index_switch = g.IndexSwitch.bundle(integer_math, (reroute_102, reroute_98, reroute_99, reroute_100, reroute_101, reroute_97, reroute_93, reroute_94, reroute_95, reroute_96, reroute_109, reroute_105, reroute_106, reroute_107, reroute_108, None, None, None, None, None, None, None, None, None, None))
            separate_bundle_2 = g.SeparateBundle(index_switch)
            best_guess_curve_1 = separate_bundle_2.items.float("Best Guess Curve 1", structure_type="SINGLE")
            best_guess_curve_2 = separate_bundle_2.items.float("Best Guess Curve 2", structure_type="SINGLE")
            intersects_in_range_1 = separate_bundle_2.items.boolean("Intersects In Range", structure_type="SINGLE")
            with g.Frame("BBox skip"):
                reroute_110.o.output.switch.float(true=best_guess_curve_1.output) >> t1
                reroute_110.o.output.switch.float(true=best_guess_curve_2.output) >> t2
                (
                    reroute_110.o.output.switch.boolean(true=intersects_in_range_1.output)
                    >> intersects_in_range
                )
        g.Frame("2,2 Circle-Circle").props(width=546.59, height=313.45)
        g.Frame("3,3 Ellipse-Ellipse").props(width=546.59, height=313.45)
        g.Frame("2,3 Circle-Ellipse").props(width=546.59, height=313.45)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (464.13, -231.39), "Frame.003", (("Boolean", "Group.009", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (460.88, -349.58), "Frame.003", (("Boolean", "Group.011", "Boolean"), )),
            "Combine Bundle": ("NodeCombineBundle", (405.93, -131.29), "Frame.001", (("Best Guess Curve 1", "Group", "Best Guess Curve 1"), ("Best Guess Curve 2", "Group", "Best Guess Curve 2"), ("Intersects In Range", "Group", "Intersects In Range"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (376.65, -75.81), "Frame.002", (("Best Guess Curve 1", "Group.001", "Best Guess Curve 1"), ("Best Guess Curve 2", "Group.001", "Best Guess Curve 2"), ("Intersects In Range", "Group.001", "Intersects In Range"), )),
            "Combine Bundle.002": ("NodeCombineBundle", (424.4, -131.33), "Frame.005", (("Best Guess Curve 1", "Reroute.095", "Output"), ("Best Guess Curve 2", "Reroute.096", "Output"), ("Intersects In Range", "Group.002", "Intersects In Range"), )),
            "Combine Bundle.003": ("NodeCombineBundle", (376.46, -75.82), "Frame.006", (("Best Guess Curve 1", "Group.003", "Best Guess Curve 1"), ("Best Guess Curve 2", "Group.003", "Best Guess Curve 2"), ("Intersects In Range", "Group.003", "Intersects In Range"), )),
            "Combine Bundle.004": ("NodeCombineBundle", (410.87, -129.35), "Frame.007", (("Best Guess Curve 1", "Reroute.094", "Output"), ("Best Guess Curve 2", "Reroute.093", "Output"), ("Intersects In Range", "Group.004", "Intersects In Range"), )),
            "Combine Bundle.005": ("NodeCombineBundle", (399.18, -75.89), "Frame.008", (("Best Guess Curve 1", "Group.005", "Best Guess Curve 1"), ("Best Guess Curve 2", "Group.005", "Best Guess Curve 2"), ("Intersects In Range", "Group.005", "Intersects In Range"), )),
            "Combine Bundle.006": ("NodeCombineBundle", (424.26, -131.25), "Frame.009", (("Best Guess Curve 1", "Reroute.097", "Output"), ("Best Guess Curve 2", "Reroute.098", "Output"), ("Intersects In Range", "Group.006", "Intersects In Range"), )),
            "Combine Bundle.007": ("NodeCombineBundle", (403.65, -75.82), "Frame.010", (("Best Guess Curve 1", "Group.007", "Best Guess Curve 1"), ("Best Guess Curve 2", "Group.007", "Best Guess Curve 2"), ("Intersects In Range", "Group.007", "Intersects In Range"), )),
            "Combine Bundle.008": ("NodeCombineBundle", (405.62, -131.37), "Frame.011", (("Best Guess Curve 1", "Group.008", "Best Guess Curve 1"), ("Best Guess Curve 2", "Group.008", "Best Guess Curve 2"), ("Intersects In Range", "Group.008", "Intersects In Range"), )),
            "Combine Bundle.009": ("NodeCombineBundle", (355.64, -47.87), "Frame.016", (("Best Guess Curve 1", "Group.012", "t1"), ("Best Guess Curve 2", "Group.012", "t2"), ("Intersects In Range", "Group.012", "Boolean"), )),
            "Combine Bundle.010": ("NodeCombineBundle", (394.86, -36.28), "Frame.017", (("Best Guess Curve 1", "Group.013", "Best Guess Curve 2"), ("Best Guess Curve 2", "Group.013", "Best Guess Curve 1"), ("Intersects In Range", "Group.013", "Intersects In Range"), )),
            "Combine Bundle.011": ("NodeCombineBundle", (373.31, -35.78), "Frame.018", (("Best Guess Curve 1", "Group.014", "Best Guess Curve 1"), ("Best Guess Curve 2", "Group.014", "Best Guess Curve 2"), ("Intersects In Range", "Group.014", "Intersects In Range"), )),
            "Combine Bundle.012": ("NodeCombineBundle", (376.54, -75.93), "Frame.019", (("Best Guess Curve 1", "Group.015", "Best Guess Curve 1"), ("Best Guess Curve 2", "Group.015", "Best Guess Curve 2"), ("Intersects In Range", "Group.015", "Intersects In Range"), )),
            "Combine Bundle.013": ("NodeCombineBundle", (389.53, -75.97), "Frame.020", (("Best Guess Curve 1", "Group.016", "Best Guess Curve 2"), ("Best Guess Curve 2", "Group.016", "Best Guess Curve 1"), ("Intersects In Range", "Group.016", "Intersects In Range"), )),
            "Frame.001": ("NodeFrame", (460.06, -494.44), None, ()),
            "Frame.002": ("NodeFrame", (1052.47, -1081.02), None, ()),
            "Frame.003": ("NodeFrame", (2075.41, 672.92), None, ()),
            "Frame.004": ("NodeFrame", (3432.71, -389.08), None, ()),
            "Frame.005": ("NodeFrame", (1049.33, -495.49), None, ()),
            "Frame.006": ("NodeFrame", (486.0, -1073.08), None, ()),
            "Frame.007": ("NodeFrame", (1683.79, -496.02), None, ()),
            "Frame.008": ("NodeFrame", (2271.8, -1068.85), None, ()),
            "Frame.009": ("NodeFrame", (2285.84, -493.38), None, ()),
            "Frame.010": ("NodeFrame", (1641.31, -1073.08), None, ()),
            "Frame.011": ("NodeFrame", (470.12, -1600.91), None, ()),
            "Frame.012": ("NodeFrame", (1628.13, -1651.68), None, ()),
            "Frame.013": ("NodeFrame", (2227.02, -2015.78), None, ()),
            "Frame.014": ("NodeFrame", (2213.98, -1651.68), None, ()),
            "Frame.015": ("NodeFrame", (481.76, -30.18), "Frame.004", ()),
            "Frame.016": ("NodeFrame", (-157.76, -15.85), None, ()),
            "Frame.017": ("NodeFrame", (427.05, 5.86), None, ()),
            "Frame.018": ("NodeFrame", (-173.12, -513.49), None, ()),
            "Frame.019": ("NodeFrame", (-150.35, -1104.85), None, ()),
            "Frame.020": ("NodeFrame", (1056.13, 2.15), None, ()),
            "Group": ("GeometryNodeGroup", (30.43, -36.08), "Frame.001", (("Iterations", "Reroute.032", "Output"), ("Segment 1", "Reroute.039", "Output"), ("Segment 2", "Reroute.038", "Output"), ("Segment Info 1", "Reroute.041", "Output"), ("Segment Info 2", "Reroute.036", "Output"), ("Tolerance Exponent", "Reroute.040", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1301.83, -346.96), None, ()),
            "Group Output": ("NodeGroupOutput", (848.04, -76.56), "Frame.004", (("Intersects In Range", "Switch.002", "Output"), ("t1", "Switch", "Output"), ("t2", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (30.3, -35.88), "Frame.002", (("Iterations", "Reroute.082", "Output"), ("Segment 1", "Reroute.076", "Output"), ("Segment 2", "Reroute.079", "Output"), ("Segment Info", "Reroute.081", "Output"), ("Segment Info#1", "Reroute.080", "Output"), ("Tolerance Exponent", "Reroute.083", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (48.9, -36.12), "Frame.005", (("Iterations", "Reroute.048", "Output"), ("Segment 1", "Reroute.022", "Output"), ("Segment 2", "Reroute.024", "Output"), ("Segment Info", "Reroute.021", "Output"), ("Segment Info#1", "Reroute.019", "Output"), ("Tolerance Exponent", "Reroute.050", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (30.11, -35.88), "Frame.006", (("Iterations", "Reroute.060", "Output"), ("Segment 1", "Reroute.062", "Output"), ("Segment 2", "Reroute.065", "Output"), ("Segment Info", "Reroute.061", "Output"), ("Segment Info#1", "Reroute.064", "Output"), ("Tolerance Exponent", "Reroute.063", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (49.92, -36.1), "Frame.007", (("Iterations", "Reroute.043", "Output"), ("Segment 1", "Reroute.018", "Output"), ("Segment 2", "Reroute.020", "Output"), ("Segment Info", "Reroute.017", "Output"), ("Segment Info#1", "Reroute", "Output"), ("Tolerance Exponent", "Reroute.042", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (52.83, -35.96), "Frame.008", (("Iterations", "Reroute.078", "Output"), ("Segment 1", "Reroute.031", "Output"), ("Segment 2", "Reroute.028", "Output"), ("Segment Info 1", "Reroute.029", "Output"), ("Segment Info 2", "Reroute.030", "Output"), ("Tolerance Exponent", "Reroute.075", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (48.75, -36.04), "Frame.009", (("Iterations", "Reroute.059", "Output"), ("Segment 1", "Reroute.026", "Output"), ("Segment 2", "Reroute.023", "Output"), ("Segment Info 1", "Reroute.025", "Output"), ("Segment Info 2", "Reroute.027", "Output"), ("Tolerance Exponent", "Reroute.058", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (57.3, -35.88), "Frame.010", (("Iterations", "Reroute.071", "Output"), ("Segment 1", "Reroute.034", "Output"), ("Segment 2", "Reroute.035", "Output"), ("Segment Info 1", "Reroute.033", "Output"), ("Segment Info 2", "Reroute.037", "Output"), ("Tolerance Exponent", "Reroute.066", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (30.11, -36.17), "Frame.011", (("Iterations", "Reroute.086", "Output"), ("Segment 1", "Reroute.088", "Output"), ("Segment 2", "Reroute.091", "Output"), ("Segment Info", "Reroute.087", "Output"), ("Segment Info#1", "Reroute.090", "Output"), ("Tolerance Exponent", "Reroute.089", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (250.54, -36.12), "Frame.003", (("Segment Info", "Reroute.100", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-149.44, 732.46), None, (("Geometry", "Group Input", "Segment 1"), ("Geometry#1", "Group Input", "Segment 2"), )),
            "Group.011": ("GeometryNodeGroup", (246.61, -148.82), "Frame.003", (("Segment Info", "Reroute.125", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (30.09, -35.92), "Frame.016", (("Seg1", "Reroute.009", "Output"), ("Seg2", "Reroute.008", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (51.51, -42.12), "Frame.017", (("Bezier Segment Info", "Reroute.013", "Output"), ("Iterations", "Reroute.011", "Output"), ("Segment 1", "Reroute.003", "Output"), ("Segment 2", "Reroute.102", "Output"), ("Tolerance Exponent", "Reroute.015", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (29.96, -41.63), "Frame.018", (("Bezier Segment Info", "Reroute.123", "Output"), ("Iterations", "Reroute.121", "Output"), ("Segment 1", "Reroute.119", "Output"), ("Segment 2", "Reroute.124", "Output"), ("Tolerance Exponent", "Reroute.120", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (30.19, -36.0), "Frame.019", (("Iterations", "Reroute.109", "Output"), ("NURBS Segment Info", "Reroute.111", "Output"), ("Segment 1", "Reroute.107", "Output"), ("Segment 2", "Reroute.112", "Output"), ("Tolerance Exponent", "Reroute.108", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (56.25, -36.03), "Frame.020", (("Iterations", "Reroute.002", "Output"), ("NURBS Segment Info", "Reroute.127", "Output"), ("Segment 1", "Reroute.128", "Output"), ("Segment 2", "Reroute.132", "Output"), ("Tolerance Exponent", "Reroute.106", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (30.17, -134.21), "Frame.004", (("0", "Reroute.150", "Output"), ("1", "Reroute.141", "Output"), ("10", "Reroute.162", "Output"), ("11", "Reroute.153", "Output"), ("12", "Reroute.154", "Output"), ("13", "Reroute.156", "Output"), ("14", "Reroute.160", "Output"), ("2", "Reroute.142", "Output"), ("3", "Reroute.144", "Output"), ("4", "Reroute.148", "Output"), ("5", "Reroute.140", "Output"), ("6", "Reroute.129", "Output"), ("7", "Reroute.130", "Output"), ("8", "Reroute.133", "Output"), ("9", "Reroute.138", "Output"), ("Index", "Integer Math.001", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (907.99, -117.03), "Frame.003", (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1108.57, -244.72), "Frame.003", (("Value", "Integer Math", "Value"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (697.25, -159.17), "Frame.003", (("Value", "Separate Bundle.001", "Segment Type"), ("Value#1", "Boolean Math", "Boolean"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (699.4, -302.11), "Frame.003", (("Value", "Separate Bundle", "Segment Type"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Reroute": ("NodeReroute", (35.21, -186.51), "Frame.007", (("Input", "Reroute.047", "Output"), )),
            "Reroute.001": ("NodeReroute", (425.86, -105.57), "Frame.004", (("Input", "Reroute.092", "Output"), )),
            "Reroute.002": ("NodeReroute", (996.42, 38.05), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.003": ("NodeReroute", (35.21, -121.94), "Frame.017", (("Input", "Reroute.010", "Output"), )),
            "Reroute.004": ("NodeReroute", (-247.06, 12.59), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.005": ("NodeReroute", (-247.06, 32.27), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.006": ("NodeReroute", (-247.06, 51.62), None, (("Input", "Group Input", "Segment Info 2"), )),
            "Reroute.007": ("NodeReroute", (-247.06, 70.68), None, (("Input", "Group Input", "Segment Info 1"), )),
            "Reroute.008": ("NodeReroute", (-247.06, 89.23), None, (("Input", "Group Input", "Segment 2"), )),
            "Reroute.009": ("NodeReroute", (-247.06, 107.79), None, (("Input", "Group Input", "Segment 1"), )),
            "Reroute.010": ("NodeReroute", (396.21, 94.92), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.011": ("NodeReroute", (396.21, 37.67), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.012": ("NodeReroute", (396.21, 76.17), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.013": ("NodeReroute", (396.21, 57.02), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.014": ("NodeReroute", (396.21, 113.14), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.015": ("NodeReroute", (396.21, 18.07), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.016": ("NodeReroute", (1569.58, 76.89), None, (("Input", "Reroute.101", "Output"), )),
            "Reroute.017": ("NodeReroute", (35.21, -208.21), "Frame.007", (("Input", "Reroute.045", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -169.91), "Frame.007", (("Input", "Reroute.044", "Output"), )),
            "Reroute.019": ("NodeReroute", (38.55, -180.52), "Frame.005", (("Input", "Reroute.049", "Output"), )),
            "Reroute.020": ("NodeReroute", (35.21, -148.21), "Frame.007", (("Input", "Reroute.046", "Output"), )),
            "Reroute.021": ("NodeReroute", (35.21, -202.22), "Frame.005", (("Input", "Reroute.053", "Output"), )),
            "Reroute.022": ("NodeReroute", (36.28, -158.81), "Frame.005", (("Input", "Reroute.052", "Output"), )),
            "Reroute.023": ("NodeReroute", (35.21, -135.11), "Frame.009", (("Input", "Reroute.055", "Output"), )),
            "Reroute.024": ("NodeReroute", (36.96, -137.1), "Frame.005", (("Input", "Reroute.051", "Output"), )),
            "Reroute.025": ("NodeReroute", (35.21, -199.82), "Frame.009", (("Input", "Reroute.054", "Output"), )),
            "Reroute.026": ("NodeReroute", (35.21, -156.68), "Frame.009", (("Input", "Reroute.057", "Output"), )),
            "Reroute.027": ("NodeReroute", (35.21, -178.25), "Frame.009", (("Input", "Reroute.056", "Output"), )),
            "Reroute.028": ("NodeReroute", (38.59, -158.88), "Frame.008", (("Input", "Reroute.072", "Output"), )),
            "Reroute.029": ("NodeReroute", (35.21, -223.49), "Frame.008", (("Input", "Reroute.073", "Output"), )),
            "Reroute.030": ("NodeReroute", (36.72, -202.01), "Frame.008", (("Input", "Reroute.074", "Output"), )),
            "Reroute.031": ("NodeReroute", (37.27, -180.39), "Frame.008", (("Input", "Reroute.077", "Output"), )),
            "Reroute.032": ("NodeReroute", (408.28, -456.0), None, (("Input", "Reroute.121", "Output"), )),
            "Reroute.033": ("NodeReroute", (41.04, -224.54), "Frame.010", (("Input", "Reroute.069", "Output"), )),
            "Reroute.034": ("NodeReroute", (39.17, -180.77), "Frame.010", (("Input", "Reroute.067", "Output"), )),
            "Reroute.035": ("NodeReroute", (35.21, -158.28), "Frame.010", (("Input", "Reroute.068", "Output"), )),
            "Reroute.036": ("NodeReroute", (408.28, -437.73), None, (("Input", "Reroute.122", "Output"), )),
            "Reroute.037": ("NodeReroute", (40.91, -202.81), "Frame.010", (("Input", "Reroute.070", "Output"), )),
            "Reroute.038": ("NodeReroute", (408.28, -399.81), None, (("Input", "Reroute.124", "Output"), )),
            "Reroute.039": ("NodeReroute", (408.28, -380.85), None, (("Input", "Reroute.119", "Output"), )),
            "Reroute.040": ("NodeReroute", (408.28, -475.38), None, (("Input", "Reroute.120", "Output"), )),
            "Reroute.041": ("NodeReroute", (408.28, -418.79), None, (("Input", "Reroute.123", "Output"), )),
            "Reroute.042": ("NodeReroute", (1562.62, -475.38), None, (("Input", "Reroute.050", "Output"), )),
            "Reroute.043": ("NodeReroute", (1562.62, -456.0), None, (("Input", "Reroute.048", "Output"), )),
            "Reroute.044": ("NodeReroute", (1562.62, -399.81), None, (("Input", "Reroute.052", "Output"), )),
            "Reroute.045": ("NodeReroute", (1562.62, -437.73), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.046": ("NodeReroute", (1562.62, -380.85), None, (("Input", "Reroute.051", "Output"), )),
            "Reroute.047": ("NodeReroute", (1562.62, -418.79), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.048": ("NodeReroute", (977.57, -456.0), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.049": ("NodeReroute", (977.57, -418.79), None, (("Input", "Reroute.041", "Output"), )),
            "Reroute.050": ("NodeReroute", (977.57, -475.38), None, (("Input", "Reroute.040", "Output"), )),
            "Reroute.051": ("NodeReroute", (977.57, -380.85), None, (("Input", "Reroute.039", "Output"), )),
            "Reroute.052": ("NodeReroute", (977.57, -399.81), None, (("Input", "Reroute.038", "Output"), )),
            "Reroute.053": ("NodeReroute", (977.57, -437.73), None, (("Input", "Reroute.036", "Output"), )),
            "Reroute.054": ("NodeReroute", (2135.91, -437.73), None, (("Input", "Reroute.045", "Output"), )),
            "Reroute.055": ("NodeReroute", (2168.3, -380.85), None, (("Input", "Reroute.046", "Output"), )),
            "Reroute.056": ("NodeReroute", (2150.03, -418.79), None, (("Input", "Reroute.047", "Output"), )),
            "Reroute.057": ("NodeReroute", (2159.17, -399.81), None, (("Input", "Reroute.044", "Output"), )),
            "Reroute.058": ("NodeReroute", (2119.78, -475.38), None, (("Input", "Reroute.042", "Output"), )),
            "Reroute.059": ("NodeReroute", (2128.92, -456.0), None, (("Input", "Reroute.043", "Output"), )),
            "Reroute.060": ("NodeReroute", (408.28, -999.82), None, (("Input", "Reroute.109", "Output"), )),
            "Reroute.061": ("NodeReroute", (408.28, -958.87), None, (("Input", "Reroute.111", "Output"), )),
            "Reroute.062": ("NodeReroute", (408.28, -919.01), None, (("Input", "Reroute.107", "Output"), )),
            "Reroute.063": ("NodeReroute", (408.28, -1021.04), None, (("Input", "Reroute.108", "Output"), )),
            "Reroute.064": ("NodeReroute", (408.28, -978.77), None, (("Input", "Reroute.110", "Output"), )),
            "Reroute.065": ("NodeReroute", (408.28, -939.17), None, (("Input", "Reroute.112", "Output"), )),
            "Reroute.066": ("NodeReroute", (1562.62, -1021.55), None, (("Input", "Reroute.083", "Output"), )),
            "Reroute.067": ("NodeReroute", (1562.62, -945.39), None, (("Input", "Reroute.079", "Output"), )),
            "Reroute.068": ("NodeReroute", (1562.62, -926.38), None, (("Input", "Reroute.076", "Output"), )),
            "Reroute.069": ("NodeReroute", (1562.62, -983.6), None, (("Input", "Reroute.080", "Output"), )),
            "Reroute.070": ("NodeReroute", (1562.62, -964.32), None, (("Input", "Reroute.081", "Output"), )),
            "Reroute.071": ("NodeReroute", (1562.62, -1001.62), None, (("Input", "Reroute.082", "Output"), )),
            "Reroute.072": ("NodeReroute", (2167.89, -929.03), None, (("Input", "Reroute.068", "Output"), )),
            "Reroute.073": ("NodeReroute", (2109.98, -977.75), None, (("Input", "Reroute.069", "Output"), )),
            "Reroute.074": ("NodeReroute", (2129.28, -961.51), None, (("Input", "Reroute.070", "Output"), )),
            "Reroute.075": ("NodeReroute", (2071.37, -1010.23), None, (("Input", "Reroute.066", "Output"), )),
            "Reroute.076": ("NodeReroute", (977.57, -922.98), None, (("Input", "Reroute.062", "Output"), )),
            "Reroute.077": ("NodeReroute", (2148.59, -945.27), None, (("Input", "Reroute.067", "Output"), )),
            "Reroute.078": ("NodeReroute", (2090.67, -993.99), None, (("Input", "Reroute.071", "Output"), )),
            "Reroute.079": ("NodeReroute", (977.57, -942.8), None, (("Input", "Reroute.065", "Output"), )),
            "Reroute.080": ("NodeReroute", (977.57, -980.71), None, (("Input", "Reroute.064", "Output"), )),
            "Reroute.081": ("NodeReroute", (977.57, -961.73), None, (("Input", "Reroute.061", "Output"), )),
            "Reroute.082": ("NodeReroute", (977.57, -999.69), None, (("Input", "Reroute.060", "Output"), )),
            "Reroute.083": ("NodeReroute", (977.57, -1017.76), None, (("Input", "Reroute.063", "Output"), )),
            "Reroute.084": ("NodeReroute", (-384.45, 364.47), None, (("Input", "Group Input", "Segment Info 1"), )),
            "Reroute.085": ("NodeReroute", (-384.45, 339.32), None, (("Input", "Group Input", "Segment Info 2"), )),
            "Reroute.086": ("NodeReroute", (408.28, -1625.39), None, (("Input", "Reroute.115", "Output"), )),
            "Reroute.087": ("NodeReroute", (408.28, -1596.05), None, (("Input", "Reroute.117", "Output"), )),
            "Reroute.088": ("NodeReroute", (408.28, -1564.73), None, (("Input", "Reroute.113", "Output"), )),
            "Reroute.089": ("NodeReroute", (408.28, -1639.58), None, (("Input", "Reroute.114", "Output"), )),
            "Reroute.090": ("NodeReroute", (408.28, -1611.06), None, (("Input", "Reroute.116", "Output"), )),
            "Reroute.091": ("NodeReroute", (408.28, -1580.39), None, (("Input", "Reroute.118", "Output"), )),
            "Reroute.092": ("NodeReroute", (3402.13, 706.65), None, (("Input", "Group.010", "Intersects"), )),
            "Reroute.093": ("NodeReroute", (384.39, -140.62), "Frame.007", (("Input", "Group.004", "Best Guess Curve 1"), )),
            "Reroute.094": ("NodeReroute", (383.46, -160.45), "Frame.007", (("Input", "Group.004", "Best Guess Curve 2"), )),
            "Reroute.095": ("NodeReroute", (401.49, -175.44), "Frame.005", (("Input", "Group.002", "Best Guess Curve 2"), )),
            "Reroute.096": ("NodeReroute", (402.96, -156.15), "Frame.005", (("Input", "Group.002", "Best Guess Curve 1"), )),
            "Reroute.097": ("NodeReroute", (389.73, -155.59), "Frame.009", (("Input", "Group.006", "Best Guess Curve 2"), )),
            "Reroute.098": ("NodeReroute", (393.15, -139.51), "Frame.009", (("Input", "Group.006", "Best Guess Curve 1"), )),
            "Reroute.099": ("NodeReroute", (1569.58, 38.64), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.100": ("NodeReroute", (36.88, -307.02), "Frame.003", (("Input", "Reroute.084", "Output"), )),
            "Reroute.101": ("NodeReroute", (996.42, 76.45), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.102": ("NodeReroute", (38.89, -114.95), "Frame.017", (("Input", "Reroute.014", "Output"), )),
            "Reroute.103": ("NodeReroute", (1569.58, 95.53), None, (("Input", "Reroute.105", "Output"), )),
            "Reroute.104": ("NodeReroute", (1569.58, 19.21), None, (("Input", "Reroute.106", "Output"), )),
            "Reroute.105": ("NodeReroute", (996.42, 95.16), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.106": ("NodeReroute", (996.42, 18.51), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.107": ("NodeReroute", (-247.06, -913.72), None, (("Input", "Group Input", "Segment 1"), )),
            "Reroute.108": ("NodeReroute", (-247.06, -1018.83), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.109": ("NodeReroute", (-247.06, -997.3), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.110": ("NodeReroute", (-247.06, -975.91), None, (("Input", "Group Input", "Segment Info 2"), )),
            "Reroute.111": ("NodeReroute", (-247.06, -955.27), None, (("Input", "Group Input", "Segment Info 1"), )),
            "Reroute.112": ("NodeReroute", (-247.06, -934.74), None, (("Input", "Group Input", "Segment 2"), )),
            "Reroute.113": ("NodeReroute", (-247.06, -1540.7), None, (("Input", "Group Input", "Segment 1"), )),
            "Reroute.114": ("NodeReroute", (-247.06, -1632.44), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.115": ("NodeReroute", (-247.06, -1613.93), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.116": ("NodeReroute", (-247.06, -1595.11), None, (("Input", "Group Input", "Segment Info 2"), )),
            "Reroute.117": ("NodeReroute", (-247.06, -1576.36), None, (("Input", "Group Input", "Segment Info 1"), )),
            "Reroute.118": ("NodeReroute", (-247.06, -1559.12), None, (("Input", "Group Input", "Segment 2"), )),
            "Reroute.119": ("NodeReroute", (-247.06, -381.03), None, (("Input", "Group Input", "Segment 1"), )),
            "Reroute.120": ("NodeReroute", (-247.06, -480.06), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.121": ("NodeReroute", (-247.06, -459.77), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.122": ("NodeReroute", (-247.06, -439.78), None, (("Input", "Group Input", "Segment Info 2"), )),
            "Reroute.123": ("NodeReroute", (-247.06, -420.48), None, (("Input", "Group Input", "Segment Info 1"), )),
            "Reroute.124": ("NodeReroute", (-247.06, -400.38), None, (("Input", "Group Input", "Segment 2"), )),
            "Reroute.125": ("NodeReroute", (35.21, -335.4), "Frame.003", (("Input", "Reroute.085", "Output"), )),
            "Reroute.126": ("NodeReroute", (996.42, 113.31), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.127": ("NodeReroute", (996.42, 57.34), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.128": ("NodeReroute", (35.21, -137.07), "Frame.020", (("Input", "Reroute.105", "Output"), )),
            "Reroute.129": ("NodeReroute", (3245.73, -836.43), None, (("Input", "Reroute.135", "Output"), )),
            "Reroute.130": ("NodeReroute", (3245.95, -852.82), None, (("Input", "Reroute.136", "Output"), )),
            "Reroute.131": ("NodeReroute", (2894.85, -883.91), None, (("Input", "Combine Bundle.006", "Bundle"), )),
            "Reroute.132": ("NodeReroute", (41.1, -130.35), "Frame.020", (("Input", "Reroute.126", "Output"), )),
            "Reroute.133": ("NodeReroute", (3246.17, -869.2), None, (("Input", "Reroute.137", "Output"), )),
            "Reroute.134": ("NodeReroute", (1412.11, -1740.54), None, (("Input", "Combine Bundle.008", "Bundle"), )),
            "Reroute.135": ("NodeReroute", (1019.67, -841.97), None, (("Input", "Combine Bundle", "Bundle"), )),
            "Reroute.136": ("NodeReroute", (1622.6, -857.32), None, (("Input", "Combine Bundle.002", "Bundle"), )),
            "Reroute.137": ("NodeReroute", (2252.53, -874.95), None, (("Input", "Combine Bundle.004", "Bundle"), )),
            "Reroute.138": ("NodeReroute", (3246.39, -885.58), None, (("Input", "Reroute.131", "Output"), )),
            "Reroute.139": ("NodeReroute", (431.82, -828.89), None, (("Input", "Combine Bundle.011", "Bundle"), )),
            "Reroute.140": ("NodeReroute", (3245.51, -820.05), None, (("Input", "Reroute.139", "Output"), )),
            "Reroute.141": ("NodeReroute", (3247.42, -325.6), None, (("Input", "Reroute.145", "Output"), )),
            "Reroute.142": ("NodeReroute", (3247.42, -341.99), None, (("Input", "Reroute.146", "Output"), )),
            "Reroute.143": ("NodeReroute", (2891.34, -382.16), None, ()),
            "Reroute.144": ("NodeReroute", (3247.42, -358.37), None, (("Input", "Reroute.147", "Output"), )),
            "Reroute.145": ("NodeReroute", (1056.89, -327.34), None, (("Input", "Combine Bundle.010", "Bundle"), )),
            "Reroute.146": ("NodeReroute", (1622.62, -350.77), None, (("Input", "Combine Bundle.013", "Bundle"), )),
            "Reroute.147": ("NodeReroute", (2252.26, -369.18), None, ()),
            "Reroute.148": ("NodeReroute", (3247.42, -374.75), None, (("Input", "Reroute.143", "Output"), )),
            "Reroute.149": ("NodeReroute", (422.89, -305.66), None, (("Input", "Combine Bundle.009", "Bundle"), )),
            "Reroute.150": ("NodeReroute", (3247.42, -309.22), None, (("Input", "Reroute.149", "Output"), )),
            "Reroute.151": ("NodeReroute", (1569.58, 113.57), None, (("Input", "Reroute.126", "Output"), )),
            "Reroute.152": ("NodeReroute", (1569.58, 57.85), None, (("Input", "Reroute.127", "Output"), )),
            "Reroute.153": ("NodeReroute", (3245.73, -1432.85), None, (("Input", "Reroute.157", "Output"), )),
            "Reroute.154": ("NodeReroute", (3245.95, -1449.23), None, (("Input", "Reroute.158", "Output"), )),
            "Reroute.155": ("NodeReroute", (2894.85, -1480.33), None, (("Input", "Combine Bundle.005", "Bundle"), )),
            "Reroute.156": ("NodeReroute", (3246.17, -1465.61), None, (("Input", "Reroute.159", "Output"), )),
            "Reroute.157": ("NodeReroute", (1019.67, -1438.39), None, (("Input", "Combine Bundle.003", "Bundle"), )),
            "Reroute.158": ("NodeReroute", (1622.6, -1453.74), None, (("Input", "Combine Bundle.001", "Bundle"), )),
            "Reroute.159": ("NodeReroute", (2252.53, -1471.37), None, (("Input", "Combine Bundle.007", "Bundle"), )),
            "Reroute.160": ("NodeReroute", (3246.39, -1481.99), None, (("Input", "Reroute.155", "Output"), )),
            "Reroute.161": ("NodeReroute", (431.82, -1425.3), None, (("Input", "Combine Bundle.012", "Bundle"), )),
            "Reroute.162": ("NodeReroute", (3245.51, -1416.47), None, (("Input", "Reroute.161", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (240.93, -357.58), "Frame.003", (("Bundle", "Reroute.125", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (242.87, -267.51), "Frame.003", (("Bundle", "Reroute.100", "Output"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (218.17, -237.29), "Frame.004", (("Bundle", "Index Switch.001", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (30.0, -36.01), "Frame.015", (("Switch", "Reroute.001", "Output"), ("True", "Separate Bundle.003", "Best Guess Curve 1"), )),
            "Switch.001": ("GeometryNodeSwitch", (32.59, -187.48), "Frame.015", (("Switch", "Reroute.001", "Output"), ("True", "Separate Bundle.003", "Best Guess Curve 2"), )),
            "Switch.002": ("GeometryNodeSwitch", (30.34, -345.97), "Frame.015", (("Switch", "Reroute.001", "Output"), ("True", "Separate Bundle.003", "Intersects In Range"), )),
        }