from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPColoredCross import SPColoredCross
from nodebpy_lib.SPCurvatureColorAttributes import SPCurvatureColorAttributes
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPEvaluateNURBSPatch import SPEvaluateNURBSPatch
from nodebpy_lib.SPFundamentalFormCoefficientsNURBSPatch import SPFundamentalFormCoefficientsNURBSPatch
from nodebpy_lib.SPFundamentalFormsFromDerivatives import SPFundamentalFormsFromDerivatives
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.SPPrincipalCurvaturesFromFundamentalForms import SPPrincipalCurvaturesFromFundamentalForms
from nodebpy_lib.SPSimpleDirectionLine import SPSimpleDirectionLine
from nodebpy_lib.SPTrefoilsAtPoints import SPTrefoilsAtPoints
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType


class SPCurvatureAnalysis(CustomGeometryGroup):
    _name = "SP - Curvature Analysis"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_curvature_analysis", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        plot_type = tree.inputs.menu("Plot Type", "Color Attribute", optional_label=True)
        data = tree.inputs.menu("Data", "Mean", optional_label=True, structure_type="SINGLE", force_non_field=True)
        color_scale = tree.inputs.menu("Color Scale", "Heat Map", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=1)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=1)
        resolution = tree.inputs.integer("Resolution", 32, min_value=4)
        scale = tree.inputs.float("Scale", 1.0, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        normal_offset = tree.inputs.float("Normal Offset", 0.005, min_value=-1.0, max_value=1.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        direction = tree.inputs.menu("Direction", "Max", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")
        curvature_color = tree.outputs.color("Curvature Color", (0.8, 0.8, 0.8, 1.0), default_attribute="Color")

        get_geometry_component = g.GetGeometryComponent(geometry)
        sp_object_type = SPObjectType(**{"Object Geometry": get_geometry_component.o.component}).props(width=224.88)
        _linear_gizmo = g.LinearGizmo(value=(normal_offset,), color_id="SECONDARY")
        _linear_gizmo_1 = g.LinearGizmo(value=(scale,), draw_style="BOX")
        reroute = g.Reroute(input=resolution_u).props(width=19.0)
        reroute_1 = g.Reroute(input=resolution_v).props(width=19.0)
        reroute_2 = g.Reroute(input=resolution).props(width=19.0)
        reroute_3 = g.Reroute(input=get_geometry_component.o.geometry).props(width=19.0)
        reroute_4 = g.Reroute(input=normal_offset).props(width=19.0)
        menu_switch = g.MenuSwitch.integer(g.Reroute(input=plot_type).props(width=19.0), {"Color Attribute": 3, "Trefoil": 1, "Cross": 0, "Direction Lines": (2, "Max Principal Direction")})
        with g.Frame("Hide irrelevant param"):
            boolean_math = (menu_switch.o.color_attribute | menu_switch.o.direction_lines).props(hide=True)
            switch = boolean_math.switch.integer((reroute.o.output + 1).props(hide=True)).props(hide=True)
            switch_1 = boolean_math.switch.integer((reroute_1.o.output + 1).props(hide=True)).props(hide=True)
            switch_2 = menu_switch.o.trefoil.switch.integer(true=reroute_2).props(hide=True)
            switch_3 = menu_switch.o.color_attribute.switch.float(reroute_4).props(hide=True)
        reroute_5 = g.Reroute(input=get_geometry_component.o.component).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        with g.Frame("3D to UV"):
            set_position = g.SetPosition(geometry=reroute_6, position=g.NamedAttribute.vector("UVMap").o.attribute).props(hide=True)
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Meshed Patch": reroute_6}).props(width=316.33)
        reroute_7 = g.Reroute(input=menu_switch.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=menu_switch.o.color_attribute).props(width=19.0)
        reroute_9 = g.Reroute(input=switch).props(width=19.0)
        reroute_10 = g.Reroute(input=switch_1).props(width=19.0)
        with g.Frame("Type specific"):
            with g.Frame("NURBS"):
                reroute_11 = g.Reroute(input=sp_rebuild_patch_control_geom.o.flipped_normal).props(width=19.0)
                reroute_12 = g.Reroute(input=sp_rebuild_patch_control_geom.o.geom_info).props(width=19.0)
                sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": reroute_12}).props(width=222.8)
                with g.Frame("Every eval point"):
                    sp_fundamental_form_coefficients_nurbs_patch = SPFundamentalFormCoefficientsNURBSPatch(**{"Geom Info": reroute_12, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "UV Evaluation Points": set_position, "Flipped Normal": reroute_11, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=320.82)
                    sp_fundamental_forms_from_derivatives = SPFundamentalFormsFromDerivatives(Su=sp_fundamental_form_coefficients_nurbs_patch.o.su, Suu=sp_fundamental_form_coefficients_nurbs_patch.o.suu, Suv=sp_fundamental_form_coefficients_nurbs_patch.o.suv, Svv=sp_fundamental_form_coefficients_nurbs_patch.o.svv, Sv=sp_fundamental_form_coefficients_nurbs_patch.o.sv).props(width=280.0)
                sp_grid_mesh = SPGridMesh(**{"U Count": reroute_9, "V Count": reroute_10, "Min U": sp_prepare_patch_knots.o.min_u, "Max U": sp_prepare_patch_knots.o.max_u, "Min V": sp_prepare_patch_knots.o.min_v, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=181.95, hide=True)
                with g.Frame("New sampling"):
                    sp_fundamental_form_coefficients_nurbs_patch_1 = SPFundamentalFormCoefficientsNURBSPatch(**{"Geom Info": reroute_12, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "UV Evaluation Points": sp_grid_mesh, "Flipped Normal": reroute_11, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=320.82)
                    sp_evaluate_nurbs_patch = SPEvaluateNURBSPatch(**{"Geom Info": reroute_12, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "UV Mesh": sp_grid_mesh, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=224.88)
                    sp_fundamental_forms_from_derivatives_1 = SPFundamentalFormsFromDerivatives(Su=sp_fundamental_form_coefficients_nurbs_patch_1.o.su, Suu=sp_fundamental_form_coefficients_nurbs_patch_1.o.suu, Suv=sp_fundamental_form_coefficients_nurbs_patch_1.o.suv, Svv=sp_fundamental_form_coefficients_nurbs_patch_1.o.svv, Sv=sp_fundamental_form_coefficients_nurbs_patch_1.o.sv).props(width=280.0)
            with g.Frame("BEZIER"):
                reroute_13 = g.Reroute(input=sp_rebuild_patch_control_geom.o.flipped_normal).props(width=19.0)
                separate_bundle = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
                grid = separate_bundle.items.geometry("Grid")
                separate_bundle.items.integer("Degree U")
                separate_bundle.items.integer("Degree V")
                u_count = separate_bundle.items.integer("U Count")
                v_count = separate_bundle.items.integer("V Count")
                separate_bundle.items.boolean("Clamped U")
                separate_bundle.items.boolean("Clamped V")
                separate_bundle.items.boolean("Cyclic U")
                separate_bundle.items.boolean("Cyclic V")
                with g.Frame("Every eval point"):
                    sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": set_position}).props(width=246.26)
                    sp_fundamental_forms_from_derivatives_2 = SPFundamentalFormsFromDerivatives(Su=sp_bezier_patch_derivatives.o.su, Suu=sp_bezier_patch_derivatives.o.suu, Suv=sp_bezier_patch_derivatives.o.suv, Svv=sp_bezier_patch_derivatives.o.svv, Sv=sp_bezier_patch_derivatives.o.sv, **{"Flipped Normal": reroute_13}).props(width=270.11)
                sp_grid_mesh_1 = SPGridMesh(**{"U Count": reroute_9, "V Count": reroute_10}).props(width=181.95, hide=True)
                with g.Frame("New sampling"):
                    sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Space Geometry": sp_grid_mesh_1}).props(width=224.88)
                    sp_bezier_patch_derivatives_1 = SPBezierPatchDerivatives(**{"Control Geom": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": sp_grid_mesh_1}).props(width=244.78)
                    sp_fundamental_forms_from_derivatives_3 = SPFundamentalFormsFromDerivatives(Su=sp_bezier_patch_derivatives_1.o.su, Suu=sp_bezier_patch_derivatives_1.o.suu, Suv=sp_bezier_patch_derivatives_1.o.suv, Svv=sp_bezier_patch_derivatives_1.o.svv, Sv=sp_bezier_patch_derivatives_1.o.sv, **{"Flipped Normal": reroute_13}).props(width=268.62)
        with g.Frame():
            reroute_14 = g.Reroute(input=sp_object_type.o.type).props(width=19.0)
            index_switch = g.IndexSwitch.bundle(reroute_14, (None, None, None, None, None, sp_fundamental_forms_from_derivatives_2.o.fundamental_forms, sp_fundamental_forms_from_derivatives.o.fundamental_forms))
            index_switch_1 = g.IndexSwitch.bundle(reroute_14, (None, None, None, None, None, sp_fundamental_forms_from_derivatives_3.o.fundamental_forms, sp_fundamental_forms_from_derivatives_1.o.fundamental_forms))
            index_switch_2 = g.IndexSwitch.geometry(reroute_14, (None, None, None, None, None, sp_evaluate_bezier_patch_loop, sp_evaluate_nurbs_patch))
        reroute_15 = g.Reroute(input=switch_2).props(width=19.0)
        reroute_16 = g.Reroute(input=switch_3).props(width=19.0)
        with g.Frame():
            reroute_17 = g.Reroute(input=g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_18 = g.Reroute(input=color_scale).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            reroute_20 = g.Reroute(input=g.Reroute(input=reroute_7.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_21 = g.Reroute(input=g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_22 = g.Reroute(input=direction).props(width=19.0)
            reroute_23 = g.Reroute(input=data).props(width=19.0)
            reroute_24 = g.Reroute(input=scale).props(width=19.0)
            sp_principal_curvatures_from_fundamental_forms = SPPrincipalCurvaturesFromFundamentalForms(**{"Fundamental Forms": index_switch}).props(width=300.0)
            combine_bundle = g.CombineBundle()
            combine_bundle.items.vector(sp_principal_curvatures_from_fundamental_forms.o.normal, "Normal")
            combine_bundle.items.vector(sp_principal_curvatures_from_fundamental_forms.o.max_principal_direction, "Max Principal Direction")
            combine_bundle.items.vector(sp_principal_curvatures_from_fundamental_forms.o.min_principal_direction, "Min Principal Direction")
            combine_bundle.items.float(sp_principal_curvatures_from_fundamental_forms.o.max_curvature, "Max Curvature")
            combine_bundle.items.float(sp_principal_curvatures_from_fundamental_forms.o.min_curvature, "Min Curvature")
            combine_bundle.items.vector(sp_principal_curvatures_from_fundamental_forms.o.u_derivative, "First Derivative U")
            combine_bundle.items.vector(sp_principal_curvatures_from_fundamental_forms.o.v_derivative, "First Derivative V")
            combine_bundle.items.float(sp_principal_curvatures_from_fundamental_forms.o.mean_curvature, "Mean Curvature")
            combine_bundle.items.float(sp_principal_curvatures_from_fundamental_forms.o.gaussian_curvature, "Gaussian Curvature")
            switch_4 = reroute_21.o.output.switch.geometry(g.Reroute(input=g.Reroute(input=geometry).props(width=19.0).o.output).props(width=19.0)).props(label="Original geom")
            sp_principal_curvatures_from_fundamental_forms_1 = SPPrincipalCurvaturesFromFundamentalForms(**{"Fundamental Forms": index_switch_1}).props(width=300.0)
            combine_bundle_1 = g.CombineBundle()
            combine_bundle_1.items.vector(sp_principal_curvatures_from_fundamental_forms_1.o.normal, "Normal")
            combine_bundle_1.items.vector(sp_principal_curvatures_from_fundamental_forms_1.o.max_principal_direction, "Max Principal Direction")
            combine_bundle_1.items.vector(sp_principal_curvatures_from_fundamental_forms_1.o.min_principal_direction, "Min Principal Direction")
            combine_bundle_1.items.float(sp_principal_curvatures_from_fundamental_forms_1.o.max_curvature, "Max Curvature")
            combine_bundle_1.items.float(sp_principal_curvatures_from_fundamental_forms_1.o.min_curvature, "Min Curvature")
            reroute_25 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            reroute_26 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            with g.Frame():
                reroute_27 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
                separate_bundle_1 = g.SeparateBundle(combine_bundle.o.bundle)
                normal = separate_bundle_1.items.vector("Normal")
                max_principal_direction = separate_bundle_1.items.vector("Max Principal Direction")
                min_principal_direction = separate_bundle_1.items.vector("Min Principal Direction")
                separate_bundle_1.items.float("Max Curvature")
                separate_bundle_1.items.float("Min Curvature")
                separate_bundle_1.items.vector("First Derivative U")
                separate_bundle_1.items.vector("First Derivative V")
                separate_bundle_1.items.float("Mean Curvature")
                separate_bundle_1.items.float("Gaussian Curvature")
                with g.Frame("Normal Offset"):
                    set_position_1 = g.SetPosition(geometry=reroute_27, offset=(normal.output * reroute_26).props(hide=True)).props(hide=True)
                sp_simple_direction_line = SPSimpleDirectionLine(Points=set_position_1, Direction=reroute_22, **{"Max Principal Direction": max_principal_direction.output, "Min Principal Direction": min_principal_direction.output}).props(width=232.87)
                geometry_to_instance = g.GeometryToInstance(sp_simple_direction_line).props(width=140.0)
            with g.Frame():
                reroute_28 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
                separate_bundle_2 = g.SeparateBundle(combine_bundle_1.o.bundle)
                normal_1 = separate_bundle_2.items.vector("Normal")
                max_principal_direction_1 = separate_bundle_2.items.vector("Max Principal Direction")
                min_principal_direction_1 = separate_bundle_2.items.vector("Min Principal Direction")
                max_curvature = separate_bundle_2.items.float("Max Curvature")
                min_curvature = separate_bundle_2.items.float("Min Curvature")
                with g.Frame("Normal Offset"):
                    set_position_2 = (
                        index_switch_2
                        >> g.SetPosition(offset=(normal_1.output * reroute_26).props(hide=True))
                    )
                sp_trefoils_at_points = SPTrefoilsAtPoints(Points=set_position_2, Normal=normal_1.output, **{"Max Principal Direction": max_principal_direction_1.output, "Min Principal Direction": min_principal_direction_1.output, "Max Curvature": max_curvature.output, "Min Curvature": min_curvature.output}, Scale=reroute_28, Resolution=reroute_25).props(width=226.91)
                geometry_to_instance_1 = g.GeometryToInstance(sp_trefoils_at_points).props(width=140.0)
                sp_colored_cross = SPColoredCross(Points=set_position_2, **{"Max Principal Direction": max_principal_direction_1.output, "Min Principal Direction": min_principal_direction_1.output, "Max Curvature": max_curvature.output, "Min Curvature": min_curvature.output}, Scale=reroute_28).props(width=232.87)
                geometry_to_instance_2 = g.GeometryToInstance(sp_colored_cross).props(width=140.0)
            with g.Frame():
                sp_curvature_color_attributes = SPCurvatureColorAttributes(Geometry=reroute_27, Bundle=combine_bundle.o.bundle, Data=reroute_23, **{"Color Scale": reroute_18}, Scale=reroute_24).props(width=250.71)
                capture = g.CaptureAttribute.point(geometry=sp_curvature_color_attributes)
                output = capture.items.color(sp_curvature_color_attributes.o.output, "Output")
            (
                reroute_21.o.output.switch.color((0.8, 0.8, 0.8, 1.0), output.output)
                >> curvature_color
            )
            index_switch_3 = g.IndexSwitch.geometry(reroute_20, (geometry_to_instance_2, geometry_to_instance_1, geometry_to_instance, capture.o.geometry))
            join_geometry = g.JoinGeometry((switch_4, g.JoinGeometry((reroute_17, index_switch_3))))
        (
            g.IsViewport().o.is_viewport.switch.geometry(g.Reroute(input=geometry).props(width=19.0), join_geometry)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (30.1, -146.35), "Frame.004", (("Boolean", "Menu Switch.002", "Color Attribute"), ("Boolean#1", "Menu Switch.002", "Direction Lines"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (406.83, -33.96), "Frame.013", (("Geometry", "Group", "Geometry"), ("Output", "Group", "Output"), )),
            "Combine Bundle.006": ("NodeCombineBundle", (379.94, -1050.36), "Frame.012", (("Max Curvature", "Group.013", "Max Curvature"), ("Max Principal Direction", "Group.013", "Max Principal Direction"), ("Min Curvature", "Group.013", "Min Curvature"), ("Min Principal Direction", "Group.013", "Min Principal Direction"), ("Normal", "Group.013", "Normal"), )),
            "Combine Bundle.007": ("NodeCombineBundle", (392.76, -1449.39), "Frame.012", (("First Derivative U", "Group.014", "U Derivative"), ("First Derivative V", "Group.014", "V Derivative"), ("Gaussian Curvature", "Group.014", "Gaussian Curvature"), ("Max Curvature", "Group.014", "Max Curvature"), ("Max Principal Direction", "Group.014", "Max Principal Direction"), ("Mean Curvature", "Group.014", "Mean Curvature"), ("Min Curvature", "Group.014", "Min Curvature"), ("Min Principal Direction", "Group.014", "Min Principal Direction"), ("Normal", "Group.014", "Normal"), )),
            "Frame": ("NodeFrame", (3931.73, -376.94), None, ()),
            "Frame.001": ("NodeFrame", (784.06, -470.08), "Frame.012", ()),
            "Frame.002": ("NodeFrame", (30.18, -1210.27), "Frame.011", ()),
            "Frame.003": ("NodeFrame", (770.82, -1156.41), "Frame.012", ()),
            "Frame.004": ("NodeFrame", (1421.47, -294.26), None, ()),
            "Frame.005": ("NodeFrame", (398.65, -621.04), "Frame.006", ()),
            "Frame.006": ("NodeFrame", (273.86, -36.04), "Frame.011", ()),
            "Frame.007": ("NodeFrame", (285.88, -30.18), "Frame.001", ()),
            "Frame.008": ("NodeFrame", (726.51, -907.45), "Frame.002", ()),
            "Frame.009": ("NodeFrame", (249.88, -30.18), "Frame.003", ()),
            "Frame.010": ("NodeFrame", (993.71, -1339.38), None, ()),
            "Frame.011": ("NodeFrame", (2171.49, -352.48), None, ()),
            "Frame.012": ("NodeFrame", (4530.71, 507.18), None, ()),
            "Frame.013": ("NodeFrame", (1028.65, -1521.0), "Frame.012", ()),
            "Frame.014": ("NodeFrame", (412.41, -36.04), "Frame.006", ()),
            "Frame.015": ("NodeFrame", (743.98, -36.04), "Frame.002", ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (892.67, -159.8), "Frame.001", (("Geometry", "Group.008", "Geometry"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (881.68, -411.24), "Frame.001", (("Geometry", "Group.005", "Geometry"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (930.37, -62.32), "Frame.003", (("Geometry", "Group.022", "Geometry"), )),
            "Get Geometry Component": ("GeometryNodeGetGeometryComponent", (294.11, 118.99), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (30.36, -30.09), "Frame.013", (("Bundle", "Combine Bundle.007", "Bundle"), ("Color Scale", "Reroute.028", "Output"), ("Data", "Reroute.040", "Output"), ("Geometry", "Reroute.048", "Output"), ("Scale", "Reroute.050", "Output"), )),
            "Group Input": ("NodeGroupInput", (-265.11, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (7874.22, 317.58), None, (("Curvature Color", "Switch.002", "Output"), ("Geometry", "Switch.003", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (30.33, -278.51), "Frame.015", (("Flipped Normal", "Reroute.002", "Output"), ("Geom Info", "Reroute.005", "Output"), ("Knot U", "Group.006", "Knot U"), ("Knot V", "Group.006", "Knot V"), ("Max U", "Group.006", "Max U"), ("Max V", "Group.006", "Max V"), ("UV Evaluation Points", "Group.020", "Mesh"), )),
            "Group.005": ("GeometryNodeGroup", (635.01, -397.31), "Frame.001", (("Max Curvature", "Separate Bundle", "Max Curvature"), ("Max Principal Direction", "Separate Bundle", "Max Principal Direction"), ("Min Curvature", "Separate Bundle", "Min Curvature"), ("Min Principal Direction", "Separate Bundle", "Min Principal Direction"), ("Normal", "Separate Bundle", "Normal"), ("Points", "Set Position.003", "Geometry"), ("Resolution", "Reroute.042", "Output"), ("Scale", "Reroute.045", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (102.05, -414.95), "Frame.002", (("Geom Info", "Reroute.005", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (636.11, -162.43), "Frame.001", (("Max Curvature", "Separate Bundle", "Max Curvature"), ("Max Principal Direction", "Separate Bundle", "Max Principal Direction"), ("Min Curvature", "Separate Bundle", "Min Curvature"), ("Min Principal Direction", "Separate Bundle", "Min Principal Direction"), ("Points", "Set Position.003", "Geometry"), ("Scale", "Reroute.045", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (1184.51, -924.32), None, (("Meshed Patch", "Reroute", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (30.13, -36.3), "Frame.008", (("Flipped Normal", "Reroute.002", "Output"), ("Geom Info", "Reroute.005", "Output"), ("Knot U", "Group.006", "Knot U"), ("Knot V", "Group.006", "Knot V"), ("Max U", "Group.006", "Max U"), ("Max V", "Group.006", "Max V"), ("UV Evaluation Points", "Set Position.004", "Geometry"), )),
            "Group.013": ("GeometryNodeGroup", (33.75, -1066.85), "Frame.012", (("Fundamental Forms", "Index Switch", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (30.38, -1455.0), "Frame.012", (("Fundamental Forms", "Index Switch.001", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (30.18, -36.26), "Frame.014", (("Control Grid", "Separate Bundle.001", "Grid"), ("U Count", "Separate Bundle.001", "U Count"), ("UV Space Geometry", "Group.016", "Mesh"), ("V Count", "Separate Bundle.001", "V Count"), )),
            "Group.016": ("GeometryNodeGroup", (45.26, -686.03), "Frame.006", (("U Count", "Reroute.009", "Output"), ("V Count", "Reroute.010", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (3387.49, 155.17), None, (("Object Geometry", "Get Geometry Component", "Component"), )),
            "Group.018": ("GeometryNodeGroup", (51.86, -36.06), "Frame.015", (("Geom Info", "Reroute.005", "Output"), ("Knot U", "Group.006", "Knot U"), ("Knot V", "Group.006", "Knot V"), ("Max U", "Group.006", "Max U"), ("Max V", "Group.006", "Max V"), ("UV Mesh", "Group.020", "Mesh"), )),
            "Group.019": ("GeometryNodeGroup", (30.89, -297.65), "Frame.014", (("Control Geom", "Separate Bundle.001", "Grid"), ("U Count", "Separate Bundle.001", "U Count"), ("UV Mesh", "Group.016", "Mesh"), ("V Count", "Separate Bundle.001", "V Count"), )),
            "Group.020": ("GeometryNodeGroup", (473.74, -247.9), "Frame.002", (("Max U", "Group.006", "Max U"), ("Max V", "Group.006", "Max V"), ("Min U", "Group.006", "Min U"), ("Min V", "Group.006", "Min V"), ("U Count", "Reroute.009", "Output"), ("V Count", "Reroute.010", "Output"), )),
            "Group.021": ("GeometryNodeGroup", (322.56, -161.66), "Frame.014", (("Flipped Normal", "Reroute.003", "Output"), ("Su", "Group.019", "Su"), ("Suu", "Group.019", "Suu"), ("Suv", "Group.019", "Suv"), ("Sv", "Group.019", "Sv"), ("Svv", "Group.019", "Svv"), )),
            "Group.022": ("GeometryNodeGroup", (675.1, -60.89), "Frame.003", (("Direction", "Reroute.038", "Output"), ("Max Principal Direction", "Separate Bundle.002", "Max Principal Direction"), ("Min Principal Direction", "Separate Bundle.002", "Min Principal Direction"), ("Points", "Set Position.006", "Geometry"), )),
            "Group.023": ("GeometryNodeGroup", (30.17, -122.71), "Frame.005", (("Control Geom", "Separate Bundle.001", "Grid"), ("U Count", "Separate Bundle.001", "U Count"), ("UV Mesh", "Set Position.004", "Geometry"), ("V Count", "Separate Bundle.001", "V Count"), )),
            "Group.024": ("GeometryNodeGroup", (326.14, -36.16), "Frame.005", (("Flipped Normal", "Reroute.003", "Output"), ("Su", "Group.023", "Su"), ("Suu", "Group.023", "Suu"), ("Suv", "Group.023", "Suv"), ("Sv", "Group.023", "Sv"), ("Svv", "Group.023", "Svv"), )),
            "Group.934": ("GeometryNodeGroup", (403.5, -117.16), "Frame.008", (("Su", "Group.011", "Su"), ("Suu", "Group.011", "Suu"), ("Suv", "Group.011", "Suv"), ("Sv", "Group.011", "Sv"), ("Svv", "Group.011", "Svv"), )),
            "Group.935": ("GeometryNodeGroup", (374.2, -257.37), "Frame.015", (("Su", "Group.002", "Su"), ("Suu", "Group.002", "Suu"), ("Suv", "Group.002", "Suv"), ("Sv", "Group.002", "Sv"), ("Svv", "Group.002", "Svv"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (79.54, -316.67), "Frame", (("5", "Group.021", "Fundamental Forms"), ("6", "Group.935", "Fundamental Forms"), ("Index", "Reroute.033", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (67.86, -656.34), "Frame", (("5", "Group.024", "Fundamental Forms"), ("6", "Group.934", "Fundamental Forms"), ("Index", "Reroute.033", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (76.92, -30.03), "Frame", (("5", "Group.015", "Geometry"), ("6", "Group.018", "Geometry"), ("Index", "Reroute.033", "Output"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (2230.49, -865.23), "Frame.012", (("0", "Geometry to Instance", "Instances"), ("1", "Geometry to Instance.001", "Instances"), ("2", "Geometry to Instance.002", "Instances"), ("3", "Capture Attribute", "Geometry"), ("Index", "Reroute.018", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (33.18, -185.05), "Frame.004", (("Value", "Reroute.021", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (32.44, -222.71), "Frame.004", (("Value", "Reroute.022", "Output"), )),
            "Is Viewport": ("GeometryNodeIsViewport", (7208.37, 698.36), None, ()),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (2426.39, -30.24), "Frame.012", (("Geometry", "Join Geometry.006", "Geometry"), ("Geometry", "Switch.001", "Output"), )),
            "Join Geometry.006": ("GeometryNodeJoinGeometry", (2426.39, -189.86), "Frame.012", (("Geometry", "Index Switch.003", "Output"), ("Geometry", "Reroute.007", "Output"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (33.9, -552.43), None, (("Value", "Group Input", "Normal Offset"), )),
            "Linear Gizmo.001": ("GeometryNodeGizmoLinear", (206.63, -460.89), None, (("Value", "Group Input", "Scale"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (1021.33, -334.77), None, (("Menu", "Reroute.029", "Output"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.18, -35.77), "Frame.010", ()),
            "Reroute": ("NodeReroute", (867.71, -1215.94), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.002": ("NodeReroute", (94.52, -899.67), "Frame.002", (("Input", "Group.010", "Flipped Normal"), )),
            "Reroute.003": ("NodeReroute", (183.44, -964.14), "Frame.006", (("Input", "Group.010", "Flipped Normal"), )),
            "Reroute.004": ("NodeReroute", (1000.25, 629.53), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (35.21, -176.5), "Frame.002", (("Input", "Group.010", "Geom Info"), )),
            "Reroute.007": ("NodeReroute", (1497.46, -160.54), "Frame.012", (("Input", "Reroute.014", "Output"), )),
            "Reroute.009": ("NodeReroute", (1958.09, -1344.86), None, (("Input", "Switch.006", "Output"), )),
            "Reroute.010": ("NodeReroute", (1949.47, -1376.12), None, (("Input", "Switch.007", "Output"), )),
            "Reroute.011": ("NodeReroute", (254.4, -522.52), "Frame.012", (("Input", "Reroute.030", "Output"), )),
            "Reroute.012": ("NodeReroute", (1497.46, -229.0), "Frame.012", (("Input", "Reroute.015", "Output"), )),
            "Reroute.014": ("NodeReroute", (254.4, -495.4), "Frame.012", (("Input", "Reroute.025", "Output"), )),
            "Reroute.015": ("NodeReroute", (251.19, -653.07), "Frame.012", (("Input", "Reroute.032", "Output"), )),
            "Reroute.018": ("NodeReroute", (1497.46, -203.48), "Frame.012", (("Input", "Reroute.019", "Output"), )),
            "Reroute.019": ("NodeReroute", (254.4, -576.76), "Frame.012", (("Input", "Reroute.031", "Output"), )),
            "Reroute.020": ("NodeReroute", (1806.7, -161.52), None, (("Input", "Switch.008", "Output"), )),
            "Reroute.021": ("NodeReroute", (944.37, -132.22), None, (("Input", "Group Input", "Resolution U"), )),
            "Reroute.022": ("NodeReroute", (944.37, -153.47), None, (("Input", "Group Input", "Resolution V"), )),
            "Reroute.023": ("NodeReroute", (944.37, -174.73), None, (("Input", "Group Input", "Resolution"), )),
            "Reroute.024": ("NodeReroute", (1497.46, -185.44), "Frame.012", (("Input", "Reroute.043", "Output"), )),
            "Reroute.025": ("NodeReroute", (675.96, 27.05), None, (("Input", "Get Geometry Component", "Geometry"), )),
            "Reroute.026": ("NodeReroute", (944.37, -221.62), None, (("Input", "Group Input", "Normal Offset"), )),
            "Reroute.027": ("NodeReroute", (1714.86, -215.76), None, (("Input", "Switch.009", "Output"), )),
            "Reroute.028": ("NodeReroute", (254.4, -631.0), "Frame.012", (("Input", "Group Input", "Color Scale"), )),
            "Reroute.029": ("NodeReroute", (944.37, -67.77), None, (("Input", "Group Input", "Plot Type"), )),
            "Reroute.030": ("NodeReroute", (675.16, -4.92), None, (("Input", "Get Geometry Component", "Component"), )),
            "Reroute.031": ("NodeReroute", (1437.13, -62.4), None, (("Input", "Menu Switch.002", "Output"), )),
            "Reroute.032": ("NodeReroute", (1441.74, -130.69), None, (("Input", "Menu Switch.002", "Color Attribute"), )),
            "Reroute.033": ("NodeReroute", (35.21, -352.87), "Frame", (("Input", "Group.017", "Type"), )),
            "Reroute.038": ("NodeReroute", (254.39, -780.52), "Frame.012", (("Input", "Group Input", "Direction"), )),
            "Reroute.040": ("NodeReroute", (254.4, -603.88), "Frame.012", (("Input", "Group Input", "Data"), )),
            "Reroute.041": ("NodeReroute", (254.39, -747.52), "Frame.012", (("Input", "Reroute.027", "Output"), )),
            "Reroute.042": ("NodeReroute", (254.4, -685.24), "Frame.012", (("Input", "Reroute.020", "Output"), )),
            "Reroute.043": ("NodeReroute", (254.4, -549.64), "Frame.012", (("Input", "Group Input", "Geometry"), )),
            "Reroute.045": ("NodeReroute", (168.35, -485.21), "Frame.001", (("Input", "Reroute.050", "Output"), )),
            "Reroute.048": ("NodeReroute", (269.34, -201.11), "Frame.003", (("Input", "Reroute.011", "Output"), )),
            "Reroute.050": ("NodeReroute", (253.44, -716.16), "Frame.012", (("Input", "Group Input", "Scale"), )),
            "Separate Bundle": ("NodeSeparateBundle", (30.0, -268.87), "Frame.001", (("Bundle", "Combine Bundle.006", "Bundle"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (30.27, -301.31), "Frame.006", (("Bundle", "Group.010", "Geom Info"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (30.36, -146.15), "Frame.003", (("Bundle", "Combine Bundle.007", "Bundle"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (98.81, -35.99), "Frame.007", (("Geometry", "Index Switch.002", "Output"), ("Offset", "Vector Math.007", "Vector"), )),
            "Set Position.004": ("GeometryNodeSetPosition", (192.27, -71.13), "Frame.010", (("Geometry", "Reroute", "Output"), ("Position", "Named Attribute.001", "Attribute"), )),
            "Set Position.006": ("GeometryNodeSetPosition", (208.62, -50.15), "Frame.009", (("Geometry", "Reroute.048", "Output"), ("Offset", "Vector Math.009", "Vector"), )),
            "Switch.001": ("GeometryNodeSwitch", (2244.91, -30.64), "Frame.012", (("False", "Reroute.024", "Output"), ("Switch", "Reroute.012", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (2238.84, -1089.28), "Frame.012", (("Switch", "Reroute.012", "Output"), ("True", "Capture Attribute", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (7402.02, 725.98), None, (("False", "Reroute.004", "Output"), ("Switch", "Is Viewport", "Is Viewport"), ("True", "Join Geometry.003", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (197.64, -178.83), "Frame.004", (("False", "Integer Math", "Value"), ("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.007": ("GeometryNodeSwitch", (197.64, -222.4), "Frame.004", (("False", "Integer Math.001", "Value"), ("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.008": ("GeometryNodeSwitch", (30.26, -103.21), "Frame.004", (("Switch", "Menu Switch.002", "Trefoil"), ("True", "Reroute.023", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (38.03, -45.12), "Frame.004", (("False", "Reroute.026", "Output"), ("Switch", "Menu Switch.002", "Color Attribute"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (30.43, -175.26), "Frame.007", (("Scale", "Reroute.041", "Output"), ("Vector", "Separate Bundle", "Normal"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (29.98, -48.56), "Frame.009", (("Scale", "Reroute.041", "Output"), ("Vector", "Separate Bundle.002", "Normal"), )),
        }