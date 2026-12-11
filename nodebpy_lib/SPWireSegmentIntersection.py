from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPCropWireIntern import SPCropWireIntern
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentSegmentIntersection import SPSegmentSegmentIntersection
from nodebpy_lib.SPWireOrientation import SPWireOrientation
from nodebpy_lib.utils.SPFragmentExtremums import SPFragmentExtremums
from nodebpy_lib.utils.SPIs2DBoundingBoxInsideOther import SPIs2DBoundingBoxInsideOther
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.knot_and_param.SPSegmentParamToWireParam import SPSegmentParamToWireParam


class SPWireSegmentIntersection(CustomGeometryGroup):
    _name = "SP - Wire-Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_wire_segment_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cutter_segment = tree.inputs.geometry("Cutter Segment")
        cutted_wire = tree.inputs.geometry("Cutted Wire")
        segment_index = tree.inputs.integer("Segment index", 0)
        segment_count = tree.inputs.integer("Segment Count", 0)
        is_closed = tree.inputs.boolean("Is Closed", False)
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -5, structure_type="SINGLE", force_non_field=True)
        cutter_fragments = tree.outputs.geometry("Cutter Fragments", description="Result of joining generated geometries from each iteration")
        cutted_fragments = tree.outputs.geometry("Cutted Fragments", description="Result of joining generated geometries from each iteration")

        with g.Frame("Flatten"):
            transform_geometry = g.TransformGeometry(geometry=cutter_segment, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True, hide_inputs=["Mode", "Translation", "Rotation", "Scale", "Transform"])
            transform_geometry_1 = g.TransformGeometry(geometry=cutted_wire, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True, hide_inputs=["Mode", "Translation", "Rotation", "Scale", "Transform"])
        sp_segment_info = SPSegmentInfo(**{"Segment CP": transform_geometry}).props(width=230.0)
        with g.Frame("Find intersections"):
            reroute = g.Reroute(input=segment_count).props(width=9.5)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(reroute).props(width=100.0, hide=True))
            t1 = for_each.main_items.float(name="t1")
            t2 = for_each.main_items.float(name="t2")
            intersects_in_range = for_each.main_items.boolean(name="Intersects In Range")
            sp_isolate_segment = SPIsolateSegment(Wire=transform_geometry_1, **{"Segment index": segment_index, "Segment Count": reroute, "Closed Wire": True}, Segment=for_each.index).props(width=230.0)
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Count": segment_count, "On Closed Wire": True}).props(width=230.0)
            sp_segment_segment_intersection = SPSegmentSegmentIntersection(**{"Segment 1": transform_geometry, "Segment 2": sp_isolate_segment.o.segment, "Segment Info 1": sp_segment_info, "Segment Info 2": sp_segment_info_1}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=278.89)
            sp_segment_param_to_wire_param = SPSegmentParamToWireParam(**{"Segment Parameter": sp_segment_segment_intersection.o.t2, "Segment Count": segment_count}, Segment=for_each.index).props(width=269.76)
            sp_segment_segment_intersection >> t1.input
            sp_segment_param_to_wire_param >> t2.input
            sp_segment_segment_intersection.o.intersects_in_range >> intersects_in_range.input
        reroute_1 = g.Reroute(input=transform_geometry.o.geometry).props(width=9.5)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=9.5)
        reroute_3 = g.Reroute(input=sp_segment_info.o.segment_info).props(width=9.5)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=9.5)
        _join_geometry = g.JoinGeometry((sp_isolate_segment.o.segment, transform_geometry))
        with g.Frame("Ranges of splited segment"):
            sp_fragment_extremums = SPFragmentExtremums(Geometry=for_each.output, _named_links=[("Value", t2.output), ("Value", intersects_in_range.output)]).props(width=219.91)
            sp_fragment_extremums_1 = SPFragmentExtremums(Geometry=for_each.output, _named_links=[("Value", t1.output), ("Value", intersects_in_range.output)]).props(width=199.17)
        reroute_5 = g.Reroute(input=transform_geometry_1.o.geometry).props(width=9.5)
        with g.Frame("Cyclic cutter inside"):
            separate_bundle = g.SeparateBundle(reroute_3)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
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
            cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            boolean_math = cyclic.output & SPIs2DBoundingBoxInsideOther(Child=reroute_1, Parent=reroute_5).props(width=240.0)
        with g.Frame():
            reroute_6 = g.Reroute(input=intersects_in_range.output).props(width=9.5)
            attribute_statistic = g.AttributeStatistic.point.float(for_each.output, reroute_6, reroute_6).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            with g.Frame("No intersections"):
                compare = g.Compare.integer.equal(g.FloatToInteger(float=attribute_statistic.o.sum, rounding_mode="FLOOR"), 0)
            integer_math = g.IntegerMath(value=attribute_statistic.o.sum, value_001=1)
            with g.Frame("Must be odd"):
                _warning = g.Warning(show=boolean_math.switch.boolean(g.Compare.integer.not_equal(integer_math.o.value % 2, 1)), message="Wrong Intersection Count Found").props(width=205.6)
            points = g.Points(integer_math).props(hide=True)
        with g.Frame("Trim Cutter"):
            for_each_1 = g.ForEachGeometryElementZone(geometry=points)
            min = for_each_1.items.float(sp_fragment_extremums_1.o.min, "Min")
            max = for_each_1.items.float((1.0 - sp_fragment_extremums_1.o.max).props(width=100.0, hide=True), "Max")
            geometry = for_each_1.generated_items.geometry(name="Geometry")
            sp_crop_segment = SPCropSegment(Input=reroute_2, **{"End 1": max.output, "End 2": min.output, "Segment Info": reroute_4}).props(width=288.59)
            g.GeometryToInstance(sp_crop_segment) >> geometry.input
            with g.Frame():
                store_named_attribute = g.StoreNamedAttribute.instance.boolean(geometry.output, name="IsReversed", value=g.IntegerMath.modulo(g.Index(), 2)).props(width=140.0)
                store_named_attribute_1 = g.StoreNamedAttribute.instance.boolean(store_named_attribute, name="Altered", value=True).props(width=140.0)
        reroute_7 = g.Reroute(input=points.o.points).props(width=9.5)
        reroute_8 = g.Reroute(input=compare.o.result).props(width=9.5)
        reroute_9 = g.Reroute(input=reroute_5.o.output).props(width=9.5)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=9.5)
        with g.Frame("Trim Cutted Wire"):
            _index = g.Index()
            reroute_11 = g.Reroute(input=segment_index).props(width=9.5)
            reroute_12 = g.Reroute(input=segment_count).props(width=9.5)
            reroute_13 = g.Reroute(input=is_closed).props(width=9.5)
            for_each_2 = g.ForEachGeometryElementZone(geometry=reroute_7)
            min_1 = for_each_2.items.float(sp_fragment_extremums.o.min, "Min")
            max_1 = for_each_2.items.float(sp_fragment_extremums.o.max, "Max")
            geometry_1 = for_each_2.generated_items.geometry(name="Geometry")
            sp_crop_wire_intern = SPCropWireIntern(Wire=reroute_9, **{"Segment Index": reroute_11, "Segment Count": reroute_12, "Is Closed": reroute_13, "End 1": min_1.output, "End 2": max_1.output}).props(width=200.19)
            g.GeometryToInstance(sp_crop_wire_intern) >> geometry_1.input
            with g.Frame():
                with g.Frame("To clarify"):
                    sp_wire_orientation = SPWireOrientation(**{"Wire CP": reroute_10}).props(width=228.5)
                    _boolean_math_1 = ~sp_wire_orientation.o.isreversed
                store_named_attribute_2 = g.StoreNamedAttribute.instance.boolean(geometry_1.output, name="IsReversed", value=g.BooleanMath.not_equal(g.IntegerMath.modulo(g.Index(), 2), sp_wire_orientation)).props(width=140.0)
                store_named_attribute_3 = g.StoreNamedAttribute.instance.boolean(store_named_attribute_2, name="Altered", value=True).props(width=140.0)
            _sp_crop_wire_intern_1 = SPCropWireIntern(Wire=reroute_10, **{"Segment Index": reroute_11, "Segment Count": reroute_12, "Is Closed": reroute_13, "End 1": 0.4}).props(width=200.19)
        with g.Frame("Skips"):
            store_named_attribute_4 = ((g.GeometryToInstance(reroute_2).props(hide=True) >> g.StoreNamedAttribute.instance.boolean(name="IsReversed", value=True)).props(width=140.0) >> g.StoreNamedAttribute.instance.boolean(name="Altered")).props(width=140.0)
            reroute_14 = g.Reroute(input=reroute_8.o.output).props(width=9.5)
            reroute_15 = g.Reroute(input=boolean_math).props(width=9.5)
            store_named_attribute_5 = (g.GeometryToInstance(reroute_9).props(hide=True) >> g.StoreNamedAttribute.instance.boolean(name="Altered")).props(width=140.0)
            reroute_16 = g.Reroute(input=store_named_attribute_5.o.geometry).props(width=9.5)
            switch = reroute_14.o.output.switch.geometry(store_named_attribute_3, reroute_16).props(hide=True)
            (
                reroute_15.o.output.switch.geometry(reroute_14.o.output.switch.geometry(store_named_attribute_1).props(hide=True), store_named_attribute_4).props(hide=True)
                >> cutter_fragments
            )
            (
                reroute_15.o.output.switch.geometry(switch, reroute_16).props(hide=True)
                >> cutted_fragments
            )
        with g.Frame("Debug viewer"):
            reroute_17 = g.Reroute(input=store_named_attribute_3.o.geometry).props(width=9.5, mute=True)
            join_geometry_1 = g.JoinGeometry((reroute_17, g.BoundingBox(reroute_17).props(mute=True))).props(mute=True)
            reroute_18 = g.Reroute(input=store_named_attribute_1.o.geometry).props(width=9.5, mute=True)
            join_geometry_2 = g.JoinGeometry((reroute_18, g.BoundingBox(reroute_18).props(mute=True))).props(mute=True)
            _join_geometry_3 = g.JoinGeometry((join_geometry_2, join_geometry_1)).props(mute=True)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (70.25, -533.57), "Frame.001", (("Attribute", "Reroute.001", "Output"), ("Geometry", "For Each Geometry Element Output", "Geometry"), ("Selection", "Reroute.001", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (363.92, -177.94), "Frame.006", (("Boolean", "Integer Math.002", "Value"), ("Boolean#1", "Group.004", "IsReversed"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (317.11, -35.7), "Frame.008", (("Boolean", "Separate Bundle", "Cyclic"), ("Boolean#1", "SP - Are Bounding Box Intersecting", "Intersects"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (284.89, -104.62), "Frame.012", (("Boolean", "Group.004", "IsReversed"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (79.65, -35.86), "Frame.013", (("Geometry", "Reroute.017", "Output"), )),
            "Bounding Box.001": ("GeometryNodeBoundBox", (70.84, -202.83), "Frame.013", (("Geometry", "Reroute.013", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (194.6, -35.55), "Frame.011", (("A", "Float to Integer", "Integer"), )),
            "Compare.008": ("FunctionNodeCompare", (202.44, -49.32), "Frame.005", (("A", "Integer Math.003", "Value"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (30.38, -78.35), "Frame.011", (("Float", "Attribute Statistic.002", "Sum"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (176.88, -100.42), "Frame", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (57.74, -56.68), "Frame.003", (("Geometry", "Reroute", "Output"), ("Max", "Group", "Max"), ("Min", "Group", "Min"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (175.71, -77.44), "Frame.004", (("Geometry", "Points.001", "Points"), ("Max", "Math.006", "Value"), ("Min", "Group.001", "Min"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1716.39, -104.22), "Frame", (("Intersects In Range", "Group.002", "Intersects In Range"), ("t1", "Group.002", "t1"), ("t2", "Reroute.004", "Wire Parameter"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (839.88, -94.62), "Frame.003", (("Geometry", "Geometry to Instance", "Instances"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (957.84, -67.65), "Frame.004", (("Geometry", "Geometry to Instance.001", "Instances"), )),
            "Frame": ("NodeFrame", (-1472.9, 366.27), None, ()),
            "Frame.001": ("NodeFrame", (638.11, 906.92), None, ()),
            "Frame.002": ("NodeFrame", (991.59, 122.74), None, ()),
            "Frame.003": ("NodeFrame", (1648.7, -220.2), None, ()),
            "Frame.004": ("NodeFrame", (1542.18, 277.86), None, ()),
            "Frame.005": ("NodeFrame", (109.95, -268.41), "Frame.001", ()),
            "Frame.006": ("NodeFrame", (1033.3, -43.04), "Frame.003", ()),
            "Frame.007": ("NodeFrame", (1137.18, -36.04), "Frame.004", ()),
            "Frame.008": ("NodeFrame", (668.65, 1245.21), None, ()),
            "Frame.009": ("NodeFrame", (3743.47, 82.84), None, ()),
            "Frame.010": ("NodeFrame", (-1962.53, -50.06), None, ()),
            "Frame.011": ("NodeFrame", (247.6, -30.18), "Frame.001", ()),
            "Frame.012": ("NodeFrame", (30.18, -287.44), "Frame.006", ()),
            "Frame.013": ("NodeFrame", (3663.3, 788.86), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (644.66, -152.91), "Frame.003", (("Geometry", "Group.012", "Output"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (762.63, -126.14), "Frame.004", (("Geometry", "Group.015", "Output"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (32.6, -230.58), "Frame.009", (("Geometry", "Reroute.015", "Output"), )),
            "Geometry to Instance.003": ("GeometryNodeGeometryToInstance", (30.31, -266.6), "Frame.009", (("Geometry", "Reroute.011", "Output"), )),
            "Group": ("GeometryNodeGroup", (30.62, -306.73), "Frame.002", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Value", "For Each Geometry Element Output", "t2"), ("Value#1", "For Each Geometry Element Output", "Intersects In Range"), )),
            "Group Input": ("NodeGroupInput", (-2183.67, -335.38), None, ()),
            "Group Output": ("NodeGroupOutput", (4994.21, -95.46), None, (("Cutted Fragments", "Switch.004", "Output"), ("Cutter Fragments", "Switch.003", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (42.89, -56.46), "Frame.002", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Value", "For Each Geometry Element Output", "t1"), ("Value#1", "For Each Geometry Element Output", "Intersects In Range"), )),
            "Group.002": ("GeometryNodeGroup", (1067.72, -55.93), "Frame", (("Iterations", "Group Input", "Iterations"), ("Segment 1", "Transform Geometry", "Geometry"), ("Segment 2", "Group.009", "Segment"), ("Segment Info 1", "Group.011", "Segment Info"), ("Segment Info 2", "Group.010", "Segment Info"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.004": ("GeometryNodeGroup", (29.78, -55.83), "Frame.012", (("Wire CP", "Reroute.007", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (395.87, -121.53), "Frame", (("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Reroute.005", "Output"), ("Segment index", "Group Input", "Segment index"), ("Wire", "Transform Geometry.001", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (690.48, -125.5), "Frame", (("Segment CP", "Group.009", "Segment"), ("Segment Count", "Group Input", "Segment Count"), )),
            "Group.011": ("GeometryNodeGroup", (-1489.83, 751.59), None, (("Segment CP", "Transform Geometry", "Geometry"), )),
            "Group.012": ("GeometryNodeGroup", (371.46, -109.98), "Frame.003", (("End 1", "For Each Geometry Element Input.001", "Min"), ("End 2", "For Each Geometry Element Input.001", "Max"), ("Is Closed", "Reroute.016", "Output"), ("Segment Count", "Reroute.014", "Output"), ("Segment Index", "Reroute.003", "Output"), ("Wire", "Reroute.011", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (183.34, -457.1), "Frame.003", (("Is Closed", "Reroute.016", "Output"), ("Segment Count", "Reroute.014", "Output"), ("Segment Index", "Reroute.003", "Output"), ("Wire", "Reroute.007", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (437.13, -83.35), "Frame.004", (("End 1", "For Each Geometry Element Input.002", "Max"), ("End 2", "For Each Geometry Element Input.002", "Min"), ("Input", "Reroute.015", "Output"), ("Segment Info", "Reroute.008", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (30.6, -230.35), "Frame.007", ()),
            "Index.001": ("GeometryNodeInputIndex", (31.05, -183.23), "Frame.006", ()),
            "Index.002": ("GeometryNodeInputIndex", (781.87, -549.17), "Frame.003", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (235.02, -552.37), "Frame.001", (("Value", "Attribute Statistic.002", "Sum"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (187.75, -194.0), "Frame.007", (("Value", "Index", "Index"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (191.83, -149.45), "Frame.006", (("Value", "Index.001", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (29.88, -71.5), "Frame.005", (("Value", "Integer Math", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (-717.68, 488.31), None, (("Geometry", "Group.009", "Segment"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (254.12, -80.87), "Frame.013", (("Geometry", "Bounding Box", "Bounding Box"), ("Geometry", "Reroute.017", "Output"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (241.94, -204.81), "Frame.013", (("Geometry", "Bounding Box.001", "Bounding Box"), ("Geometry", "Reroute.013", "Output"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (616.37, -77.83), "Frame.013", (("Geometry", "Join Geometry.001", "Geometry"), ("Geometry", "Join Geometry.002", "Geometry"), )),
            "Math.006": ("ShaderNodeMath", (30.24, -243.26), "Frame.004", (("Value#1", "Group.001", "Max"), )),
            "Points": ("GeometryNodePoints", (57.97, -182.33), "Frame", (("Count", "Reroute.005", "Output"), )),
            "Points.001": ("GeometryNodePoints", (415.07, -580.64), "Frame.001", (("Count", "Integer Math", "Value"), )),
            "Reroute": ("NodeReroute", (1602.25, -239.01), None, (("Input", "Points.001", "Points"), )),
            "Reroute.001": ("NodeReroute", (35.21, -692.7), "Frame.001", (("Input", "For Each Geometry Element Output", "Intersects In Range"), )),
            "Reroute.002": ("NodeReroute", (2347.09, 808.18), None, (("Input", "Compare.002", "Result"), )),
            "Reroute.003": ("NodeReroute", (37.37, -419.51), "Frame.003", (("Input", "Group Input", "Segment index"), )),
            "Reroute.004": ("GeometryNodeGroup", (1392.58, -227.56), "Frame", (("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Group Input", "Segment Count"), ("Segment Parameter", "Group.002", "t2"), )),
            "Reroute.005": ("NodeReroute", (35.21, -284.06), "Frame", (("Input", "Group Input", "Segment Count"), )),
            "Reroute.006": ("NodeReroute", (407.52, -128.0), None, (("Input", "Transform Geometry", "Geometry"), )),
            "Reroute.007": ("NodeReroute", (1682.22, -610.45), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.008": ("NodeReroute", (1607.48, 642.59), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.009": ("NodeReroute", (407.52, -158.48), None, (("Input", "Transform Geometry.001", "Geometry"), )),
            "Reroute.010": ("NodeReroute", (536.02, -165.18), "Frame.009", (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.011": ("NodeReroute", (1396.95, -160.52), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.012": ("NodeReroute", (530.33, -41.06), "Frame.009", (("Input", "Reroute.002", "Output"), )),
            "Reroute.013": ("NodeReroute", (45.78, -401.95), "Frame.013", (("Input", "Store Named Attribute.003", "Geometry"), )),
            "Reroute.014": ("NodeReroute", (37.04, -445.68), "Frame.003", (("Input", "Group Input", "Segment Count"), )),
            "Reroute.015": ("NodeReroute", (1399.55, -131.84), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.016": ("NodeReroute", (35.21, -473.95), "Frame.003", (("Input", "Group Input", "Is Closed"), )),
            "Reroute.017": ("NodeReroute", (35.21, -222.95), "Frame.013", (("Input", "Store Named Attribute.004", "Geometry"), )),
            "Reroute.018": ("NodeReroute", (735.85, -278.88), "Frame.009", (("Input", "Store Named Attribute.006", "Geometry"), )),
            "Reroute.019": ("NodeReroute", (284.99, 646.31), None, (("Input", "Group.011", "Segment Info"), )),
            "SP - Are Bounding Box Intersecting": ("GeometryNodeGroup", (29.7, -160.75), "Frame.008", (("Child", "Reroute.006", "Output"), ("Parent", "Reroute.009", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (65.16, -47.47), "Frame.008", (("Bundle", "Reroute.019", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (365.9, -50.6), "Frame.007", (("Geometry", "For Each Geometry Element Output.002", "Geometry#1"), ("Value", "Integer Math.001", "Value"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (546.03, -50.37), "Frame.006", (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Value", "Boolean Math", "Boolean"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (204.65, -93.44), "Frame.009", (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (706.55, -49.65), "Frame.006", (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (520.61, -52.31), "Frame.007", (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (361.06, -89.55), "Frame.009", (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (356.42, -271.23), "Frame.009", (("Geometry", "Geometry to Instance.003", "Instances"), )),
            "Switch": ("GeometryNodeSwitch", (818.3, -208.62), "Frame.009", (("False", "Store Named Attribute.003", "Geometry"), ("Switch", "Reroute.012", "Output"), ("True", "Reroute.018", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (818.3, -93.72), "Frame.009", (("False", "Store Named Attribute.004", "Geometry"), ("Switch", "Reroute.012", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (383.84, -62.61), "Frame.005", (("False", "Compare.008", "Result"), ("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.003": ("GeometryNodeSwitch", (818.3, -140.3), "Frame.009", (("False", "Switch.001", "Output"), ("Switch", "Reroute.010", "Output"), ("True", "Store Named Attribute.005", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (818.3, -255.21), "Frame.009", (("False", "Switch", "Output"), ("Switch", "Reroute.010", "Output"), ("True", "Reroute.018", "Output"), )),
            "Transform Geometry": ("GeometryNodeTransform", (29.99, -60.55), "Frame.010", (("Geometry", "Group Input", "Cutter Segment"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (30.56, -94.22), "Frame.010", (("Geometry", "Group Input", "Cutted Wire"), )),
            "Warning": ("GeometryNodeWarning", (549.42, -36.0), "Frame.005", (("Show", "Switch.002", "Output"), )),
        }