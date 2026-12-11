from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropOrExtendBezierPatchIntern import SPCropOrExtendBezierPatchIntern
from nodebpy_lib.SPRaiseDegreeBezierPatchIntern import SPRaiseDegreeBezierPatchIntern
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.SPTrimRangeBezierPatch import SPTrimRangeBezierPatch
from nodebpy_lib.utils.SPAlignCVsOfBezierPatch import SPAlignCVsOfBezierPatch
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.SPSmoothShadingPassThrough import SPSmoothShadingPassThrough
from nodebpy_lib.utils.index_utils.SPFlipGridIndex import SPFlipGridIndex
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPConnectToSquareBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Connect to Square Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 280, "node_tool_idname": "geometry.sp_bezier_patch_continuities_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        self = tree.inputs.geometry("Self")
        target_geom_info = tree.inputs.bundle("Target Geom Info")
        target_side = tree.inputs.integer("Target Side", 0, structure_type="SINGLE", force_non_field=True)
        self_side = tree.inputs.integer("Self Side", 0, min_value=-3, max_value=3, structure_type="SINGLE", force_non_field=True)
        invert = tree.inputs.boolean("Invert", True, structure_type="SINGLE", force_non_field=True)
        continuity_level = tree.inputs.integer("Continuity Level", 0, structure_type="SINGLE", force_non_field=True)
        tension = tree.inputs.float("Tension", 0.5, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        keep_a_free_row = tree.inputs.boolean("Keep a Free Row", False)
        switch_u_and_v = tree.inputs.boolean("Switch U and V", False)
        influence = tree.inputs.float("Influence", 0.5, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_end_1 = tree.inputs.float("Portion end 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_end_2 = tree.inputs.float("Portion end 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        perpendicular_offset = tree.inputs.float("Perpendicular Offset", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        self_1 = tree.outputs.geometry("Self")

        reroute = g.Reroute(input=switch_u_and_v).props(label="Switch U and V", width=19.0)
        reroute_1 = g.Reroute(input=self).props(width=19.0)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_1}).props(width=254.48)
        reroute_2 = g.Reroute(input=self_side).props(width=19.0)
        boolean_math = g.BooleanMath.l_or(reroute_2.o.output % 2).props(label="To convert", width=100.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=invert).props(label="Invert", width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=target_side % 4).props(label="Target side", width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(target_geom_info)
        grid = separate_bundle.items.geometry("Grid", structure_type="")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        with g.Frame("Offset parallel"):
            reroute_7 = g.Reroute(input=perpendicular_offset).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            sp_crop_or_extend_bezier_patch_intern = SPCropOrExtendBezierPatchIntern(Grid=grid.output, **{"U Start": g.Compare.integer.equal(reroute_8, 1).o.result.switch.float(1.0, reroute_7), "U End": g.Compare.integer.equal(reroute_8, 3).o.result.switch.float(1.0, reroute_7), "V Start": g.Compare.integer.equal(reroute_8, 0).o.result.switch.float(1.0, reroute_7), "V End": g.Compare.integer.equal(reroute_8, 2).o.result.switch.float(1.0, reroute_7)}).props(width=337.31)
        switch = boolean_math.o.boolean.switch.integer(sp_retrieve_grid_size.o.u_count, sp_retrieve_grid_size.o.v_count).props(hide=True)
        reroute_9 = g.Reroute(input=switch).props(label="Seem direction", width=19.0)
        with g.Frame("Match Degree"):
            reroute_10 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=continuity_level).props(width=19.0)
            integer_math = reroute_11.o.output + 1
            integer_math_1 = g.IntegerMath(value=integer_math, value_001=keep_a_free_row).props(width=100.0, hide=True)
            reroute_12 = g.Reroute(input=integer_math_1.o.value).props(label="Needed rows (seem direction)", width=19.0)
            reroute_13 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            reroute_17 = g.Reroute(input=boolean_math.o.boolean).props(width=19.0)
            reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
            boolean_math_1 = (~g.Reroute(input=reroute_18.o.output).props(width=19.0).o.output).props(width=100.0, hide=True)
            reroute_19 = g.Reroute(input=u_count.output).props(width=19.0)
            reroute_20 = g.Reroute(input=v_count.output).props(width=19.0)
            switch_1 = reroute.o.output.switch.integer(reroute_19, reroute_20)
            with g.Frame("Seem direction count adapt"):
                integer_math_2 = reroute_9.o.output - switch_1
                integer_math_3 = abs(integer_math_2.min(0)).props(width=100.0, hide=True)
                integer_math_4 = integer_math_2.max(0)
            sp_raise_degree_bezier_patch_intern = SPRaiseDegreeBezierPatchIntern(Geometry=reroute_10, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "U|V": reroute_17}, Iterations=integer_math_3).props(width=142.65)
            switch_2 = reroute_18.o.output.switch.integer(sp_raise_degree_bezier_patch_intern.o.v_count, sp_raise_degree_bezier_patch_intern.o.u_count).props(label="Available rows", hide=True)
            sp_raise_degree_bezier_patch_intern_1 = SPRaiseDegreeBezierPatchIntern(Geometry=sp_raise_degree_bezier_patch_intern, **{"U Count": sp_raise_degree_bezier_patch_intern.o.u_count, "V Count": sp_raise_degree_bezier_patch_intern.o.v_count, "U|V": boolean_math_1}, Iterations=(reroute_12.o.output - switch_2).props(hide=True).max(0))
            sp_raise_degree_bezier_patch_intern_2 = SPRaiseDegreeBezierPatchIntern(Geometry=sp_crop_or_extend_bezier_patch_intern, **{"U Count": reroute_19, "V Count": reroute_20, "U|V": reroute_13}, Iterations=integer_math_4).props(width=240.0)
            switch_3 = reroute_14.o.output.switch.integer(sp_raise_degree_bezier_patch_intern_2.o.v_count, sp_raise_degree_bezier_patch_intern_2.o.u_count).props(label="Available rows", hide=True)
            integer_math_5 = (g.Reroute(input=integer_math).props(label="Needed rows", width=19.0).o.output - switch_3).props(hide=True)
            sp_raise_degree_bezier_patch_intern_3 = SPRaiseDegreeBezierPatchIntern(Geometry=sp_raise_degree_bezier_patch_intern_2, **{"U Count": sp_raise_degree_bezier_patch_intern_2.o.u_count, "V Count": sp_raise_degree_bezier_patch_intern_2.o.v_count, "U|V": (~reroute_15.o.output).props(width=100.0, hide=True)}, Iterations=integer_math_5.max(0))
            with g.Frame():
                reroute_21 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
                reroute_22 = g.Reroute(input=sp_raise_degree_bezier_patch_intern_3.o.u_count).props(width=19.0)
                reroute_23 = g.Reroute(input=sp_raise_degree_bezier_patch_intern_3.o.v_count).props(width=19.0)
                switch_4 = reroute_21.o.output.switch.integer(reroute_23, reroute_22).props(hide=True)
                switch_5 = reroute_21.o.output.switch.integer(reroute_22, reroute_23).props(hide=True)
        reroute_24 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=g.Reroute(input=reroute_24.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=sp_raise_degree_bezier_patch_intern_1.o.v_count).props(width=19.0)
        reroute_27 = g.Reroute(input=sp_raise_degree_bezier_patch_intern_1.o.u_count).props(width=19.0)
        with g.Frame():
            sp_rotate_grid_index = SPRotateGridIndex(**{"Side offset": reroute_2, "U Count": reroute_27, "V Count": reroute_26}).props(width=259.7)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": sp_rotate_grid_index.o.u_count}, Index=sp_rotate_grid_index.o.index)
        reroute_28 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        reroute_29 = g.Reroute(input=g.Reroute(input=sp_raise_degree_bezier_patch_intern_3.o.geometry).props(width=19.0).o.output).props(width=19.0)
        reroute_30 = g.Reroute(input=switch_4).props(width=19.0)
        reroute_31 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
        reroute_32 = g.Reroute(input=switch_5).props(width=19.0)
        with g.Frame("Portion"):
            with g.Frame():
                sample_index = g.SampleIndex.point.vector(sp_raise_degree_bezier_patch_intern_3, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
            reroute_33 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
            reroute_34 = g.Reroute(input=g.Reroute(input=reroute_30.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_35 = g.Reroute(input=g.Reroute(input=reroute_32.o.output).props(width=19.0).o.output).props(width=19.0)
            sp_rotate_grid_index_1 = SPRotateGridIndex(**{"Side offset": reroute_33, "U Count": reroute_35, "V Count": reroute_34}).props(width=259.7)
            sp_rotate_grid_index_2 = SPRotateGridIndex(**{"Side offset": g.IntegerMath.subtract(value_001=reroute_33).props(hide=True), "U Count": sp_rotate_grid_index_1.o.u_count, "V Count": sp_rotate_grid_index_1.o.v_count}).props(width=259.7)
            sp_trim_range_bezier_patch = SPTrimRangeBezierPatch(CP=sample_index.o.value.point.at(sp_rotate_grid_index_1.o.index), **{"Start Parameter": (1.0 - portion_end_1).props(hide=True), "End Parameter": portion_end_2, "U Count": reroute_35, "V Count": reroute_34}).props(width=230.7)
            evaluate_at_index = sp_trim_range_bezier_patch.o.cp.point.at(sp_rotate_grid_index_2.o.index)
        reroute_36 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
        with g.Frame("Tension"):
            with g.Frame("Tension"):
                math_1 = (tension + 1.0).props(label="+1", hide=True)
            integer_math_6 = (1 - g.IntegerMath(value=reroute_25, value_001=reroute_25) + (reroute_6.o.output + 2) % 4).props(hide=True)
            reroute_37 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
            reroute_38 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
            sp_rotate_grid_index_3 = SPRotateGridIndex(**{"Side offset": integer_math_6, "U Count": reroute_37, "V Count": reroute_38}).props(width=259.7)
            sp_rotate_grid_index_4 = SPRotateGridIndex(**{"Side offset": integer_math_6, "U Count": sp_rotate_grid_index_3.o.u_count, "V Count": sp_rotate_grid_index_3.o.v_count}).props(width=237.83)
            sp_trim_range_bezier_patch_1 = SPTrimRangeBezierPatch(CP=evaluate_at_index.point.at(sp_rotate_grid_index_3.o.index), **{"End Parameter": math_1, "U Count": reroute_37, "V Count": reroute_38}).props(width=230.7)
            evaluate_at_index_1 = sp_trim_range_bezier_patch_1.o.cp.point.at(sp_rotate_grid_index_4.o.index)
        with g.Frame("Side select"):
            reroute_39 = g.Reroute(input=g.Reroute(input=reroute_25.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_40 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
            sp_rotate_grid_index_5 = SPRotateGridIndex(Index=SPFlipGridIndex(Enable=reroute_4, **{"U Count": reroute_40}).props(width=186.73), **{"Side offset": g.Reroute(input=reroute_6.o.output).props(width=19.0), "U Count": reroute_40, "V Count": g.Reroute(input=reroute_31.o.output).props(width=19.0)}).props(width=259.7)
            evaluate_at_index_2 = evaluate_at_index_1.point.at(sp_rotate_grid_index_5.o.index)
            switch_6 = reroute_39.o.output.switch.integer(sp_rotate_grid_index_5.o.u_count, sp_rotate_grid_index_5.o.v_count)
            reroute_41 = g.Reroute(input=switch_6).props(width=19.0)
            switch_7 = reroute_39.o.output.switch.integer(sp_rotate_grid_index_5.o.v_count, sp_rotate_grid_index_5.o.u_count)
            reroute_42 = g.Reroute(input=switch_7).props(width=19.0)
        with g.Frame("Curvature matching"):
            reroute_43 = g.Reroute(input=reroute_28.o.output).props(width=19.0)
            sample_index_1 = (reroute_29 >> g.SampleIndex.point.vector(value=evaluate_at_index_2, index=g.Index())).props(hide=True)
            reroute_44 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            reroute_45 = g.Reroute(input=reroute_44.o.output.point.at(reroute_43).props(label="P0")).props(width=19.0)
            reroute_46 = g.Reroute(input=g.Reroute(input=reroute_41.o.output).props(width=19.0).o.output).props(width=19.0)
            evaluate_at_index_3 = reroute_44.o.output.point.at(reroute_43.o.output + reroute_46.o.output * 2).props(label="P12")
            evaluate_at_index_4 = reroute_44.o.output.point.at(reroute_43.o.output + reroute_46.o.output * 3).props(label="P13")
            evaluate_at_index_5 = reroute_44.o.output.point.at(reroute_43.o.output + reroute_46.o.output * 4).props(label="P14")
            reroute_47 = g.Reroute(input=reroute_44.o.output.point.at(reroute_43.o.output + reroute_46).props(label="P11")).props(width=19.0)
            sp_align_cvs_of_bezier_patch = SPAlignCVsOfBezierPatch(**{"Row 0": reroute_45, "Row 1": reroute_47, "Row 2": g.Reroute(input=evaluate_at_index_3).props(width=19.0), "Row 3": g.Reroute(input=evaluate_at_index_4).props(width=19.0), "Row 4": g.Reroute(input=evaluate_at_index_5).props(width=19.0)}, k=sp_rotate_grid_index.o.v_count, n=g.Reroute(input=reroute_42.o.output).props(width=19.0)).props(width=273.45)
            index_switch = g.IndexSwitch.vector(sp_grid_coordinates.o.index_v, (sp_align_cvs_of_bezier_patch.o.row_0, sp_align_cvs_of_bezier_patch.o.row_1, sp_align_cvs_of_bezier_patch.o.row_2, sp_align_cvs_of_bezier_patch.o.row_3, sp_align_cvs_of_bezier_patch.o.row_4))
        with g.Frame("Affect first rows only"):
            reroute_48 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)
            switch_8 = (reroute_48 <= reroute_11).switch.vector(g.Position(), index_switch)
        with g.Frame("Influence"):
            reroute_49 = g.Reroute(input=switch_8).props(width=19.0)
            mix = g.Mix.vector(influence, g.Mix.vector((reroute_48 < 1).props(hide=True), g.Position(), reroute_49).o.result_vector, reroute_49, clamp_factor=False)
        (
            SPSmoothShadingPassThrough(New=g.Reroute(input=sp_raise_degree_bezier_patch_intern_1.o.geometry).props(width=19.0), Reference=g.Reroute(input=reroute_10.o.output).props(width=19.0))
            >> g.SetPosition(position=mix.o.result_vector)
            >> self_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-5218.62, 428.86), None, (("Boolean", "Integer Math.016", "Value"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (1215.36, -240.78), "Frame.014", (("Boolean", "Reroute.024", "Output"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (936.38, -238.27), "Frame.015", (("Boolean", "Reroute.026", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (113.69, -35.81), "Frame.004", (("A", "Reroute.036", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (113.69, -188.66), "Frame.004", (("A", "Reroute.036", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (113.69, -341.51), "Frame.004", (("A", "Reroute.036", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (113.69, -494.35), "Frame.004", (("A", "Reroute.036", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (69.48, -35.91), "Frame", (("A", "Reroute.009", "Output"), ("B", "Reroute.025", "Output"), )),
            "Compare.014": ("FunctionNodeCompare", (32.22, -116.0), "Frame.003", (("A", "Reroute.009", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1199.52, -76.56), "Frame.005", (("Index", "Group.021", "Index"), ("Value", "Evaluate at Index.002", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (961.15, -53.21), "Frame.009", (("Index", "Group.026", "Index"), ("Value", "Evaluate at Index.009", "Value"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (1443.75, -65.48), "Frame.009", (("Index", "Group.027", "Index"), ("Value", "Group.029", "CP"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (806.49, -55.08), "Frame.012", (("Index", "Group.030", "Index"), ("Value", "Sample Index.006", "Value"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (654.89, -340.99), "Frame.020", (("Index", "Integer Math.015", "Value"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (656.14, -191.75), "Frame.020", (("Index", "Reroute.032", "Output"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (653.55, -495.21), "Frame.020", (("Index", "Integer Math.017", "Value"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (651.94, -646.39), "Frame.020", (("Index", "Integer Math.019", "Value"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.008": ("GeometryNodeFieldAtIndex", (649.19, -801.9), "Frame.020", (("Index", "Integer Math.021", "Value"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.009": ("GeometryNodeFieldAtIndex", (1322.55, -81.11), "Frame.012", (("Index", "Group.031", "Index"), ("Value", "Group.033", "CP"), )),
            "Frame": ("NodeFrame", (3826.11, 123.92), None, ()),
            "Frame.001": ("NodeFrame", (1225.51, -526.12), "Frame.013", ()),
            "Frame.002": ("NodeFrame", (322.87, -622.47), "Frame.013", ()),
            "Frame.003": ("NodeFrame", (4284.53, 162.56), None, ()),
            "Frame.004": ("NodeFrame", (-5399.68, -853.38), None, ()),
            "Frame.005": ("NodeFrame", (792.75, -636.32), None, ()),
            "Frame.006": ("NodeFrame", (704.65, -133.51), "Frame.009", ()),
            "Frame.007": ("NodeFrame", (2133.0, 512.88), None, ()),
            "Frame.008": ("NodeFrame", (246.5, -36.04), "Frame.012", ()),
            "Frame.009": ("NodeFrame", (369.0, 247.15), None, ()),
            "Frame.011": ("NodeFrame", (1394.88, -78.71), "Frame.015", ()),
            "Frame.012": ("NodeFrame", (-1677.5, 206.97), None, ()),
            "Frame.013": ("NodeFrame", (-4740.28, 661.68), None, ()),
            "Frame.014": ("NodeFrame", (832.09, -36.04), "Frame.013", ()),
            "Frame.015": ("NodeFrame", (885.21, -945.04), "Frame.013", ()),
            "Frame.020": ("NodeFrame", (2378.02, -258.32), None, ()),
            "Group": ("GeometryNodeGroup", (-5375.1, 572.94), None, (("Mesh Grid", "Reroute.008", "Output"), )),
            "Group Input": ("NodeGroupInput", (-5903.58, 19.12), None, ()),
            "Group Output": ("NodeGroupOutput", (5134.86, 0.0), None, (("Self", "Set Position.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (988.74, -105.17), "Frame.020", (("Row 0", "Reroute.085", "Output"), ("Row 1", "Reroute.086", "Output"), ("Row 2", "Reroute.031", "Output"), ("Row 3", "Reroute.013", "Output"), ("Row 4", "Reroute.087", "Output"), ("k", "Group.032", "V Count"), ("n", "Reroute.055", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (241.27, -88.05), "Frame.005", (("Enable", "Reroute.044", "Output"), ("U Count", "Reroute.040", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (133.81, -62.92), "Frame.015", (("Geometry", "Group.009", "Grid"), ("Iterations", "Integer Math.009", "Value"), ("U Count", "Reroute.048", "Output"), ("U|V", "Reroute.094", "Output"), ("V Count", "Reroute.052", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (111.5, -88.7), "Frame.014", (("Geometry", "Reroute.002", "Output"), ("Iterations", "Integer Math.008", "Value"), ("U Count", "Group", "U Count"), ("U|V", "Reroute.096", "Output"), ("V Count", "Group", "V Count"), )),
            "Group.006": ("GeometryNodeGroup", (1371.7, -49.92), "Frame.014", (("Geometry", "Group.005", "Geometry"), ("Iterations", "Integer Math.004", "Value"), ("U Count", "Group.005", "U Count"), ("U|V", "Boolean Math.010", "Boolean"), ("V Count", "Group.005", "V Count"), )),
            "Group.009": ("GeometryNodeGroup", (482.13, -115.61), "Frame.004", (("Grid", "Separate Bundle.001", "Grid"), ("U End", "Switch.015", "Output"), ("U Start", "Switch.009", "Output"), ("V End", "Switch.010", "Output"), ("V Start", "Switch.008", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (1069.12, -49.94), "Frame.015", (("Geometry", "Group.004", "Geometry"), ("Iterations", "Integer Math.005", "Value"), ("U Count", "Group.004", "U Count"), ("U|V", "Boolean Math.011", "Boolean"), ("V Count", "Group.004", "V Count"), )),
            "Group.018": ("GeometryNodeGroup", (382.51, -50.17), "Frame.007", (("Index", "Group.032", "Index"), ("U Count", "Group.032", "U Count"), )),
            "Group.021": ("GeometryNodeGroup", (494.37, -65.08), "Frame.005", (("Index", "Group.002", "Flipped index"), ("Side offset", "Reroute.058", "Output"), ("U Count", "Reroute.040", "Output"), ("V Count", "Reroute.039", "Output"), )),
            "Group.026": ("GeometryNodeGroup", (564.54, -274.76), "Frame.009", (("Side offset", "Integer Math.013", "Value"), ("U Count", "Reroute.028", "Output"), ("V Count", "Reroute.029", "Output"), )),
            "Group.027": ("GeometryNodeGroup", (1156.08, -268.55), "Frame.009", (("Side offset", "Integer Math.013", "Value"), ("U Count", "Group.026", "U Count"), ("V Count", "Group.026", "V Count"), )),
            "Group.029": ("GeometryNodeGroup", (1155.65, -55.95), "Frame.009", (("CP", "Evaluate at Index.001", "Value"), ("End Parameter", "Math.013", "Value"), ("U Count", "Reroute.028", "Output"), ("V Count", "Reroute.029", "Output"), )),
            "Group.030": ("GeometryNodeGroup", (421.89, -411.13), "Frame.012", (("Side offset", "Reroute.019", "Output"), ("U Count", "Reroute.047", "Output"), ("V Count", "Reroute.046", "Output"), )),
            "Group.031": ("GeometryNodeGroup", (998.01, -297.29), "Frame.012", (("Side offset", "Integer Math.018", "Value"), ("U Count", "Group.030", "U Count"), ("V Count", "Group.030", "V Count"), )),
            "Group.032": ("GeometryNodeGroup", (30.26, -74.95), "Frame.007", (("Side offset", "Reroute.043", "Output"), ("U Count", "Reroute.022", "Output"), ("V Count", "Reroute.011", "Output"), )),
            "Group.033": ("GeometryNodeGroup", (1015.67, -99.99), "Frame.012", (("CP", "Evaluate at Index.003", "Value"), ("End Parameter", "Group Input", "Portion end 2"), ("Start Parameter", "Math", "Value"), ("U Count", "Reroute.047", "Output"), ("V Count", "Reroute.046", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1307.56, -35.83), "Frame.020", (("0", "Group.001", "Row 0"), ("1", "Group.001", "Row 1"), ("2", "Group.001", "Row 2"), ("3", "Group.001", "Row 3"), ("4", "Group.001", "Row 4"), ("Index", "Group.018", "Index V"), )),
            "Index.003": ("GeometryNodeInputIndex", (30.11, -83.12), "Frame.008", ()),
            "Index.010": ("GeometryNodeInputIndex", (65.57, -237.71), "Frame.020", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (30.2, -156.44), "Frame.001", (("Value", "Reroute.025", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (458.98, -240.55), "Frame.001", (("Value", "Reroute.006", "Output"), ("Value#1", "Switch.014", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (474.77, -114.72), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Switch.012", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (195.56, -110.75), "Frame.001", (("Value", "Integer Math", "Value"), ("Value#1", "Group Input", "Keep a Free Row"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (634.78, -36.09), "Frame.001", (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (629.64, -167.9), "Frame.001", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.14, -121.44), "Frame.002", (("Value", "Reroute", "Output"), ("Value#1", "Switch.013", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (199.73, -36.26), "Frame.002", (("Value", "Integer Math.006", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (362.53, -61.73), "Frame.002", (("Value", "Integer Math.007", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (196.96, -169.32), "Frame.002", (("Value", "Integer Math.006", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (-5583.56, -578.68), None, (("Value", "Group Input", "Target Side"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (34.59, -479.05), "Frame.009", (("Value", "Reroute.030", "Output"), ("Value#1", "Reroute.030", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (195.35, -483.14), "Frame.009", (("Value#1", "Integer Math.011", "Value"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (375.66, -524.55), "Frame.009", (("Value", "Integer Math.012", "Value"), ("Value#1", "Integer Math.020", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (30.34, -615.7), "Frame.009", (("Value", "Reroute.057", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (446.71, -365.84), "Frame.020", (("Value", "Reroute.032", "Output"), ("Value#1", "Reroute.050", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (-5374.13, 433.09), None, (("Value", "Reroute.043", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (445.48, -514.99), "Frame.020", (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.022", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (837.31, -440.67), "Frame.012", (("Value#1", "Reroute.019", "Output"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (446.09, -685.1), "Frame.020", (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.023", "Value"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (190.97, -616.07), "Frame.009", (("Value", "Integer Math.014", "Value"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (449.17, -833.63), "Frame.020", (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.024", "Value"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (234.75, -578.03), "Frame.020", (("Value", "Reroute.050", "Output"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (234.75, -704.87), "Frame.020", (("Value", "Reroute.050", "Output"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (234.75, -831.72), "Frame.020", (("Value", "Reroute.050", "Output"), )),
            "Math": ("ShaderNodeMath", (820.75, -201.56), "Frame.012", (("Value#1", "Group Input", "Portion end 1"), )),
            "Math.013": ("ShaderNodeMath", (30.38, -40.1), "Frame.006", (("Value", "Group Input", "Tension"), )),
            "Mix": ("ShaderNodeMix", (430.93, -79.24), "Frame.003", (("A#1", "Mix.001", "Result#1"), ("B#1", "Reroute.074", "Output"), ("Factor", "Group Input", "Influence"), )),
            "Mix.001": ("ShaderNodeMix", (226.25, -36.14), "Frame.003", (("A#1", "Position.003", "Position"), ("B#1", "Reroute.074", "Output"), ("Factor", "Compare.014", "Result"), )),
            "Position": ("GeometryNodeInputPosition", (29.94, -45.92), "Frame.008", ()),
            "Position.003": ("GeometryNodeInputPosition", (29.99, -164.14), "Frame.003", ()),
            "Position.004": ("GeometryNodeInputPosition", (53.6, -246.74), "Frame", ()),
            "Reroute": ("NodeReroute", (-4845.15, 435.85), None, (("Input", "Switch.011", "Output"), )),
            "Reroute.001": ("NodeReroute", (378.53, -115.43), "Frame.001", (("Input", "Integer Math.003", "Value"), )),
            "Reroute.002": ("NodeReroute", (35.21, -36.37), "Frame.014", (("Input", "Reroute.008", "Output"), )),
            "Reroute.003": ("NodeReroute", (-5114.54, -674.3), None, (("Input", "Group Input", "Switch U and V"), )),
            "Reroute.004": ("NodeReroute", (1112.92, -115.03), "Frame.005", (("Input", "Switch.003", "Output"), )),
            "Reroute.005": ("NodeReroute", (2820.07, 384.99), None, (("Input", "Group.018", "Index U"), )),
            "Reroute.006": ("NodeReroute", (332.52, -217.91), "Frame.001", (("Input", "Integer Math", "Value"), )),
            "Reroute.007": ("NodeReroute", (1110.95, -146.59), "Frame.005", (("Input", "Switch.001", "Output"), )),
            "Reroute.008": ("NodeReroute", (-5419.7, 604.22), None, (("Input", "Group Input", "Self"), )),
            "Reroute.009": ("NodeReroute", (35.21, -114.66), "Frame", (("Input", "Group.018", "Index V"), )),
            "Reroute.010": ("NodeReroute", (551.12, -372.52), "Frame.014", (("Input", "Reroute.096", "Output"), )),
            "Reroute.011": ("NodeReroute", (1955.14, 473.21), None, (("Input", "Group.006", "V Count"), )),
            "Reroute.012": ("NodeReroute", (94.37, -134.87), "Frame.011", (("Input", "Reroute.015", "Output"), )),
            "Reroute.013": ("NodeReroute", (884.65, -571.39), "Frame.020", (("Input", "Evaluate at Index.007", "Value"), )),
            "Reroute.014": ("NodeReroute", (856.91, -44.97), "Frame.005", (("Input", "Reroute.017", "Output"), )),
            "Reroute.015": ("NodeReroute", (1199.84, -368.86), "Frame.015", (("Input", "Reroute.026", "Output"), )),
            "Reroute.016": ("NodeReroute", (-5425.5, -615.87), None, (("Input", "Integer Math.010", "Value"), )),
            "Reroute.017": ("NodeReroute", (35.21, -46.62), "Frame.005", (("Input", "Reroute.030", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -428.91), "Frame.012", (("Input", "Reroute.037", "Output"), )),
            "Reroute.019": ("NodeReroute", (93.12, -460.92), "Frame.012", (("Input", "Reroute.023", "Output"), )),
            "Reroute.020": ("NodeReroute", (40.77, -48.52), "Frame.011", (("Input", "Group.010", "U Count"), )),
            "Reroute.021": ("NodeReroute", (35.21, -77.23), "Frame.011", (("Input", "Group.010", "V Count"), )),
            "Reroute.022": ("NodeReroute", (1963.29, 494.76), None, (("Input", "Group.006", "U Count"), )),
            "Reroute.023": ("NodeReroute", (-2005.91, -754.43), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.024": ("NodeReroute", (1097.54, -370.12), "Frame.014", (("Input", "Reroute.010", "Output"), )),
            "Reroute.025": ("NodeReroute", (1092.05, -590.38), "Frame.013", (("Input", "Group Input", "Continuity Level"), )),
            "Reroute.026": ("NodeReroute", (817.51, -368.86), "Frame.015", (("Input", "Reroute.095", "Output"), )),
            "Reroute.027": ("NodeReroute", (-146.92, -697.94), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.028": ("NodeReroute", (289.74, -233.06), "Frame.009", (("Input", "Reroute.027", "Output"), )),
            "Reroute.029": ("NodeReroute", (300.77, -259.42), "Frame.009", (("Input", "Reroute.033", "Output"), )),
            "Reroute.030": ("NodeReroute", (270.21, -608.7), None, (("Input", "Reroute.054", "Output"), )),
            "Reroute.031": ("NodeReroute", (884.65, -540.39), "Frame.020", (("Input", "Evaluate at Index.006", "Value"), )),
            "Reroute.032": ("NodeReroute", (394.3, -536.97), "Frame.020", (("Input", "Reroute.005", "Output"), )),
            "Reroute.033": ("NodeReroute", (-146.92, -728.79), None, (("Input", "Reroute.038", "Output"), )),
            "Reroute.034": ("NodeReroute", (-146.92, -667.09), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.035": ("NodeReroute", (52.39, -450.56), "Frame.012", (("Input", "Reroute.038", "Output"), )),
            "Reroute.036": ("NodeReroute", (43.95, -266.58), "Frame.004", (("Input", "Reroute.056", "Output"), )),
            "Reroute.037": ("NodeReroute", (-2005.91, -694.27), None, (("Input", "Switch", "Output"), )),
            "Reroute.038": ("NodeReroute", (-2005.91, -724.35), None, (("Input", "Switch.002", "Output"), )),
            "Reroute.039": ("NodeReroute", (58.11, -237.35), "Frame.005", (("Input", "Reroute.027", "Output"), )),
            "Reroute.040": ("NodeReroute", (55.01, -261.88), "Frame.005", (("Input", "Reroute.033", "Output"), )),
            "Reroute.041": ("NodeReroute", (35.21, -411.91), "Frame.004", (("Input", "Group Input", "Perpendicular Offset"), )),
            "Reroute.042": ("NodeReroute", (4494.27, 572.52), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.043": ("NodeReroute", (-5505.7, 252.88), None, (("Input", "Group Input", "Self Side"), )),
            "Reroute.044": ("NodeReroute", (-146.92, -636.24), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.045": ("NodeReroute", (622.94, -343.32), "Frame.020", (("Input", "Sample Index.007", "Value"), )),
            "Reroute.046": ("NodeReroute", (96.14, -431.39), "Frame.012", (("Input", "Reroute.018", "Output"), )),
            "Reroute.047": ("NodeReroute", (91.14, -411.5), "Frame.012", (("Input", "Reroute.035", "Output"), )),
            "Reroute.048": ("NodeReroute", (35.21, -1047.69), "Frame.013", (("Input", "Separate Bundle.001", "U Count"), )),
            "Reroute.049": ("NodeReroute", (-2005.91, -634.11), None, (("Input", "Reroute.051", "Output"), )),
            "Reroute.050": ("NodeReroute", (133.8, -446.28), "Frame.020", (("Input", "Reroute.063", "Output"), )),
            "Reroute.051": ("NodeReroute", (-5101.77, -607.16), None, (("Input", "Group Input", "Invert"), )),
            "Reroute.052": ("NodeReroute", (35.96, -1068.13), "Frame.013", (("Input", "Separate Bundle.001", "V Count"), )),
            "Reroute.053": ("NodeReroute", (-2005.91, -664.19), None, (("Input", "Group.010", "Geometry"), )),
            "Reroute.054": ("NodeReroute", (-146.92, -759.64), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.055": ("NodeReroute", (35.27, -317.61), "Frame.020", (("Input", "Reroute.004", "Output"), )),
            "Reroute.056": ("NodeReroute", (-5375.73, -784.23), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.057": ("NodeReroute", (-143.89, -788.3), None, (("Input", "Reroute.056", "Output"), )),
            "Reroute.058": ("NodeReroute", (62.48, -301.18), "Frame.005", (("Input", "Reroute.057", "Output"), )),
            "Reroute.059": ("NodeReroute", (4473.92, 548.1), None, (("Input", "Group.006", "Geometry"), )),
            "Reroute.063": ("NodeReroute", (35.21, -344.0), "Frame.020", (("Input", "Reroute.007", "Output"), )),
            "Reroute.074": ("NodeReroute", (167.19, -260.09), "Frame.003", (("Input", "Switch.004", "Output"), )),
            "Reroute.085": ("NodeReroute", (884.65, -478.39), "Frame.020", (("Input", "Evaluate at Index.005", "Value"), )),
            "Reroute.086": ("NodeReroute", (884.65, -509.39), "Frame.020", (("Input", "Evaluate at Index.004", "Value"), )),
            "Reroute.087": ("NodeReroute", (884.65, -602.39), "Frame.020", (("Input", "Evaluate at Index.008", "Value"), )),
            "Reroute.094": ("NodeReroute", (35.21, -368.86), "Frame.015", (("Input", "Reroute.003", "Output"), )),
            "Reroute.095": ("NodeReroute", (401.18, -368.86), "Frame.015", (("Input", "Reroute.094", "Output"), )),
            "Reroute.096": ("NodeReroute", (45.69, -370.37), "Frame.014", (("Input", "Boolean Math.002", "Boolean"), )),
            "SP - Smooth Shading Pass Through": ("GeometryNodeGroup", (4722.42, 351.69), None, (("New", "Reroute.059", "Output"), ("Reference", "Reroute.042", "Output"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (209.76, -59.37), "Frame.008", (("Geometry", "Group.010", "Geometry"), ("Index", "Index.003", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (242.37, -210.65), "Frame.020", (("Geometry", "Reroute.034", "Output"), ("Index", "Index.010", "Index"), ("Value", "Evaluate at Index", "Value"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-5491.7, 212.66), None, (("Bundle", "Group Input", "Target Geom Info"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (4944.86, 196.5), None, (("Geometry", "SP - Smooth Shading Pass Through", "New"), ("Position", "Mix", "Result#1"), )),
            "Switch": ("GeometryNodeSwitch", (129.12, -39.23), "Frame.011", (("False", "Reroute.021", "Output"), ("Switch", "Reroute.012", "Output"), ("True", "Reroute.020", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (926.86, -179.65), "Frame.005", (("False", "Group.021", "U Count"), ("Switch", "Reroute.014", "Output"), ("True", "Group.021", "V Count"), )),
            "Switch.002": ("GeometryNodeSwitch", (128.88, -79.0), "Frame.011", (("False", "Reroute.020", "Output"), ("Switch", "Reroute.012", "Output"), ("True", "Reroute.021", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (932.09, -35.84), "Frame.005", (("False", "Group.021", "V Count"), ("Switch", "Reroute.014", "Output"), ("True", "Group.021", "U Count"), )),
            "Switch.004": ("GeometryNodeSwitch", (255.24, -197.82), "Frame", (("False", "Position.004", "Position"), ("Switch", "Compare.011", "Result"), ("True", "Index Switch", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (276.36, -37.85), "Frame.004", (("Switch", "Compare.001", "Result"), ("True", "Reroute.041", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (276.36, -192.08), "Frame.004", (("Switch", "Compare.002", "Result"), ("True", "Reroute.041", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (276.36, -346.3), "Frame.004", (("Switch", "Compare.003", "Result"), ("True", "Reroute.041", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (-5060.12, 447.9), None, (("False", "Group", "U Count"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Group", "V Count"), )),
            "Switch.012": ("GeometryNodeSwitch", (611.32, -302.27), "Frame.014", (("False", "Group.005", "V Count"), ("Switch", "Reroute.010", "Output"), ("True", "Group.005", "U Count"), )),
            "Switch.013": ("GeometryNodeSwitch", (135.28, -843.33), "Frame.013", (("False", "Reroute.048", "Output"), ("Switch", "Reroute.003", "Output"), ("True", "Reroute.052", "Output"), )),
            "Switch.014": ("GeometryNodeSwitch", (450.51, -223.28), "Frame.015", (("False", "Group.004", "V Count"), ("Switch", "Reroute.095", "Output"), ("True", "Group.004", "U Count"), )),
            "Switch.015": ("GeometryNodeSwitch", (276.36, -500.53), "Frame.004", (("Switch", "Compare.004", "Result"), ("True", "Reroute.041", "Output"), )),
        }