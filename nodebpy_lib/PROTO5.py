from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierBezierSegmentIntersection import SPBezierBezierSegmentIntersection
from nodebpy_lib.SPBezierLineSegmentIntersection import SPBezierLineSegmentIntersection
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPLineLineSegmentIntersection import SPLineLineSegmentIntersection
from nodebpy_lib.SPNURBSLineSegmentIntersection import SPNURBSLineSegmentIntersection
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPAre2DBoundingBoxIntersecting import SPAre2DBoundingBoxIntersecting
from nodebpy_lib.utils.SPIsLineSegment import SPIsLineSegment
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class PROTO5(CustomGeometryGroup):
    _name = "PROTO 5"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.sp_trim_curve_with_curve", "show_modifier_manage_panel": False, "is_modifier": True, "is_tool": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        cutter = tree.inputs.object("Cutter")
        cutter_segment = tree.inputs.integer("Cutter Segment", 0, structure_type="SINGLE", force_non_field=True)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -6, min_value=-15, max_value=20)
        switch_side = tree.inputs.boolean("Switch Side", False)
        max_iteration = tree.inputs.integer("Max Iteration", 10, min_value=0)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(cutter).o.geometry}).props(width=303.84)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=cutter_segment).props(width=303.84)
        reroute = g.Reroute(input=switch_side).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=max_iteration).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=sp_isolate_segment_from_flat_list.o.segment_info).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=tolerance_exponent).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        _reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        _reroute_6 = g.Reroute(input=g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        _reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=g.Reroute().props(width=19.0).o.output).props(width=19.0)
        sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=200.0)
        with g.Frame("Flatten"):
            transform_geometry = (sp_isolate_segment_from_flat_list >> g.TransformGeometry(scale=(1.0, 1.0, 0.0))).props(width=140.0, hide=True, hide_inputs=["Mode", "Translation", "Rotation", "Scale", "Transform"])
            transform_geometry_1 = (sp_prepare_wire >> g.TransformGeometry(scale=(1.0, 1.0, 0.0))).props(width=140.0, hide=True, hide_inputs=["Mode", "Translation", "Rotation", "Scale", "Transform"])
        reroute_10 = g.Reroute(input=transform_geometry.o.geometry).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        _reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        sp_isolate_segment = SPIsolateSegment(Wire=transform_geometry_1, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": True}, Segment=segment).props(width=230.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed}).props(width=230.0)
        sp_are_2d_bounding_box_intersecting = SPAre2DBoundingBoxIntersecting(_named_links=[("Geometry", transform_geometry), ("Geometry", sp_isolate_segment.o.segment)]).props(width=292.69)
        reroute_14 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        with g.Frame("-1,-1 Line-Line"):
            sp_line_line_segment_intersection = SPLineLineSegmentIntersection(Seg1=reroute_10, Seg2=reroute_14).props(width=300.0)
            combine_bundle = g.CombineBundle(define_signature=True)
            combine_bundle.items.float(sp_line_line_segment_intersection.o.t1, "Best Guess Curve 1")
            combine_bundle.items.float(sp_line_line_segment_intersection.o.t2, "Best Guess Curve 2")
            combine_bundle.items.boolean(sp_line_line_segment_intersection.o.boolean, "Intersects In Range")
        reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=g.Reroute(input=sp_segment_info.o.segment_info).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("-1,0 Line-Bezier"):
            reroute_17 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_18 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            sp_bezier_line_segment_intersection = SPBezierLineSegmentIntersection(**{"Segment 1": reroute_18, "Segment 2": reroute_17, "Bezier Segment Info": reroute_16}, Iterations=reroute_1, **{"Tolerance Exponent": reroute_3}).props(width=300.0)
            combine_bundle_1 = g.CombineBundle()
            combine_bundle_1.items.float(sp_bezier_line_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 1")
            combine_bundle_1.items.float(sp_bezier_line_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 2")
            combine_bundle_1.items.boolean(sp_bezier_line_segment_intersection.o.intersects_in_range, "Intersects In Range")
        sp_bezier_bezier_segment_intersection = SPBezierBezierSegmentIntersection(**{"Segment 1": reroute_18, "Segment 2": reroute_17, "Segment Info 1": reroute_16}, Iterations=reroute_1, **{"Tolerance Exponent": reroute_3}).props(width=300.0)
        combine_bundle_2 = g.CombineBundle()
        combine_bundle_2.items.float(sp_bezier_bezier_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 1")
        combine_bundle_2.items.float(sp_bezier_bezier_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 2")
        combine_bundle_2.items.boolean(sp_bezier_bezier_segment_intersection.o.intersects_in_range, "Intersects In Range")
        reroute_19 = g.Reroute(input=sp_segment_info.o.segment_info).props(width=19.0)
        reroute_20 = g.Reroute(input=sp_are_2d_bounding_box_intersecting.o.intersects).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        _reroute_22 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
        with g.Frame("Case"):
            reroute_23 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
            boolean_math = (~SPIsLineSegment(**{"Segment Info": reroute_23}).props(width=160.0).o.boolean).props(hide=True)
            separate_bundle = g.SeparateBundle(reroute_23)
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
            integer_math = g.IntegerMath(value=segment_type.output, value_001=boolean_math)
        reroute_24 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        with g.Frame("-1,1 Line-NURBS"):
            sp_nurbs_line_segment_intersection = SPNURBSLineSegmentIntersection(**{"Segment 1": g.Reroute(input=reroute_21.o.output).props(width=19.0), "Segment 2": g.Reroute(input=reroute_12.o.output).props(width=19.0), "NURBS Segment Info": reroute_24}, Iterations=reroute_4, **{"Tolerance Exponent": reroute_7}).props(width=301.51)
            combine_bundle_3 = g.CombineBundle()
            combine_bundle_3.items.float(sp_nurbs_line_segment_intersection.o.best_guess_curve_2, "Best Guess Curve 1")
            combine_bundle_3.items.float(sp_nurbs_line_segment_intersection.o.best_guess_curve_1, "Best Guess Curve 2")
            combine_bundle_3.items.boolean(sp_nurbs_line_segment_intersection.o.intersects_in_range, "Intersects In Range")
        reroute_25 = g.Reroute(input=g.Reroute(input=combine_bundle_3.o.bundle).props(width=19.0).o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=g.Reroute(input=combine_bundle.o.bundle).props(width=19.0).o.output).props(width=19.0)
        _reroute_27 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=g.Switch.bundle(True, combine_bundle_1.o.bundle, combine_bundle_2.o.bundle).o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=reroute_28.o.output).props(width=19.0)
        with g.Frame():
            reroute_30 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
            index_switch = g.IndexSwitch.bundle(integer_math, (reroute_26, reroute_29, reroute_25, reroute_9, None, None, None, None))
            separate_bundle_1 = g.SeparateBundle(index_switch)
            best_guess_curve_1 = separate_bundle_1.items.float("Best Guess Curve 1", structure_type="SINGLE")
            best_guess_curve_2 = separate_bundle_1.items.float("Best Guess Curve 2", structure_type="SINGLE")
            intersects_in_range = separate_bundle_1.items.boolean("Intersects In Range", structure_type="SINGLE")
            with g.Frame("BBox skip"):
                _switch = reroute_30.o.output.switch.float(true=best_guess_curve_1.output)
                switch_1 = reroute_30.o.output.switch.float(true=best_guess_curve_2.output)
                switch_2 = reroute_30.o.output.switch.boolean(true=intersects_in_range.output)
        sp_crop_segment = SPCropSegment(Input=sp_isolate_segment.o.segment, **{"End 1": reroute.o.output.switch.float(1.0, (1.0 - switch_1).props(width=117.29, hide=True)), "End 2": reroute.o.output.switch.float(switch_1, 1.0), "Segment Info": sp_segment_info}).props(width=350.78)
        join_geometry = g.JoinGeometry((sp_isolate_segment.o.inverted, switch_2.switch.geometry(sp_isolate_segment.o.segment, sp_crop_segment)))
        (
            switch_2.switch.geometry(geometry, g.MergeByDistance(geometry=join_geometry, distance=0.00001))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (431.82, -73.9), "Frame.003", (("Boolean", "Group.018", "Boolean"), )),
            "Combine Bundle.009": ("NodeCombineBundle", (373.73, -35.89), "Frame.017", (("Best Guess Curve 1", "Group.016", "t1"), ("Best Guess Curve 2", "Group.016", "t2"), ("Intersects In Range", "Group.016", "Boolean"), )),
            "Combine Bundle.010": ("NodeCombineBundle", (394.86, -51.19), "Frame.018", (("Best Guess Curve 1", "Group.019", "Best Guess Curve 2"), ("Best Guess Curve 2", "Group.019", "Best Guess Curve 1"), ("Intersects In Range", "Group.019", "Intersects In Range"), )),
            "Combine Bundle.011": ("NodeCombineBundle", (5024.35, -192.44), None, (("Best Guess Curve 1", "Group.021", "Best Guess Curve 2"), ("Best Guess Curve 2", "Group.021", "Best Guess Curve 1"), ("Intersects In Range", "Group.021", "Intersects In Range"), )),
            "Combine Bundle.013": ("NodeCombineBundle", (389.53, -76.1), "Frame.021", (("Best Guess Curve 1", "Group.022", "Best Guess Curve 2"), ("Best Guess Curve 2", "Group.022", "Best Guess Curve 1"), ("Intersects In Range", "Group.022", "Intersects In Range"), )),
            "Frame.003": ("NodeFrame", (4538.9, 724.8), None, ()),
            "Frame.004": ("NodeFrame", (6316.94, 296.51), None, ()),
            "Frame.010": ("NodeFrame", (2898.0, 556.24), None, ()),
            "Frame.016": ("NodeFrame", (481.24, -30.18), "Frame.004", ()),
            "Frame.017": ("NodeFrame", (4028.29, 167.33), None, ()),
            "Frame.018": ("NodeFrame", (4625.08, 165.74), None, ()),
            "Frame.021": ("NodeFrame", (5247.77, 191.68), None, ()),
            "Group Input": ("NodeGroupInput", (1538.25, -370.55), None, ()),
            "Group Output": ("NodeGroupOutput", (10653.73, -234.77), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (2049.92, 585.11), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (2507.26, 576.99), None, (("Segment", "Group Input", "Cutter Segment"), ("Wires", "Group.006", "Prepared Wires"), )),
            "Group.008": ("GeometryNodeGroup", (7977.31, -1114.03), None, (("End 1", "Switch.003", "Output"), ("End 2", "Switch.002", "Output"), ("Input", "Group.009", "Segment"), ("Segment Info", "Group.010", "Segment Info"), )),
            "Group.009": ("GeometryNodeGroup", (3092.61, -431.48), None, (("Segment", "Group Input", "Segment"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "Transform Geometry.001", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (3434.79, -599.15), None, (("Clamped", "SP - Prepare Wire", "Clamped"), ("On Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment CP", "Group.009", "Segment"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), )),
            "Group.015": ("GeometryNodeGroup", (3859.94, 1069.46), None, (("Geometry", "Transform Geometry", "Geometry"), ("Geometry#1", "Group.009", "Segment"), )),
            "Group.016": ("GeometryNodeGroup", (30.38, -41.73), "Frame.017", (("Seg1", "Reroute.009", "Output"), ("Seg2", "Reroute.008", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (219.97, -36.14), "Frame.003", (("Segment Info", "Reroute.125", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (52.62, -35.98), "Frame.018", (("Bezier Segment Info", "Reroute.013", "Output"), ("Iterations", "Reroute.011", "Output"), ("Segment 1", "Reroute.003", "Output"), ("Segment 2", "Reroute.102", "Output"), ("Tolerance Exponent", "Reroute.015", "Output"), )),
            "Group.021": ("GeometryNodeGroup", (4690.57, -189.46), None, (("Iterations", "Reroute.011", "Output"), ("Segment 1", "Reroute.003", "Output"), ("Segment 2", "Reroute.102", "Output"), ("Segment Info 1", "Reroute.013", "Output"), ("Tolerance Exponent", "Reroute.015", "Output"), )),
            "Group.022": ("GeometryNodeGroup", (56.25, -36.17), "Frame.021", (("Iterations", "Reroute.101", "Output"), ("NURBS Segment Info", "Reroute.128", "Output"), ("Segment 1", "Reroute.132", "Output"), ("Segment 2", "Reroute.163", "Output"), ("Tolerance Exponent", "Reroute.126", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (29.99, -134.15), "Frame.004", (("0", "Reroute.150", "Output"), ("1", "Reroute.141", "Output"), ("2", "Reroute.142", "Output"), ("3", "Reroute.144", "Output"), ("Index", "Integer Math.003", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (699.4, -111.52), "Frame.003", (("Value", "Separate Bundle", "Segment Type"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (9374.19, -708.98), None, (("Geometry", "Group.009", "Inverted"), ("Geometry", "Switch", "Output"), )),
            "Math": ("ShaderNodeMath", (7611.45, -1025.89), None, (("Value#1", "Switch.005", "Output"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (9547.31, -692.87), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (1893.14, 582.54), None, (("Object", "Group Input", "Cutter"), )),
            "Reroute": ("NodeReroute", (7670.84, -1195.86), None, (("Input", "Group Input", "Switch Side"), )),
            "Reroute.002": ("NodeReroute", (425.68, -105.51), "Frame.004", (("Input", "Reroute.092", "Output"), )),
            "Reroute.003": ("NodeReroute", (35.21, -136.85), "Frame.018", (("Input", "Reroute.010", "Output"), )),
            "Reroute.004": ("NodeReroute", (3947.91, 187.57), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.005": ("NodeReroute", (3947.91, 207.25), None, (("Input", "Group Input", "Max Iteration"), )),
            "Reroute.006": ("NodeReroute", (3947.91, 226.6), None, (("Input", "Group.010", "Segment Info"), )),
            "Reroute.007": ("NodeReroute", (3947.91, 245.67), None, (("Input", "Group.007", "Segment Info"), )),
            "Reroute.008": ("NodeReroute", (3947.91, 264.21), None, (("Input", "Group.009", "Segment"), )),
            "Reroute.009": ("NodeReroute", (3947.91, 282.77), None, (("Input", "Transform Geometry", "Geometry"), )),
            "Reroute.010": ("NodeReroute", (4599.92, 284.31), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.011": ("NodeReroute", (4599.92, 227.06), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.012": ("NodeReroute", (4599.92, 265.56), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.013": ("NodeReroute", (4599.92, 246.41), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.014": ("NodeReroute", (4599.92, 302.53), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.015": ("NodeReroute", (4599.92, 207.46), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.016": ("NodeReroute", (5935.58, 266.28), None, (("Input", "Reroute.105", "Output"), )),
            "Reroute.017": ("NodeReroute", (5797.16, -207.6), None, (("Input", "Switch.007", "Output"), )),
            "Reroute.085": ("NodeReroute", (4114.23, 543.72), None, (("Input", "Group.010", "Segment Info"), )),
            "Reroute.092": ("NodeReroute", (5894.85, 1043.65), None, (("Input", "Group.015", "Intersects"), )),
            "Reroute.099": ("NodeReroute", (5935.58, 228.03), None, (("Input", "Reroute.101", "Output"), )),
            "Reroute.101": ("NodeReroute", (5188.07, 227.44), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.102": ("NodeReroute", (38.89, -129.86), "Frame.018", (("Input", "Reroute.014", "Output"), )),
            "Reroute.103": ("NodeReroute", (5935.58, 284.92), None, (("Input", "Reroute.106", "Output"), )),
            "Reroute.104": ("NodeReroute", (5935.58, 208.6), None, (("Input", "Reroute.126", "Output"), )),
            "Reroute.105": ("NodeReroute", (5188.07, 265.84), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.106": ("NodeReroute", (5188.07, 284.55), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.125": ("NodeReroute", (35.21, -144.81), "Frame.003", (("Input", "Reroute.085", "Output"), )),
            "Reroute.126": ("NodeReroute", (5188.07, 207.9), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.127": ("NodeReroute", (5188.07, 302.7), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.128": ("NodeReroute", (5188.07, 246.73), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.132": ("NodeReroute", (35.21, -137.21), "Frame.021", (("Input", "Reroute.106", "Output"), )),
            "Reroute.141": ("NodeReroute", (6174.14, -136.21), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.142": ("NodeReroute", (6174.14, -152.6), None, (("Input", "Reroute.146", "Output"), )),
            "Reroute.144": ("NodeReroute", (6174.14, -168.98), None, (("Input", "Reroute.147", "Output"), )),
            "Reroute.146": ("NodeReroute", (5852.62, -214.8), None, (("Input", "Combine Bundle.013", "Bundle"), )),
            "Reroute.147": ("NodeReroute", (5994.4, -207.95), None, ()),
            "Reroute.149": ("NodeReroute", (4614.54, -116.27), None, (("Input", "Combine Bundle.009", "Bundle"), )),
            "Reroute.150": ("NodeReroute", (6174.14, -119.83), None, (("Input", "Reroute.149", "Output"), )),
            "Reroute.151": ("NodeReroute", (5935.58, 302.96), None, (("Input", "Reroute.127", "Output"), )),
            "Reroute.152": ("NodeReroute", (5935.58, 247.24), None, (("Input", "Reroute.128", "Output"), )),
            "Reroute.163": ("NodeReroute", (41.1, -130.49), "Frame.021", (("Input", "Reroute.127", "Output"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (2461.58, -686.81), None, (("Wire", "Group Input", "Geometry"), )),
            "Separate Bundle": ("NodeSeparateBundle", (240.93, -166.98), "Frame.003", (("Bundle", "Reroute.125", "Output"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (217.99, -237.23), "Frame.004", (("Bundle", "Index Switch.001", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (8440.02, -962.38), None, (("False", "Group.009", "Segment"), ("Switch", "Switch.006", "Output"), ("True", "Group.008", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (10357.54, -485.17), None, (("False", "Group Input", "Geometry"), ("Switch", "Switch.006", "Output"), ("True", "Merge by Distance", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (7742.96, -1057.17), None, (("False", "Switch.005", "Output"), ("Switch", "Reroute", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (7741.77, -906.31), None, (("Switch", "Reroute", "Output"), ("True", "Math", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (30.35, -35.95), "Frame.016", (("Switch", "Reroute.002", "Output"), ("True", "Separate Bundle.003", "Best Guess Curve 1"), )),
            "Switch.005": ("GeometryNodeSwitch", (32.94, -187.42), "Frame.016", (("Switch", "Reroute.002", "Output"), ("True", "Separate Bundle.003", "Best Guess Curve 2"), )),
            "Switch.006": ("GeometryNodeSwitch", (30.69, -345.91), "Frame.016", (("Switch", "Reroute.002", "Output"), ("True", "Separate Bundle.003", "Intersects In Range"), )),
            "Switch.007": ("GeometryNodeSwitch", (5228.86, -176.0), None, (("False", "Combine Bundle.010", "Bundle"), ("True", "Combine Bundle.011", "Bundle"), )),
            "Transform Geometry": ("GeometryNodeTransform", (30.39, -40.15), "Frame.010", (("Geometry", "Group.007", "Segment"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (30.95, -73.82), "Frame.010", (("Geometry", "SP - Prepare Wire", "Wire"), )),
        }