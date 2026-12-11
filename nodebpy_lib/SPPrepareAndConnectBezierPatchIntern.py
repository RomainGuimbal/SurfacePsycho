from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPConnectPatchToBezierCurveIntern import SPConnectPatchToBezierCurveIntern
from nodebpy_lib.SPConnectToSquareBezierPatchIntern import SPConnectToSquareBezierPatchIntern
from nodebpy_lib.SPContinuitySelectorGizmo import SPContinuitySelectorGizmo
from nodebpy_lib.SPFundamentalFormsFromDerivatives import SPFundamentalFormsFromDerivatives
from nodebpy_lib.SPInvertSideGizmo import SPInvertSideGizmo
from nodebpy_lib.SPMeshedSegmentMidpoint import SPMeshedSegmentMidpoint
from nodebpy_lib.SPPrepareTargetGeom import SPPrepareTargetGeom
from nodebpy_lib.SPPrincipalCurvaturesFromFundamentalForms import SPPrincipalCurvaturesFromFundamentalForms
from nodebpy_lib.SPSideSelectorGizmo import SPSideSelectorGizmo
from nodebpy_lib.SPTensionGizmo import SPTensionGizmo
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPPrepareAndConnectBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Prepare and Connect Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_prepare_and_connect_bezier_patch_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        self = tree.inputs.geometry("Self")
        self_side = tree.inputs.integer("Self Side", 0, min_value=-3, max_value=3, structure_type="SINGLE", force_non_field=True)
        invert = tree.inputs.boolean("Invert", True, structure_type="SINGLE", force_non_field=True)
        continuity_level = tree.inputs.integer("Continuity Level", 0, structure_type="SINGLE", force_non_field=True)
        transform = tree.inputs.matrix("Transform")
        with tree.inputs.panel("Target Info"):
            meshed_target = tree.inputs.geometry("Meshed Target")
            target_segment = tree.inputs.integer("Target Segment", 0, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Direction"):
            direction_method = tree.inputs.integer("Direction Method", 0)
            angle = tree.inputs.float("Angle", 0.0, subtype="ANGLE")
            angle_bias = tree.inputs.float("Angle Bias", 0.0, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        with tree.inputs.panel("Tension"):
            tension = tree.inputs.float("Tension", 0.5, min_value=-10_000.0, max_value=10_000.0)
            bias_interpolation_method = tree.inputs.integer("Bias Interpolation Method", 0, min_value=0, max_value=2)
            tension_bias = tree.inputs.float("Tension Bias", 0.0, min_value=-1.0, max_value=1.0, subtype="FACTOR")
            additional_samples = tree.inputs.integer("Additional Samples", 0, min_value=0, max_value=24)
            debug_tension = tree.inputs.float("Debug Tension", 0.4)
        with tree.inputs.panel("Range"):
            portion = tree.inputs.vector("Portion", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, subtype="FACTOR")
            perpendicular_offset = tree.inputs.float("Perpendicular Offset", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        with tree.inputs.panel("Advanced"):
            ignore_trim_contour = tree.inputs.boolean("Ignore Trim Contour", False, structure_type="SINGLE", force_non_field=True)
            keep_a_free_row = tree.inputs.boolean("Keep a Free Row", False)
            prolongate_if_straight = tree.inputs.boolean("Prolongate If Straight", False, structure_type="SINGLE", force_non_field=True)
            flip_tangent = tree.inputs.boolean("Flip Tangent", False, structure_type="SINGLE", force_non_field=True)
            continuity_influence = tree.inputs.float("Continuity Influence", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        output = tree.outputs.geometry("Output")

        with g.Frame("Prepare Self"):
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": self}).props(width=160.0)
            switch = g.Switch.integer(self_side % 2, sp_retrieve_grid_size.o.u_count, sp_retrieve_grid_size.o.v_count).props(width=100.0, hide=True)
            reroute = g.Reroute(input=switch.o.output).props(label="Self U count", width=19.0)
        with g.Frame("Broken"):
            reroute_1 = g.Reroute(input=target_segment).props(width=19.0, mute=True)
            reroute_2 = g.Reroute(input=g.Reroute(input=invert).props(width=19.0, mute=True).o.output).props(width=19.0)
            sp_meshed_segment_midpoint = SPMeshedSegmentMidpoint(Meshed=g.Reroute(input=meshed_target).props(width=19.0), Segment=reroute_1).props(width=259.46)
            _sp_side_selector_gizmo = SPSideSelectorGizmo(Side=reroute_1, Position=sp_meshed_segment_midpoint.o.midpoint, Direction=sp_meshed_segment_midpoint.o.surface_normal).props(width=254.29, mute=True)
            _sp_invert_side_gizmo = SPInvertSideGizmo(Invert=reroute_2, Position=sp_meshed_segment_midpoint.o.midpoint, Direction=sp_meshed_segment_midpoint.o.surface_normal).props(width=254.29)
            _sp_continuity_selector_gizmo = SPContinuitySelectorGizmo(**{"Continuity Level": g.Reroute(input=continuity_level).props(width=19.0, mute=True)}, Position=sp_meshed_segment_midpoint.o.midpoint, Sensitivity=1.0).props(width=254.29, mute=True)
            _sp_tension_gizmo = SPTensionGizmo(Tension=g.Reroute(input=tension).props(width=19.0, mute=True), Position=sp_meshed_segment_midpoint.o.midpoint, Direction=sp_meshed_segment_midpoint.o.edge_normal).props(width=254.29)
            _vector_math = (sp_meshed_segment_midpoint.o.midpoint + (0.0, 0.0, 0.0)).props(hide=True)
        reroute_3 = g.Reroute(input=g.Reroute(input=keep_a_free_row).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=g.Reroute(input=perpendicular_offset).props(width=19.0).o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=continuity_influence).props(width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=self).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=continuity_level).props(width=19.0)
        output_1 = g.Reroute(input=g.Reroute(input=portion).props(width=19.0).o.output).props(width=19.0).o.output
        sp_prepare_target_geom = SPPrepareTargetGeom(**{"Continuity Level": reroute_8, "Debug tension": g.Reroute(input=debug_tension).props(width=19.0), "Meshed Target": g.Reroute(input=meshed_target).props(width=19.0), "Target Segment": g.Reroute(input=target_segment).props(width=19.0), "Direction Method": g.Reroute(input=direction_method).props(width=19.0)}, Angle=g.Reroute(input=angle).props(width=19.0), **{"Angle Bias": g.Reroute(input=angle_bias).props(width=19.0), "Interpolation Method": g.Reroute(input=bias_interpolation_method).props(width=19.0), "Tension Bias": g.Reroute(input=tension_bias).props(width=19.0), "Self U Count": reroute, "Additional Samples": g.Reroute(input=additional_samples).props(width=19.0), "Ignore Trim Contour": g.Reroute(input=ignore_trim_contour).props(width=19.0), "Prolongate If Straight": g.Reroute(input=prolongate_if_straight).props(width=19.0), "Flip Tangent": g.Reroute(input=flip_tangent).props(width=19.0)}, Transform=g.Reroute(input=transform).props(width=19.0)).props(width=200.0)
        sp_connect_patch_to_bezier_curve_intern = SPConnectPatchToBezierCurveIntern(Self=reroute_6, **{"Target Geom Info": sp_prepare_target_geom.o.target_geom_info, "Self Side": self_side}, Invert=invert, **{"Portion end 1": output_1.x, "Portion end 2": output_1.y}).props(width=352.8)
        reroute_9 = g.Reroute(input=sp_prepare_target_geom.o.target_geom_info).props(width=19.0)
        with g.Frame("TODO plot deviation"):
            reroute_10 = g.Reroute().props(width=19.0, mute=True)
            separate_bundle = g.SeparateBundle(g.Reroute(input=reroute_9.o.output).props(width=19.0))
            grid = separate_bundle.items.geometry("Grid")
            separate_bundle.items.integer("Degree U")
            separate_bundle.items.integer("Degree V")
            u_count = separate_bundle.items.integer("U Count")
            v_count = separate_bundle.items.integer("V Count")
            separate_bundle.items.boolean("Clamped U")
            separate_bundle.items.boolean("Clamped V")
            separate_bundle.items.boolean("Cyclic U")
            separate_bundle.items.boolean("Cyclic V")
            sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": sp_prepare_target_geom.o.segment}).props(width=244.78)
            sp_fundamental_forms_from_derivatives = SPFundamentalFormsFromDerivatives(Su=sp_bezier_patch_derivatives.o.su, Suu=sp_bezier_patch_derivatives.o.suu, Suv=sp_bezier_patch_derivatives.o.suv, Svv=sp_bezier_patch_derivatives.o.svv, Sv=sp_bezier_patch_derivatives.o.sv, **{"Flipped Normal": sp_prepare_target_geom.o.flipped_normal}).props(width=280.0)
            sp_principal_curvatures_from_fundamental_forms = SPPrincipalCurvaturesFromFundamentalForms(**{"Fundamental Forms": sp_fundamental_forms_from_derivatives.o.fundamental_forms}).props(width=320.0)
            _extrude_mesh = g.ExtrudeMesh.vertices(reroute_10, offset=sp_principal_curvatures_from_fundamental_forms.o.normal, offset_scale=0.18).props(mute=True)
            _extrude_mesh_1 = g.ExtrudeMesh.vertices(reroute_10, offset=sp_principal_curvatures_from_fundamental_forms.o.max_principal_direction, offset_scale=0.04).props(mute=True)
        sp_connect_to_square_bezier_patch_intern = SPConnectToSquareBezierPatchIntern(Self=reroute_7, **{"Target Geom Info": reroute_9, "Target Side": g.Reroute(input=sp_prepare_target_geom.o.target_segment).props(width=19.0), "Self Side": self_side}, Invert=invert, **{"Continuity Level": reroute_8}, Tension=g.Reroute(input=g.Reroute(input=tension).props(width=19.0).o.output).props(width=19.0), **{"Keep a Free Row": reroute_3, "Switch U and V": g.Reroute(input=sp_prepare_target_geom.o.switch_u_and_v).props(width=19.0)}, Influence=reroute_5, **{"Portion end 1": output_1.x, "Portion end 2": output_1.y, "Perpendicular Offset": reroute_4}).props(width=352.8)
        separate_bundle_1 = g.SeparateBundle(sp_prepare_target_geom.o.target_geom_info)
        separate_bundle_1.items.geometry("Grid")
        separate_bundle_1.items.integer("Degree U")
        separate_bundle_1.items.integer("Degree V")
        separate_bundle_1.items.integer("U Count")
        v_count_1 = separate_bundle_1.items.integer("V Count")
        separate_bundle_1.items.boolean("Clamped U")
        separate_bundle_1.items.boolean("Clamped V")
        separate_bundle_1.items.boolean("Cyclic U")
        separate_bundle_1.items.boolean("Cyclic V")
        switch_1 = g.Compare.integer.equal(v_count_1.output, 1).o.result.switch.geometry(sp_connect_to_square_bezier_patch_intern, sp_connect_patch_to_bezier_curve_intern)
        (
            g.Reroute(input=sp_prepare_target_geom.o.skip).props(width=19.0).o.output.switch.geometry(switch_1, g.Reroute(input=reroute_7.o.output).props(width=19.0))
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-375.87, -22.01), None, (("A", "Separate Bundle.005", "V Count"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (1368.69, -361.88), "Frame.008", (("Mesh", "Reroute.081", "Output"), ("Offset", "Group.004", "Normal"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (1386.34, -584.26), "Frame.008", (("Mesh", "Reroute.081", "Output"), ("Offset", "Group.004", "Max Principal Direction"), )),
            "Frame": ("NodeFrame", (-1495.08, 1721.15), None, ()),
            "Frame.008": ("NodeFrame", (-109.59, 1949.33), None, ()),
            "Frame.009": ("NodeFrame", (-1463.82, 875.15), None, ()),
            "Group": ("GeometryNodeGroup", (160.1, -256.15), "Frame", (("Meshed", "Reroute.082", "Output"), ("Segment", "Reroute.006", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1773.53, 565.48), None, ()),
            "Group Output": ("NodeGroupOutput", (873.84, 806.51), None, (("Output", "Switch.002", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-893.52, 292.1), None, (("Additional Samples", "Reroute.019", "Output"), ("Angle", "Reroute", "Output"), ("Angle Bias", "Reroute.024", "Output"), ("Continuity Level", "Reroute.074", "Output"), ("Debug tension", "Reroute.072", "Output"), ("Direction Method", "Reroute.056", "Output"), ("Flip Tangent", "Reroute.009", "Output"), ("Ignore Trim Contour", "Reroute.029", "Output"), ("Interpolation Method", "Reroute.003", "Output"), ("Meshed Target", "Reroute.030", "Output"), ("Prolongate If Straight", "Reroute.017", "Output"), ("Self U Count", "Reroute.016", "Output"), ("Target Segment", "Reroute.036", "Output"), ("Tension Bias", "Reroute.037", "Output"), ("Transform", "Reroute.020", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (30.22, -170.62), "Frame.009", (("Mesh Grid", "Group Input", "Self"), )),
            "Group.004": ("GeometryNodeGroup", (809.15, -43.37), "Frame.008", (("Fundamental Forms", "Group.017", "Fundamental Forms"), )),
            "Group.008": ("GeometryNodeGroup", (-73.94, 664.04), None, (("Continuity Level", "Reroute.074", "Output"), ("Influence", "Reroute.035", "Output"), ("Invert", "Group Input", "Invert"), ("Keep a Free Row", "Reroute.014", "Output"), ("Perpendicular Offset", "Reroute.022", "Output"), ("Portion end 1", "Separate XYZ", "X"), ("Portion end 2", "Separate XYZ", "Y"), ("Self", "Reroute.013", "Output"), ("Self Side", "Group Input", "Self Side"), ("Switch U and V", "Reroute.015", "Output"), ("Target Geom Info", "Reroute.011", "Output"), ("Target Side", "Reroute.012", "Output"), ("Tension", "Reroute.032", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (-88.67, 190.48), None, (("Invert", "Group Input", "Invert"), ("Portion end 1", "Separate XYZ", "X"), ("Portion end 2", "Separate XYZ", "Y"), ("Self", "Reroute.055", "Output"), ("Self Side", "Group Input", "Self Side"), ("Target Geom Info", "Group.001", "Target Geom Info"), )),
            "Group.011": ("GeometryNodeGroup", (713.52, -532.18), "Frame", (("Direction", "Group", "Surface Normal"), ("Position", "Group", "Midpoint"), ("Side", "Reroute.006", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (676.61, -36.14), "Frame", (("Direction", "Group", "Surface Normal"), ("Invert", "Reroute.065", "Output"), ("Position", "Group", "Midpoint"), )),
            "Group.014": ("GeometryNodeGroup", (689.09, -190.3), "Frame", (("Continuity Level", "Reroute.004", "Output"), ("Position", "Group", "Midpoint"), )),
            "Group.015": ("GeometryNodeGroup", (706.31, -365.32), "Frame", (("Direction", "Group", "Edge Normal"), ("Position", "Group", "Midpoint"), ("Tension", "Reroute.002", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (149.09, -157.37), "Frame.008", (("Control Geom", "Separate Bundle.004", "Grid"), ("U Count", "Separate Bundle.004", "U Count"), ("UV Mesh", "Group.001", "Segment"), ("V Count", "Separate Bundle.004", "V Count"), )),
            "Group.017": ("GeometryNodeGroup", (480.48, -35.99), "Frame.008", (("Flipped Normal", "Group.001", "Flipped Normal"), ("Su", "Group.016", "Su"), ("Suu", "Group.016", "Suu"), ("Suv", "Group.016", "Suv"), ("Sv", "Group.016", "Sv"), ("Svv", "Group.016", "Svv"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (49.32, -35.88), "Frame.009", (("Value", "Group Input", "Self Side"), )),
            "Reroute": ("NodeReroute", (-1247.06, 352.45), None, (("Input", "Group Input", "Angle"), )),
            "Reroute.001": ("NodeReroute", (-1247.06, 192.31), None, (("Input", "Group Input", "Portion"), )),
            "Reroute.002": ("NodeReroute", (41.4, -452.75), "Frame", (("Input", "Group Input", "Tension"), )),
            "Reroute.003": ("NodeReroute", (-1247.06, 283.81), None, (("Input", "Group Input", "Bias Interpolation Method"), )),
            "Reroute.004": ("NodeReroute", (35.21, -379.59), "Frame", (("Input", "Group Input", "Continuity Level"), )),
            "Reroute.005": ("NodeReroute", (-47.78, 736.59), None, (("Input", "Group.001", "Skip"), )),
            "Reroute.006": ("NodeReroute", (37.68, -434.09), "Frame", (("Input", "Group Input", "Target Segment"), )),
            "Reroute.007": ("NodeReroute", (35.21, -352.29), "Frame", (("Input", "Group Input", "Invert"), )),
            "Reroute.008": ("NodeReroute", (148.37, -989.1), "Frame.008", (("Input", "Reroute.011", "Output"), )),
            "Reroute.009": ("NodeReroute", (-1247.06, 77.92), None, (("Input", "Group Input", "Flip Tangent"), )),
            "Reroute.010": ("NodeReroute", (-1247.06, 123.67), None, (("Input", "Group Input", "Keep a Free Row"), )),
            "Reroute.011": ("NodeReroute", (-378.67, 558.57), None, (("Input", "Group.001", "Target Geom Info"), )),
            "Reroute.012": ("NodeReroute", (-378.67, 535.67), None, (("Input", "Group.001", "Target Segment"), )),
            "Reroute.013": ("NodeReroute", (-391.75, 581.46), None, (("Input", "Reroute.055", "Output"), )),
            "Reroute.014": ("NodeReroute", (-892.11, 419.02), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.015": ("NodeReroute", (-436.66, 403.45), None, (("Input", "Group.001", "Switch U and V"), )),
            "Reroute.016": ("NodeReroute", (380.6, -156.53), "Frame.009", (("Input", "Switch.001", "Output"), )),
            "Reroute.017": ("NodeReroute", (-1247.06, 100.8), None, (("Input", "Group Input", "Prolongate If Straight"), )),
            "Reroute.018": ("NodeReroute", (-892.11, 352.01), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.019": ("NodeReroute", (-1247.06, 238.06), None, (("Input", "Group Input", "Additional Samples"), )),
            "Reroute.020": ("NodeReroute", (-1245.87, 8.85), None, (("Input", "Group Input", "Transform"), )),
            "Reroute.022": ("NodeReroute", (-892.11, 319.46), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.024": ("NodeReroute", (-1247.06, 329.57), None, (("Input", "Group Input", "Angle Bias"), )),
            "Reroute.028": ("NodeReroute", (-1247.06, 169.43), None, (("Input", "Group Input", "Perpendicular Offset"), )),
            "Reroute.029": ("NodeReroute", (-1247.06, 146.55), None, (("Input", "Group Input", "Ignore Trim Contour"), )),
            "Reroute.030": ("NodeReroute", (-1245.23, 419.26), None, (("Input", "Group Input", "Meshed Target"), )),
            "Reroute.031": ("NodeReroute", (-1247.06, 306.69), None, (("Input", "Group Input", "Tension"), )),
            "Reroute.032": ("NodeReroute", (-892.11, 446.4), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.035": ("NodeReroute", (-892.11, 388.16), None, (("Input", "Reroute.041", "Output"), )),
            "Reroute.036": ("NodeReroute", (-1245.23, 396.38), None, (("Input", "Group Input", "Target Segment"), )),
            "Reroute.037": ("NodeReroute", (-1247.06, 260.94), None, (("Input", "Group Input", "Tension Bias"), )),
            "Reroute.041": ("NodeReroute", (-1247.06, 55.04), None, (("Input", "Group Input", "Continuity Influence"), )),
            "Reroute.051": ("NodeReroute", (-283.83, 686.28), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.055": ("NodeReroute", (-439.71, 534.98), None, (("Input", "Group Input", "Self"), )),
            "Reroute.056": ("NodeReroute", (-1247.06, 375.32), None, (("Input", "Group Input", "Direction Method"), )),
            "Reroute.065": ("NodeReroute", (163.24, -223.4), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.072": ("NodeReroute", (-1247.06, 215.18), None, (("Input", "Group Input", "Debug Tension"), )),
            "Reroute.074": ("NodeReroute", (-1247.06, 466.83), None, (("Input", "Group Input", "Continuity Level"), )),
            "Reroute.081": ("NodeReroute", (1225.9, -394.5), "Frame.008", ()),
            "Reroute.082": ("NodeReroute", (37.68, -406.8), "Frame", (("Input", "Group Input", "Meshed Target"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (29.97, -610.15), "Frame.008", (("Bundle", "Reroute.008", "Output"), )),
            "Separate Bundle.005": ("NodeSeparateBundle", (-578.38, 52.58), None, (("Bundle", "Group.001", "Target Geom Info"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-283.99, 357.38), None, (("Vector", "Reroute.018", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (219.67, -147.92), "Frame.009", (("False", "Group.003", "U Count"), ("Switch", "Integer Math.006", "Value"), ("True", "Group.003", "V Count"), )),
            "Switch.002": ("GeometryNodeSwitch", (654.05, 816.87), None, (("False", "Switch.003", "Output"), ("Switch", "Reroute.005", "Output"), ("True", "Reroute.051", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (369.0, 584.81), None, (("False", "Group.008", "Self"), ("Switch", "Compare", "Result"), ("True", "Group.009", "Self"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (485.95, -504.78), "Frame", (("Vector", "Group", "Midpoint"), )),
        }