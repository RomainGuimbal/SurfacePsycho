from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.CheckEndpointsDistanceForTolerance import CheckEndpointsDistanceForTolerance
from nodebpy_lib.SPNearestPointsOnSegmentNewton import SPNearestPointsOnSegmentNewton
from nodebpy_lib.SPRationalBezierClippingStep import SPRationalBezierClippingStep


class SPRationalBeziersClippingSingleIntersection(CustomGeometryGroup):
    _name = "SP - Rational Beziers Clipping single intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 310, "node_tool_idname": "geometry.sp_rational_beziers_clipping_single_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve_1 = tree.inputs.geometry("Curve 1")
        curve_2 = tree.inputs.geometry("Curve 2")
        rational_1 = tree.inputs.boolean("Rational 1", False)
        rational_2 = tree.inputs.boolean("Rational 2", False)
        iterations = tree.inputs.integer("Iterations", 0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0)
        solution = tree.outputs.bundle("Solution")
        solution_geometry = tree.outputs.bundle("Solution Geometry")

        reroute = g.Reroute(input=g.Reroute(input=tolerance_exponent).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            reroute_1 = g.Reroute(input=curve_1).props(width=19.0)
            domain_size = g.DomainSize(reroute_1).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            transform_geometry = g.TransformGeometry(geometry=reroute_1, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True)
        reroute_2 = g.Reroute(input=g.Reroute(input=domain_size.o.edge_count).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            reroute_3 = g.Reroute(input=curve_2).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_3).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            transform_geometry_1 = g.TransformGeometry(geometry=reroute_3, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True)
        reroute_4 = g.Reroute(input=g.Reroute(input=domain_size_1.o.edge_count).props(width=19.0).o.output).props(width=19.0)
        repeat_zone = g.RepeatZone(iterations)
        repeat_zone.output.node.inspection_index = 3
        no_clip = repeat_zone.items.boolean(name="No Clip")
        achieved_tolerance = repeat_zone.items.boolean(name="Achieved tolerance")
        curve_1_1 = repeat_zone.items.geometry(transform_geometry, "Curve 1")
        curve_2_1 = repeat_zone.items.geometry(transform_geometry_1, "Curve 2")
        curve_1_range = repeat_zone.items.float(1.0, "Curve 1 Range")
        curve_1_min = repeat_zone.items.float(name="Curve 1 Min")
        curve_1_max = repeat_zone.items.float(1.0, "Curve 1 Max")
        curve_2_range = repeat_zone.items.float(1.0, "Curve 2 Range")
        curve_2_min = repeat_zone.items.float(name="Curve 2 Min")
        curve_2_max = repeat_zone.items.float(1.0, "Curve 2 Max")
        _join_geometry = g.JoinGeometry((curve_1_1.current, curve_2_1.current))
        reroute_5 = g.Reroute(input=curve_1_range.current).props(width=19.0)
        reroute_6 = g.Reroute(input=no_clip.current).props(width=19.0)
        reroute_7 = g.Reroute(input=curve_2_range.current).props(width=19.0)
        reroute_8 = g.Reroute(input=curve_2_1.current).props(width=19.0)
        reroute_9 = g.Reroute(input=curve_1_1.current).props(width=19.0)
        sp_rational_bezier_clipping_step = SPRationalBezierClippingStep(**{"To Clip": reroute_8, "Which Clips": reroute_9}, Rational=rational_1).props(width=224.99)
        bounding_box = g.BoundingBox(geometry=sp_rational_bezier_clipping_step, use_radius=False).props(hide=True)
        points = g.Points(position=g.Mix.vector(0.5, bounding_box.o.min, bounding_box.o.max).props(hide=True).o.result_vector).props(hide=True)
        reroute_10 = g.Reroute(input=sp_rational_bezier_clipping_step.o.clipped).props(width=19.0)
        _join_geometry_1 = g.JoinGeometry((g.Reroute(input=reroute_9.o.output).props(width=19.0), sp_rational_bezier_clipping_step))
        reroute_11 = g.Reroute(input=sp_rational_bezier_clipping_step.o.min).props(width=19.0)
        math_1 = ((reroute_11.o.output * reroute_7).props(width=100.0, hide=True) + g.Reroute(input=curve_2_min.current).props(width=19.0)).props(hide=True)
        reroute_12 = g.Reroute(input=math_1).props(width=19.0)
        reroute_13 = g.Reroute(input=sp_rational_bezier_clipping_step.o.max).props(width=19.0)
        math_2 = ((reroute_13.o.output - reroute_11).props(width=100.0, hide=True) * reroute_7).props(hide=True)
        math_3 = ((reroute_13.o.output - 1.0).props(width=100.0, hide=True) * reroute_7).props(width=100.0, hide=True)
        math_4 = (g.Reroute(input=curve_2_max.current).props(width=19.0).o.output + math_3).props(hide=True)
        reroute_14 = g.Reroute(input=math_4).props(width=19.0)
        reroute_15 = g.Reroute(input=math_2).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        _sp_nearest_points_on_segment_newton = SPNearestPointsOnSegmentNewton(Points=points, **{"Initial Guess": g.Mix.float(0.5, curve_1_min.current, curve_1_max.current).props(hide=True).o.result_float, "Segment CP": g.Reroute(input=reroute_9.o.output).props(width=19.0)}).props(width=180.0)
        reroute_17 = g.Reroute(input=g.Reroute(input=curve_1_min.current).props(width=19.0).o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=g.Reroute(input=curve_1_max.current).props(width=19.0).o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=g.Reroute(input=no_clip.current).props(width=19.0).o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=g.Reroute(input=curve_1_range.current).props(width=19.0).o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=g.Reroute(input=curve_2_max.current).props(width=19.0).o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=g.Reroute(input=curve_2_min.current).props(width=19.0).o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=g.Reroute(input=curve_2_range.current).props(width=19.0).o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=g.Reroute(input=curve_1_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=g.Reroute(input=curve_2_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=g.Reroute(input=achieved_tolerance.current).props(width=19.0).o.output).props(width=19.0)
        compare = g.Compare(a=(bounding_box.o.max - bounding_box.o.min).props(hide=True), epsilon=(10.0 ** tolerance_exponent).props(hide=True), b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True, hide_inputs=["B"])
        switch = compare.o.result.switch.geometry(sp_rational_bezier_clipping_step, reroute_8).props(hide=True)
        sp_rational_bezier_clipping_step_1 = SPRationalBezierClippingStep(**{"To Clip": reroute_9, "Which Clips": switch}, Rational=rational_2).props(width=224.6)
        with g.Frame("No Clip"):
            boolean_math = (sp_rational_bezier_clipping_step_1.o.no_clip & sp_rational_bezier_clipping_step.o.no_clip).props(width=100.0, hide=True)
            boolean_math_1 = (boolean_math | reroute_6).props(width=100.0, hide=True)
        _join_geometry_2 = g.JoinGeometry((sp_rational_bezier_clipping_step_1, sp_rational_bezier_clipping_step))
        reroute_27 = g.Reroute(input=sp_rational_bezier_clipping_step_1.o.min).props(width=19.0)
        math_5 = ((reroute_27.o.output * reroute_5).props(width=100.0, hide=True) + g.Reroute(input=curve_1_min.current).props(width=19.0)).props(hide=True)
        reroute_28 = g.Reroute(input=math_5).props(width=19.0)
        reroute_29 = g.Reroute(input=sp_rational_bezier_clipping_step_1.o.max).props(width=19.0)
        math_6 = ((reroute_29.o.output - reroute_27).props(width=100.0, hide=True) * reroute_5).props(hide=True)
        math_7 = ((reroute_29.o.output - 1.0).props(width=100.0, hide=True) * reroute_5).props(width=100.0, hide=True)
        math_8 = (g.Reroute(input=curve_1_max.current).props(width=19.0).o.output + math_7).props(hide=True)
        reroute_30 = g.Reroute(input=math_8).props(width=19.0)
        reroute_31 = g.Reroute(input=math_6).props(width=19.0)
        reroute_32 = g.Reroute(input=sp_rational_bezier_clipping_step_1.o.clipped).props(width=19.0)
        check_endpoints_distance_for_tolerance = CheckEndpointsDistanceForTolerance(**{"Tolerance Exponent": reroute}, _named_links=[("Input", reroute_32), ("Input", reroute_10), ("Last Index", reroute_2), ("Last Index", reroute_4)]).props(width=259.01, hide=True)
        boolean_math_2 = (g.Reroute(input=achieved_tolerance.current).props(width=19.0).o.output | check_endpoints_distance_for_tolerance).props(width=100.0, hide=True)
        reroute_33 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
        reroute_34 = g.Reroute(input=boolean_math_2).props(width=19.0)
        reroute_35 = g.Reroute(input=boolean_math_1).props(width=19.0)
        with g.Frame("Skip if tolerence or no further clip"):
            boolean_math_3 = (reroute_19.o.output | reroute_26).props(width=100.0, hide=True)
            switch_1 = boolean_math_3.switch.geometry(reroute_16, reroute_25).props(hide=True)
            switch_2 = boolean_math_3.switch.float(reroute_15, reroute_23).props(hide=True)
            switch_3 = boolean_math_3.switch.float(reroute_12, reroute_22).props(hide=True)
            switch_4 = boolean_math_3.switch.float(reroute_14, reroute_21).props(hide=True)
            switch_5 = boolean_math_3.switch.geometry(reroute_33, reroute_24).props(hide=True)
            switch_6 = boolean_math_3.switch.float(reroute_31, reroute_20).props(hide=True)
            switch_7 = boolean_math_3.switch.float(reroute_28, reroute_17).props(hide=True)
            switch_8 = boolean_math_3.switch.float(reroute_30, reroute_18).props(hide=True)
            switch_9 = boolean_math_3.switch.boolean(reroute_35, reroute_19).props(hide=True)
            switch_10 = boolean_math_3.switch.boolean(reroute_34, reroute_26).props(hide=True)
        switch_9 >> no_clip.next
        switch_10 >> achieved_tolerance.next
        switch_5 >> curve_1_1.next
        switch_1 >> curve_2_1.next
        switch_6 >> curve_1_range.next
        switch_7 >> curve_1_min.next
        switch_8 >> curve_1_max.next
        switch_2 >> curve_2_range.next
        switch_3 >> curve_2_min.next
        switch_4 >> curve_2_max.next
        with g.Frame("No more positionnal resolution"):
            bounding_box_1 = g.BoundingBox(curve_1_1.result)
            bounding_box_2 = g.BoundingBox(curve_2_1.result)
            vector_math = bounding_box_2.o.min.distance(bounding_box_2.o.max).props(hide=True)
            compare_1 = g.Compare.float.equal(vector_math, bounding_box_1.o.min.distance(bounding_box_1.o.max).props(hide=True), 0.0)
            boolean_math_4 = compare_1.o.result | g.Compare.float.equal(vector_math, 0.0, 0.0)
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.geometry(curve_1_1.result, "Curve 1")
        combine_bundle.items.geometry(curve_2_1.result, "Curve 2")
        combine_bundle.items.float(curve_1_min.result, "Min Curve 1")
        combine_bundle.items.float(curve_1_max.result, "Max Curve 1")
        combine_bundle.items.float(curve_2_min.result, "Min Curve 2")
        combine_bundle.items.float(curve_2_max.result, "Max Curve 2")
        reroute_36 = g.Reroute(input=curve_2_range.result).props(width=19.0)
        reroute_37 = g.Reroute(input=curve_1_range.result).props(width=19.0)
        with g.Frame("Reduced either by at least 20%"):
            boolean_math_5 = (reroute_37 < 0.8) & (reroute_36 < 0.8)
        combine_bundle_1 = g.CombineBundle(define_signature=True)
        combine_bundle_1.items.boolean(boolean_math_5, "Reduced")
        combine_bundle_1.items.boolean((~no_clip.result).props(hide=True), "Clipped")
        combine_bundle_1.items.boolean((achieved_tolerance.result | boolean_math_4).props(hide=True), "Achieved tolerance")
        combine_bundle_1.items.float(g.Mix.float(0.5, curve_1_min.result, curve_1_max.result).props(hide=True).o.result_float, "Best Guess Curve 1")
        combine_bundle_1.items.float(g.Mix.float(0.5, curve_2_min.result, curve_2_max.result).props(hide=True).o.result_float, "Best Guess Curve 2")
        combine_bundle_1.items.float(reroute_37, "Curve 1 Range")
        combine_bundle_1.items.float(reroute_36, "Curve 2 Range")

        combine_bundle_1.o.bundle >> solution
        combine_bundle.o.bundle >> solution_geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (2905.86, -21.14), None, (("Boolean", "Repeat Output", "Achieved tolerance"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (529.71, -115.65), "Frame.007", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (30.07, -60.46), "Frame.004", (("Boolean", "Reroute.041", "Output"), ("Boolean#1", "Reroute.040", "Output"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (2909.56, 15.77), None, (("Boolean", "Repeat Output", "No Clip"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (874.31, -4.15), None, (("Boolean", "Reroute.035", "Output"), ("Boolean#1", "Group", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (30.34, -40.06), "Frame.003", (("Boolean", "Group.003", "No Clip"), ("Boolean#1", "Group.002", "No Clip"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (156.75, -50.02), "Frame.003", (("Boolean", "Boolean Math.005", "Boolean"), ("Boolean#1", "Reroute.019", "Output"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (249.39, -92.68), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (30.25, -87.68), "Frame.007", (("Geometry", "Repeat Output", "Curve 1"), )),
            "Bounding Box.001": ("GeometryNodeBoundBox", (30.25, -239.82), "Frame.007", (("Geometry", "Repeat Output", "Curve 2"), )),
            "Bounding Box.002": ("GeometryNodeBoundBox", (30.43, -92.08), "Frame.006", (("Geometry", "Group.002", "Clipped"), )),
            "Combine Bundle.003": ("NodeCombineBundle", (3613.4, -166.29), None, (("Curve 1", "Repeat Output", "Curve 1"), ("Curve 2", "Repeat Output", "Curve 2"), ("Max Curve 1", "Repeat Output", "Curve 1 Max"), ("Max Curve 2", "Repeat Output", "Curve 2 Max"), ("Min Curve 1", "Repeat Output", "Curve 1 Min"), ("Min Curve 2", "Repeat Output", "Curve 2 Min"), )),
            "Combine Bundle.006": ("NodeCombineBundle", (3614.68, 87.19), None, (("Achieved tolerance", "Boolean Math", "Boolean"), ("Best Guess Curve 1", "Mix", "Result"), ("Best Guess Curve 2", "Mix.001", "Result"), ("Clipped", "Boolean Math.003", "Boolean"), ("Curve 1 Range", "Reroute.045", "Output"), ("Curve 2 Range", "Reroute.044", "Output"), ("Reduced", "Boolean Math.008", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (30.26, -35.84), "Frame.001", (("A", "Reroute.045", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.26, -193.23), "Frame.001", (("A", "Reroute.044", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (201.89, -111.65), "Frame.006", (("A", "Vector Math.002", "Vector"), ("Epsilon", "Math.008", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (354.69, -213.59), "Frame.007", (("A", "Vector Math.001", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (352.63, -35.85), "Frame.007", (("A", "Vector Math.001", "Value"), ("B", "Vector Math", "Value"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (68.76, -106.73), "Frame", (("Geometry", "Reroute.028", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (63.87, -97.14), "Frame.002", (("Geometry", "Reroute.027", "Output"), )),
            "Frame": ("NodeFrame", (-1529.66, -568.01), None, ()),
            "Frame.001": ("NodeFrame", (3030.35, -350.96), None, ()),
            "Frame.002": ("NodeFrame", (-1522.11, -296.42), None, ()),
            "Frame.003": ("NodeFrame", (123.35, 164.47), None, ()),
            "Frame.004": ("NodeFrame", (1544.82, -35.91), None, ()),
            "Frame.005": ("NodeFrame", (-798.79, 436.27), None, ()),
            "Frame.006": ("NodeFrame", (-483.88, 899.82), None, ()),
            "Frame.007": ("NodeFrame", (2151.53, -333.49), None, ()),
            "Frame.009": ("NodeFrame", (43.67, -65.86), None, ()),
            "Frame.010": ("NodeFrame", (46.88, -310.83), None, ()),
            "Group": ("GeometryNodeGroup", (539.95, -19.37), None, (("Input", "Reroute.017", "Output"), ("Input#1", "Reroute.016", "Output"), ("Last Index", "Reroute.011", "Output"), ("Last Index#1", "Reroute.008", "Output"), ("Tolerance Exponent", "Reroute.010", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1756.82, -217.53), None, ()),
            "Group Output": ("NodeGroupOutput", (3926.52, 21.12), None, (("Solution", "Combine Bundle.006", "Bundle"), ("Solution Geometry", "Combine Bundle.003", "Bundle"), )),
            "Group.002": ("GeometryNodeGroup", (78.79, -36.27), "Frame.005", (("Rational", "Group Input", "Rational 1"), ("To Clip", "Reroute.034", "Output"), ("Which Clips", "Reroute.037", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (474.24, -110.77), "Frame.005", (("Rational", "Group Input", "Rational 2"), ("To Clip", "Reroute.037", "Output"), ("Which Clips", "Switch.003", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (250.29, 869.15), None, (("Initial Guess", "Mix.002", "Result"), ("Points", "Points", "Points"), ("Segment CP", "Reroute.046", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (-441.4, 547.77), None, (("Geometry", "Group.002", "Clipped"), ("Geometry", "Reroute.020", "Output"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (-796.82, 590.46), None, (("Geometry", "Repeat Input", "Curve 1"), ("Geometry", "Repeat Input", "Curve 2"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (-69.7, 427.95), None, (("Geometry", "Group.002", "Clipped"), ("Geometry", "Group.003", "Clipped"), )),
            "Math": ("ShaderNodeMath", (269.09, -86.95), "Frame.009", (("Value", "Math.003", "Value"), ("Value#1", "Reroute.018", "Output"), )),
            "Math.001": ("ShaderNodeMath", (269.78, -121.97), "Frame.009", (("Value", "Math.004", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.003": ("ShaderNodeMath", (132.6, -34.39), "Frame.009", (("Value", "Reroute.014", "Output"), ("Value#1", "Reroute.013", "Output"), )),
            "Math.004": ("ShaderNodeMath", (132.52, -67.89), "Frame.009", (("Value", "Reroute.013", "Output"), ("Value#1", "Reroute.018", "Output"), )),
            "Math.005": ("ShaderNodeMath", (270.25, -158.13), "Frame.009", (("Value", "Reroute.021", "Output"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (91.92, -171.2), "Frame.009", (("Value", "Math.007", "Value"), ("Value#1", "Reroute.018", "Output"), )),
            "Math.007": ("ShaderNodeMath", (92.63, -135.99), "Frame.009", (("Value", "Reroute.014", "Output"), )),
            "Math.008": ("ShaderNodeMath", (30.51, -144.61), "Frame.006", (("Value#1", "Group Input", "Tolerance Exponent"), )),
            "Math.009": ("ShaderNodeMath", (273.33, -86.4), "Frame.010", (("Value", "Math.011", "Value"), ("Value#1", "Reroute.025", "Output"), )),
            "Math.010": ("ShaderNodeMath", (273.14, -121.23), "Frame.010", (("Value", "Math.012", "Value"), ("Value#1", "Reroute.024", "Output"), )),
            "Math.011": ("ShaderNodeMath", (121.01, -39.13), "Frame.010", (("Value", "Reroute.023", "Output"), ("Value#1", "Reroute.022", "Output"), )),
            "Math.012": ("ShaderNodeMath", (121.69, -72.51), "Frame.010", (("Value", "Reroute.022", "Output"), ("Value#1", "Reroute.025", "Output"), )),
            "Math.013": ("ShaderNodeMath", (270.95, -156.61), "Frame.010", (("Value", "Reroute.026", "Output"), ("Value#1", "Math.014", "Value"), )),
            "Math.014": ("ShaderNodeMath", (92.53, -173.22), "Frame.010", (("Value", "Math.015", "Value"), ("Value#1", "Reroute.025", "Output"), )),
            "Math.015": ("ShaderNodeMath", (90.07, -139.23), "Frame.010", (("Value", "Reroute.023", "Output"), )),
            "Mix": ("ShaderNodeMix", (3202.15, -50.69), None, (("A", "Repeat Output", "Curve 1 Min"), ("B", "Repeat Output", "Curve 1 Max"), )),
            "Mix.001": ("ShaderNodeMix", (3201.37, -95.7), None, (("A", "Repeat Output", "Curve 2 Min"), ("B", "Repeat Output", "Curve 2 Max"), )),
            "Mix.002": ("ShaderNodeMix", (10.03, 755.35), None, (("A", "Repeat Input", "Curve 1 Min"), ("B", "Repeat Input", "Curve 1 Max"), )),
            "Mix.003": ("ShaderNodeMix", (213.52, -59.85), "Frame.006", (("A#1", "Bounding Box.002", "Min"), ("B#1", "Bounding Box.002", "Max"), )),
            "Points": ("GeometryNodePoints", (16.14, 843.58), None, (("Position", "Mix.003", "Result#1"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1192.32, 97.91), None, (("Curve 1", "Transform Geometry.006", "Geometry"), ("Curve 2", "Transform Geometry.005", "Geometry"), ("Iterations", "Group Input", "Iterations"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1983.69, 23.28), None, (("Achieved tolerance", "Switch.010", "Output"), ("Curve 1", "Switch", "Output"), ("Curve 1 Max", "Switch.005", "Output"), ("Curve 1 Min", "Switch.004", "Output"), ("Curve 1 Range", "Switch.001", "Output"), ("Curve 2", "Switch.002", "Output"), ("Curve 2 Max", "Switch.008", "Output"), ("Curve 2 Min", "Switch.007", "Output"), ("Curve 2 Range", "Switch.006", "Output"), ("No Clip", "Switch.009", "Output"), )),
            "Reroute": ("NodeReroute", (-1106.99, -429.35), None, (("Input", "Domain Size.002", "Edge Count"), )),
            "Reroute.001": ("NodeReroute", (-1106.99, -441.2), None, (("Input", "Domain Size.001", "Edge Count"), )),
            "Reroute.002": ("NodeReroute", (-1106.99, -453.06), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.003": ("NodeReroute", (1310.57, -263.76), None, (("Input", "Math.010", "Value"), )),
            "Reroute.004": ("NodeReroute", (1310.57, -291.09), None, (("Input", "Math.013", "Value"), )),
            "Reroute.005": ("NodeReroute", (1310.57, -236.43), None, (("Input", "Math.009", "Value"), )),
            "Reroute.006": ("NodeReroute", (1310.57, -209.1), None, (("Input", "Math.005", "Value"), )),
            "Reroute.007": ("NodeReroute", (1310.57, -154.44), None, (("Input", "Math", "Value"), )),
            "Reroute.008": ("NodeReroute", (-558.01, -47.7), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.009": ("NodeReroute", (1310.57, -181.77), None, (("Input", "Math.001", "Value"), )),
            "Reroute.010": ("NodeReroute", (-557.83, -59.21), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.011": ("NodeReroute", (-559.96, -36.61), None, (("Input", "Reroute", "Output"), )),
            "Reroute.012": ("NodeReroute", (1182.54, -713.29), None, (("Input", "Reroute.054", "Output"), )),
            "Reroute.013": ("NodeReroute", (79.38, -58.96), "Frame.009", (("Input", "Group.003", "Min"), )),
            "Reroute.014": ("NodeReroute", (58.58, -38.12), "Frame.009", (("Input", "Group.003", "Max"), )),
            "Reroute.015": ("NodeReroute", (36.45, -101.73), "Frame.009", (("Input", "Repeat Input", "Curve 1 Min"), )),
            "Reroute.016": ("NodeReroute", (486.16, 254.05), None, (("Input", "Group.002", "Clipped"), )),
            "Reroute.017": ("NodeReroute", (486.93, 277.56), None, (("Input", "Group.003", "Clipped"), )),
            "Reroute.018": ("NodeReroute", (36.17, -77.01), "Frame.009", (("Input", "Repeat Input", "Curve 1 Range"), )),
            "Reroute.019": ("NodeReroute", (175.85, 34.99), None, (("Input", "Repeat Input", "No Clip"), )),
            "Reroute.020": ("NodeReroute", (-747.2, 517.66), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.021": ("NodeReroute", (35.21, -123.02), "Frame.009", (("Input", "Repeat Input", "Curve 1 Max"), )),
            "Reroute.022": ("NodeReroute", (79.38, -56.05), "Frame.010", (("Input", "Group.002", "Min"), )),
            "Reroute.023": ("NodeReroute", (58.58, -35.21), "Frame.010", (("Input", "Group.002", "Max"), )),
            "Reroute.024": ("NodeReroute", (36.45, -98.81), "Frame.010", (("Input", "Repeat Input", "Curve 2 Min"), )),
            "Reroute.025": ("NodeReroute", (36.17, -74.1), "Frame.010", (("Input", "Repeat Input", "Curve 2 Range"), )),
            "Reroute.026": ("NodeReroute", (35.21, -120.11), "Frame.010", (("Input", "Repeat Input", "Curve 2 Max"), )),
            "Reroute.027": ("NodeReroute", (35.21, -83.85), "Frame.002", (("Input", "Group Input", "Curve 1"), )),
            "Reroute.028": ("NodeReroute", (35.21, -87.09), "Frame", (("Input", "Group Input", "Curve 2"), )),
            "Reroute.029": ("NodeReroute", (1182.54, -636.29), None, (("Input", "Reroute.052", "Output"), )),
            "Reroute.030": ("NodeReroute", (1311.22, -121.92), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.031": ("NodeReroute", (1182.54, -617.04), None, (("Input", "Reroute.057", "Output"), )),
            "Reroute.032": ("NodeReroute", (1182.54, -674.79), None, (("Input", "Reroute.050", "Output"), )),
            "Reroute.033": ("NodeReroute", (1311.22, -94.59), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.034": ("NodeReroute", (38.79, -276.27), "Frame.005", (("Input", "Repeat Input", "Curve 2"), )),
            "Reroute.035": ("NodeReroute", (599.53, 20.34), None, (("Input", "Repeat Input", "Achieved tolerance"), )),
            "Reroute.036": ("NodeReroute", (1315.71, -64.78), None, (("Input", "Boolean Math.004", "Boolean"), )),
            "Reroute.037": ("NodeReroute", (35.21, -257.79), "Frame.005", (("Input", "Repeat Input", "Curve 1"), )),
            "Reroute.038": ("NodeReroute", (1182.54, -694.04), None, (("Input", "Reroute.055", "Output"), )),
            "Reroute.039": ("NodeReroute", (1182.54, -732.54), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.040": ("NodeReroute", (1182.54, -578.54), None, (("Input", "Reroute.058", "Output"), )),
            "Reroute.041": ("NodeReroute", (1182.54, -559.29), None, (("Input", "Reroute.051", "Output"), )),
            "Reroute.042": ("NodeReroute", (1182.54, -597.79), None, (("Input", "Reroute.056", "Output"), )),
            "Reroute.043": ("NodeReroute", (1182.54, -655.54), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.044": ("NodeReroute", (3004.36, -291.12), None, (("Input", "Repeat Output", "Curve 2 Range"), )),
            "Reroute.045": ("NodeReroute", (3016.8, -267.13), None, (("Input", "Repeat Output", "Curve 1 Range"), )),
            "Reroute.046": ("NodeReroute", (-582.74, 592.02), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.049": ("NodeReroute", (-330.05, -657.97), None, (("Input", "Repeat Input", "Curve 1 Min"), )),
            "Reroute.050": ("NodeReroute", (-330.05, -676.43), None, (("Input", "Repeat Input", "Curve 1 Max"), )),
            "Reroute.051": ("NodeReroute", (-330.05, -565.68), None, (("Input", "Repeat Input", "No Clip"), )),
            "Reroute.052": ("NodeReroute", (-330.05, -639.51), None, (("Input", "Repeat Input", "Curve 1 Range"), )),
            "Reroute.053": ("NodeReroute", (-330.05, -731.8), None, (("Input", "Repeat Input", "Curve 2 Max"), )),
            "Reroute.054": ("NodeReroute", (-330.05, -713.35), None, (("Input", "Repeat Input", "Curve 2 Min"), )),
            "Reroute.055": ("NodeReroute", (-330.05, -694.89), None, (("Input", "Repeat Input", "Curve 2 Range"), )),
            "Reroute.056": ("NodeReroute", (-330.05, -602.6), None, (("Input", "Repeat Input", "Curve 1"), )),
            "Reroute.057": ("NodeReroute", (-330.05, -621.06), None, (("Input", "Repeat Input", "Curve 2"), )),
            "Reroute.058": ("NodeReroute", (-330.05, -584.14), None, (("Input", "Repeat Input", "Achieved tolerance"), )),
            "Reroute.059": ("NodeReroute", (1315.71, -37.45), None, (("Input", "Boolean Math.007", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (169.51, -124.84), "Frame.004", (("False", "Reroute.033", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.042", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (169.51, -202.03), "Frame.004", (("False", "Reroute.007", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.029", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (169.51, -163.43), "Frame.004", (("False", "Reroute.030", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.031", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (195.51, -161.89), "Frame.006", (("False", "Group.002", "Clipped"), ("Switch", "Compare.002", "Result"), ("True", "Reroute.034", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (169.51, -240.62), "Frame.004", (("False", "Reroute.009", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.043", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (169.51, -279.22), "Frame.004", (("False", "Reroute.006", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.032", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (169.51, -317.81), "Frame.004", (("False", "Reroute.005", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.038", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (169.51, -356.41), "Frame.004", (("False", "Reroute.003", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.012", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (169.51, -395.0), "Frame.004", (("False", "Reroute.004", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.039", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (167.0, -45.0), "Frame.004", (("False", "Reroute.059", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.041", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (169.81, -83.53), "Frame.004", (("False", "Reroute.036", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.040", "Output"), )),
            "Transform Geometry.005": ("GeometryNodeTransform", (73.73, -49.43), "Frame", (("Geometry", "Reroute.028", "Output"), )),
            "Transform Geometry.006": ("GeometryNodeTransform", (65.75, -49.27), "Frame.002", (("Geometry", "Reroute.027", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (190.26, -148.47), "Frame.007", (("Vector", "Bounding Box", "Min"), ("Vector#1", "Bounding Box", "Max"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (190.05, -296.9), "Frame.007", (("Vector", "Bounding Box.001", "Min"), ("Vector#1", "Bounding Box.001", "Max"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (32.94, -39.9), "Frame.006", (("Vector", "Bounding Box.002", "Max"), ("Vector#1", "Bounding Box.002", "Min"), )),
        }