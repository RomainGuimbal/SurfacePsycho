from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTORebuild3DSegmentNEW import PROTORebuild3DSegmentNEW
from nodebpy_lib.SPContinuityCase import SPContinuityCase
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPIsolateControlGridSide import SPIsolateControlGridSide
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPNearestCurveOnBezierPatchIntern import SPNearestCurveOnBezierPatchIntern
from nodebpy_lib.SPNearestPointOnBezierPatch import SPNearestPointOnBezierPatch
from nodebpy_lib.SPPatchTangentToBezierSegment import SPPatchTangentToBezierSegment
from nodebpy_lib.SPRaiseDegreeBezierPatchIntern import SPRaiseDegreeBezierPatchIntern
from nodebpy_lib.SPRebuild3DSegment import SPRebuild3DSegment
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPReverseSegment import SPReverseSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection
from nodebpy_lib.SPUVSpacePatchTangentToSegment import SPUVSpacePatchTangentToSegment
from nodebpy_lib.SPUVSpaceViewer import SPUVSpaceViewer
from nodebpy_lib.SPWireOrientation import SPWireOrientation
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.SPRetrieveFlatPatchOrientation import SPRetrieveFlatPatchOrientation
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.attribute_utils.SPHasTrimFromMeshed import SPHasTrimFromMeshed
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class PROTOPrepareTargetGeomfdsfff(CustomGeometryGroup):
    _name = "PROTO Prepare Target Geomfdsfff"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        continuity_level = tree.inputs.integer("Continuity Level", 0)
        debug_tension = tree.inputs.float("Debug tension", 0.0, structure_type="SINGLE", force_non_field=True)
        meshed_target = tree.inputs.geometry("Meshed Target")
        target_segment = tree.inputs.integer("Target Segment", 0)
        target_rotation = tree.inputs.rotation("Target rotation", (0.0, 0.0, 0.0), structure_type="SINGLE", force_non_field=True)
        direction_method = tree.inputs.integer("Direction Method", 0)
        angle = tree.inputs.float("Angle", 0.0, subtype="ANGLE")
        angle_bias = tree.inputs.float("Angle Bias", 0.0, subtype="ANGLE")
        interpolation_method = tree.inputs.integer("Interpolation Method", 0, min_value=0, max_value=2, structure_type="SINGLE", force_non_field=True)
        tension_bias = tree.inputs.float("Tension Bias", 0.0, subtype="FACTOR")
        additional_samples = tree.inputs.integer("Additional Samples", 0, min_value=0)
        ignore_trim_contour = tree.inputs.boolean("Ignore Trim Contour", False, structure_type="SINGLE", force_non_field=True)
        prolongate_if_straight = tree.inputs.boolean("Prolongate If Straight", False)
        flip_tangent = tree.inputs.boolean("Flip Tangent", False, structure_type="SINGLE", force_non_field=True)
        input = tree.inputs.geometry("Input")
        value = tree.inputs.integer("Value", 0)
        object_transform = tree.inputs.matrix("Object Transform")
        target_geom_info = tree.outputs.bundle("Target Geom Info")
        target_segment_1 = tree.outputs.integer("Target Segment")
        segment = tree.outputs.geometry("Segment")
        flipped_normal = tree.outputs.boolean("Flipped Normal")
        switch_u_and_v = tree.outputs.boolean("Switch U and V")
        skip = tree.outputs.boolean("Skip")

        reroute = g.Reroute(input=target_segment).props(label="Target Segment", width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=value).props(width=19.0)
        reroute_3 = g.Reroute(input=input).props(width=19.0)
        with g.Frame("Prepare Self"):
            integer_math = reroute_2.o.output % 2
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_3}).props(width=160.0)
            switch = g.Switch.integer(integer_math, sp_retrieve_grid_size.o.u_count, sp_retrieve_grid_size.o.v_count).props(width=100.0, hide=True)
            reroute_4 = g.Reroute(input=switch.o.output).props(label="Self U count", width=19.0)
        reroute_5 = g.Reroute(input=meshed_target).props(width=19.0)
        with g.Frame():
            reroute_6 = g.Reroute(input=meshed_target).props(width=19.0)
            sp_object_type = SPObjectType(**{"Object Geometry": reroute_6}).props(width=234.75)
            with g.Frame("Errors"):
                reroute_7 = g.Reroute(input=sp_object_type.o.type).props(width=19.0)
                compare = g.Compare.integer.equal(reroute_7, SPObjectTypeID(**{"Object Type": "Nurbs Surface"})).props(hide=True)
                compare_1 = g.Compare.integer.equal(SPObjectTypeID(**{"Object Type": "Other"}), reroute_7).props(hide=True)
                domain_size = (g.Reroute(input=reroute_5.o.output).props(width=19.0) >> g.DomainSize()).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                warning = g.Warning(show=((domain_size.o.point_count > 0).props(hide=True) & compare_1).props(hide=True), message="Target is not an SP object").props(width=180.0)
                boolean_math = (warning.o.show | g.Warning(show=compare, message="NURBS not supported yet").props(width=180.0)).props(width=100.0, hide=True)
            reroute_8 = g.Reroute(input=sp_object_type.o.type).props(width=19.0)
            reroute_9 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=ignore_trim_contour).props(width=19.0)
            with g.Frame("Consider Trim"):
                boolean_math_1 = g.BooleanMath.subtract(SPHasTrimFromMeshed(**{"Meshed Geom": reroute_6}).props(width=200.0), reroute_10).props(width=100.0, hide=True)
            sp_continuity_case = SPContinuityCase(**{"Object Type": sp_object_type, "Consider Trim": boolean_math_1}, A=g.Reroute(input=additional_samples).props(width=19.0), _named_links=[("Input", g.Reroute(input=continuity_level).props(width=19.0)), ("Input", g.Reroute(input=tension_bias).props(width=19.0))]).props(width=196.18)
        reroute_11 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=sp_continuity_case.o.target_type).props(width=19.0)
        reroute_13 = g.Reroute(input=sp_continuity_case.o.continuity_type).props(width=19.0)
        with g.Frame("U or V"):
            with g.Frame("U or V for natural flow"):
                boolean_math_2 = g.BooleanMath.subtract((reroute_9.o.output % 2).props(hide=True), boolean_math_1).props(width=100.0, hide=True)
            index_switch = g.IndexSwitch.boolean(reroute_12, (False, g.IndexSwitch.boolean(reroute_13, (False, boolean_math_2, False)), False))
            _reroute_14 = g.Reroute().props(label=" 0: Direct target", width=19.0)
            _reroute_15 = g.Reroute().props(label="1: UV Aligned target", width=19.0)
            _reroute_16 = g.Reroute().props(label="2: Interpolated target", width=19.0)
            _reroute_17 = g.Reroute().props(label=" 0: G0", width=19.0)
            _reroute_18 = g.Reroute().props(label="1: Gn", width=19.0)
            _reroute_19 = g.Reroute().props(label="2: Gn biased", width=19.0)
        reroute_20 = g.Reroute(input=target_rotation).props(width=19.0)
        g.Reroute(input=index_switch.o.output).props(width=19.0) >> switch_u_and_v
        reroute_21 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        with g.Frame("Flat Patch"):
            compare_2 = g.Compare.integer.equal(reroute_11, SPObjectTypeID().props(width=160.0)).props(hide=True)
            sp_retrieve_flatpatch_orientation = SPRetrieveFlatPatchOrientation(Meshed=reroute_21, **{"Object rotation": reroute_20}).props(width=259.73)
        reroute_22 = g.Reroute(input=sp_retrieve_flatpatch_orientation.o.oriented).props(width=19.0)
        reroute_23 = g.Reroute(input=sp_retrieve_flatpatch_orientation.o.normal).props(width=19.0)
        reroute_24 = g.Reroute(input=compare_2.o.result).props(width=19.0)
        reroute_25 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        with g.Frame("Effective Target Segment"):
            reroute_27 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_28 = g.Reroute(input=reroute_25.o.output).props(width=19.0)
            index_switch_1 = g.IndexSwitch.integer(g.Reroute(input=reroute_26.o.output).props(width=19.0), (g.IndexSwitch.integer(reroute_28, (reroute_27, 2, 0)), g.IndexSwitch.integer(reroute_28, (reroute_27, reroute_27, 0)), 0))
        g.Reroute(input=index_switch_1.o.output).props(width=19.0) >> target_segment_1
        reroute_29 = g.Reroute(input=reroute_25.o.output).props(width=19.0)
        reroute_30 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
        reroute_31 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        with g.Frame("Target Segment"):
            reroute_32 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_33 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_transform, "Meshed Patch": reroute_33}).props(width=220.0)
            with g.Frame("No trim"):
                reroute_34 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
                boolean_math_3 = g.BooleanMath.l_not((reroute_34.o.output % 2).props(hide=True)).props(hide=True)
                _reroute_35 = g.Reroute().props(width=19.0)
                _reroute_36 = g.Reroute().props(width=19.0)
                separate_bundle = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
                grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
                separate_bundle.items.integer("Degree U", structure_type="SINGLE")
                separate_bundle.items.integer("Degree V", structure_type="SINGLE")
                u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
                v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
                separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
                separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
                separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
                separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
                sp_isolate_control_grid_side = SPIsolateControlGridSide(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output}, Side=reroute_34).props(width=295.0)
                sp_grid_mesh = SPGridMesh(**{"U Count": u_count.output, "V Count": v_count.output, "Shade Smooth": False}).props(width=145.3, hide=True)
                sp_isolate_control_grid_side_1 = SPIsolateControlGridSide(**{"Control Grid": sp_grid_mesh, "U Count": u_count.output, "V Count": v_count.output}, Side=reroute_34).props(width=295.0)
                switch_1 = boolean_math_3.o.boolean.switch.geometry(sp_isolate_control_grid_side, SPSwitchCurveDirection(Geometry=sp_isolate_control_grid_side).props(width=295.0))
                switch_2 = boolean_math_3.o.boolean.switch.geometry(sp_isolate_control_grid_side_1, SPSwitchCurveDirection(Geometry=sp_isolate_control_grid_side_1).props(width=295.0))
            reroute_37 = g.Reroute(input=g.Reroute(input=sp_rebuild_patch_control_geom.o.geom_info).props(width=19.0).o.output).props(width=19.0)
            reroute_38 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            reroute_39 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            with g.Frame():
                compare_3 = g.Compare.integer.equal(reroute_38, 0)
                reroute_40 = g.Reroute(input=reroute_39.o.output).props(width=19.0)
                index_switch_2 = g.IndexSwitch.boolean(reroute_38, (g.IndexSwitch.boolean(reroute_40, (False, False, False)), g.IndexSwitch.boolean(reroute_40, (False, False, False)), g.IndexSwitch.boolean(reroute_40, (True, True, True))))
                switch_3 = compare_3.o.result.switch.string("IsClamped_trim_contour", "IsClamped").props(width=271.27)
                sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": reroute_33, "Keep Position Global": index_switch_2, "Degree Name": compare_3.o.result.switch.string("Contour Degree", "Degree").props(width=201.09), "IsClamped Name": switch_3}).props(width=220.0)
            reroute_41 = g.Reroute(input=sp_rebuild_contour_control_geom.o.prepared_wires).props(width=19.0)
            with g.Frame("UV or direct"):
                reroute_42 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
                sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=reroute_42, Segment=reroute_32).props(width=235.02)
                with g.Frame("Reverse wires for correct normals"):
                    reroute_43 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
                    switch_4 = g.Reroute(input=reroute_24.o.output).props(width=19.0).o.output.switch.vector((0.0, 0.0, 1.0), reroute_43)
                    for_each = g.ForEachGeometryElementZone.instance(geometry=reroute_42)
                    output = for_each.items.vector(switch_4, "Output")
                    isreversed = for_each.main_items.boolean(name="IsReversed")
                    sp_wire_orientation = SPWireOrientation(**{"Wire CP": g.RealizeInstances(for_each.input.o.element)}, Normal=output.output).props(width=160.0)
                    boolean_math_4 = g.BooleanMath.equal(g.Compare.integer.equal(for_each.index, 0), sp_wire_orientation).props(hide=True)
                    boolean_math_4 >> isreversed.input
                    sample_index = (
                        for_each.output
                        >> g.SampleIndex.instance.boolean(value=isreversed.output, index=sp_isolate_segment_from_flat_list.o.wire_of_segment)
                    )
                reroute_44 = g.Reroute(input=sp_isolate_segment_from_flat_list.o.point_indices_in_curve).props(width=19.0)
                reroute_45 = g.Reroute(input=sp_isolate_segment_from_flat_list.o.segment).props(width=19.0)
                sp_reverse_segment = SPReverseSegment(Segment=reroute_45, **{"Segment Info": sp_isolate_segment_from_flat_list.o.segment_info}).props(width=160.0, hide=True)
                switch_5 = sample_index.o.value.switch.geometry(reroute_45, sp_reverse_segment)
            reroute_46 = g.Reroute(input=reroute_44.o.output).props(width=19.0)
            reroute_47 = g.Reroute(input=g.RealizeInstances(reroute_41).props(hide=True).o.geometry).props(label="For prolongate straight", width=19.0)
            reroute_48 = g.Reroute(input=reroute_47.o.output).props(width=19.0)
            _join_geometry = g.JoinGeometry((SPUVSpaceViewer(Enable=True).props(width=160.0), switch_2))
            with g.Frame("3D"):
                reroute_49 = g.Reroute(input=switch_5).props(width=19.0)
                sp_rebuild_3d_segment = SPRebuild3DSegment(**{"UV Segment": reroute_49, "Segment Info": SPSegmentInfo(**{"Segment CP": reroute_49, "Segment Count": 0}).props(width=196.53), "Grid Info": reroute_37}).props(width=297.48)
            with g.Frame():
                reroute_50 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
                _reroute_51 = g.Reroute().props(label=" 0: Direct target", width=19.0)
                _reroute_52 = g.Reroute().props(label="1: UV Aligned target", width=19.0)
                _reroute_53 = g.Reroute().props(label="2: Interpolated target", width=19.0)
                _reroute_54 = g.Reroute().props(label=" 0: G0", width=19.0)
                _reroute_55 = g.Reroute().props(label="1: Gn", width=19.0)
                _reroute_56 = g.Reroute().props(label="2: Gn biased", width=19.0)
                reroute_57 = g.Reroute(input=switch_5).props(width=19.0)
                index_switch_3 = g.IndexSwitch.geometry(g.Reroute(input=reroute_31.o.output).props(width=19.0), (g.Reroute(input=reroute_57.o.output).props(width=19.0), g.IndexSwitch.geometry(reroute_50, (switch_1, None, switch_2)), g.IndexSwitch.geometry(reroute_50, (sp_rebuild_3d_segment, reroute_57, reroute_57))))
        (
            g.Reroute(input=sp_rebuild_patch_control_geom.o.flipped_normal).props(width=19.0, hide=True)
            >> flipped_normal
        )
        reroute_58 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
        reroute_59 = g.Reroute(input=reroute_58.o.output).props(width=19.0)
        with g.Frame("Target patch"):
            reroute_60 = g.Reroute(input=prolongate_if_straight).props(width=19.0)
            reroute_61 = g.Reroute(input=additional_samples).props(width=19.0)
            reroute_62 = g.Reroute(input=angle_bias).props(width=19.0)
            reroute_63 = g.Reroute(input=flip_tangent).props(width=19.0)
            reroute_64 = g.Reroute(input=continuity_level).props(width=19.0)
            reroute_65 = g.Reroute(input=debug_tension).props(width=19.0)
            reroute_66 = g.Reroute(input=g.Reroute(input=angle).props(width=19.0).o.output).props(width=19.0)
            reroute_67 = g.Reroute(input=g.Reroute(input=direction_method).props(width=19.0).o.output).props(width=19.0)
            reroute_68 = g.Reroute(input=g.Reroute(input=interpolation_method).props(width=19.0).o.output).props(width=19.0)
            reroute_69 = g.Reroute(input=g.Reroute(input=tension_bias).props(width=19.0).o.output).props(width=19.0)
            reroute_70 = g.Reroute(input=g.Reroute(input=reroute_23.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_71 = g.Reroute(input=g.Reroute(input=reroute_24.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_72 = g.Reroute(input=g.Reroute(input=reroute_37.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_73 = g.Reroute(input=reroute_72.o.output).props(width=19.0)
            with g.Frame("Natural Grid"):
                reroute_74 = g.Reroute(input=g.Reroute(input=reroute_73.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_75 = g.Reroute(input=g.Reroute(input=reroute_22.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_76 = g.Reroute(input=reroute_64.o.output).props(width=19.0)
            reroute_77 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            _sp_wire_orientation_1 = SPWireOrientation().props(width=160.0)
            reroute_78 = g.Reroute(input=reroute_46.o.output).props(width=19.0)
            reroute_79 = g.Reroute(input=reroute_48.o.output).props(width=19.0)
            reroute_80 = g.Reroute(input=index_switch_3.o.output).props(width=19.0)
            with g.Frame("Interpolated target"):
                _proto_rebuild_3d_segment_new = PROTORebuild3DSegmentNEW().props(width=274.49)
                _sp_rebuild_3d_segment_1 = SPRebuild3DSegment().props(width=274.49)
                _sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform().props(width=240.0)
                reroute_81 = g.Reroute(input=reroute_72.o.output).props(width=19.0)
                reroute_82 = g.Reroute(input=sp_retrieve_grid_size.o.v_count).props(width=19.0)
                reroute_83 = g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)
                _sp_nearest_curve_on_bezier_patch_intern = SPNearestCurveOnBezierPatchIntern().props(width=260.0)
                separate_bundle_1 = g.SeparateBundle(reroute_81)
                grid_1 = separate_bundle_1.items.geometry("Grid", structure_type="SINGLE")
                separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
                separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
                u_count_1 = separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
                v_count_1 = separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
                separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
                separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
                separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
                separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
                _sp_nearest_point_on_bezier_patch = SPNearestPointOnBezierPatch(**{"Control Grid": grid_1.output, "U Count": u_count_1.output, "V Count": v_count_1.output}).props(width=558.74)
                separate_bundle_2 = g.SeparateBundle(reroute_81)
                separate_bundle_2.items.geometry("Grid", structure_type="SINGLE")
                separate_bundle_2.items.integer("Degree U", structure_type="SINGLE")
                separate_bundle_2.items.integer("Degree V", structure_type="SINGLE")
                u_count_2 = separate_bundle_2.items.integer("U Count", structure_type="SINGLE")
                v_count_2 = separate_bundle_2.items.integer("V Count", structure_type="SINGLE")
                separate_bundle_2.items.boolean("Clamped U", structure_type="SINGLE")
                separate_bundle_2.items.boolean("Clamped V", structure_type="SINGLE")
                separate_bundle_2.items.boolean("Cyclic U", structure_type="SINGLE")
                separate_bundle_2.items.boolean("Cyclic V", structure_type="SINGLE")
                reroute_84 = g.Reroute(input=reroute_80.o.output).props(width=19.0)
                sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute_84})
                separate_bundle_3 = g.SeparateBundle(sp_segment_info)
                separate_bundle_3.items.string("Type", structure_type="SINGLE")
                separate_bundle_3.items.integer("Segment Type", structure_type="SINGLE")
                separate_bundle_3.items.integer("Point Count", structure_type="SINGLE")
                degree = separate_bundle_3.items.integer("Degree", structure_type="SINGLE")
                separate_bundle_3.items.integer("Resolution", structure_type="SINGLE")
                separate_bundle_3.items.geometry("Knot Support", structure_type="SINGLE")
                separate_bundle_3.items.float("Knot", structure_type="FIELD")
                separate_bundle_3.items.float("Unique Knot", structure_type="FIELD")
                separate_bundle_3.items.integer("Multiplicity", structure_type="FIELD")
                separate_bundle_3.items.integer("Compact Knot Length", structure_type="SINGLE")
                separate_bundle_3.items.matrix("Scaled Basis", structure_type="SINGLE")
                separate_bundle_3.items.float("Min Parameter", structure_type="SINGLE")
                separate_bundle_3.items.float("Max Parameter", structure_type="SINGLE")
                separate_bundle_3.items.boolean("Rational", structure_type="SINGLE")
                separate_bundle_3.items.boolean("Clamped", structure_type="SINGLE")
                separate_bundle_3.items.boolean("Cyclic", structure_type="SINGLE")
                with g.Frame("degree = mp + np"):
                    reroute_85 = g.Reroute(input=degree.output).props(width=19.0)
                    integer_math_1 = (reroute_85.o.output * (u_count_2.output - 1).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                    integer_math_2 = (reroute_85.o.output * (v_count_2.output - 1).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                    integer_math_3 = (integer_math_1 + integer_math_2).props(width=100.0, hide=True)
                switch_6 = g.Compare.integer.equal(reroute_58, 1).o.result.switch.integer(integer_math_3, degree.output)
                integer_math_4 = ((switch_6 + 1).props(width=100.0, hide=True) + reroute_61).props(width=100.0, hide=True)
                sp_uv_space_patch_tangent_to_segment = SPUVSpacePatchTangentToSegment(**{"UV Segment CP": reroute_84, "Segment Info": sp_segment_info}, Tension=reroute_65, Angle=reroute_66, **{"Direction Method": reroute_67, "U Count": integer_math_4, "Continuity Level": g.Reroute(input=reroute_76.o.output).props(width=19.0), "Tension Bias": reroute_69, "Interpolation Method": reroute_68}).props(width=260.0)
                sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": grid_1.output, "U Count": u_count_1.output, "V Count": v_count_1.output, "UV Space Geometry": sp_uv_space_patch_tangent_to_segment}).props(width=224.88, hide=True)
                _sp_evaluate_bezier_patch_loop_1 = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_77, "U Count": reroute_83, "V Count": reroute_82, "UV Space Geometry": SPGridMesh(**{"U Count": integer_math_4, "V Count": reroute_64}).props(width=224.88)}).props(width=224.88)
                separate_bundle_4 = g.SeparateBundle(sp_uv_space_patch_tangent_to_segment.o.geom_info)
                separate_bundle_4.items.geometry("Grid", structure_type="SINGLE")
                degree_u = separate_bundle_4.items.integer("Degree U", structure_type="SINGLE")
                degree_v = separate_bundle_4.items.integer("Degree V", structure_type="SINGLE")
                u_count_3 = separate_bundle_4.items.integer("U Count", structure_type="SINGLE")
                v_count_3 = separate_bundle_4.items.integer("V Count", structure_type="SINGLE")
                clamped_u = separate_bundle_4.items.boolean("Clamped U", structure_type="SINGLE")
                clamped_v = separate_bundle_4.items.boolean("Clamped V", structure_type="SINGLE")
                cyclic_u = separate_bundle_4.items.boolean("Cyclic U", structure_type="SINGLE")
                cyclic_v = separate_bundle_4.items.boolean("Cyclic V", structure_type="SINGLE")
                sp_interpolate_bezier_patch_uniform_1 = SPInterpolateBezierPatchUniform(Geometry=sp_evaluate_bezier_patch_loop, **{"U Count": u_count_3.output, "V Count": v_count_3.output}).props(width=246.18, hide=True)
                combine_bundle = g.CombineBundle()
                combine_bundle.items.geometry(sp_interpolate_bezier_patch_uniform_1, "Grid")
                combine_bundle.items.integer(degree_u.output, "Degree U")
                combine_bundle.items.integer(degree_v.output, "Degree V")
                combine_bundle.items.integer(u_count_3.output, "U Count")
                combine_bundle.items.integer(v_count_3.output, "V Count")
                combine_bundle.items.boolean(clamped_u.output, "Clamped U")
                combine_bundle.items.boolean(clamped_v.output, "Clamped V")
                combine_bundle.items.boolean(cyclic_u.output, "Cyclic U")
                combine_bundle.items.boolean(cyclic_v.output, "Cyclic V")
                _sp_raise_degree_bezier_patch_intern = SPRaiseDegreeBezierPatchIntern(Geometry=reroute_77, **{"U Count": reroute_83, "V Count": reroute_82, "U|V": integer_math}, Iterations=(reroute_4.o.output - 1).props(hide=True) - degree.output).props(width=274.49)
            reroute_86 = g.Reroute(input=reroute_80.o.output).props(width=19.0)
            reroute_87 = g.Reroute(input=reroute_86.o.output).props(width=19.0)
            with g.Frame("Simple segment target"):
                domain_size_1 = g.DomainSize(reroute_87).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                combine_bundle_1 = g.CombineBundle()
                combine_bundle_1.items.geometry(reroute_87, "Grid")
                combine_bundle_1.items.integer(domain_size_1.o.point_count - 1, "Degree U")
                combine_bundle_1.items.integer(name="Degree V")
                combine_bundle_1.items.integer(domain_size_1.o.point_count, "U Count")
                combine_bundle_1.items.integer(1, "V Count")
                combine_bundle_1.items.boolean(True, "Clamped U")
                combine_bundle_1.items.boolean(True, "Clamped V")
                combine_bundle_1.items.boolean(name="Cyclic U")
                combine_bundle_1.items.boolean(name="Cyclic V")
            reroute_88 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            with g.Frame("Grid tangent to segment"):
                reroute_89 = g.Reroute(input=g.Reroute(input=reroute_60.o.output).props(width=19.0).o.output).props(width=19.0)
                reroute_90 = g.Reroute(input=g.Reroute(input=reroute_63.o.output).props(width=19.0).o.output).props(width=19.0)
                reroute_91 = g.Reroute(input=g.Reroute(input=reroute_88.o.output).props(width=19.0).o.output).props(width=19.0)
                sp_patch_tangent_to_bezier_segment = SPPatchTangentToBezierSegment(**{"Target Geometry": reroute_86, "Flip Tangent": reroute_90, "Self Count": reroute_91, "Continuity Level": reroute_76, "Angle Bias": reroute_62, "Prolongate if Straight": reroute_89}, Wires=g.Reroute(input=reroute_79.o.output).props(width=19.0), **{"Index in curve": g.Reroute(input=reroute_78.o.output).props(width=19.0), "Is Flat Patch": reroute_71}, Oriented=reroute_75, **{"Orient Normal": reroute_70}).props(width=295.32)
            with g.Frame():
                reroute_92 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
                _reroute_93 = g.Reroute().props(label=" 0: Direct target", width=19.0)
                _reroute_94 = g.Reroute().props(label="1: UV Aligned target", width=19.0)
                _reroute_95 = g.Reroute().props(label="2: Interpolated target", width=19.0)
                _reroute_96 = g.Reroute().props(label=" 0: G0", width=19.0)
                _reroute_97 = g.Reroute().props(label="1: Gn", width=19.0)
                _reroute_98 = g.Reroute().props(label="2: Gn biased", width=19.0)
                reroute_99 = g.Reroute(input=combine_bundle_1.o.bundle).props(width=19.0)
                reroute_100 = g.Reroute(input=combine_bundle.o.bundle).props(width=19.0)
                index_switch_4 = g.IndexSwitch.bundle(reroute_92, (reroute_99, g.Reroute(input=reroute_74.o.output).props(width=19.0), reroute_100))
                index_switch_5 = g.IndexSwitch.bundle(reroute_92, (reroute_99, g.Reroute(input=sp_patch_tangent_to_bezier_segment.o.geom_info).props(width=19.0), reroute_100))
                (
                    g.IndexSwitch.bundle(reroute_59, (index_switch_5, index_switch_4, g.IndexSwitch.bundle(reroute_92, (reroute_99, reroute_100, reroute_100))))
                    >> target_geom_info
                )
        with g.Frame():
            reroute_101 = g.Reroute(input=reroute_74.o.output).props(width=19.0)
            reroute_102 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
            _reroute_103 = g.Reroute().props(label=" 0: Direct target", width=19.0)
            _reroute_104 = g.Reroute().props(label="1: UV Aligned target", width=19.0)
            _reroute_105 = g.Reroute().props(label="2: Interpolated target", width=19.0)
            _reroute_106 = g.Reroute().props(label=" 0: G0", width=19.0)
            _reroute_107 = g.Reroute().props(label="1: Gn", width=19.0)
            _reroute_108 = g.Reroute().props(label="2: Gn biased", width=19.0)
            _reroute_109 = g.Reroute(input=combine_bundle_1.o.bundle).props(width=19.0)
            reroute_110 = g.Reroute(input=combine_bundle.o.bundle).props(width=19.0)
            reroute_111 = g.Reroute(input=sp_patch_tangent_to_bezier_segment.o.geom_info).props(width=19.0)
            _index_switch_6 = g.IndexSwitch.bundle(reroute_59, (g.IndexSwitch.bundle(reroute_102, (reroute_111, reroute_111, reroute_110)), g.IndexSwitch.bundle(reroute_102, (reroute_101, reroute_101, reroute_110)), g.IndexSwitch.bundle(reroute_102, (reroute_110, reroute_110, reroute_110))))
        _reroute_112 = g.Reroute().props(label=" 0: Direct target", width=19.0)
        _reroute_113 = g.Reroute().props(label="1: UV Aligned target", width=19.0)
        _reroute_114 = g.Reroute().props(label="2: Interpolated target", width=19.0)
        _reroute_115 = g.Reroute().props(label=" 0: G0", width=19.0)
        _reroute_116 = g.Reroute().props(label="1: Gn", width=19.0)
        _reroute_117 = g.Reroute().props(label="2: Gn biased", width=19.0)
        _extrude_mesh = g.ExtrudeMesh.vertices(reroute_42, offset=reroute_43)
        g.Reroute(input=index_switch_3.o.output).props(width=19.0) >> segment
        _viewer = g.Viewer()
        g.Reroute(input=boolean_math).props(width=19.0) >> skip

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (858.89, -52.86), "Frame.009", (("Boolean", "Integer Math", "Value"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (798.37, -137.29), "Frame.021", (("Boolean", "Compare", "Result"), ("Boolean#1", "SP - Wire Orientation.002", "IsReversed"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (45.63, -79.51), "Frame.005", (("Boolean", "Integer Math.010", "Value"), ("Boolean#1", "Boolean Math.006", "Boolean"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (262.64, -67.66), "Frame.011", (("Boolean", "Group.007", "Has Trim"), ("Boolean#1", "Reroute.048", "Output"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (208.74, -123.26), "Frame.002", (("Boolean", "Compare.009", "Result"), ("Boolean#1", "Compare.010", "Result"), )),
            "Boolean Math.012": ("FunctionNodeBooleanMath", (584.24, -97.06), "Frame.002", (("Boolean", "Warning.001", "Show"), ("Boolean#1", "Warning", "Show"), )),
            "Combine Bundle": ("NodeCombineBundle", (1985.28, -80.35), "Frame.007", (("Clamped U", "Separate Bundle.002", "Clamped U"), ("Clamped V", "Separate Bundle.002", "Clamped V"), ("Cyclic U", "Separate Bundle.002", "Cyclic U"), ("Cyclic V", "Separate Bundle.002", "Cyclic V"), ("Degree U", "Separate Bundle.002", "Degree U"), ("Degree V", "Separate Bundle.002", "Degree V"), ("Grid", "Group.014", "Geometry"), ("U Count", "Separate Bundle.002", "U Count"), ("V Count", "Separate Bundle.002", "V Count"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (398.1, -35.91), "Frame", (("Degree U", "Integer Math.001", "Value"), ("Grid", "Reroute.017", "Output"), ("U Count", "Domain Size.001", "Point Count"), )),
            "Compare": ("FunctionNodeCompare", (455.38, -36.24), "Frame.021", (("A", "For Each Geometry Element Input", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (72.08, -683.96), "Frame.003", (("A", "Reroute.097", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (155.67, -36.1), "Frame.007", (("A", "Reroute.043", "Output"), )),
            "Compare.006": ("FunctionNodeCompare", (314.96, -52.77), "Frame.006", (("A", "Reroute.007", "Output"), ("B", "Group.011", "ID"), )),
            "Compare.008": ("FunctionNodeCompare", (211.15, -236.13), "Frame.002", (("A", "Reroute.026", "Output"), ("B", "Group.020", "ID"), )),
            "Compare.009": ("FunctionNodeCompare", (208.74, -87.93), "Frame.002", (("A", "Domain Size", "Point Count"), )),
            "Compare.010": ("FunctionNodeCompare", (207.16, -158.3), "Frame.002", (("A", "Group.015", "ID"), ("B", "Reroute.026", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (208.74, -51.86), "Frame.002", (("Geometry", "Reroute.020", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (30.42, -127.58), "Frame", (("Geometry", "Reroute.017", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (424.16, -1545.13), None, (("Mesh", "Reroute.016", "Output"), ("Offset", "Reroute.074", "Output"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (292.36, -121.98), "Frame.021", (("Geometry", "Reroute.016", "Output"), ("Output", "Switch.006", "Output"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (958.8, -116.98), "Frame.021", (("IsReversed", "Boolean Math.001", "Boolean"), )),
            "Frame": ("NodeFrame", (1230.49, -36.04), "Frame.014", ()),
            "Frame.001": ("NodeFrame", (998.97, -388.09), "Frame.014", ()),
            "Frame.002": ("NodeFrame", (391.04, -498.14), "Frame.015", ()),
            "Frame.003": ("NodeFrame", (30.18, -443.58), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-672.14, 202.7), None, ()),
            "Frame.005": ("NodeFrame", (30.18, -126.74), "Frame.020", ()),
            "Frame.006": ("NodeFrame", (-436.76, 947.15), None, ()),
            "Frame.007": ("NodeFrame", (223.93, -1155.21), "Frame.014", ()),
            "Frame.008": ("NodeFrame", (1028.92, -1043.39), "Frame.014", ()),
            "Frame.009": ("NodeFrame", (1358.79, -106.31), "Frame.004", ()),
            "Frame.010": ("NodeFrame", (2934.62, -36.04), "Frame.004", ()),
            "Frame.011": ("NodeFrame", (84.51, -210.14), "Frame.015", ()),
            "Frame.012": ("NodeFrame", (3069.0, 160.98), None, ()),
            "Frame.013": ("NodeFrame", (2524.47, -133.48), "Frame.014", ()),
            "Frame.014": ("NodeFrame", (3553.8, 951.42), None, ()),
            "Frame.015": ("NodeFrame", (-2053.39, 1569.71), None, ()),
            "Frame.016": ("NodeFrame", (342.68, -560.28), "Frame.007", ()),
            "Frame.017": ("NodeFrame", (1663.39, 1878.92), None, ()),
            "Frame.018": ("NodeFrame", (2327.53, -870.78), "Frame.004", ()),
            "Frame.019": ("NodeFrame", (884.22, -889.31), "Frame.004", ()),
            "Frame.020": ("NodeFrame", (-670.76, 1474.45), None, ()),
            "Frame.021": ("NodeFrame", (30.18, -324.53), "Frame.019", ()),
            "Frame.022": ("NodeFrame", (6677.13, 830.12), None, ()),
            "Group": ("GeometryNodeGroup", (661.07, -30.28), "Frame.015", (("A", "Reroute.005", "Output"), ("Consider Trim", "Boolean Math.006", "Boolean"), ("Input", "Reroute.002", "Output"), ("Input#1", "Reroute.004", "Output"), ("Object Type", "Group.013", "Type"), )),
            "Group Input": ("NodeGroupInput", (-2674.76, 666.7), None, ()),
            "Group Output": ("NodeGroupOutput", (7105.53, 1193.43), None, (("Flipped Normal", "Reroute.072", "Output"), ("Segment", "Reroute.083", "Output"), ("Skip", "Reroute.037", "Output"), ("Switch U and V", "Reroute.064", "Output"), ("Target Geom Info", "Index Switch.008", "Output"), ("Target Segment", "Reroute.068", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (588.76, -816.43), "Frame.007", (("Geometry", "Reroute.148", "Output"), ("Iterations", "Integer Math.003", "Value"), ("U Count", "Reroute.147", "Output"), ("U|V", "Integer Math.008", "Value"), ("V Count", "Reroute.146", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (204.11, -94.82), "Frame.006", (("Meshed", "Reroute.066", "Output"), ("Object rotation", "Reroute.059", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1076.12, -245.17), "Frame.007", (("Angle", "Reroute.086", "Output"), ("Continuity Level", "Reroute.098", "Output"), ("Direction Method", "Reroute.087", "Output"), ("Interpolation Method", "Reroute.088", "Output"), ("Segment Info", "SP - Isolate Segment from Flat List.003", "Segment Info"), ("Tension", "Reroute.085", "Output"), ("Tension Bias", "Reroute.089", "Output"), ("U Count", "Integer Math.012", "Value"), ("UV Segment CP", "Reroute.051", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (537.68, -35.97), "Frame.001", (("Angle Bias", "Reroute.033", "Output"), ("Continuity Level", "Reroute.104", "Output"), ("Flip Tangent", "Reroute.109", "Output"), ("Index in curve", "Reroute.078", "Output"), ("Is Flat Patch", "Reroute.082", "Output"), ("Orient Normal", "Reroute.065", "Output"), ("Oriented", "Reroute.101", "Output"), ("Prolongate if Straight", "Reroute.102", "Output"), ("Self Count", "Reroute.061", "Output"), ("Target Geometry", "Reroute.073", "Output"), ("Wires", "Reroute.079", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (30.15, -170.85), "Frame.012", (("Mesh Grid", "Reroute.042", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1458.75, -596.84), "Frame.007", (("Control Grid", "Separate Bundle.003", "Grid"), ("U Count", "Separate Bundle.003", "U Count"), ("V Count", "Separate Bundle.003", "V Count"), )),
            "Group.007": ("GeometryNodeGroup", (30.12, -36.3), "Frame.011", (("Meshed Geom", "Reroute.015", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (1055.12, -1146.66), "Frame.007", ()),
            "Group.009": ("GeometryNodeGroup", (1400.47, -157.84), "Frame.007", (("Control Grid", "Separate Bundle.003", "Grid"), ("U Count", "Separate Bundle.003", "U Count"), ("UV Space Geometry", "Group.003", "Grid"), ("V Count", "Separate Bundle.003", "V Count"), )),
            "Group.010": ("GeometryNodeGroup", (628.21, -1150.6), "Frame.007", (("Control Grid", "Reroute.148", "Output"), ("U Count", "Reroute.147", "Output"), ("UV Space Geometry", "Group.016", "Mesh"), ("V Count", "Reroute.146", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (30.19, -36.26), "Frame.006", ()),
            "Group.012": ("GeometryNodeGroup", (573.05, -109.03), "Frame.004", (("Meshed Patch", "Reroute.027", "Output"), ("Object Transform", "Group Input", "Object Transform"), )),
            "Group.013": ("GeometryNodeGroup", (86.27, -63.66), "Frame.015", (("Object Geometry", "Reroute.015", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (1702.81, -125.43), "Frame.007", (("Geometry", "Group.009", "Geometry"), ("U Count", "Separate Bundle.002", "U Count"), ("V Count", "Separate Bundle.002", "V Count"), )),
            "Group.015": ("GeometryNodeGroup", (34.91, -88.52), "Frame.002", ()),
            "Group.016": ("GeometryNodeGroup", (899.71, -690.47), "Frame.007", (("U Count", "Integer Math.012", "Value"), ("V Count", "Reroute.039", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (1402.06, -1007.85), "Frame.007", ()),
            "Group.018": ("GeometryNodeGroup", (54.41, -153.83), "Frame.018", (("Segment CP", "Reroute.100", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (374.74, -104.19), "Frame.019", (("Segment", "Reroute.006", "Output"), ("Wires", "Reroute.016", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (30.22, -227.96), "Frame.002", ()),
            "Group.025": ("GeometryNodeGroup", (293.9, -36.0), "Frame.018", (("Grid Info", "Reroute.045", "Output"), ("Segment Info", "Group.018", "Segment Info"), ("UV Segment", "Reroute.100", "Output"), )),
            "Group.027": ("GeometryNodeGroup", (1080.39, -681.46), "Frame.007", ()),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (125.41, -129.66), "Frame.017", (("0", "Reroute.011", "Output"), ("Index", "Reroute.008", "Output"), )),
            "Index Switch.005": ("GeometryNodeIndexSwitch", (353.42, -36.22), "Frame.017", (("0", "Index Switch.004", "Output"), ("1", "Index Switch.006", "Output"), ("Index", "Reroute.009", "Output"), )),
            "Index Switch.006": ("GeometryNodeIndexSwitch", (125.41, -324.88), "Frame.017", (("0", "Reroute.011", "Output"), ("1", "Reroute.011", "Output"), ("Index", "Reroute.008", "Output"), )),
            "Index Switch.008": ("GeometryNodeIndexSwitch", (341.72, -30.16), "Frame.013", (("0", "Index Switch.013", "Output"), ("1", "Index Switch.012", "Output"), ("2", "Index Switch.009", "Output"), ("Index", "Reroute.024", "Output"), )),
            "Index Switch.009": ("GeometryNodeIndexSwitch", (157.03, -481.78), "Frame.013", (("0", "Reroute.056", "Output"), ("1", "Reroute.055", "Output"), ("2", "Reroute.055", "Output"), ("Index", "Reroute.084", "Output"), )),
            "Index Switch.010": ("GeometryNodeIndexSwitch", (324.83, -40.84), "Frame.010", (("0", "Reroute.067", "Output"), ("1", "Index Switch.016", "Output"), ("2", "Index Switch.011", "Output"), ("Index", "Reroute.080", "Output"), )),
            "Index Switch.011": ("GeometryNodeIndexSwitch", (130.21, -429.3), "Frame.010", (("0", "Group.025", "3D Segment"), ("1", "Reroute.044", "Output"), ("2", "Reroute.044", "Output"), ("Index", "Reroute.040", "Output"), )),
            "Index Switch.012": ("GeometryNodeIndexSwitch", (155.36, -290.66), "Frame.013", (("0", "Reroute.056", "Output"), ("1", "Reroute.053", "Output"), ("2", "Reroute.055", "Output"), ("Index", "Reroute.084", "Output"), )),
            "Index Switch.013": ("GeometryNodeIndexSwitch", (153.69, -99.53), "Frame.013", (("0", "Reroute.056", "Output"), ("1", "Reroute.054", "Output"), ("2", "Reroute.055", "Output"), ("Index", "Reroute.084", "Output"), )),
            "Index Switch.014": ("GeometryNodeIndexSwitch", (341.73, -30.4), "Frame.022", (("0", "Index Switch.025", "Output"), ("1", "Index Switch.024", "Output"), ("2", "Index Switch.019", "Output"), ("Index", "Reroute.024", "Output"), )),
            "Index Switch.016": ("GeometryNodeIndexSwitch", (130.21, -234.01), "Frame.010", (("0", "Switch.004", "Output"), ("2", "Switch.005", "Output"), ("Index", "Reroute.040", "Output"), )),
            "Index Switch.017": ("GeometryNodeIndexSwitch", (451.23, -36.11), "Frame.020", (("1", "Index Switch.018", "Output"), ("Index", "Reroute.013", "Output"), )),
            "Index Switch.018": ("GeometryNodeIndexSwitch", (280.25, -166.93), "Frame.020", (("1", "Boolean Math.003", "Boolean"), ("Index", "Reroute.023", "Output"), )),
            "Index Switch.019": ("GeometryNodeIndexSwitch", (157.03, -482.02), "Frame.022", (("0", "Reroute.111", "Output"), ("1", "Reroute.111", "Output"), ("2", "Reroute.111", "Output"), ("Index", "Reroute.139", "Output"), )),
            "Index Switch.020": ("GeometryNodeIndexSwitch", (330.14, -86.55), "Frame.003", (("0", "Index Switch.023", "Output"), ("1", "Index Switch.021", "Output"), ("2", "Index Switch.022", "Output"), ("Index", "Reroute.097", "Output"), )),
            "Index Switch.021": ("GeometryNodeIndexSwitch", (94.17, -226.66), "Frame.003", (("Index", "Reroute.105", "Output"), )),
            "Index Switch.022": ("GeometryNodeIndexSwitch", (94.17, -420.0), "Frame.003", (("Index", "Reroute.105", "Output"), )),
            "Index Switch.023": ("GeometryNodeIndexSwitch", (94.17, -30.01), "Frame.003", (("Index", "Reroute.105", "Output"), )),
            "Index Switch.024": ("GeometryNodeIndexSwitch", (155.36, -290.9), "Frame.022", (("0", "Reroute.062", "Output"), ("1", "Reroute.062", "Output"), ("2", "Reroute.111", "Output"), ("Index", "Reroute.139", "Output"), )),
            "Index Switch.025": ("GeometryNodeIndexSwitch", (153.69, -99.77), "Frame.022", (("0", "Reroute.108", "Output"), ("1", "Reroute.108", "Output"), ("2", "Reroute.111", "Output"), ("Index", "Reroute.139", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (692.78, -48.1), "Frame.009", (("Value", "Reroute.050", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (206.68, -107.27), "Frame", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (172.97, -40.24), "Frame.016", (("Value", "Reroute.069", "Output"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (370.63, -908.51), "Frame.007", (("Value", "Integer Math.009", "Value"), ("Value#1", "Separate Bundle.001", "Degree"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (294.24, -59.38), "Frame.016", (("Value", "Integer Math.002", "Value"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (174.1, -73.53), "Frame.016", (("Value", "Reroute.069", "Output"), ("Value#1", "Integer Math.007", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (31.72, -70.8), "Frame.016", (("Value", "Separate Bundle.005", "U Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (30.01, -104.67), "Frame.016", (("Value", "Separate Bundle.005", "V Count"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (49.25, -36.11), "Frame.012", (("Value", "Reroute.035", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (193.78, -919.96), "Frame.007", (("Value", "Reroute.029", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (30.21, -40.24), "Frame.005", (("Value", "Reroute.046", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (860.16, -458.58), "Frame.007", (("Value", "Switch", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (859.91, -498.53), "Frame.007", (("Value", "Integer Math.011", "Value"), ("Value#1", "Reroute.025", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2924.36, -1355.36), "Frame.004", (("Geometry", "SP - UV Space Viewer", "Output"), ("Geometry", "Switch.005", "Output"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (451.71, -194.14), "Frame.021", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (1308.77, -803.22), "Frame.004", (("Geometry", "Reroute.028", "Output"), )),
            "Reroute": ("NodeReroute", (6051.92, 997.14), None, (("Input", "Reroute.106", "Output"), )),
            "Reroute.001": ("NodeReroute", (-2240.27, 554.65), None, (("Input", "Group Input", "Target Segment"), )),
            "Reroute.002": ("NodeReroute", (213.66, -462.8), "Frame.015", (("Input", "Group Input", "Continuity Level"), )),
            "Reroute.003": ("NodeReroute", (1198.83, -41.06), "Frame.008", (("Input", "Reroute.022", "Output"), )),
            "Reroute.004": ("NodeReroute", (220.03, -478.47), "Frame.015", (("Input", "Group Input", "Tension Bias"), )),
            "Reroute.005": ("NodeReroute", (231.44, -494.85), "Frame.015", (("Input", "Group Input", "Additional Samples"), )),
            "Reroute.006": ("NodeReroute", (1117.87, -147.05), "Frame.004", (("Input", "Reroute.010", "Output"), )),
            "Reroute.007": ("NodeReroute", (-227.34, 1091.67), None, (("Input", "Reroute.038", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -143.78), "Frame.017", (("Input", "Reroute.093", "Output"), )),
            "Reroute.009": ("NodeReroute", (36.67, -123.38), "Frame.017", (("Input", "Reroute.095", "Output"), )),
            "Reroute.010": ("NodeReroute", (-25.61, 557.48), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.011": ("NodeReroute", (36.05, -444.64), "Frame.017", (("Input", "Reroute.010", "Output"), )),
            "Reroute.012": ("NodeReroute", (1370.88, -697.47), "Frame.004", (("Input", "Group.012", "Geom Info"), )),
            "Reroute.013": ("NodeReroute", (-733.41, 1005.82), None, (("Input", "Group", "Target Type"), )),
            "Reroute.014": ("NodeReroute", (36.93, -651.9), "Frame.014", (("Input", "Group Input", "Prolongate If Straight"), )),
            "Reroute.015": ("NodeReroute", (35.21, -254.9), "Frame.015", (("Input", "Group Input", "Meshed Target"), )),
            "Reroute.016": ("NodeReroute", (230.24, -241.32), "Frame.019", (("Input", "Reroute.028", "Output"), )),
            "Reroute.017": ("NodeReroute", (1246.61, -161.7), "Frame.014", (("Input", "Reroute.073", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -454.25), "Frame.014", (("Input", "Group Input", "Direction Method"), )),
            "Reroute.019": ("NodeReroute", (35.41, -477.53), "Frame.014", (("Input", "Group Input", "Angle"), )),
            "Reroute.020": ("NodeReroute", (36.11, -57.31), "Frame.002", (("Input", "Reroute.049", "Output"), )),
            "Reroute.021": ("NodeReroute", (35.21, -304.63), "Frame.001", (("Input", "Reroute.014", "Output"), )),
            "Reroute.022": ("NodeReroute", (35.21, -41.51), "Frame.008", (("Input", "Reroute.071", "Output"), )),
            "Reroute.023": ("NodeReroute", (-741.65, 986.26), None, (("Input", "Group", "Continuity Type"), )),
            "Reroute.024": ("NodeReroute", (6055.72, 1018.19), None, (("Input", "Reroute.043", "Output"), )),
            "Reroute.025": ("NodeReroute", (36.41, -592.83), "Frame.014", (("Input", "Group Input", "Additional Samples"), )),
            "Reroute.026": ("NodeReroute", (163.57, -190.06), "Frame.002", (("Input", "Group.013", "Type"), )),
            "Reroute.027": ("NodeReroute", (392.23, -156.74), "Frame.004", (("Input", "Reroute.066", "Output"), )),
            "Reroute.028": ("NodeReroute", (999.17, -797.47), "Frame.004", (("Input", "SP - Rebuild Contour Control Geom", "Prepared Wires"), )),
            "Reroute.029": ("NodeReroute", (380.53, -156.76), "Frame.012", (("Input", "Switch.007", "Output"), )),
            "Reroute.030": ("NodeReroute", (36.22, -570.65), "Frame.014", (("Input", "Reroute.029", "Output"), )),
            "Reroute.031": ("NodeReroute", (36.02, -547.37), "Frame.014", (("Input", "Group Input", "Tension Bias"), )),
            "Reroute.032": ("NodeReroute", (35.81, -524.09), "Frame.014", (("Input", "Group Input", "Interpolation Method"), )),
            "Reroute.033": ("NodeReroute", (35.61, -500.81), "Frame.014", (("Input", "Group Input", "Angle Bias"), )),
            "Reroute.034": ("NodeReroute", (37.13, -675.18), "Frame.014", (("Input", "Group Input", "Flip Tangent"), )),
            "Reroute.035": ("NodeReroute", (3005.82, 228.65), None, (("Input", "Group Input", "Value"), )),
            "Reroute.036": ("NodeReroute", (107.16, -406.15), "Frame.014", (("Input", "Reroute.060", "Output"), )),
            "Reroute.037": ("NodeReroute", (-725.17, 1025.39), None, (("Input", "Boolean Math.012", "Boolean"), )),
            "Reroute.038": ("NodeReroute", (755.53, -467.29), "Frame.015", (("Input", "Group.013", "Type"), )),
            "Reroute.039": ("NodeReroute", (194.0, -338.69), "Frame.014", (("Input", "Group Input", "Continuity Level"), )),
            "Reroute.040": ("NodeReroute", (59.44, -44.2), "Frame.010", (("Input", "Reroute.106", "Output"), )),
            "Reroute.041": ("NodeReroute", (45.77, -203.45), "Frame.021", (("Input", "Reroute.091", "Output"), )),
            "Reroute.042": ("NodeReroute", (3023.81, 244.81), None, (("Input", "Group Input", "Input"), )),
            "Reroute.043": ("NodeReroute", (3865.15, 1017.59), None, (("Input", "Reroute.107", "Output"), )),
            "Reroute.044": ("NodeReroute", (35.21, -566.25), "Frame.010", (("Input", "Switch.002", "Output"), )),
            "Reroute.045": ("NodeReroute", (2493.65, -697.47), "Frame.004", (("Input", "Reroute.012", "Output"), )),
            "Reroute.046": ("NodeReroute", (771.09, -265.81), "Frame.015", (("Input", "Reroute.001", "Output"), )),
            "Reroute.047": ("NodeReroute", (35.21, -214.24), "Frame.007", (("Input", "Reroute.092", "Output"), )),
            "Reroute.048": ("NodeReroute", (244.8, -510.03), "Frame.015", (("Input", "Group Input", "Ignore Trim Contour"), )),
            "Reroute.049": ("NodeReroute", (-2172.21, 580.24), None, (("Input", "Group Input", "Meshed Target"), )),
            "Reroute.050": ("NodeReroute", (363.82, -49.32), "Frame.009", (("Input", "Reroute.006", "Output"), )),
            "Reroute.051": ("NodeReroute", (121.34, -346.16), "Frame.007", (("Input", "Reroute.081", "Output"), )),
            "Reroute.052": ("NodeReroute", (2969.7, -1132.98), "Frame.004", (("Input", "Reroute.094", "Output"), )),
            "Reroute.053": ("NodeReroute", (35.7, -454.06), "Frame.013", (("Input", "Reroute.003", "Output"), )),
            "Reroute.054": ("NodeReroute", (35.45, -425.56), "Frame.013", (("Input", "Group.004", "Geom Info"), )),
            "Reroute.055": ("NodeReroute", (35.95, -482.55), "Frame.013", (("Input", "Combine Bundle", "Bundle"), )),
            "Reroute.056": ("NodeReroute", (35.21, -397.07), "Frame.013", (("Input", "Combine Bundle.001", "Bundle"), )),
            "Reroute.057": ("NodeReroute", (107.16, -426.16), "Frame.014", (("Input", "Reroute.090", "Output"), )),
            "Reroute.058": ("NodeReroute", (107.16, -386.13), "Frame.014", (("Input", "Reroute.091", "Output"), )),
            "Reroute.059": ("NodeReroute", (-436.52, 536.27), None, (("Input", "Group Input", "Target rotation"), )),
            "Reroute.060": ("NodeReroute", (259.46, 551.45), None, (("Input", "Group.002", "Oriented"), )),
            "Reroute.061": ("NodeReroute", (292.91, -145.33), "Frame.001", (("Input", "Reroute.103", "Output"), )),
            "Reroute.062": ("NodeReroute", (35.7, -454.3), "Frame.022", (("Input", "Reroute.003", "Output"), )),
            "Reroute.063": ("NodeReroute", (35.37, -323.3), "Frame.001", (("Input", "Reroute.034", "Output"), )),
            "Reroute.064": ("NodeReroute", (2201.39, 1058.93), None, (("Input", "Index Switch.017", "Output"), )),
            "Reroute.065": ("NodeReroute", (464.26, -783.83), "Frame.014", (("Input", "Reroute.057", "Output"), )),
            "Reroute.066": ("NodeReroute", (-474.16, 576.68), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.067": ("NodeReroute", (49.34, -201.79), "Frame.010", (("Input", "Reroute.044", "Output"), )),
            "Reroute.068": ("NodeReroute", (3154.73, 1135.55), None, (("Input", "Index Switch.005", "Output"), )),
            "Reroute.069": ("NodeReroute", (128.22, -41.06), "Frame.016", (("Input", "Separate Bundle.001", "Degree"), )),
            "Reroute.070": ("NodeReroute", (3065.38, -816.56), "Frame.004", (("Input", "Reroute.099", "Output"), )),
            "Reroute.071": ("NodeReroute", (156.35, -1091.13), "Frame.014", (("Input", "Reroute.092", "Output"), )),
            "Reroute.072": ("NodeReroute", (1186.57, 1102.06), None, (("Input", "Group.012", "Flipped Normal"), )),
            "Reroute.073": ("NodeReroute", (649.63, -417.71), "Frame.014", (("Input", "Reroute.081", "Output"), )),
            "Reroute.074": ("NodeReroute", (35.21, -288.87), "Frame.021", (("Input", "Reroute.090", "Output"), )),
            "Reroute.075": ("NodeReroute", (36.56, -610.08), "Frame.014", (("Input", "Reroute.070", "Output"), )),
            "Reroute.076": ("NodeReroute", (45.55, -1446.19), "Frame.014", (("Input", "Reroute.045", "Output"), )),
            "Reroute.077": ("NodeReroute", (36.73, -629.0), "Frame.014", (("Input", "Reroute.052", "Output"), )),
            "Reroute.078": ("NodeReroute", (467.63, -303.68), "Frame.001", (("Input", "Reroute.077", "Output"), )),
            "Reroute.079": ("NodeReroute", (469.39, -282.19), "Frame.001", (("Input", "Reroute.075", "Output"), )),
            "Reroute.080": ("NodeReroute", (87.71, -35.21), "Frame.010", (("Input", "Reroute.107", "Output"), )),
            "Reroute.081": ("NodeReroute", (218.08, -896.53), "Frame.014", (("Input", "Index Switch.010", "Output"), )),
            "Reroute.082": ("NodeReroute", (474.64, -745.16), "Frame.014", (("Input", "Reroute.058", "Output"), )),
            "Reroute.083": ("NodeReroute", (3161.05, 1117.48), None, (("Input", "Index Switch.010", "Output"), )),
            "Reroute.084": ("NodeReroute", (88.21, -220.11), "Frame.013", (("Input", "Reroute", "Output"), )),
            "Reroute.085": ("NodeReroute", (194.31, -362.95), "Frame.014", (("Input", "Group Input", "Debug tension"), )),
            "Reroute.086": ("NodeReroute", (283.81, -495.57), "Frame.014", (("Input", "Reroute.019", "Output"), )),
            "Reroute.087": ("NodeReroute", (237.8, -468.21), "Frame.014", (("Input", "Reroute.018", "Output"), )),
            "Reroute.088": ("NodeReroute", (162.7, -533.82), "Frame.014", (("Input", "Reroute.032", "Output"), )),
            "Reroute.089": ("NodeReroute", (201.57, -554.25), "Frame.014", (("Input", "Reroute.031", "Output"), )),
            "Reroute.090": ("NodeReroute", (249.41, 533.42), None, (("Input", "Group.002", "Normal"), )),
            "Reroute.091": ("NodeReroute", (269.51, 569.49), None, (("Input", "Compare.006", "Result"), )),
            "Reroute.092": ("NodeReroute", (73.15, -1364.34), "Frame.014", (("Input", "Reroute.076", "Output"), )),
            "Reroute.093": ("NodeReroute", (225.6, 994.42), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.094": ("NodeReroute", (721.3, -241.69), "Frame.019", (("Input", "Group.019", "Point Indices in Curve"), )),
            "Reroute.095": ("NodeReroute", (218.71, 1011.25), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.096": ("NodeReroute", (796.96, -142.46), "Frame.019", (("Input", "Group.019", "Segment"), )),
            "Reroute.097": ("NodeReroute", (67.49, -219.16), "Frame.004", (("Input", "Reroute.013", "Output"), )),
            "Reroute.098": ("NodeReroute", (1027.28, -311.62), "Frame.007", (("Input", "Reroute.104", "Output"), )),
            "Reroute.099": ("NodeReroute", (1524.85, -813.78), "Frame.004", (("Input", "Realize Instances.001", "Geometry"), )),
            "Reroute.100": ("NodeReroute", (35.21, -115.36), "Frame.018", (("Input", "Switch.002", "Output"), )),
            "Reroute.101": ("NodeReroute", (470.22, -764.68), "Frame.014", (("Input", "Reroute.036", "Output"), )),
            "Reroute.102": ("NodeReroute", (109.78, -244.55), "Frame.001", (("Input", "Reroute.021", "Output"), )),
            "Reroute.103": ("NodeReroute", (192.49, -226.27), "Frame.001", (("Input", "Reroute.030", "Output"), )),
            "Reroute.104": ("NodeReroute", (357.89, -499.01), "Frame.014", (("Input", "Reroute.039", "Output"), )),
            "Reroute.105": ("NodeReroute", (35.21, -124.34), "Frame.003", (("Input", "Reroute.110", "Output"), )),
            "Reroute.106": ("NodeReroute", (2200.4, 993.14), None, (("Input", "Reroute.093", "Output"), )),
            "Reroute.107": ("NodeReroute", (2217.29, 1016.29), None, (("Input", "Reroute.095", "Output"), )),
            "Reroute.108": ("NodeReroute", (35.45, -425.8), "Frame.022", (("Input", "Group.004", "Geom Info"), )),
            "Reroute.109": ("NodeReroute", (288.09, -126.08), "Frame.001", (("Input", "Reroute.063", "Output"), )),
            "Reroute.110": ("NodeReroute", (54.3, -225.05), "Frame.004", (("Input", "Reroute.023", "Output"), )),
            "Reroute.111": ("NodeReroute", (35.95, -482.79), "Frame.022", (("Input", "Combine Bundle", "Bundle"), )),
            "Reroute.112": ("NodeReroute", (35.21, -397.31), "Frame.022", (("Input", "Combine Bundle.001", "Bundle"), )),
            "Reroute.113": ("NodeReroute", (864.68, -180.97), "Frame.009", ()),
            "Reroute.114": ("NodeReroute", (859.33, -338.3), "Frame.009", ()),
            "Reroute.115": ("NodeReroute", (411.88, -273.0), "Frame.013", ()),
            "Reroute.116": ("NodeReroute", (412.13, -301.97), "Frame.013", ()),
            "Reroute.117": ("NodeReroute", (412.39, -331.62), "Frame.013", ()),
            "Reroute.118": ("NodeReroute", (98.51, -71.12), "Frame.013", ()),
            "Reroute.119": ("NodeReroute", (98.83, -108.06), "Frame.013", ()),
            "Reroute.120": ("NodeReroute", (99.16, -145.86), "Frame.013", ()),
            "Reroute.121": ("NodeReroute", (434.86, -309.32), "Frame.010", ()),
            "Reroute.122": ("NodeReroute", (435.12, -338.29), "Frame.010", ()),
            "Reroute.123": ("NodeReroute", (435.37, -367.93), "Frame.010", ()),
            "Reroute.124": ("NodeReroute", (345.08, -304.7), "Frame.010", ()),
            "Reroute.125": ("NodeReroute", (345.4, -341.64), "Frame.010", ()),
            "Reroute.126": ("NodeReroute", (345.73, -379.45), "Frame.010", ()),
            "Reroute.127": ("NodeReroute", (2110.83, 1546.0), None, ()),
            "Reroute.128": ("NodeReroute", (2111.08, 1517.03), None, ()),
            "Reroute.129": ("NodeReroute", (2111.34, 1487.39), None, ()),
            "Reroute.130": ("NodeReroute", (2021.05, 1550.62), None, ()),
            "Reroute.131": ("NodeReroute", (2021.37, 1513.68), None, ()),
            "Reroute.132": ("NodeReroute", (2021.7, 1475.88), None, ()),
            "Reroute.133": ("NodeReroute", (563.7, -254.63), "Frame.020", ()),
            "Reroute.134": ("NodeReroute", (563.95, -283.6), "Frame.020", ()),
            "Reroute.135": ("NodeReroute", (564.21, -313.24), "Frame.020", ()),
            "Reroute.136": ("NodeReroute", (474.01, -260.42), "Frame.020", ()),
            "Reroute.137": ("NodeReroute", (474.24, -287.07), "Frame.020", ()),
            "Reroute.138": ("NodeReroute", (474.48, -314.34), "Frame.020", ()),
            "Reroute.139": ("NodeReroute", (88.21, -220.35), "Frame.022", (("Input", "Reroute", "Output"), )),
            "Reroute.140": ("NodeReroute", (411.88, -273.24), "Frame.022", ()),
            "Reroute.141": ("NodeReroute", (412.13, -302.21), "Frame.022", ()),
            "Reroute.142": ("NodeReroute", (412.39, -331.86), "Frame.022", ()),
            "Reroute.143": ("NodeReroute", (98.51, -71.36), "Frame.022", ()),
            "Reroute.144": ("NodeReroute", (98.83, -108.3), "Frame.022", ()),
            "Reroute.145": ("NodeReroute", (99.16, -146.1), "Frame.022", ()),
            "Reroute.146": ("NodeReroute", (115.32, -1085.48), "Frame.007", (("Input", "Group.005", "V Count"), )),
            "Reroute.147": ("NodeReroute", (120.4, -1064.34), "Frame.007", (("Input", "Group.005", "U Count"), )),
            "Reroute.148": ("NodeReroute", (741.34, -2027.09), "Frame.014", (("Input", "Reroute.042", "Output"), )),
            "SP - Isolate Segment from Flat List.003": ("GeometryNodeGroup", (155.27, -367.51), "Frame.007", (("Segment CP", "Reroute.051", "Output"), )),
            "SP - Nearest Curve on Bezier Patch [Intern]": ("GeometryNodeGroup", (953.31, -843.74), "Frame.007", ()),
            "SP - Rebuild Contour Control Geom": ("GeometryNodeGroup", (583.42, -290.17), "Frame.003", (("Degree Name", "Switch.001", "Output"), ("IsClamped Name", "Switch.003", "Output"), ("Keep Position Global", "Index Switch.020", "Output"), ("Target meshed Curve", "Reroute.027", "Output"), )),
            "SP - Rebuild Contour Control Geom.001": ("GeometryNodeGroup", (402.51, -278.77), "Frame.009", (("Control Grid", "SP - Rebuild Contour Control Geom.003", "Mesh"), ("Side", "Reroute.050", "Output"), ("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "SP - Rebuild Contour Control Geom.002": ("GeometryNodeGroup", (403.92, -106.81), "Frame.009", (("Control Grid", "Separate Bundle", "Grid"), ("Side", "Reroute.050", "Output"), ("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "SP - Rebuild Contour Control Geom.003": ("GeometryNodeGroup", (211.78, -314.06), "Frame.009", (("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "SP - Switch Curve Direction": ("GeometryNodeGroup", (732.99, -155.03), "Frame.009", (("Geometry", "SP - Rebuild Contour Control Geom.002", "Selection"), )),
            "SP - Switch Curve Direction.001": ("GeometryNodeGroup", (730.92, -317.28), "Frame.009", (("Geometry", "SP - Rebuild Contour Control Geom.001", "Selection"), )),
            "SP - UV Space Viewer": ("GeometryNodeGroup", (2719.74, -1360.76), "Frame.004", ()),
            "SP - Wire Orientation": ("GeometryNodeGroup", (2445.62, -1252.7), "Frame.014", ()),
            "SP - Wire Orientation.002": ("GeometryNodeGroup", (614.69, -154.39), "Frame.021", (("Normal", "For Each Geometry Element Input", "Output"), ("Wire CP", "Realize Instances", "Geometry"), )),
            "SP - Wire Orientation.003": ("GeometryNodeGroup", (823.89, -166.91), "Frame.019", (("Segment", "Reroute.096", "Output"), ("Segment Info", "Group.019", "Segment Info"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1126.87, -56.88), "Frame.021", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Group.019", "Wire of Segment"), ("Value", "For Each Geometry Element Output", "IsReversed"), )),
            "Separate Bundle": ("NodeSeparateBundle", (30.4, -79.69), "Frame.009", (("Bundle", "Group.012", "Geom Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (345.24, -354.95), "Frame.007", (("Bundle", "SP - Isolate Segment from Flat List.003", "Segment Info"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (1435.87, -226.05), "Frame.007", (("Bundle", "Group.003", "Geom Info"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (1187.59, -95.16), "Frame.007", (("Bundle", "Reroute.047", "Output"), )),
            "Separate Bundle.005": ("NodeSeparateBundle", (153.57, -651.87), "Frame.007", (("Bundle", "Reroute.047", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (680.51, -384.87), "Frame.007", (("False", "Integer Math.004", "Value"), ("Switch", "Compare.003", "Result"), ("True", "Separate Bundle.001", "Degree"), )),
            "Switch.001": ("GeometryNodeSwitch", (308.16, -612.42), "Frame.003", (("Switch", "Compare.002", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (1170.29, -35.92), "Frame.019", (("False", "Reroute.096", "Output"), ("Switch", "Sample Index", "Value"), ("True", "SP - Wire Orientation.003", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (254.54, -771.22), "Frame.003", (("Switch", "Compare.002", "Result"), )),
            "Switch.004": ("GeometryNodeSwitch", (1068.46, -35.99), "Frame.009", (("False", "SP - Rebuild Contour Control Geom.002", "Selection"), ("Switch", "Boolean Math", "Boolean"), ("True", "SP - Switch Curve Direction", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (1063.94, -201.64), "Frame.009", (("False", "SP - Rebuild Contour Control Geom.001", "Selection"), ("Switch", "Boolean Math", "Boolean"), ("True", "SP - Switch Curve Direction.001", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (90.38, -129.76), "Frame.021", (("Switch", "Reroute.041", "Output"), ("True", "Reroute.074", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (219.59, -148.15), "Frame.012", (("False", "Group.005", "U Count"), ("Switch", "Integer Math.008", "Value"), ("True", "Group.005", "V Count"), )),
            "Viewer": ("GeometryNodeViewer", (5063.3, -1043.54), None, ()),
            "Warning": ("GeometryNodeWarning", (371.24, -191.36), "Frame.002", (("Show", "Compare.008", "Result"), )),
            "Warning.001": ("GeometryNodeWarning", (373.26, -36.01), "Frame.002", (("Show", "Boolean Math.011", "Boolean"), )),
        }