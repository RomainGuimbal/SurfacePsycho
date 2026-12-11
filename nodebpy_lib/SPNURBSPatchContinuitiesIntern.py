from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropOrExtendBezierPatchIntern import SPCropOrExtendBezierPatchIntern
from nodebpy_lib.SPRaiseDegreeBezierPatchIntern import SPRaiseDegreeBezierPatchIntern
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.SPTrimRangeBezierPatch import SPTrimRangeBezierPatch
from nodebpy_lib.utils.SPAlignCVsOfBezierPatch import SPAlignCVsOfBezierPatch
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.index_utils.SPFlipGridIndex import SPFlipGridIndex
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPNURBSPatchContinuitiesIntern(CustomGeometryGroup):
    _name = "SP - NURBS Patch Continuities [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_nurbs_patch_continuities_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.geometry("Target")
        target_u_count = tree.inputs.integer("Target U Count", 0, min_value=0)
        target_v_count = tree.inputs.integer("Target V Count", 0, min_value=0)
        target_side = tree.inputs.integer("Target Side", 0, structure_type="SINGLE", force_non_field=True)
        self_side = tree.inputs.integer("Self Side", 0, min_value=-3, max_value=3, structure_type="SINGLE", force_non_field=True)
        invert = tree.inputs.boolean("Invert", True, structure_type="SINGLE", force_non_field=True)
        continuity_level = tree.inputs.integer("Continuity Level", 0, structure_type="SINGLE", force_non_field=True)
        tension = tree.inputs.float("Tension", 0.5, min_value=-10_000.0, max_value=10_000.0)
        keep_a_free_row = tree.inputs.boolean("Keep a Free Row", False)
        switch_u_and_v = tree.inputs.boolean("Switch U and V", False)
        influence = tree.inputs.float("Influence", 0.5, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_end_1 = tree.inputs.float("Portion end 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_end_2 = tree.inputs.float("Portion end 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        offset_parallel = tree.inputs.float("Offset Parallel", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=switch_u_and_v).props(label="Switch U and V", width=19.0)
        reroute_1 = g.Reroute(input=geometry).props(width=19.0)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_1}).props(width=254.48)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=target_side % 4).props(label="Target side", width=19.0)
        with g.Frame("Offset parallel"):
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_5 = g.Reroute(input=offset_parallel).props(width=19.0)
            sp_crop_or_extend_bezier_patch_intern = SPCropOrExtendBezierPatchIntern(Grid=target, **{"U Start": g.Compare.integer.equal(reroute_4, 1).o.result.switch.float(1.0, reroute_5), "U End": g.Compare.integer.equal(reroute_4, 3).o.result.switch.float(1.0, reroute_5), "V Start": g.Compare.integer.equal(reroute_4, 0).o.result.switch.float(1.0, reroute_5), "V End": g.Compare.integer.equal(reroute_4, 2).o.result.switch.float(1.0, reroute_5)}).props(width=337.31)
        reroute_6 = g.Reroute(input=self_side).props(width=19.0)
        boolean_math = g.BooleanMath.l_or(reroute_6.o.output % 2).props(label="To convert", width=100.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=invert).props(label="Invert", width=19.0).o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output).props(width=19.0)
        integer_math = (reroute_9.o.output + 2) % 4
        reroute_10 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=boolean_math.o.boolean).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        boolean_math_1 = (~g.Reroute(input=reroute_15.o.output).props(width=19.0).o.output).props(width=100.0, hide=True)
        switch = boolean_math.o.boolean.switch.integer(sp_retrieve_grid_size.o.u_count, sp_retrieve_grid_size.o.v_count)
        reroute_16 = g.Reroute(input=switch).props(label="Seem direction", width=19.0)
        switch_1 = reroute.o.output.switch.integer(target_u_count, target_v_count)
        with g.Frame("Seem direction count adapt"):
            integer_math_1 = reroute_16.o.output - switch_1
            integer_math_2 = abs(integer_math_1.min(0)).props(width=100.0, hide=True)
            integer_math_3 = integer_math_1.max(0)
        sp_raise_degree_bezier_patch_intern = SPRaiseDegreeBezierPatchIntern(Geometry=reroute_2, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "U|V": reroute_14}, Iterations=integer_math_2).props(width=142.65)
        switch_2 = reroute_15.o.output.switch.integer(sp_raise_degree_bezier_patch_intern.o.v_count, sp_raise_degree_bezier_patch_intern.o.u_count).props(label="Available rows", hide=True)
        sp_raise_degree_bezier_patch_intern_1 = SPRaiseDegreeBezierPatchIntern(Geometry=sp_crop_or_extend_bezier_patch_intern, **{"U Count": target_u_count, "V Count": target_v_count, "U|V": reroute_10}, Iterations=integer_math_3)
        switch_3 = reroute_11.o.output.switch.integer(sp_raise_degree_bezier_patch_intern_1.o.v_count, sp_raise_degree_bezier_patch_intern_1.o.u_count).props(label="Available rows", hide=True)
        with g.Frame("Tangent count adapt"):
            integer_math_4 = continuity_level + 1
            integer_math_5 = g.IntegerMath(value=integer_math_4, value_001=keep_a_free_row).props(width=100.0, hide=True)
            reroute_17 = g.Reroute(input=integer_math_5.o.value).props(label="Needed rows (seem direction)", width=19.0)
            integer_math_6 = (reroute_17.o.output - switch_2).props(hide=True).max(0)
            integer_math_7 = (g.Reroute(input=integer_math_4).props(label="Needed rows", width=19.0).o.output - switch_3).props(hide=True)
            integer_math_8 = integer_math_7.max(0)
        sp_raise_degree_bezier_patch_intern_2 = SPRaiseDegreeBezierPatchIntern(Geometry=sp_raise_degree_bezier_patch_intern, **{"U Count": sp_raise_degree_bezier_patch_intern.o.u_count, "V Count": sp_raise_degree_bezier_patch_intern.o.v_count, "U|V": boolean_math_1}, Iterations=integer_math_6)
        with g.Frame("Smooth shading"):
            set_shade_smooth = (
                sp_raise_degree_bezier_patch_intern_2
                >> g.SetShadeSmooth.face(shade_smooth=g.SampleIndex.point.boolean(reroute_2, g.IsFaceSmooth()))
            )
        with g.Frame():
            sp_rotate_grid_index = SPRotateGridIndex(**{"Side offset": reroute_6, "U Count": sp_raise_degree_bezier_patch_intern_2.o.u_count, "V Count": sp_raise_degree_bezier_patch_intern_2.o.v_count}).props(width=259.7)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": sp_rotate_grid_index.o.u_count}, Index=sp_rotate_grid_index.o.index)
        reroute_18 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        sp_raise_degree_bezier_patch_intern_3 = SPRaiseDegreeBezierPatchIntern(Geometry=sp_raise_degree_bezier_patch_intern_1, **{"U Count": sp_raise_degree_bezier_patch_intern_1.o.u_count, "V Count": sp_raise_degree_bezier_patch_intern_1.o.v_count, "U|V": (~reroute_12.o.output).props(width=100.0, hide=True)}, Iterations=integer_math_8)
        with g.Frame():
            reroute_19 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            reroute_20 = g.Reroute(input=sp_raise_degree_bezier_patch_intern_3.o.u_count).props(width=19.0)
            reroute_21 = g.Reroute(input=sp_raise_degree_bezier_patch_intern_3.o.v_count).props(width=19.0)
            switch_4 = reroute_19.o.output.switch.integer(reroute_21, reroute_20).props(hide=True)
            switch_5 = reroute_19.o.output.switch.integer(reroute_20, reroute_21).props(hide=True)
        reroute_22 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=g.Reroute(input=reroute_22.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=g.Reroute(input=sp_raise_degree_bezier_patch_intern_3.o.geometry).props(width=19.0).o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=switch_4).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_25.o.output).props(width=19.0)
        reroute_27 = g.Reroute(input=switch_5).props(width=19.0)
        with g.Frame("Portion"):
            with g.Frame():
                sample_index = g.SampleIndex.point.vector(sp_raise_degree_bezier_patch_intern_3, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
            reroute_28 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
            reroute_29 = g.Reroute(input=g.Reroute(input=reroute_25.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_30 = g.Reroute(input=g.Reroute(input=reroute_27.o.output).props(width=19.0).o.output).props(width=19.0)
            sp_rotate_grid_index_1 = SPRotateGridIndex(**{"Side offset": reroute_28, "U Count": reroute_30, "V Count": reroute_29}).props(width=259.7)
            sp_rotate_grid_index_2 = SPRotateGridIndex(**{"Side offset": g.IntegerMath.subtract(value_001=reroute_28).props(hide=True), "U Count": sp_rotate_grid_index_1.o.u_count, "V Count": sp_rotate_grid_index_1.o.v_count}).props(width=259.7)
            sp_trim_range_bezier_patch = SPTrimRangeBezierPatch(CP=sample_index.o.value.point.at(sp_rotate_grid_index_1.o.index), **{"Start Parameter": (1.0 - portion_end_1).props(hide=True), "End Parameter": portion_end_2, "U Count": reroute_30, "V Count": reroute_29}).props(width=230.7)
            evaluate_at_index = sp_trim_range_bezier_patch.o.cp.point.at(sp_rotate_grid_index_2.o.index)
        reroute_31 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
        with g.Frame("Tension"):
            with g.Frame("Tension"):
                math_1 = (tension + 1.0).props(label="+1", hide=True)
            integer_math_9 = (1 - g.IntegerMath.multiply(reroute_23, 2) + integer_math).props(hide=True)
            reroute_32 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
            reroute_33 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
            sp_rotate_grid_index_3 = SPRotateGridIndex(**{"Side offset": integer_math_9, "U Count": reroute_32, "V Count": reroute_33}).props(width=259.7)
            sp_rotate_grid_index_4 = SPRotateGridIndex(**{"Side offset": integer_math_9, "U Count": sp_rotate_grid_index_3.o.u_count, "V Count": sp_rotate_grid_index_3.o.v_count}).props(width=237.83)
            sp_trim_range_bezier_patch_1 = SPTrimRangeBezierPatch(CP=evaluate_at_index.point.at(sp_rotate_grid_index_3.o.index), **{"End Parameter": math_1, "U Count": reroute_32, "V Count": reroute_33}).props(width=230.7)
            evaluate_at_index_1 = sp_trim_range_bezier_patch_1.o.cp.point.at(sp_rotate_grid_index_4.o.index)
        with g.Frame("Side select"):
            reroute_34 = g.Reroute(input=g.Reroute(input=reroute_23.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_35 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
            sp_rotate_grid_index_5 = SPRotateGridIndex(Index=SPFlipGridIndex(Enable=reroute_8, **{"U Count": reroute_35}).props(width=186.73), **{"Side offset": g.Reroute(input=reroute_9.o.output).props(width=19.0), "U Count": reroute_35, "V Count": g.Reroute(input=reroute_26.o.output).props(width=19.0)}).props(width=259.7)
            evaluate_at_index_2 = evaluate_at_index_1.point.at(sp_rotate_grid_index_5.o.index)
            switch_6 = reroute_34.o.output.switch.integer(sp_rotate_grid_index_5.o.u_count, sp_rotate_grid_index_5.o.v_count)
            reroute_36 = g.Reroute(input=switch_6).props(width=19.0)
            switch_7 = reroute_34.o.output.switch.integer(sp_rotate_grid_index_5.o.v_count, sp_rotate_grid_index_5.o.u_count)
            reroute_37 = g.Reroute(input=switch_7).props(width=19.0)
        with g.Frame("Curvature matching"):
            reroute_38 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
            sample_index_1 = (reroute_24 >> g.SampleIndex.point.vector(value=evaluate_at_index_2, index=g.Index())).props(hide=True)
            reroute_39 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            reroute_40 = g.Reroute(input=reroute_39.o.output.point.at(reroute_38).props(label="P0")).props(width=19.0)
            reroute_41 = g.Reroute(input=g.Reroute(input=reroute_36.o.output).props(width=19.0).o.output).props(width=19.0)
            evaluate_at_index_3 = reroute_39.o.output.point.at(reroute_38.o.output + reroute_41.o.output * 2).props(label="P12")
            evaluate_at_index_4 = reroute_39.o.output.point.at(reroute_38.o.output + reroute_41.o.output * 3).props(label="P13")
            evaluate_at_index_5 = reroute_39.o.output.point.at(reroute_38.o.output + reroute_41.o.output * 4).props(label="P14")
            reroute_42 = g.Reroute(input=reroute_39.o.output.point.at(reroute_38.o.output + reroute_41).props(label="P11")).props(width=19.0)
            sp_align_cvs_of_bezier_patch = SPAlignCVsOfBezierPatch(**{"Row 0": reroute_40, "Row 1": reroute_42, "Row 2": g.Reroute(input=evaluate_at_index_3).props(width=19.0), "Row 3": g.Reroute(input=evaluate_at_index_4).props(width=19.0), "Row 4": g.Reroute(input=evaluate_at_index_5).props(width=19.0)}, k=sp_rotate_grid_index.o.v_count, n=g.Reroute(input=reroute_37.o.output).props(width=19.0)).props(width=273.45)
            index_switch = g.IndexSwitch.vector(sp_grid_coordinates.o.index_v, (sp_align_cvs_of_bezier_patch.o.row_0, sp_align_cvs_of_bezier_patch.o.row_1, sp_align_cvs_of_bezier_patch.o.row_2, sp_align_cvs_of_bezier_patch.o.row_3, sp_align_cvs_of_bezier_patch.o.row_4))
        with g.Frame("Affect first rows only"):
            reroute_43 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)
            switch_8 = (reroute_43 <= continuity_level).switch.vector(g.Position(), index_switch)
        with g.Frame("Influence"):
            reroute_44 = g.Reroute(input=switch_8).props(width=19.0)
            mix = g.Mix.vector(influence, g.Mix.vector((reroute_43 < 1).props(hide=True), g.Position(), reroute_44).o.result_vector, reroute_44, clamp_factor=False)
        set_shade_smooth >> g.SetPosition(position=mix.o.result_vector) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-4917.61, 409.73), None, (("Boolean", "Integer Math.016", "Value"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (-2838.86, 372.65), None, (("Boolean", "Reroute.024", "Output"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (-2979.43, -645.13), None, (("Boolean", "Reroute.026", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (113.69, -35.95), "Frame.004", (("A", "Reroute.036", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (113.69, -188.8), "Frame.004", (("A", "Reroute.036", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (113.69, -341.64), "Frame.004", (("A", "Reroute.036", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (113.69, -494.49), "Frame.004", (("A", "Reroute.036", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (76.32, -35.77), "Frame", (("A", "Reroute.009", "Output"), ("B", "Group Input", "Continuity Level"), )),
            "Compare.014": ("FunctionNodeCompare", (32.44, -115.8), "Frame.003", (("A", "Reroute.009", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1183.45, -87.04), "Frame.005", (("Index", "Group.021", "Index"), ("Value", "Evaluate at Index.002", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (984.4, -53.4), "Frame.009", (("Index", "Group.026", "Index"), ("Value", "Evaluate at Index.009", "Value"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (1467.0, -65.67), "Frame.009", (("Index", "Group.027", "Index"), ("Value", "Group.029", "CP"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (806.49, -43.29), "Frame.012", (("Index", "Group.030", "Index"), ("Value", "Sample Index.006", "Value"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (654.89, -340.99), "Frame.020", (("Index", "Integer Math.015", "Value"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (656.14, -191.75), "Frame.020", (("Index", "Reroute.032", "Output"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (653.55, -495.21), "Frame.020", (("Index", "Integer Math.017", "Value"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (651.94, -646.39), "Frame.020", (("Index", "Integer Math.019", "Value"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.008": ("GeometryNodeFieldAtIndex", (649.19, -801.9), "Frame.020", (("Index", "Integer Math.021", "Value"), ("Value", "Reroute.045", "Output"), )),
            "Evaluate at Index.009": ("GeometryNodeFieldAtIndex", (1322.55, -69.31), "Frame.012", (("Index", "Group.031", "Index"), ("Value", "Group.033", "CP"), )),
            "Frame": ("NodeFrame", (4271.0, 164.68), None, ()),
            "Frame.001": ("NodeFrame", (-3646.59, 98.51), None, ()),
            "Frame.002": ("NodeFrame", (-4551.35, 2.15), None, ()),
            "Frame.003": ("NodeFrame", (4743.0, 180.04), None, ()),
            "Frame.004": ("NodeFrame", (-5089.19, -755.44), None, ()),
            "Frame.005": ("NodeFrame", (1184.51, -667.55), None, ()),
            "Frame.006": ("NodeFrame", (700.41, -133.51), "Frame.009", ()),
            "Frame.007": ("NodeFrame", (2540.12, 430.94), None, ()),
            "Frame.008": ("NodeFrame", (246.23, -36.04), "Frame.012", ()),
            "Frame.009": ("NodeFrame", (624.71, 149.74), None, ()),
            "Frame.010": ("NodeFrame", (2533.76, 768.21), None, ()),
            "Frame.011": ("NodeFrame", (-2371.52, -480.65), None, ()),
            "Frame.012": ("NodeFrame", (-1398.23, 195.18), None, ()),
            "Frame.020": ("NodeFrame", (2835.73, -258.32), None, ()),
            "Group": ("GeometryNodeGroup", (-5074.09, 553.81), None, (("Mesh Grid", "Reroute.008", "Output"), )),
            "Group Input": ("NodeGroupInput", (-5602.57, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (5592.57, 0.0), None, (("Geometry", "Set Position.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (988.74, -105.17), "Frame.020", (("Row 0", "Reroute.085", "Output"), ("Row 1", "Reroute.086", "Output"), ("Row 2", "Reroute.031", "Output"), ("Row 3", "Reroute.013", "Output"), ("Row 4", "Reroute.087", "Output"), ("k", "Group.032", "V Count"), ("n", "Reroute.055", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (241.27, -88.29), "Frame.005", (("Enable", "Reroute.044", "Output"), ("U Count", "Reroute.040", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-3768.24, -469.33), None, (("Geometry", "Group.008", "Grid"), ("Iterations", "Integer Math.009", "Value"), ("U Count", "Group Input", "Target U Count"), ("U|V", "Reroute.094", "Output"), ("V Count", "Group Input", "Target V Count"), )),
            "Group.005": ("GeometryNodeGroup", (-3937.18, 563.51), None, (("Geometry", "Reroute.002", "Output"), ("Iterations", "Integer Math.008", "Value"), ("U Count", "Group", "U Count"), ("U|V", "Reroute.096", "Output"), ("V Count", "Group", "V Count"), )),
            "Group.006": ("GeometryNodeGroup", (-2682.52, 563.51), None, (("Geometry", "Group.005", "Geometry"), ("Iterations", "Integer Math.004", "Value"), ("U Count", "Group.005", "U Count"), ("U|V", "Boolean Math.010", "Boolean"), ("V Count", "Group.005", "V Count"), )),
            "Group.008": ("GeometryNodeGroup", (513.04, -171.7), "Frame.004", (("Grid", "Group Input", "Target"), ("U End", "Switch.015", "Output"), ("U Start", "Switch.009", "Output"), ("V End", "Switch.010", "Output"), ("V Start", "Switch.008", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-2846.7, -456.81), None, (("Geometry", "Group.004", "Geometry"), ("Iterations", "Integer Math.005", "Value"), ("U Count", "Group.004", "U Count"), ("U|V", "Boolean Math.011", "Boolean"), ("V Count", "Group.004", "V Count"), )),
            "Group.018": ("GeometryNodeGroup", (382.24, -29.99), "Frame.007", (("Index", "Group.032", "Index"), ("U Count", "Group.032", "U Count"), )),
            "Group.021": ("GeometryNodeGroup", (494.37, -65.32), "Frame.005", (("Index", "Group.002", "Flipped index"), ("Side offset", "Reroute.058", "Output"), ("U Count", "Reroute.040", "Output"), ("V Count", "Reroute.039", "Output"), )),
            "Group.026": ("GeometryNodeGroup", (560.03, -274.96), "Frame.009", (("Side offset", "Integer Math.013", "Value"), ("U Count", "Reroute.028", "Output"), ("V Count", "Reroute.029", "Output"), )),
            "Group.027": ("GeometryNodeGroup", (1179.33, -268.74), "Frame.009", (("Side offset", "Integer Math.013", "Value"), ("U Count", "Group.026", "U Count"), ("V Count", "Group.026", "V Count"), )),
            "Group.029": ("GeometryNodeGroup", (1178.91, -56.15), "Frame.009", (("CP", "Evaluate at Index.001", "Value"), ("End Parameter", "Math.013", "Value"), ("U Count", "Reroute.028", "Output"), ("V Count", "Reroute.029", "Output"), )),
            "Group.030": ("GeometryNodeGroup", (421.89, -399.34), "Frame.012", (("Side offset", "Reroute.019", "Output"), ("U Count", "Reroute.047", "Output"), ("V Count", "Reroute.046", "Output"), )),
            "Group.031": ("GeometryNodeGroup", (998.01, -285.5), "Frame.012", (("Side offset", "Integer Math.018", "Value"), ("U Count", "Group.030", "U Count"), ("V Count", "Group.030", "V Count"), )),
            "Group.032": ("GeometryNodeGroup", (29.99, -54.76), "Frame.007", (("Side offset", "Reroute.043", "Output"), ("U Count", "Group.006", "U Count"), ("V Count", "Group.006", "V Count"), )),
            "Group.033": ("GeometryNodeGroup", (1015.67, -88.2), "Frame.012", (("CP", "Evaluate at Index.003", "Value"), ("End Parameter", "Group Input", "Portion end 2"), ("Start Parameter", "Math", "Value"), ("U Count", "Reroute.047", "Output"), ("V Count", "Reroute.046", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1307.56, -35.83), "Frame.020", (("0", "Group.001", "Row 0"), ("1", "Group.001", "Row 1"), ("2", "Group.001", "Row 2"), ("3", "Group.001", "Row 3"), ("4", "Group.001", "Row 4"), ("Index", "Group.018", "Index V"), )),
            "Index.003": ("GeometryNodeInputIndex", (30.39, -71.33), "Frame.008", ()),
            "Index.010": ("GeometryNodeInputIndex", (65.57, -237.71), "Frame.020", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (30.15, -174.97), "Frame.001", (("Value", "Group Input", "Continuity Level"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (452.11, -270.85), "Frame.001", (("Value", "Reroute.006", "Output"), ("Value#1", "Switch.014", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (472.86, -114.65), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Switch.012", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (209.15, -118.73), "Frame.001", (("Value", "Integer Math", "Value"), ("Value#1", "Group Input", "Keep a Free Row"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (632.87, -36.02), "Frame.001", (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (622.77, -198.2), "Frame.001", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.35, -121.37), "Frame.002", (("Value", "Reroute", "Output"), ("Value#1", "Switch.013", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (199.94, -36.19), "Frame.002", (("Value", "Integer Math.006", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (362.74, -61.65), "Frame.002", (("Value", "Integer Math.007", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (197.17, -169.24), "Frame.002", (("Value", "Integer Math.006", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (-5354.81, -607.16), None, (("Value", "Group Input", "Target Side"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (30.08, -479.25), "Frame.009", (("Value", "Reroute.030", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (190.85, -483.34), "Frame.009", (("Value#1", "Integer Math.011", "Value"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (371.16, -524.74), "Frame.009", (("Value", "Integer Math.012", "Value"), ("Value#1", "Integer Math.020", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (236.14, -700.95), None, (("Value", "Reroute.057", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (446.71, -365.84), "Frame.020", (("Value", "Reroute.032", "Output"), ("Value#1", "Reroute.050", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (-5073.12, 413.97), None, (("Value", "Reroute.043", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (445.48, -514.99), "Frame.020", (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.022", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (837.31, -428.88), "Frame.012", (("Value#1", "Reroute.019", "Output"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (446.09, -685.1), "Frame.020", (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.023", "Value"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (404.86, -700.17), None, (("Value", "Integer Math.014", "Value"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (449.17, -833.63), "Frame.020", (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.024", "Value"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (234.75, -578.03), "Frame.020", (("Value", "Reroute.050", "Output"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (234.75, -704.87), "Frame.020", (("Value", "Reroute.050", "Output"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (234.75, -831.72), "Frame.020", (("Value", "Reroute.050", "Output"), )),
            "Is Shade Smooth": ("GeometryNodeInputShadeSmooth", (30.38, -174.26), "Frame.010", ()),
            "Math": ("ShaderNodeMath", (820.75, -189.76), "Frame.012", (("Value#1", "Group Input", "Portion end 1"), )),
            "Math.013": ("ShaderNodeMath", (30.11, -40.3), "Frame.006", (("Value", "Group Input", "Tension"), )),
            "Mix": ("ShaderNodeMix", (431.15, -79.04), "Frame.003", (("A#1", "Mix.001", "Result#1"), ("B#1", "Reroute.074", "Output"), ("Factor", "Group Input", "Influence"), )),
            "Mix.001": ("ShaderNodeMix", (226.48, -35.94), "Frame.003", (("A#1", "Position.003", "Position"), ("B#1", "Reroute.074", "Output"), ("Factor", "Compare.014", "Result"), )),
            "Position": ("GeometryNodeInputPosition", (30.21, -34.12), "Frame.008", ()),
            "Position.003": ("GeometryNodeInputPosition", (30.21, -163.94), "Frame.003", ()),
            "Position.004": ("GeometryNodeInputPosition", (75.16, -207.67), "Frame", ()),
            "Reroute": ("NodeReroute", (-4584.13, 94.64), None, (("Input", "Switch.011", "Output"), )),
            "Reroute.001": ("NodeReroute", (376.62, -115.35), "Frame.001", (("Input", "Integer Math.003", "Value"), )),
            "Reroute.002": ("NodeReroute", (-4014.5, 596.73), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.003": ("NodeReroute", (-4988.0, -517.51), None, (("Input", "Group Input", "Switch U and V"), )),
            "Reroute.004": ("NodeReroute", (1112.92, -115.27), "Frame.005", (("Input", "Switch.003", "Output"), )),
            "Reroute.005": ("NodeReroute", (3226.92, 323.24), None, (("Input", "Group.018", "Index U"), )),
            "Reroute.006": ("NodeReroute", (360.36, -245.74), "Frame.001", (("Input", "Integer Math", "Value"), )),
            "Reroute.007": ("NodeReroute", (1110.95, -146.83), "Frame.005", (("Input", "Switch.001", "Output"), )),
            "Reroute.008": ("NodeReroute", (-5118.68, 585.09), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.009": ("NodeReroute", (35.21, -96.11), "Frame", (("Input", "Group.018", "Index V"), )),
            "Reroute.010": ("NodeReroute", (-3499.7, 272.2), None, (("Input", "Reroute.096", "Output"), )),
            "Reroute.012": ("NodeReroute", (94.37, -134.84), "Frame.011", (("Input", "Reroute.015", "Output"), )),
            "Reroute.013": ("NodeReroute", (884.65, -571.39), "Frame.020", (("Input", "Evaluate at Index.007", "Value"), )),
            "Reroute.014": ("NodeReroute", (856.91, -45.22), "Frame.005", (("Input", "Reroute.017", "Output"), )),
            "Reroute.015": ("NodeReroute", (-2715.97, -775.72), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.016": ("NodeReroute", (-5196.75, -644.35), None, (("Input", "Integer Math.010", "Value"), )),
            "Reroute.017": ("NodeReroute", (35.21, -46.86), "Frame.005", (("Input", "Reroute.030", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -417.12), "Frame.012", (("Input", "Reroute.037", "Output"), )),
            "Reroute.019": ("NodeReroute", (93.12, -449.13), "Frame.012", (("Input", "Reroute.023", "Output"), )),
            "Reroute.020": ("NodeReroute", (40.77, -48.5), "Frame.011", (("Input", "Group.010", "U Count"), )),
            "Reroute.021": ("NodeReroute", (35.21, -77.21), "Frame.011", (("Input", "Group.010", "V Count"), )),
            "Reroute.023": ("NodeReroute", (-1680.52, -595.57), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.024": ("NodeReroute", (-2912.82, 272.2), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.026": ("NodeReroute", (-3098.31, -775.72), None, (("Input", "Reroute.095", "Output"), )),
            "Reroute.027": ("NodeReroute", (178.46, -539.07), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.028": ("NodeReroute", (285.23, -233.25), "Frame.009", (("Input", "Reroute.027", "Output"), )),
            "Reroute.029": ("NodeReroute", (296.26, -259.61), "Frame.009", (("Input", "Reroute.033", "Output"), )),
            "Reroute.030": ("NodeReroute", (549.48, -608.7), None, (("Input", "Reroute.054", "Output"), )),
            "Reroute.031": ("NodeReroute", (884.65, -540.39), "Frame.020", (("Input", "Evaluate at Index.006", "Value"), )),
            "Reroute.032": ("NodeReroute", (394.3, -536.97), "Frame.020", (("Input", "Reroute.005", "Output"), )),
            "Reroute.033": ("NodeReroute", (178.46, -569.92), None, (("Input", "Reroute.038", "Output"), )),
            "Reroute.034": ("NodeReroute", (178.46, -508.22), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.035": ("NodeReroute", (52.39, -438.77), "Frame.012", (("Input", "Reroute.038", "Output"), )),
            "Reroute.036": ("NodeReroute", (43.95, -266.72), "Frame.004", (("Input", "Reroute.016", "Output"), )),
            "Reroute.037": ("NodeReroute", (-1680.52, -535.4), None, (("Input", "Switch", "Output"), )),
            "Reroute.038": ("NodeReroute", (-1680.52, -565.49), None, (("Input", "Switch.002", "Output"), )),
            "Reroute.039": ("NodeReroute", (58.11, -237.59), "Frame.005", (("Input", "Reroute.027", "Output"), )),
            "Reroute.040": ("NodeReroute", (55.01, -262.12), "Frame.005", (("Input", "Reroute.033", "Output"), )),
            "Reroute.041": ("NodeReroute", (35.21, -412.05), "Frame.004", (("Input", "Group Input", "Offset Parallel"), )),
            "Reroute.042": ("NodeReroute", (-3901.8, -797.97), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.043": ("NodeReroute", (-5204.69, 233.76), None, (("Input", "Group Input", "Self Side"), )),
            "Reroute.044": ("NodeReroute", (178.46, -477.37), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.045": ("NodeReroute", (622.94, -343.32), "Frame.020", (("Input", "Sample Index.007", "Value"), )),
            "Reroute.046": ("NodeReroute", (96.14, -419.59), "Frame.012", (("Input", "Reroute.018", "Output"), )),
            "Reroute.047": ("NodeReroute", (91.14, -399.7), "Frame.012", (("Input", "Reroute.035", "Output"), )),
            "Reroute.049": ("NodeReroute", (-1680.52, -475.24), None, (("Input", "Reroute.051", "Output"), )),
            "Reroute.050": ("NodeReroute", (133.8, -446.28), "Frame.020", (("Input", "Reroute.063", "Output"), )),
            "Reroute.051": ("NodeReroute", (-4654.05, -438.85), None, (("Input", "Group Input", "Invert"), )),
            "Reroute.053": ("NodeReroute", (-1680.52, -505.32), None, (("Input", "Group.010", "Geometry"), )),
            "Reroute.054": ("NodeReroute", (178.46, -600.77), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.055": ("NodeReroute", (35.27, -317.61), "Frame.020", (("Input", "Reroute.004", "Output"), )),
            "Reroute.057": ("NodeReroute", (135.38, -788.3), None, (("Input", "Reroute.042", "Output"), )),
            "Reroute.058": ("NodeReroute", (62.48, -301.42), "Frame.005", (("Input", "Reroute.057", "Output"), )),
            "Reroute.063": ("NodeReroute", (35.21, -344.0), "Frame.020", (("Input", "Reroute.007", "Output"), )),
            "Reroute.074": ("NodeReroute", (154.68, -246.09), "Frame.003", (("Input", "Switch.004", "Output"), )),
            "Reroute.085": ("NodeReroute", (884.65, -478.39), "Frame.020", (("Input", "Evaluate at Index.005", "Value"), )),
            "Reroute.086": ("NodeReroute", (884.65, -509.39), "Frame.020", (("Input", "Evaluate at Index.004", "Value"), )),
            "Reroute.087": ("NodeReroute", (884.65, -602.39), "Frame.020", (("Input", "Evaluate at Index.008", "Value"), )),
            "Reroute.094": ("NodeReroute", (-3880.61, -775.72), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.095": ("NodeReroute", (-3514.64, -775.72), None, (("Input", "Reroute.094", "Output"), )),
            "Reroute.096": ("NodeReroute", (-4013.69, 272.2), None, (("Input", "Boolean Math.002", "Boolean"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (203.3, -36.04), "Frame.010", (("Geometry", "Reroute.002", "Output"), ("Value", "Is Shade Smooth", "Smooth"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (210.03, -47.58), "Frame.008", (("Geometry", "Group.010", "Geometry"), ("Index", "Index.003", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (242.37, -210.65), "Frame.020", (("Geometry", "Reroute.034", "Output"), ("Index", "Index.010", "Index"), ("Value", "Evaluate at Index", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (5402.57, 196.5), None, (("Geometry", "Set Shade Smooth", "Mesh"), ("Position", "Mix", "Result#1"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (397.96, -141.14), "Frame.010", (("Mesh", "Group.006", "Geometry"), ("Shade Smooth", "Sample Index.005", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (129.12, -39.2), "Frame.011", (("False", "Reroute.021", "Output"), ("Switch", "Reroute.012", "Output"), ("True", "Reroute.020", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (926.86, -179.9), "Frame.005", (("False", "Group.021", "U Count"), ("Switch", "Reroute.014", "Output"), ("True", "Group.021", "V Count"), )),
            "Switch.002": ("GeometryNodeSwitch", (128.88, -78.97), "Frame.011", (("False", "Reroute.020", "Output"), ("Switch", "Reroute.012", "Output"), ("True", "Reroute.021", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (932.09, -36.09), "Frame.005", (("False", "Group.021", "V Count"), ("Switch", "Reroute.014", "Output"), ("True", "Group.021", "U Count"), )),
            "Switch.004": ("GeometryNodeSwitch", (276.81, -158.74), "Frame", (("False", "Position.004", "Position"), ("Switch", "Compare.011", "Result"), ("True", "Index Switch", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (276.36, -37.99), "Frame.004", (("Switch", "Compare.001", "Result"), ("True", "Reroute.041", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (276.36, -192.21), "Frame.004", (("Switch", "Compare.002", "Result"), ("True", "Reroute.041", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (276.36, -346.44), "Frame.004", (("Switch", "Compare.003", "Result"), ("True", "Reroute.041", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (-4738.79, 556.66), None, (("False", "Group", "U Count"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Group", "V Count"), )),
            "Switch.012": ("GeometryNodeSwitch", (-3437.36, 349.94), None, (("False", "Group.005", "V Count"), ("Switch", "Reroute.010", "Output"), ("True", "Group.005", "U Count"), )),
            "Switch.013": ("GeometryNodeSwitch", (-4738.73, -218.63), None, (("False", "Group Input", "Target U Count"), ("Switch", "Reroute.003", "Output"), ("True", "Group Input", "Target V Count"), )),
            "Switch.014": ("GeometryNodeSwitch", (-3465.3, -630.15), None, (("False", "Group.004", "V Count"), ("Switch", "Reroute.095", "Output"), ("True", "Group.004", "U Count"), )),
            "Switch.015": ("GeometryNodeSwitch", (276.36, -500.66), "Frame.004", (("Switch", "Compare.004", "Result"), ("True", "Reroute.041", "Output"), )),
        }