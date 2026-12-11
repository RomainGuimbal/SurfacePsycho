from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPNURBSPatchContinuitiesIntern import SPNURBSPatchContinuitiesIntern
from nodebpy_lib.SPPatchTangentToBezierSegment import SPPatchTangentToBezierSegment
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPRebuildSegmentOfBezierPatchTrim3DSpace import SPRebuildSegmentOfBezierPatchTrim3DSpace
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.attribute_utils.SPHasTrimFromMeshed import SPHasTrimFromMeshed
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType


class SPPrepareForConnectIntern(CustomGeometryGroup):
    _name = "SP - Prepare for Connect [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_prepare_and_connect_bezier_patch_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        self = tree.inputs.geometry("Self")
        target_transform = tree.inputs.matrix("Target Transform")
        target = tree.inputs.geometry("Target")
        target_segment = tree.inputs.integer("Target Segment", 0)
        self_side = tree.inputs.integer("Self Side", 0, min_value=-3, max_value=3, structure_type="SINGLE", force_non_field=True)
        invert = tree.inputs.boolean("Invert", True, structure_type="SINGLE", force_non_field=True)
        continuity_level = tree.inputs.integer("Continuity Level", 0, structure_type="SINGLE", force_non_field=True)
        tension = tree.inputs.float("Tension", 0.5, min_value=-10_000.0, max_value=10_000.0)
        ignore_trim_contour = tree.inputs.boolean("Ignore Trim Contour", False, structure_type="SINGLE", force_non_field=True)
        keep_a_free_row = tree.inputs.boolean("Keep a Free Row", False)
        influence = tree.inputs.float("Influence", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_end_1 = tree.inputs.float("Portion end 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_end_2 = tree.inputs.float("Portion end 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        input = tree.inputs.boolean("Input", False)
        offset_parallel = tree.inputs.float("Offset Parallel", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        flip_tangent = tree.inputs.boolean("Flip Tangent", False, structure_type="SINGLE", force_non_field=True)
        angle = tree.inputs.float("Angle", 0.0, subtype="ANGLE")
        target_rotation = tree.inputs.rotation("Target Rotation", (0.0, 0.0, 0.0), hide_value=True)
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=g.Reroute(input=flip_tangent).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=target_segment).props(width=19.0)
        reroute_2 = g.Reroute(input=self).props(width=19.0)
        with g.Frame("Prepare Self"):
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_2}).props(width=254.48)
            switch = g.Switch.integer(self_side % 2, sp_retrieve_grid_size.o.u_count, sp_retrieve_grid_size.o.v_count)
        reroute_3 = g.Reroute(input=target).props(width=19.0)
        with g.Frame("For flat and curves"):
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            with g.Frame("Orient"):
                named_attribute = g.NamedAttribute.vector("planar_orient").props(width=196.25)
                reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
                sample_index = g.SampleIndex.point.boolean(reroute_5, named_attribute.o.exists).props(hide=True)
                reroute_6 = g.Reroute(input=sample_index.o.value).props(width=19.0)
                switch_1 = sample_index.o.value.switch.vector((0.0, 0.0, 1.0), g.SampleIndex.point.vector(reroute_5, named_attribute.o.attribute).props(hide=True))
                reroute_7 = g.Reroute(input=switch_1.rotate(target_rotation)).props(width=19.0)
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": reroute_4}).props(width=295.62)
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=reroute_1).props(width=227.86)
        reroute_8 = g.Reroute(input=g.Reroute(input=offset_parallel).props(width=19.0).o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=g.Reroute(input=sp_rebuild_contour_control_geom.o.prepared_wires).props(width=19.0).o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=continuity_level).props(width=19.0)
        reroute_11 = g.Reroute(input=g.Reroute(input=portion_end_2).props(width=19.0).o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=g.Reroute(input=portion_end_1).props(width=19.0).o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=g.Reroute(input=keep_a_free_row).props(width=19.0).o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        sp_object_type = SPObjectType(**{"Object Geometry": reroute_14}).props(width=234.75)
        compare = g.Compare.integer.equal(sp_object_type, 6)
        boolean_math = g.Compare.integer.equal(sp_object_type, 5).o.result | compare
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": target_transform, "Meshed Patch": reroute_14}).props(width=280.06)
        reroute_15 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        sp_rebuild_segment_of_bezier_patch_trim_3d_space = SPRebuildSegmentOfBezierPatchTrim3DSpace(**{"Meshed Bezier patch": reroute_15}, Segment=reroute_1, **{"Grid Info": sp_rebuild_patch_control_geom.o.geom_info}).props(width=305.01)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        with g.Frame():
            domain_size = (reroute_16 >> g.DomainSize()).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            boolean_math_1 = ((domain_size.o.point_count > 0).props(hide=True) & g.Compare.integer.equal(sp_object_type, 14).props(hide=True)).props(hide=True)
            _warning = g.Warning(show=compare, message="NURBS not supported yet").props(width=305.06, mute=True)
            _warning_1 = g.Warning(show=boolean_math_1, message="Target is not an SP object").props(width=305.06)
        boolean_math_2 = (~g.Reroute(input=ignore_trim_contour).props(width=19.0).o.output).props(width=100.0, hide=True)
        boolean_math_3 = (SPHasTrimFromMeshed(**{"Meshed Geom": reroute_14}).props(width=234.75).o.has_trim & boolean_math_2).props(width=100.0, hide=True)
        with g.Frame("Clamp unsupported continuity levels"):
            reroute_17 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            boolean_math_4 = (g.Compare.integer.less_equal(0, 1).props(hide=True).o.result & boolean_math_3).props(hide=True)
            reroute_18 = g.Reroute(input=boolean_math_4.switch.integer(reroute_17).props(width=100.0, hide=True)).props(width=19.0)
            _warning_2 = g.Warning.warning((boolean_math_4 & reroute_17).props(width=100.0, hide=True), "Only G0 Continuity can be achieved here").props(width=203.96)
        reroute_19 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
        grid = separate_bundle.items.geometry("Grid", structure_type="")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        with g.Frame():
            reroute_20 = g.Reroute(input=boolean_math_3).props(width=19.0)
            switch_2 = reroute_20.o.output.switch.geometry(sp_rebuild_patch_control_geom, grid.output).props(hide=True)
            switch_3 = reroute_20.o.output.switch.integer(u_count.output).props(hide=True)
            switch_4 = reroute_20.o.output.switch.integer(v_count.output).props(hide=True)
            switch_5 = reroute_20.o.output.switch.integer(reroute_19).props(hide=True)
        with g.Frame("For natural flow"):
            boolean_math_5 = ((~reroute_20.o.output).props(width=100.0, hide=True) & g.BooleanMath.l_or(reroute_19.o.output % 2).props(label="To convert", width=100.0)).props(width=100.0, hide=True)
        with g.Frame():
            reroute_21 = g.Reroute(input=boolean_math).props(width=19.0)
            switch_6 = reroute_21.o.output.switch.geometry(true=switch_2)
            switch_7 = reroute_21.o.output.switch.integer(true=switch_3)
            switch_8 = reroute_21.o.output.switch.integer(true=switch_4)
            switch_9 = reroute_21.o.output.switch.integer(true=switch_5)
            switch_10 = reroute_21.o.output.switch.boolean(true=boolean_math_5)
        switch_11 = g.Compare.integer.equal(0, 2).props(width=100.0, hide=True).o.result.switch.geometry(sp_rebuild_segment_of_bezier_patch_trim_3d_space, sp_isolate_segment_from_flat_list.o.segment).props(width=100.0, hide=True)
        _sp_patch_tangent_to_bezier_segment = SPPatchTangentToBezierSegment(**{"Target Geometry": switch_11, "Flip Tangent": reroute, "Self Count": switch, "Continuity Level": reroute_18, "Angle Bias": g.Reroute(input=g.Reroute(input=angle).props(width=19.0).o.output).props(width=19.0), "Prolongate if Straight": g.Reroute(input=g.Reroute(input=input).props(width=19.0).o.output).props(width=19.0)}, Wires=reroute_9, **{"Index in curve": sp_isolate_segment_from_flat_list.o.point_indices_in_curve}, Oriented=reroute_6, **{"Orient Normal": reroute_7}).props(width=295.32)
        (
            SPNURBSPatchContinuitiesIntern(Geometry=g.Reroute(input=reroute_2.o.output).props(width=19.0), Target=switch_6, **{"Target U Count": switch_7, "Target V Count": switch_8, "Target Side": switch_9, "Self Side": g.Reroute(input=self_side).props(width=19.0)}, Invert=g.Reroute(input=invert).props(width=19.0), **{"Continuity Level": reroute_18}, Tension=g.Reroute(input=g.Reroute(input=tension).props(width=19.0).o.output).props(width=19.0), **{"Keep a Free Row": reroute_13, "Switch U and V": switch_10}, Influence=g.Reroute(input=g.Reroute(input=influence).props(width=19.0).o.output).props(width=19.0), **{"Portion end 1": reroute_12, "Portion end 2": reroute_11, "Offset Parallel": reroute_8}).props(width=315.99)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (30.36, -83.12), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Boolean Math.006", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (191.67, -56.56), "Frame.003", (("Boolean", "Integer Math.010", "Value"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (305.34, -116.71), "Frame.003", (("Boolean", "Boolean Math.004", "Boolean"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (200.01, -85.75), "Frame.001", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Reroute.046", "Output"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (314.2, -70.57), "Frame.003", (("Boolean", "Reroute.014", "Output"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (42.76, -132.6), "Frame.002", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (-1195.67, 919.71), None, (("Boolean", "Group.010", "Has Trim"), ("Boolean#1", "Boolean Math.007", "Boolean"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (-1326.8, 913.38), None, (("Boolean", "Reroute.047", "Output"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (-744.78, 1599.1), None, (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Compare": ("FunctionNodeCompare", (33.56, -43.41), "Frame.001", ()),
            "Compare.002": ("FunctionNodeCompare", (-492.07, 689.2), None, ()),
            "Compare.004": ("FunctionNodeCompare", (47.69, -93.88), "Frame.002", (("A", "Domain Size", "Point Count"), )),
            "Compare.005": ("FunctionNodeCompare", (-961.79, 1540.01), None, (("A", "Group.006", "Type"), )),
            "Compare.006": ("FunctionNodeCompare", (-958.27, 1697.87), None, (("A", "Group.006", "Type"), )),
            "Compare.007": ("FunctionNodeCompare", (30.36, -175.3), "Frame.002", (("A", "Group.006", "Type"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (51.39, -54.37), "Frame.002", (("Geometry", "Reroute.026", "Output"), )),
            "Frame.001": ("NodeFrame", (-1128.71, 521.03), None, ()),
            "Frame.002": ("NodeFrame", (642.18, 1711.26), None, ()),
            "Frame.003": ("NodeFrame", (394.41, -148.73), None, ()),
            "Frame.004": ("NodeFrame", (1001.25, 673.2), None, ()),
            "Frame.005": ("NodeFrame", (52.57, 688.52), None, ()),
            "Frame.006": ("NodeFrame", (30.18, -343.59), "Frame.007", ()),
            "Frame.007": ("NodeFrame", (-1693.06, -35.96), None, ()),
            "Frame.009": ("NodeFrame", (-1582.94, 1413.04), None, ()),
            "Group Input": ("NodeGroupInput", (-2610.25, 355.69), None, ()),
            "Group Output": ("NodeGroupOutput", (2379.04, 493.23), None, (("Output", "Group.008", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (182.24, -113.09), "Frame.009", (("Mesh Grid", "Reroute.019", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-339.21, 93.66), None, (("Angle Bias", "Reroute.024", "Output"), ("Continuity Level", "Reroute.050", "Output"), ("Flip Tangent", "Reroute.009", "Output"), ("Index in curve", "Group.019", "Point Indices in Curve"), ("Orient Normal", "Reroute.023", "Output"), ("Oriented", "Reroute.022", "Output"), ("Prolongate if Straight", "Reroute.017", "Output"), ("Self Count", "Switch.001", "Output"), ("Target Geometry", "Switch.004", "Output"), ("Wires", "Reroute.030", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (-1383.89, 1620.56), None, (("Object Geometry", "Reroute.044", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (-1676.26, 887.99), None, (("Meshed Patch", "Reroute.044", "Output"), ("Object Transform", "Group Input", "Target Transform"), )),
            "Group.008": ("GeometryNodeGroup", (1504.48, 497.39), None, (("Continuity Level", "Reroute.050", "Output"), ("Geometry", "Reroute.029", "Output"), ("Influence", "Reroute.041", "Output"), ("Invert", "Reroute.035", "Output"), ("Keep a Free Row", "Reroute.043", "Output"), ("Offset Parallel", "Reroute.028", "Output"), ("Portion end 1", "Reroute.042", "Output"), ("Portion end 2", "Reroute.040", "Output"), ("Self Side", "Reroute.038", "Output"), ("Switch U and V", "Switch.012", "Output"), ("Target", "Switch.008", "Output"), ("Target Side", "Switch.011", "Output"), ("Target U Count", "Switch.009", "Output"), ("Target V Count", "Switch.010", "Output"), ("Tension", "Reroute.032", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (311.21, -35.79), "Frame.007", (("Target meshed Curve", "Reroute.027", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-1632.33, 1008.35), None, (("Meshed Geom", "Reroute.044", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (-858.03, 722.35), None, (("Grid Info", "Group.007", "Geom Info"), ("Meshed Bezier patch", "Reroute.045", "Output"), ("Segment", "Reroute.012", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (718.35, -54.59), "Frame.007", (("Segment", "Reroute.012", "Output"), ("Wires", "Group.009", "Prepared Wires"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (29.96, -38.73), "Frame.009", (("Value", "Group Input", "Self Side"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (30.11, -35.97), "Frame.003", (("Value", "Reroute.049", "Output"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (30.19, -66.11), "Frame.006", ()),
            "Reroute": ("NodeReroute", (-1169.33, 39.99), None, (("Input", "Group Input", "Flip Tangent"), )),
            "Reroute.001": ("NodeReroute", (35.21, -35.21), "Frame.004", (("Input", "Boolean Math.008", "Boolean"), )),
            "Reroute.003": ("NodeReroute", (-1167.24, 61.01), None, (("Input", "Group Input", "Offset Parallel"), )),
            "Reroute.009": ("NodeReroute", (-550.54, 50.27), None, (("Input", "Reroute", "Output"), )),
            "Reroute.012": ("NodeReroute", (-1144.62, 293.4), None, (("Input", "Group Input", "Target Segment"), )),
            "Reroute.014": ("NodeReroute", (35.21, -35.21), "Frame.005", (("Input", "Boolean Math.006", "Boolean"), )),
            "Reroute.015": ("NodeReroute", (-1009.43, 0.32), None, (("Input", "Group.009", "Prepared Wires"), )),
            "Reroute.016": ("NodeReroute", (-1171.41, 18.97), None, (("Input", "Group Input", "Angle"), )),
            "Reroute.017": ("NodeReroute", (-546.41, 91.9), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.018": ("NodeReroute", (232.16, -66.49), "Frame.006", (("Input", "Reroute.027", "Output"), )),
            "Reroute.019": ("NodeReroute", (-1717.28, 1158.24), None, (("Input", "Group Input", "Self"), )),
            "Reroute.020": ("NodeReroute", (-1917.35, 310.09), None, (("Input", "Group Input", "Target"), )),
            "Reroute.022": ("NodeReroute", (866.17, -99.49), "Frame.006", (("Input", "Sample Index.001", "Value"), )),
            "Reroute.023": ("NodeReroute", (872.75, -116.51), "Frame.006", (("Input", "Rotate Vector.002", "Vector"), )),
            "Reroute.024": ("NodeReroute", (-552.61, 29.45), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.025": ("NodeReroute", (-1165.15, 82.03), None, (("Input", "Group Input", "Input"), )),
            "Reroute.026": ("NodeReroute", (-887.75, 893.94), None, (("Input", "Reroute.045", "Output"), )),
            "Reroute.027": ("NodeReroute", (149.03, -189.79), "Frame.007", (("Input", "Reroute.020", "Output"), )),
            "Reroute.028": ("NodeReroute", (-548.48, 71.08), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.029": ("NodeReroute", (1207.4, 1154.45), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.030": ("NodeReroute", (-554.68, 8.64), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.031": ("NodeReroute", (-1153.38, 206.5), None, (("Input", "Group Input", "Tension"), )),
            "Reroute.032": ("NodeReroute", (-534.15, 215.26), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.033": ("NodeReroute", (-1160.97, 124.07), None, (("Input", "Group Input", "Portion end 1"), )),
            "Reroute.034": ("NodeReroute", (-1158.89, 145.09), None, (("Input", "Group Input", "Influence"), )),
            "Reroute.035": ("NodeReroute", (-1149.2, 248.54), None, (("Input", "Group Input", "Invert"), )),
            "Reroute.036": ("NodeReroute", (-1163.06, 103.05), None, (("Input", "Group Input", "Portion end 2"), )),
            "Reroute.037": ("NodeReroute", (-1156.8, 166.11), None, (("Input", "Group Input", "Keep a Free Row"), )),
            "Reroute.038": ("NodeReroute", (-1147.12, 269.56), None, (("Input", "Group Input", "Self Side"), )),
            "Reroute.039": ("NodeReroute", (-1151.29, 227.52), None, (("Input", "Group Input", "Continuity Level"), )),
            "Reroute.040": ("NodeReroute", (-544.34, 112.71), None, (("Input", "Reroute.036", "Output"), )),
            "Reroute.041": ("NodeReroute", (-540.21, 154.34), None, (("Input", "Reroute.034", "Output"), )),
            "Reroute.042": ("NodeReroute", (-542.27, 133.53), None, (("Input", "Reroute.033", "Output"), )),
            "Reroute.043": ("NodeReroute", (-538.14, 175.16), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.044": ("NodeReroute", (-1714.85, 894.21), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.045": ("NodeReroute", (-884.3, 630.93), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.046": ("NodeReroute", (170.78, -134.75), "Frame.001", (("Input", "Reroute.039", "Output"), )),
            "Reroute.047": ("NodeReroute", (-1400.89, 189.7), None, (("Input", "Group Input", "Ignore Trim Contour"), )),
            "Reroute.049": ("NodeReroute", (-77.47, 307.85), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.050": ("NodeReroute", (550.87, -86.66), "Frame.001", (("Input", "Switch.005", "Output"), )),
            "Rotate Vector.002": ("FunctionNodeRotateVector", (651.68, -84.91), "Frame.006", (("Rotation", "Group Input", "Target Rotation"), ("Vector", "Switch.006", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (286.76, -120.01), "Frame.006", (("Geometry", "Reroute.018", "Output"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (276.23, -169.08), "Frame.006", (("Geometry", "Reroute.018", "Output"), ("Value", "Named Attribute.002", "Exists"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1125.93, 741.89), None, (("Bundle", "Group.007", "Geom Info"), )),
            "Switch": ("GeometryNodeSwitch", (74.8, -51.37), "Frame.005", (("False", "Group.007", "Control Grid"), ("Switch", "Reroute.014", "Output"), ("True", "Separate Bundle", "Grid"), )),
            "Switch.001": ("GeometryNodeSwitch", (482.03, -36.03), "Frame.009", (("False", "Group.003", "U Count"), ("Switch", "Integer Math.006", "Value"), ("True", "Group.003", "V Count"), )),
            "Switch.002": ("GeometryNodeSwitch", (71.36, -85.94), "Frame.005", (("False", "Separate Bundle", "U Count"), ("Switch", "Reroute.014", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (67.93, -120.51), "Frame.005", (("False", "Separate Bundle", "V Count"), ("Switch", "Reroute.014", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (-495.13, 652.0), None, (("False", "Group.018", "Segment CP"), ("Switch", "Compare.002", "Result"), ("True", "Group.019", "Segment"), )),
            "Switch.005": ("GeometryNodeSwitch", (204.57, -44.84), "Frame.001", (("False", "Reroute.046", "Output"), ("Switch", "Boolean Math", "Boolean"), )),
            "Switch.006": ("GeometryNodeSwitch", (487.36, -36.0), "Frame.006", (("Switch", "Sample Index.001", "Value"), ("True", "Sample Index", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (62.9, -161.06), "Frame.005", (("False", "Reroute.049", "Output"), ("Switch", "Reroute.014", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (58.75, -33.2), "Frame.004", (("Switch", "Reroute.001", "Output"), ("True", "Switch", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (53.67, -191.18), "Frame.004", (("Switch", "Reroute.001", "Output"), ("True", "Switch.002", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (54.33, -354.07), "Frame.004", (("Switch", "Reroute.001", "Output"), ("True", "Switch.003", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (54.33, -513.01), "Frame.004", (("Switch", "Reroute.001", "Output"), ("True", "Switch.007", "Output"), )),
            "Switch.012": ("GeometryNodeSwitch", (51.69, -669.97), "Frame.004", (("Switch", "Reroute.001", "Output"), ("True", "Boolean Math.002", "Boolean"), )),
            "Warning": ("GeometryNodeWarning", (216.66, -381.19), "Frame.002", (("Show", "Compare.005", "Result"), )),
            "Warning.001": ("GeometryNodeWarning", (203.87, -253.69), "Frame.002", (("Show", "Boolean Math.005", "Boolean"), )),
            "Warning.002": ("GeometryNodeWarning", (334.67, -73.58), "Frame.001", (("Show", "Boolean Math.003", "Boolean"), )),
        }