from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPInterpolatePatchCustomParam import SPInterpolatePatchCustomParam
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPLoftTargetInfo import SPLoftTargetInfo
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSampleBezierSegmentPointCountTimes import SPSampleBezierSegmentPointCountTimes
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPLoft(CustomGeometryGroup):
    _name = "SP - Loft"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.sp_loft", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        method = tree.inputs.menu("Method", "Even", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        target_1 = tree.inputs.object("Target 1", optional_label=True)
        segment_1 = tree.inputs.integer("Segment 1", 0, structure_type="SINGLE", force_non_field=True)
        target_2 = tree.inputs.object("Target 2", optional_label=True)
        segment_2 = tree.inputs.integer("Segment 2", 0, structure_type="SINGLE", force_non_field=True)
        target_3 = tree.inputs.object("Target 3", optional_label=True)
        segment_3 = tree.inputs.integer("Segment 3", 0, structure_type="SINGLE", force_non_field=True)
        target_4 = tree.inputs.object("Target 4", optional_label=True)
        segment_4 = tree.inputs.integer("Segment 4", 0, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Additional targets", default_closed=True):
            target_5 = tree.inputs.object("Target 5", optional_label=True)
            segment_5 = tree.inputs.integer("Segment 5", 0, structure_type="SINGLE", force_non_field=True)
            target_6 = tree.inputs.object("Target 6", optional_label=True)
            segment_6 = tree.inputs.integer("Segment 6", 0, structure_type="SINGLE", force_non_field=True)
            target_7 = tree.inputs.object("Target 7", optional_label=True)
            segment_7 = tree.inputs.integer("Segment 7", 0, structure_type="SINGLE", force_non_field=True)
            target_8 = tree.inputs.object("Target 8", optional_label=True)
            segment_8 = tree.inputs.integer("Segment 8", 0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_loft_target_info = SPLoftTargetInfo(Object=target_8, Segment=segment_8)
        sp_loft_target_info_1 = SPLoftTargetInfo(Object=target_7, Segment=segment_7)
        sp_loft_target_info_2 = SPLoftTargetInfo(Object=target_6, Segment=segment_6)
        sp_loft_target_info_3 = SPLoftTargetInfo(Object=target_5, Segment=segment_5)
        sp_loft_target_info_4 = SPLoftTargetInfo(Object=target_4, Segment=segment_4)
        sp_loft_target_info_5 = SPLoftTargetInfo(Object=target_3, Segment=segment_3)
        sp_loft_target_info_6 = SPLoftTargetInfo(Object=target_2, Segment=segment_2)
        sp_loft_target_info_7 = SPLoftTargetInfo(Object=target_1, Segment=segment_1)
        with g.Frame("Highest curve p count"):
            integer_math = sp_loft_target_info_7.o.p_count.max(sp_loft_target_info_6.o.p_count).props(hide=True).max(sp_loft_target_info_5.o.p_count.max(sp_loft_target_info_4.o.p_count).props(hide=True)).props(hide=True)
            integer_math_1 = sp_loft_target_info_3.o.p_count.max(sp_loft_target_info_2.o.p_count).props(hide=True).max(sp_loft_target_info_1.o.p_count.max(sp_loft_target_info.o.p_count).props(hide=True)).props(hide=True)
            integer_math_2 = integer_math.max(integer_math_1).props(hide=True)
        with g.Frame("CVs of rows"):
            sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=sp_loft_target_info_7.o.geometry, Iterations=(integer_math_2 - sp_loft_target_info_7.o.p_count).props(hide=True))
            sp_raise_degree_bezier_segment_1 = SPRaiseDegreeBezierSegment(Geometry=sp_loft_target_info_6.o.geometry, Iterations=(integer_math_2 - sp_loft_target_info_6.o.p_count).props(hide=True))
            sp_raise_degree_bezier_segment_2 = SPRaiseDegreeBezierSegment(Geometry=sp_loft_target_info_5.o.geometry, Iterations=(integer_math_2 - sp_loft_target_info_5.o.p_count).props(hide=True))
            sp_raise_degree_bezier_segment_3 = SPRaiseDegreeBezierSegment(Geometry=sp_loft_target_info_4.o.geometry, Iterations=(integer_math_2 - sp_loft_target_info_4.o.p_count).props(hide=True))
            sp_raise_degree_bezier_segment_4 = SPRaiseDegreeBezierSegment(Geometry=sp_loft_target_info_3.o.geometry, Iterations=(integer_math_2 - sp_loft_target_info_3.o.p_count).props(hide=True))
            sp_raise_degree_bezier_segment_5 = SPRaiseDegreeBezierSegment(Geometry=sp_loft_target_info_2.o.geometry, Iterations=(integer_math_2 - sp_loft_target_info_2.o.p_count).props(hide=True))
            sp_raise_degree_bezier_segment_6 = SPRaiseDegreeBezierSegment(Geometry=sp_loft_target_info_1.o.geometry, Iterations=(integer_math_2 - sp_loft_target_info_1.o.p_count).props(hide=True))
            sp_raise_degree_bezier_segment_7 = SPRaiseDegreeBezierSegment(Geometry=sp_loft_target_info.o.geometry, Iterations=(integer_math_2 - sp_loft_target_info.o.p_count).props(hide=True))
        with g.Frame("Samples of rows"):
            sp_sample_bezier_segment_point_count_times = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment).props(width=300.0)
            sp_sample_bezier_segment_point_count_times_1 = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_1).props(width=300.0)
            sp_sample_bezier_segment_point_count_times_2 = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_2).props(width=300.0)
            sp_sample_bezier_segment_point_count_times_3 = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_3).props(width=300.0)
            sp_sample_bezier_segment_point_count_times_4 = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_4).props(width=300.0)
            sp_sample_bezier_segment_point_count_times_5 = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_5).props(width=300.0)
            sp_sample_bezier_segment_point_count_times_6 = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_6).props(width=300.0)
            sp_sample_bezier_segment_point_count_times_7 = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_7).props(width=300.0)
        reroute = g.Reroute(input=integer_math_2).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=geometry).props(width=19.0)
        with g.Frame():
            switch = g.Reroute(input=sp_loft_target_info_7.o.is_target_present).props(width=19.0).o.output.switch.integer(true=1)
            switch_1 = g.Reroute(input=sp_loft_target_info_6.o.is_target_present).props(width=19.0).o.output.switch.integer(switch, 2)
            switch_2 = g.Reroute(input=sp_loft_target_info_5.o.is_target_present).props(width=19.0).o.output.switch.integer(switch_1, 3)
            switch_3 = g.Reroute(input=sp_loft_target_info_4.o.is_target_present).props(width=19.0).o.output.switch.integer(switch_2, 4)
            switch_4 = g.Reroute(input=sp_loft_target_info_3.o.is_target_present).props(width=19.0).o.output.switch.integer(switch_3, 5)
            switch_5 = g.Reroute(input=sp_loft_target_info_2.o.is_target_present).props(width=19.0).o.output.switch.integer(switch_4, 6)
            switch_6 = g.Reroute(input=sp_loft_target_info_1.o.is_target_present).props(width=19.0).o.output.switch.integer(switch_5, 7)
            switch_7 = g.Reroute(input=sp_loft_target_info.o.is_target_present).props(width=19.0).o.output.switch.integer(switch_6, 8)
        reroute_3 = g.Reroute(input=geometry).props(width=19.0)
        reroute_4 = g.Reroute().props(width=19.0)
        with g.Frame():
            for_each = g.ForEachGeometryElementZone.instance(geometry=g.CollectionInfo(None).props(mute=True))
            degree = for_each.main_items.integer(name="Degree")
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True).props(mute=True)
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": realize_instances}).props(width=233.85, mute=True)
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=reroute_4).props(width=296.97, mute=True)
            domain_size = g.DomainSize(sp_isolate_segment_from_flat_list.o.segment).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"], mute=True)
            domain_size >> degree.input
            sp_isolate_segment_from_flat_list >> geometry_2.input
        separate_geometry = g.SeparateGeometry.point(reroute_2, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        reroute_5 = g.Reroute(input=g.Reroute(input=switch_7).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute}, Index=g.Index())
            sp_grid_mesh = SPGridMesh(**{"U Count": reroute, "V Count": reroute_5, "Shade Smooth": reroute_3 >> g.SampleIndex.face.boolean(value=g.IsFaceSmooth())})
        with g.Frame():
            attribute_statistic = g.AttributeStatistic.point.float(for_each.output, attribute=degree.output).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Min", "Range", "Standard Deviation", "Variance"], mute=True)
            for_each_1 = g.ForEachGeometryElementZone.instance(geometry=for_each.output)
            degree_1 = for_each_1.items.integer(degree.output, "Degree")
            geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
            value = for_each_1.generated_items.vector(name="Value")
            integer_math_3 = g.IntegerMath.subtract(attribute_statistic.o.max, degree_1.output).props(hide=True, mute=True)
            realize_instances_1 = g.RealizeInstances(geometry=for_each_1.input.o.element, realize_to_point_domain=True).props(mute=True)
            sp_raise_degree_bezier_segment_8 = SPRaiseDegreeBezierSegment(Geometry=realize_instances_1, Iterations=integer_math_3).props(mute=True)
            sp_sample_bezier_segment_point_count_times_8 = SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_8).props(width=265.87, mute=True)
            sample_index = g.SampleIndex.point.vector(sp_sample_bezier_segment_point_count_times_8, g.Position().props(mute=True), sp_grid_coordinates.o.index_v).props(mute=True)
            sp_sample_bezier_segment_point_count_times_8 >> geometry_3.input
            sample_index >> value.input
        reroute_6 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        with g.Frame("Col of rows"):
            position = g.Position()
            sample_index_1 = (sp_sample_bezier_segment_point_count_times >> g.SampleIndex.point.vector(value=position, index=reroute_7)).props(hide=True)
            sample_index_2 = (sp_sample_bezier_segment_point_count_times_1 >> g.SampleIndex.point.vector(value=position, index=reroute_7)).props(hide=True)
            sample_index_3 = (sp_sample_bezier_segment_point_count_times_2 >> g.SampleIndex.point.vector(value=position, index=reroute_7)).props(hide=True)
            sample_index_4 = (sp_sample_bezier_segment_point_count_times_3 >> g.SampleIndex.point.vector(value=position, index=reroute_7)).props(hide=True)
            sample_index_5 = (sp_sample_bezier_segment_point_count_times_4 >> g.SampleIndex.point.vector(value=position, index=reroute_7)).props(hide=True)
            sample_index_6 = (sp_sample_bezier_segment_point_count_times_5 >> g.SampleIndex.point.vector(value=position, index=reroute_7)).props(hide=True)
            sample_index_7 = (sp_sample_bezier_segment_point_count_times_6 >> g.SampleIndex.point.vector(value=position, index=reroute_7)).props(hide=True)
            sample_index_8 = (sp_sample_bezier_segment_point_count_times_7 >> g.SampleIndex.point.vector(value=position, index=reroute_7)).props(hide=True)
        index_switch = g.IndexSwitch.vector(g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0), (sample_index_1, sample_index_2, sample_index_3, sample_index_4, sample_index_5, sample_index_6, sample_index_7, sample_index_8))
        reroute_8 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        with g.Frame("skip cond"):
            compare = reroute_8 < 2
        reroute_9 = g.Reroute(input=SPGridUVMap(**{"U Count": reroute, "V Count": reroute_5}, Index=g.Index()).o.uv_map.x).props(width=19.0)
        reroute_10 = g.Reroute(input=(sp_grid_mesh >> g.SetPosition(position=index_switch)).o.geometry).props(width=19.0)
        with g.Frame("Parametrize Chordal"):
            index = g.Index()
            with g.Frame("Distance between CV rows"):
                reroute_11 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
                reroute_12 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
                reroute_13 = g.Reroute(input=sample_index_3.o.value).props(width=19.0)
                compare_1 = g.Compare(a=reroute_13, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
                reroute_14 = g.Reroute(input=sample_index_4.o.value).props(width=19.0)
                compare_2 = g.Compare(a=reroute_14, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
                reroute_15 = g.Reroute(input=sample_index_5.o.value).props(width=19.0)
                compare_3 = g.Compare(a=reroute_15, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
                reroute_16 = g.Reroute(input=sample_index_6.o.value).props(width=19.0)
                compare_4 = g.Compare(a=reroute_16, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
                reroute_17 = g.Reroute(input=sample_index_7.o.value).props(width=19.0)
                compare_5 = g.Compare(a=reroute_17, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
                reroute_18 = g.Reroute(input=sample_index_8.o.value).props(width=19.0)
                compare_6 = g.Compare(a=reroute_18, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
                with g.Frame("Always present row"):
                    vector_math = (reroute_11.o.output - reroute_12).props(hide=True).length().props(hide=True)
                vector_math_1 = (compare_2.o.result.switch.vector(reroute_13, (0.0, 0.0, 0.0)).props(hide=True) - reroute_14).props(hide=True)
                vector_math_2 = vector_math_1.length().props(hide=True)
                vector_math_3 = (compare_4.o.result.switch.vector(reroute_15, (0.0, 0.0, 0.0)).props(hide=True) - reroute_16).props(hide=True)
                vector_math_4 = (compare_6.o.result.switch.vector(reroute_17, (0.0, 0.0, 0.0)).props(hide=True) - reroute_18).props(hide=True)
                vector_math_5 = (compare_3.o.result.switch.vector(reroute_14, (0.0, 0.0, 0.0)).props(hide=True) - reroute_15).props(hide=True)
                vector_math_6 = (compare_5.o.result.switch.vector(reroute_16, (0.0, 0.0, 0.0)).props(hide=True) - reroute_17).props(hide=True)
                vector_math_7 = (compare_1.o.result.switch.vector(reroute_12, (0.0, 0.0, 0.0)).props(hide=True) - reroute_13).props(hide=True)
                vector_math_8 = vector_math_7.length().props(hide=True)
                vector_math_9 = vector_math_5.length().props(hide=True)
                vector_math_10 = vector_math_3.length().props(hide=True)
                vector_math_11 = vector_math_6.length().props(hide=True)
                vector_math_12 = vector_math_4.length().props(hide=True)
            reroute_19 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            sample_index_9 = g.SampleIndex.point.float(reroute_19, reroute_9, index).props(hide=True)
            with g.Frame("Length of each column"):
                math_1 = ((vector_math + vector_math_8).props(hide=True) + (vector_math_2 + vector_math_9).props(hide=True)).props(hide=True)
                math_2 = (math_1 + ((vector_math_10 + vector_math_11).props(hide=True) + vector_math_12).props(hide=True)).props(hide=True)
            index_switch_1 = g.IndexSwitch.float(g.Index().o.index // reroute, (0.0, (vector_math / math_2).props(hide=True), (vector_math_8 / math_2).props(hide=True), (vector_math_2 / math_2).props(hide=True), (vector_math_9 / math_2).props(hide=True), (vector_math_10 / math_2).props(hide=True), (vector_math_11 / math_2).props(hide=True), 1.0))
            sample_index_10 = g.SampleIndex.point.float(reroute_19, index_switch_1.o.output.point.leading(reroute_6), index).props(hide=True)
        sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=reroute_10, **{"U Count": reroute_1, "V Count": reroute_8}).props(width=240.0)
        sp_interpolate_patch_custom_param = SPInterpolatePatchCustomParam(Geometry=reroute_10, **{"U Count": reroute_1, "V Count": reroute_8, "U Parameter": sample_index_9, "V Parameter": sample_index_10}).props(width=240.0)
        set_shade_smooth = (
            g.MenuSwitch.geometry(g.Reroute(input=method).props(width=19.0), {"Even": sp_interpolate_bezier_patch_uniform, "Chordal": sp_interpolate_patch_custom_param})
            >> g.SetShadeSmooth.face()
        )
        join_geometry = g.JoinGeometry((SPPassTrough(Geom=set_shade_smooth, All=reroute_2).props(width=236.83), separate_geometry.o.selection))
        compare.switch.geometry(join_geometry, reroute_2) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1615.72, -129.97), "Frame.002", (("Group ID", "Reroute.021", "Output"), ("Value", "Index Switch.001", "Output"), )),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (30.32, -263.11), "Frame.007", (("Attribute", "For Each Geometry Element Output", "Degree"), ("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "Collection Info": ("GeometryNodeCollectionInfo", (29.98, -50.74), "Frame.006", ()),
            "Compare": ("FunctionNodeCompare", (30.2, -36.15), "Frame.003", (("A", "Reroute.011", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (111.1, -86.67), "Frame.005", (("A", "Reroute.032", "Output"), )),
            "Compare.008": ("FunctionNodeCompare", (111.1, -133.61), "Frame.005", (("A", "Reroute.044", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (111.1, -180.56), "Frame.005", (("A", "Reroute.043", "Output"), )),
            "Compare.010": ("FunctionNodeCompare", (111.1, -227.51), "Frame.005", (("A", "Reroute.026", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (111.1, -274.45), "Frame.005", (("A", "Reroute.028", "Output"), )),
            "Compare.012": ("FunctionNodeCompare", (111.1, -321.4), "Frame.005", (("A", "Reroute.007", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1304.0, -76.36), "Frame.006", (("Geometry", "Group.039", "Segment"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (210.38, -50.39), "Frame.006", (("Geometry", "Collection Info", "Instances"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (34.33, -50.4), "Frame.007", (("Degree", "For Each Geometry Element Output", "Degree"), ("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1487.24, -56.79), "Frame.006", (("Degree", "Domain Size", "Point Count"), ("Geometry", "Group.039", "Segment"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1090.31, -80.5), "Frame.007", (("Geometry", "Group.029", "Geometry"), ("Value", "Sample Index.010", "Value"), )),
            "Frame": ("NodeFrame", (564.35, -373.94), None, ()),
            "Frame.001": ("NodeFrame", (108.53, 2072.12), None, ()),
            "Frame.002": ("NodeFrame", (2510.22, 790.84), None, ()),
            "Frame.003": ("NodeFrame", (5371.94, -380.61), None, ()),
            "Frame.004": ("NodeFrame", (1309.24, -562.76), None, ()),
            "Frame.005": ("NodeFrame", (30.18, -36.04), "Frame.002", ()),
            "Frame.006": ("NodeFrame", (437.82, -1892.65), None, ()),
            "Frame.007": ("NodeFrame", (2324.12, -1836.53), None, ()),
            "Frame.008": ("NodeFrame", (496.84, -36.04), "Frame.005", ()),
            "Frame.009": ("NodeFrame", (2140.41, 677.74), None, ()),
            "Frame.010": ("NodeFrame", (1694.65, 770.86), None, ()),
            "Frame.011": ("NodeFrame", (1271.65, 875.15), None, ()),
            "Frame.012": ("NodeFrame", (967.49, -118.66), "Frame.002", ()),
            "Group": ("GeometryNodeGroup", (4708.32, 265.28), None, (("Geometry", "Reroute.008", "Output"), ("U Count", "Reroute.003", "Output"), ("V Count", "Reroute.011", "Output"), )),
            "Group Input": ("NodeGroupInput", (-918.79, 5.61), None, ()),
            "Group Output": ("NodeGroupOutput", (6173.68, -20.72), None, (("Geometry", "Switch.016", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (462.44, -273.46), "Frame.004", (("Index", "Index", "Index"), ("U Count", "Reroute", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (465.53, -524.65), "Frame.004", (("Index", "Index.002", "Index"), ("U Count", "Reroute", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (30.3, -35.78), "Frame.010", (("Geometry", "Group.012", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (30.3, -161.62), "Frame.010", (("Geometry", "Group.013", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (30.3, -287.45), "Frame.010", (("Geometry", "Group.014", "Geometry"), )),
            "Group.011": ("GeometryNodeGroup", (30.3, -413.29), "Frame.010", (("Geometry", "Group.015", "Geometry"), )),
            "Group.012": ("GeometryNodeGroup", (202.72, -36.07), "Frame.011", (("Geometry", "Group.037", "Geometry"), ("Iterations", "Integer Math.002", "Value"), )),
            "Group.013": ("GeometryNodeGroup", (202.72, -190.08), "Frame.011", (("Geometry", "Group.036", "Geometry"), ("Iterations", "Integer Math.009", "Value"), )),
            "Group.014": ("GeometryNodeGroup", (202.72, -344.08), "Frame.011", (("Geometry", "Group.035", "Geometry"), ("Iterations", "Integer Math.010", "Value"), )),
            "Group.015": ("GeometryNodeGroup", (202.72, -498.09), "Frame.011", (("Geometry", "Group.034", "Geometry"), ("Iterations", "Integer Math.011", "Value"), )),
            "Group.016": ("GeometryNodeGroup", (30.3, -539.12), "Frame.010", (("Geometry", "Group.022", "Geometry"), )),
            "Group.017": ("GeometryNodeGroup", (30.3, -664.96), "Frame.010", (("Geometry", "Group.023", "Geometry"), )),
            "Group.019": ("GeometryNodeGroup", (615.06, -40.77), "Frame.006", (("Target meshed Curve", "Realize Instances", "Geometry"), )),
            "Group.020": ("GeometryNodeGroup", (30.3, -790.13), "Frame.010", (("Geometry", "Group.024", "Geometry"), )),
            "Group.021": ("GeometryNodeGroup", (30.3, -913.91), "Frame.010", (("Geometry", "Group.025", "Geometry"), )),
            "Group.022": ("GeometryNodeGroup", (202.72, -652.1), "Frame.011", (("Geometry", "Group.033", "Geometry"), ("Iterations", "Integer Math.012", "Value"), )),
            "Group.023": ("GeometryNodeGroup", (202.72, -806.11), "Frame.011", (("Geometry", "Group.032", "Geometry"), ("Iterations", "Integer Math.013", "Value"), )),
            "Group.024": ("GeometryNodeGroup", (202.72, -958.47), "Frame.011", (("Geometry", "Group.031", "Geometry"), ("Iterations", "Integer Math.014", "Value"), )),
            "Group.025": ("GeometryNodeGroup", (202.72, -1109.1), "Frame.011", (("Geometry", "Group.030", "Geometry"), ("Iterations", "Integer Math.015", "Value"), )),
            "Group.028": ("GeometryNodeGroup", (454.23, -111.28), "Frame.007", (("Geometry", "Realize Instances.001", "Geometry"), ("Iterations", "Integer Math.001", "Value"), )),
            "Group.029": ("GeometryNodeGroup", (624.86, -127.39), "Frame.007", (("Geometry", "Group.028", "Geometry"), )),
            "Group.030": ("GeometryNodeGroup", (126.73, -191.26), None, (("Object", "Group Input", "Target 8"), ("Segment", "Group Input", "Segment 8"), )),
            "Group.031": ("GeometryNodeGroup", (126.73, -24.57), None, (("Object", "Group Input", "Target 7"), ("Segment", "Group Input", "Segment 7"), )),
            "Group.032": ("GeometryNodeGroup", (126.73, 143.16), None, (("Object", "Group Input", "Target 6"), ("Segment", "Group Input", "Segment 6"), )),
            "Group.033": ("GeometryNodeGroup", (126.73, 313.52), None, (("Object", "Group Input", "Target 5"), ("Segment", "Group Input", "Segment 5"), )),
            "Group.034": ("GeometryNodeGroup", (126.73, 483.88), None, (("Object", "Group Input", "Target 4"), ("Segment", "Group Input", "Segment 4"), )),
            "Group.035": ("GeometryNodeGroup", (126.73, 654.24), None, (("Object", "Group Input", "Target 3"), ("Segment", "Group Input", "Segment 3"), )),
            "Group.036": ("GeometryNodeGroup", (126.73, 824.59), None, (("Object", "Group Input", "Target 2"), ("Segment", "Group Input", "Segment 2"), )),
            "Group.037": ("GeometryNodeGroup", (126.73, 994.95), None, (("Object", "Group Input", "Target 1"), ("Segment", "Group Input", "Segment 1"), )),
            "Group.038": ("GeometryNodeGroup", (5423.21, 88.51), None, (("All", "Reroute.006", "Output"), ("Geom", "Set Shade Smooth", "Mesh"), )),
            "Group.039": ("GeometryNodeGroup", (916.89, -41.51), "Frame.006", (("Segment", "Reroute.019", "Output"), ("Wires", "Group.019", "Prepared Wires"), )),
            "Group.040": ("GeometryNodeGroup", (4707.51, 91.97), None, (("Geometry", "Reroute.008", "Output"), ("U Count", "Reroute.003", "Output"), ("U Parameter", "Sample Index.011", "Value"), ("V Count", "Reroute.011", "Output"), ("V Parameter", "Sample Index.009", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (276.05, -485.82), "Frame.004", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (2579.86, 110.67), None, (("0", "Sample Index", "Value"), ("1", "Sample Index.001", "Value"), ("2", "Sample Index.002", "Value"), ("3", "Sample Index.003", "Value"), ("4", "Sample Index.005", "Value"), ("5", "Sample Index.006", "Value"), ("6", "Sample Index.007", "Value"), ("7", "Sample Index.008", "Value"), ("Index", "Reroute.020", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1442.12, -79.13), "Frame.002", (("1", "Math.017", "Value"), ("2", "Math.018", "Value"), ("3", "Math.019", "Value"), ("4", "Math.020", "Value"), ("5", "Math.021", "Value"), ("6", "Math.022", "Value"), ("Index", "Integer Math.016", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (1821.44, -322.53), "Frame.002", ()),
            "Index.002": ("GeometryNodeInputIndex", (286.84, -586.76), "Frame.004", ()),
            "Index.006": ("GeometryNodeInputIndex", (1075.3, -73.28), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (30.21, -161.47), "Frame", (("Value", "Group.033", "P Count"), ("Value#1", "Group.032", "P Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (242.42, -198.65), "Frame.007", (("Value", "Attribute Statistic", "Max"), ("Value#1", "For Each Geometry Element Input.001", "Degree"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (30.43, -135.71), "Frame.011", (("Value", "Integer Math.008", "Value"), ("Value#1", "Group.037", "P Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (30.21, -40.07), "Frame", (("Value", "Group.037", "P Count"), ("Value#1", "Group.036", "P Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (191.92, -101.8), "Frame", (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (30.21, -100.77), "Frame", (("Value", "Group.035", "P Count"), ("Value#1", "Group.034", "P Count"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.21, -222.17), "Frame", (("Value", "Group.031", "P Count"), ("Value#1", "Group.030", "P Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (191.92, -162.5), "Frame", (("Value", "Integer Math", "Value"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (355.68, -130.26), "Frame", (("Value", "Integer Math.004", "Value"), ("Value#1", "Integer Math.007", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (30.43, -269.51), "Frame.011", (("Value", "Integer Math.008", "Value"), ("Value#1", "Group.036", "P Count"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (30.43, -424.89), "Frame.011", (("Value", "Integer Math.008", "Value"), ("Value#1", "Group.035", "P Count"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (30.43, -580.27), "Frame.011", (("Value", "Integer Math.008", "Value"), ("Value#1", "Group.034", "P Count"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (30.43, -735.65), "Frame.011", (("Value", "Integer Math.008", "Value"), ("Value#1", "Group.033", "P Count"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (30.43, -891.03), "Frame.011", (("Value", "Integer Math.008", "Value"), ("Value#1", "Group.032", "P Count"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (30.43, -1046.42), "Frame.011", (("Value", "Integer Math.008", "Value"), ("Value#1", "Group.031", "P Count"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (30.43, -1200.89), "Frame.011", (("Value", "Integer Math.008", "Value"), ("Value#1", "Group.030", "P Count"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (1243.4, -36.48), "Frame.002", (("Value", "Index.006", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Is Face Smooth": ("GeometryNodeInputShadeSmooth", (29.92, -391.28), "Frame.004", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5704.01, -46.54), None, (("Geometry", "Group.038", "Geom"), ("Geometry", "Separate Geometry", "Selection"), )),
            "Math.011": ("ShaderNodeMath", (30.43, -40.08), "Frame.012", (("Value", "Vector Math", "Value"), ("Value#1", "Vector Math.008", "Value"), )),
            "Math.012": ("ShaderNodeMath", (30.43, -78.29), "Frame.012", (("Value", "Vector Math.003", "Value"), ("Value#1", "Vector Math.010", "Value"), )),
            "Math.013": ("ShaderNodeMath", (30.43, -116.5), "Frame.012", (("Value", "Vector Math.011", "Value"), ("Value#1", "Vector Math.012", "Value"), )),
            "Math.014": ("ShaderNodeMath", (30.43, -192.93), "Frame.012", (("Value", "Math.013", "Value"), ("Value#1", "Vector Math.013", "Value"), )),
            "Math.015": ("ShaderNodeMath", (30.43, -154.72), "Frame.012", (("Value", "Math.011", "Value"), ("Value#1", "Math.012", "Value"), )),
            "Math.016": ("ShaderNodeMath", (30.43, -231.14), "Frame.012", (("Value", "Math.015", "Value"), ("Value#1", "Math.014", "Value"), )),
            "Math.017": ("ShaderNodeMath", (1240.43, -201.48), "Frame.002", (("Value", "Vector Math", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.018": ("ShaderNodeMath", (1240.43, -235.9), "Frame.002", (("Value", "Vector Math.008", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.019": ("ShaderNodeMath", (1240.43, -270.32), "Frame.002", (("Value", "Vector Math.003", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.020": ("ShaderNodeMath", (1240.43, -304.74), "Frame.002", (("Value", "Vector Math.010", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.021": ("ShaderNodeMath", (1240.43, -339.16), "Frame.002", (("Value", "Vector Math.011", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Math.022": ("ShaderNodeMath", (1240.43, -373.58), "Frame.002", (("Value", "Vector Math.012", "Value"), ("Value#1", "Math.016", "Value"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (5032.03, 30.81), None, (("Chordal", "Group.040", "Geometry"), ("Even", "Group", "Geometry"), ("Menu", "Reroute.005", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (5080.75, -277.53), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (38.12, -697.29), "Frame.009", ()),
            "Position.003": ("GeometryNodeInputPosition", (742.83, -248.11), "Frame.007", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (403.66, -65.89), "Frame.006", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (239.57, -30.65), "Frame.007", (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (1658.49, -460.97), None, (("Input", "Integer Math.008", "Value"), )),
            "Reroute.001": ("NodeReroute", (1653.04, -496.64), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.002": ("NodeReroute", (2126.35, -157.44), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.003": ("NodeReroute", (4495.24, -255.95), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (1654.48, 1066.94), None, (("Input", "Switch.015", "Output"), )),
            "Reroute.005": ("NodeReroute", (4953.84, -189.13), None, (("Input", "Group Input", "Method"), )),
            "Reroute.006": ("NodeReroute", (5192.12, -158.0), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.007": ("NodeReroute", (35.21, -370.98), "Frame.005", (("Input", "Sample Index.008", "Value"), )),
            "Reroute.008": ("NodeReroute", (4048.48, 47.62), None, (("Input", "Set Position", "Geometry"), )),
            "Reroute.009": ("NodeReroute", (259.27, -921.08), "Frame.001", (("Input", "Group.037", "Is Target Present"), )),
            "Reroute.010": ("NodeReroute", (311.74, -891.19), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.011": ("NodeReroute", (4502.81, -279.6), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.012": ("NodeReroute", (589.27, -921.08), "Frame.001", (("Input", "Group.032", "Is Target Present"), )),
            "Reroute.013": ("NodeReroute", (721.27, -921.08), "Frame.001", (("Input", "Group.030", "Is Target Present"), )),
            "Reroute.014": ("NodeReroute", (325.27, -921.08), "Frame.001", (("Input", "Group.036", "Is Target Present"), )),
            "Reroute.015": ("NodeReroute", (523.27, -921.08), "Frame.001", (("Input", "Group.033", "Is Target Present"), )),
            "Reroute.016": ("NodeReroute", (4039.35, -38.81), None, (("Input", "Separate XYZ", "X"), )),
            "Reroute.017": ("NodeReroute", (655.27, -921.08), "Frame.001", (("Input", "Group.031", "Is Target Present"), )),
            "Reroute.018": ("NodeReroute", (1785.51, -261.83), "Frame.002", (("Input", "Reroute.008", "Output"), )),
            "Reroute.019": ("NodeReroute", (763.87, -1735.31), None, ()),
            "Reroute.020": ("NodeReroute", (2033.42, -739.57), None, (("Input", "Group.002", "Index V"), )),
            "Reroute.021": ("NodeReroute", (2016.86, -727.55), None, (("Input", "Group.002", "Index U"), )),
            "Reroute.024": ("NodeReroute", (457.27, -921.08), "Frame.001", (("Input", "Group.034", "Is Target Present"), )),
            "Reroute.025": ("NodeReroute", (391.27, -921.08), "Frame.001", (("Input", "Group.035", "Is Target Present"), )),
            "Reroute.026": ("NodeReroute", (35.21, -282.76), "Frame.005", (("Input", "Sample Index.006", "Value"), )),
            "Reroute.028": ("NodeReroute", (35.21, -326.87), "Frame.005", (("Input", "Sample Index.007", "Value"), )),
            "Reroute.032": ("NodeReroute", (35.21, -150.43), "Frame.005", (("Input", "Sample Index.002", "Value"), )),
            "Reroute.038": ("NodeReroute", (35.21, -106.33), "Frame.005", (("Input", "Sample Index.001", "Value"), )),
            "Reroute.042": ("NodeReroute", (35.21, -62.22), "Frame.005", (("Input", "Sample Index", "Value"), )),
            "Reroute.043": ("NodeReroute", (35.21, -238.65), "Frame.005", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.044": ("NodeReroute", (35.21, -194.54), "Frame.005", (("Input", "Sample Index.003", "Value"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (448.75, -30.05), "Frame.004", (("Shade Smooth", "Sample Index.004", "Value"), ("U Count", "Reroute", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (30.01, -45.34), "Frame.009", (("Geometry", "Group.005", "Geometry"), ("Index", "Reroute.002", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (30.01, -125.04), "Frame.009", (("Geometry", "Group.008", "Geometry"), ("Index", "Reroute.002", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (30.01, -204.74), "Frame.009", (("Geometry", "Group.010", "Geometry"), ("Index", "Reroute.002", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (30.01, -284.44), "Frame.009", (("Geometry", "Group.011", "Geometry"), ("Index", "Reroute.002", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (231.25, -184.62), "Frame.004", (("Geometry", "Reroute.010", "Output"), ("Value", "Is Face Smooth", "Smooth"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (30.01, -364.14), "Frame.009", (("Geometry", "Group.016", "Geometry"), ("Index", "Reroute.002", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (30.01, -443.84), "Frame.009", (("Geometry", "Group.017", "Geometry"), ("Index", "Reroute.002", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (30.01, -523.54), "Frame.009", (("Geometry", "Group.020", "Geometry"), ("Index", "Reroute.002", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (30.01, -603.24), "Frame.009", (("Geometry", "Group.021", "Geometry"), ("Index", "Reroute.002", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (1821.44, -279.85), "Frame.002", (("Geometry", "Reroute.018", "Output"), ("Index", "Index.001", "Index"), ("Value", "Accumulate Field", "Leading"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (920.29, -80.94), "Frame.007", (("Geometry", "Group.029", "Geometry"), ("Index", "Group.002", "Index V"), ("Value", "Position.003", "Position"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (1821.44, -224.62), "Frame.002", (("Geometry", "Reroute.018", "Output"), ("Index", "Index.001", "Index"), ("Value", "Reroute.016", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (5253.32, -204.97), None, (("Geometry", "Reroute.006", "Output"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (631.3, -539.16), "Frame.004", (("Vector", "Group.003", "UV Map"), )),
            "Set Position": ("GeometryNodeSetPosition", (3542.6, 91.04), None, (("Geometry", "SP - Grid Mesh", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (5200.82, 54.27), None, (("Mesh", "Menu Switch.001", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (305.89, -79.98), "Frame.005", (("False", "Reroute.038", "Output"), ("Switch", "Compare.007", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (305.89, -125.66), "Frame.005", (("False", "Reroute.032", "Output"), ("Switch", "Compare.008", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (305.89, -171.34), "Frame.005", (("False", "Reroute.044", "Output"), ("Switch", "Compare.009", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (305.89, -217.03), "Frame.005", (("False", "Reroute.043", "Output"), ("Switch", "Compare.010", "Result"), )),
            "Switch.004": ("GeometryNodeSwitch", (30.22, -29.97), "Frame.001", (("Switch", "Reroute.009", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (194.03, -138.89), "Frame.001", (("False", "Switch.004", "Output"), ("Switch", "Reroute.014", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (357.83, -247.8), "Frame.001", (("False", "Switch.005", "Output"), ("Switch", "Reroute.025", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (521.64, -356.72), "Frame.001", (("False", "Switch.006", "Output"), ("Switch", "Reroute.024", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (305.89, -262.71), "Frame.005", (("False", "Reroute.026", "Output"), ("Switch", "Compare.011", "Result"), )),
            "Switch.009": ("GeometryNodeSwitch", (305.89, -308.39), "Frame.005", (("False", "Reroute.028", "Output"), ("Switch", "Compare.012", "Result"), )),
            "Switch.012": ("GeometryNodeSwitch", (685.45, -465.63), "Frame.001", (("False", "Switch.007", "Output"), ("Switch", "Reroute.015", "Output"), )),
            "Switch.013": ("GeometryNodeSwitch", (849.26, -574.55), "Frame.001", (("False", "Switch.012", "Output"), ("Switch", "Reroute.012", "Output"), )),
            "Switch.014": ("GeometryNodeSwitch", (1013.06, -683.46), "Frame.001", (("False", "Switch.013", "Output"), ("Switch", "Reroute.017", "Output"), )),
            "Switch.015": ("GeometryNodeSwitch", (1176.87, -792.38), "Frame.001", (("False", "Switch.014", "Output"), ("Switch", "Reroute.013", "Output"), )),
            "Switch.016": ("GeometryNodeSwitch", (5972.02, -18.63), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Reroute.006", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (196.93, -39.84), "Frame.008", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.23, -39.8), "Frame.008", (("Vector", "Reroute.042", "Output"), ("Vector#1", "Reroute.038", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (524.67, -172.88), "Frame.005", (("Vector", "Switch.001", "Output"), ("Vector#1", "Reroute.044", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (693.77, -174.58), "Frame.005", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (527.07, -261.48), "Frame.005", (("Vector", "Switch.003", "Output"), ("Vector#1", "Reroute.026", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (527.07, -350.55), "Frame.005", (("Vector", "Switch.009", "Output"), ("Vector#1", "Reroute.007", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (527.07, -216.95), "Frame.005", (("Vector", "Switch.002", "Output"), ("Vector#1", "Reroute.043", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (527.07, -306.01), "Frame.005", (("Vector", "Switch.008", "Output"), ("Vector#1", "Reroute.028", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (693.77, -130.9), "Frame.005", (("Vector", "Vector Math.009", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (527.07, -128.06), "Frame.005", (("Vector", "Switch", "Output"), ("Vector#1", "Reroute.032", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (693.77, -218.98), "Frame.005", (("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (693.77, -261.01), "Frame.005", (("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (693.77, -305.42), "Frame.005", (("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (693.77, -349.83), "Frame.005", (("Vector", "Vector Math.005", "Vector"), )),
        }