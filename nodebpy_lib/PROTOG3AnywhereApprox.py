from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOUVSpacePatchTangentToSegmentFdsfs import PROTOUVSpacePatchTangentToSegmentFdsfs
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPConnectToSquareBezierPatchIntern import SPConnectToSquareBezierPatchIntern
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPFundamentalFormsFromDerivatives import SPFundamentalFormsFromDerivatives
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPIsolateControlGridSide import SPIsolateControlGridSide
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrincipalCurvaturesFromFundamentalForms import SPPrincipalCurvaturesFromFundamentalForms
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPHasTrimFromMeshed import SPHasTrimFromMeshed


class PROTOG3AnywhereApprox(CustomGeometryGroup):
    _name = "PROTO G3 anywhere approx"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.proto_g3_anywhere_approx", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_patch = tree.inputs.object("Target Patch", optional_label=True)
        menu = tree.inputs.menu("Menu", "Angle", optional_label=True, structure_type="SINGLE", force_non_field=True)
        continuity = tree.inputs.menu("Continuity", "G3", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        tension = tree.inputs.float("Tension", 0.029999994, min_value=-10_000.0, max_value=10_000.0)
        angle = tree.inputs.float("Angle", 0.0, description="Angle to rotate the input vector by", subtype="ANGLE")
        tension_1 = tree.inputs.float("Tension", 2.0, min_value=-10_000.0, max_value=10_000.0)
        target_side = tree.inputs.integer("Target Side", 0, structure_type="SINGLE", force_non_field=True)
        bias = tree.inputs.float("Bias", 0.0, min_value=-1.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        self_side = tree.inputs.integer("Self Side", -1, min_value=-3, max_value=3, structure_type="SINGLE", force_non_field=True)
        invert = tree.inputs.boolean("Invert", False, structure_type="SINGLE", force_non_field=True)
        _switch = tree.inputs.boolean("Switch", True)
        tension_interpolation = tree.inputs.menu("Tension Interpolation", "Linear", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(tension_interpolation, {"Linear": 0, "Smooth Step": 1, "Smoother Step": 2}).props(width=177.88)
        object_info = g.ObjectInfo(object=target_patch, transform_space="RELATIVE")
        reroute = g.Reroute(input=g.Reroute(input=bias).props(width=19.0).o.output).props(width=19.0)
        compare = g.Compare.float.equal(reroute, 0.0, 0.0)
        reroute_1 = g.Reroute(input=target_side).props(width=19.0)
        with g.Frame("UV space target edge"):
            with g.Frame():
                sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry, "Keep Position Global": True, "Degree Name": "Contour Degree", "IsClamped Name": "IsClamped_trim_contour"}).props(width=295.0)
                sp_has_trim_from_meshed = SPHasTrimFromMeshed(**{"Meshed Geom": object_info.o.geometry}).props(width=200.0)
                sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=315.0)
                reroute_2 = g.Reroute(input=sp_rebuild_patch_control_geom.o.geom_info).props(width=19.0)
            with g.Frame():
                reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=reroute_3).props(width=240.0)
                reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                separate_bundle = g.SeparateBundle(reroute_2)
                separate_bundle.items.geometry("Grid", structure_type="SINGLE")
                separate_bundle.items.integer("Degree U", structure_type="SINGLE")
                separate_bundle.items.integer("Degree V", structure_type="SINGLE")
                u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
                v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
                separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
                separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
                separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
                separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
                sp_grid_mesh = SPGridMesh(**{"U Count": u_count.output, "V Count": v_count.output, "Shade Smooth": False}).props(width=295.0)
                sp_isolate_control_grid_side = SPIsolateControlGridSide(**{"Control Grid": sp_grid_mesh, "U Count": u_count.output, "V Count": v_count.output}, Side=reroute_3.o.output % 4).props(width=295.0)
                switch_1 = sp_has_trim_from_meshed.o.has_trim.switch.geometry(sp_isolate_control_grid_side, sp_isolate_segment_from_flat_list.o.segment)
                switch_2 = sp_has_trim_from_meshed.o.has_trim.switch.bundle(SPSegmentInfo(**{"Segment CP": sp_isolate_control_grid_side, "On Closed Wire": True}), sp_isolate_segment_from_flat_list.o.segment_info)
            reroute_5 = g.Reroute(input=sp_rebuild_patch_control_geom.o.flipped_normal).props(width=19.0)
        menu_switch_1 = g.MenuSwitch.integer(g.Reroute(input=continuity).props(width=19.0), {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4})
        menu_switch_2 = g.MenuSwitch.integer(g.Reroute(input=menu).props(width=19.0), {"Angle": 0, "Perpendicular": 1, "Target Boundary": 2}).props(width=177.88)
        reroute_6 = g.Reroute(input=g.Reroute(input=geometry).props(width=19.0).o.output).props(width=19.0)
        boolean_math = compare.o.result & ~sp_has_trim_from_meshed.o.has_trim
        separate_bundle_1 = g.SeparateBundle(reroute_4)
        grid = separate_bundle_1.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
        u_count_1 = separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
        v_count_1 = separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
        reroute_7 = g.Reroute(input=v_count_1.output).props(width=19.0)
        reroute_8 = g.Reroute(input=grid.output).props(width=19.0)
        reroute_9 = g.Reroute(input=u_count_1.output).props(width=19.0)
        proto_uv_space_patch_tangent_to_segment_fdsfs = PROTOUVSpacePatchTangentToSegmentFdsfs(**{"UV Segment CP": switch_1, "Segment Info": switch_2}, Tension=g.Reroute(input=g.Reroute(input=tension).props(width=19.0).o.output).props(width=19.0), Angle=g.Reroute(input=g.Reroute(input=angle).props(width=19.0).o.output).props(width=19.0), Method=g.Reroute(input=menu_switch_2.o.output).props(width=19.0), **{"U Count": reroute_9, "V Count": reroute_7}, Bias=reroute, **{"Interpolation Method": menu_switch.o.output}).props(width=260.0)
        with g.Frame():
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_8, "U Count": reroute_9, "V Count": reroute_7, "UV Space Geometry": proto_uv_space_patch_tangent_to_segment_fdsfs}).props(width=224.88)
            separate_bundle_2 = g.SeparateBundle(proto_uv_space_patch_tangent_to_segment_fdsfs.o.geom_info)
            separate_bundle_2.items.geometry("Grid", structure_type="SINGLE")
            degree_u = separate_bundle_2.items.integer("Degree U", structure_type="SINGLE")
            degree_v = separate_bundle_2.items.integer("Degree V", structure_type="SINGLE")
            u_count_2 = separate_bundle_2.items.integer("U Count", structure_type="SINGLE")
            v_count_2 = separate_bundle_2.items.integer("V Count", structure_type="SINGLE")
            clamped_u = separate_bundle_2.items.boolean("Clamped U", structure_type="SINGLE")
            clamped_v = separate_bundle_2.items.boolean("Clamped V", structure_type="SINGLE")
            cyclic_u = separate_bundle_2.items.boolean("Cyclic U", structure_type="SINGLE")
            cyclic_v = separate_bundle_2.items.boolean("Cyclic V", structure_type="SINGLE")
            sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=sp_evaluate_bezier_patch_loop, **{"U Count": u_count_2.output, "V Count": v_count_2.output}).props(width=224.88)
            combine_bundle = g.CombineBundle()
            combine_bundle.items.geometry(sp_interpolate_bezier_patch_uniform, "Grid")
            combine_bundle.items.integer(degree_u.output, "Degree U")
            combine_bundle.items.integer(degree_v.output, "Degree V")
            combine_bundle.items.integer(u_count_2.output, "U Count")
            combine_bundle.items.integer(v_count_2.output, "V Count")
            combine_bundle.items.boolean(clamped_u.output, "Clamped U")
            combine_bundle.items.boolean(clamped_v.output, "Clamped V")
            combine_bundle.items.boolean(cyclic_u.output, "Cyclic U")
            combine_bundle.items.boolean(cyclic_v.output, "Cyclic V")
            switch_3 = boolean_math.switch.integer(true=reroute_1.o.output % 4)
        switch_4 = boolean_math.switch.bundle(combine_bundle.o.bundle, g.Reroute(input=reroute_4.o.output).props(width=19.0))
        with g.Frame("TODO plot deviation"):
            reroute_10 = g.Reroute().props(width=19.0)
            separate_bundle_3 = g.SeparateBundle(switch_4)
            grid_1 = separate_bundle_3.items.geometry("Grid")
            separate_bundle_3.items.integer("Degree U")
            separate_bundle_3.items.integer("Degree V")
            u_count_3 = separate_bundle_3.items.integer("U Count")
            v_count_3 = separate_bundle_3.items.integer("V Count")
            separate_bundle_3.items.boolean("Clamped U")
            separate_bundle_3.items.boolean("Clamped V")
            separate_bundle_3.items.boolean("Cyclic U")
            separate_bundle_3.items.boolean("Cyclic V")
            sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": grid_1.output, "U Count": u_count_3.output, "V Count": v_count_3.output, "UV Mesh": switch_1}).props(width=244.78)
            sp_fundamental_forms_from_derivatives = SPFundamentalFormsFromDerivatives(Su=sp_bezier_patch_derivatives.o.su, Suu=sp_bezier_patch_derivatives.o.suu, Suv=sp_bezier_patch_derivatives.o.suv, Svv=sp_bezier_patch_derivatives.o.svv, Sv=sp_bezier_patch_derivatives.o.sv, **{"Flipped Normal": reroute_5}).props(width=280.0)
            sp_principal_curvatures_from_fundamental_forms = SPPrincipalCurvaturesFromFundamentalForms(**{"Fundamental Forms": sp_fundamental_forms_from_derivatives.o.fundamental_forms}).props(width=320.0)
            _extrude_mesh = g.ExtrudeMesh.vertices(reroute_10, offset=sp_principal_curvatures_from_fundamental_forms.o.normal, offset_scale=0.18)
            _extrude_mesh_1 = g.ExtrudeMesh.vertices(reroute_10, offset=sp_principal_curvatures_from_fundamental_forms.o.max_principal_direction, offset_scale=0.04)
        sp_connect_to_square_bezier_patch_intern = SPConnectToSquareBezierPatchIntern(Self=reroute_6, **{"Target Geom Info": switch_4, "Target Side": switch_3, "Self Side": g.Reroute(input=self_side).props(width=19.0)}, Invert=g.Reroute(input=invert).props(width=19.0), **{"Continuity Level": menu_switch_1.o.output}, Tension=g.Reroute(input=g.Reroute(input=tension_1).props(width=19.0).o.output).props(width=19.0), Influence=1.0).props(width=315.99)
        (
            SPPassTrough(Geom=sp_connect_to_square_bezier_patch_intern, All=reroute_6)
            >> geometry_1
        )
        _warning = g.Warning.warning(~compare.o.result, "Bias may break the selected continuity").props(width=304.55)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1323.11, -1001.33), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1043.9, -1098.42), None, (("Boolean", "SP - Rebuild Contour Control Geom.004", "Has Trim"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1326.26, -886.91), None, (("Boolean", "Compare", "Result"), )),
            "Combine Bundle": ("NodeCombineBundle", (831.35, -95.28), "Frame.001", (("Clamped U", "Separate Bundle.002", "Clamped U"), ("Clamped V", "Separate Bundle.002", "Clamped V"), ("Cyclic U", "Separate Bundle.002", "Cyclic U"), ("Cyclic V", "Separate Bundle.002", "Cyclic V"), ("Degree U", "Separate Bundle.002", "Degree U"), ("Degree V", "Separate Bundle.002", "Degree V"), ("Grid", "Group.011", "Geometry"), ("U Count", "Separate Bundle.002", "U Count"), ("V Count", "Separate Bundle.002", "V Count"), )),
            "Compare": ("FunctionNodeCompare", (1038.88, -907.89), None, (("A", "Reroute.008", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (1369.09, -36.02), "Frame.002", (("Mesh", "Reroute.011", "Output"), ("Offset", "Group.003", "Normal"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (1380.92, -258.78), "Frame.002", (("Mesh", "Reroute.011", "Output"), ("Offset", "Group.003", "Max Principal Direction"), )),
            "Frame": ("NodeFrame", (30.18, -236.68), "Frame.004", ()),
            "Frame.001": ("NodeFrame", (1452.18, 824.82), None, ()),
            "Frame.002": ("NodeFrame", (2963.65, -844.38), None, ()),
            "Frame.003": ("NodeFrame", (579.71, -36.04), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-1777.76, -656.44), None, ()),
            "Group Input": ("NodeGroupInput", (-2203.11, -139.85), None, ()),
            "Group Output": ("NodeGroupOutput", (3858.04, -83.95), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (540.7, -447.62), None, (("Angle", "Reroute.013", "Output"), ("Bias", "Reroute.008", "Output"), ("Interpolation Method", "Menu Switch.002", "Output"), ("Method", "Reroute.023", "Output"), ("Segment Info", "Switch.001", "Output"), ("Tension", "Reroute.016", "Output"), ("U Count", "Reroute.022", "Output"), ("UV Segment CP", "Switch", "Output"), ("V Count", "Reroute.002", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (847.64, -283.8), "Frame.002", (("Fundamental Forms", "Group.017", "Fundamental Forms"), )),
            "Group.008": ("GeometryNodeGroup", (3259.63, -109.75), None, (("Continuity Level", "Menu Switch", "Output"), ("Invert", "Reroute.017", "Output"), ("Self", "Reroute.007", "Output"), ("Self Side", "Reroute.019", "Output"), ("Target Geom Info", "Switch.005", "Output"), ("Target Side", "Switch.002", "Output"), ("Tension", "Reroute.009", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (29.99, -30.27), "Frame.001", (("Control Grid", "Reroute.021", "Output"), ("U Count", "Reroute.022", "Output"), ("UV Space Geometry", "Group.001", "Grid"), ("V Count", "Reroute.002", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (488.77, -38.05), "Frame.001", (("Geometry", "Group.009", "Geometry"), ("U Count", "Separate Bundle.002", "U Count"), ("V Count", "Separate Bundle.002", "V Count"), )),
            "Group.015": ("GeometryNodeGroup", (187.59, -397.8), "Frame.002", (("Control Geom", "Separate Bundle.004", "Grid"), ("U Count", "Separate Bundle.004", "U Count"), ("UV Mesh", "Switch", "Output"), ("V Count", "Separate Bundle.004", "V Count"), )),
            "Group.017": ("GeometryNodeGroup", (518.97, -276.42), "Frame.002", (("Flipped Normal", "Reroute.006", "Output"), ("Su", "Group.015", "Su"), ("Suu", "Group.015", "Suu"), ("Suv", "Group.015", "Suv"), ("Sv", "Group.015", "Sv"), ("Svv", "Group.015", "Svv"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (347.63, -494.36), "Frame.001", (("Value", "Reroute.024", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (375.56, -126.8), "Frame.003", (("Value", "Reroute.003", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-778.93, 335.07), None, (("Menu", "Reroute.027", "Output"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-795.76, 66.64), None, (("Menu", "Reroute.028", "Output"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (-1089.38, -520.94), None, (("Menu", "Group Input", "Tension Interpolation"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-2018.57, -492.5), None, (("Object", "Group Input", "Target Patch"), )),
            "Reroute.001": ("NodeReroute", (1482.34, -638.93), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.002": ("NodeReroute", (317.79, -359.91), None, (("Input", "Separate Bundle.003", "V Count"), )),
            "Reroute.003": ("NodeReroute", (278.52, -187.73), "Frame.003", (("Input", "Reroute.024", "Output"), )),
            "Reroute.006": ("NodeReroute", (459.23, -634.17), "Frame.004", (("Input", "SP - Rebuild Patch Control Geom", "Flipped Normal"), )),
            "Reroute.007": ("NodeReroute", (3203.37, -78.27), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.008": ("NodeReroute", (428.9, -692.22), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.009": ("NodeReroute", (2683.74, -278.77), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.010": ("NodeReroute", (438.13, -371.54), "Frame", (("Input", "SP - Rebuild Patch Control Geom", "Geom Info"), )),
            "Reroute.011": ("NodeReroute", (1199.54, -217.53), "Frame.002", ()),
            "Reroute.013": ("NodeReroute", (318.77, -267.85), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.014": ("NodeReroute", (-1713.05, -281.15), None, (("Input", "Group Input", "Angle"), )),
            "Reroute.016": ("NodeReroute", (318.77, -246.6), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.017": ("NodeReroute", (-1713.05, -393.55), None, (("Input", "Group Input", "Invert"), )),
            "Reroute.018": ("NodeReroute", (1234.73, -565.9), "Frame.003", (("Input", "Reroute.010", "Output"), )),
            "Reroute.019": ("NodeReroute", (-1713.05, -371.07), None, (("Input", "Group Input", "Self Side"), )),
            "Reroute.020": ("NodeReroute", (-1713.05, -348.59), None, (("Input", "Group Input", "Bias"), )),
            "Reroute.021": ("NodeReroute", (317.79, -318.77), None, (("Input", "Separate Bundle.003", "Grid"), )),
            "Reroute.022": ("NodeReroute", (317.79, -339.34), None, (("Input", "Separate Bundle.003", "U Count"), )),
            "Reroute.023": ("NodeReroute", (317.79, -296.3), None, (("Input", "Menu Switch.001", "Output"), )),
            "Reroute.024": ("NodeReroute", (-1713.05, -326.11), None, (("Input", "Group Input", "Target Side"), )),
            "Reroute.025": ("NodeReroute", (-1713.05, -303.63), None, (("Input", "Group Input", "Tension#1"), )),
            "Reroute.026": ("NodeReroute", (-1713.05, -258.67), None, (("Input", "Group Input", "Tension"), )),
            "Reroute.027": ("NodeReroute", (-1713.05, -236.19), None, (("Input", "Group Input", "Continuity"), )),
            "Reroute.028": ("NodeReroute", (-1713.05, -213.71), None, (("Input", "Group Input", "Menu"), )),
            "Reroute.029": ("NodeReroute", (-1713.05, -165.84), None, (("Input", "Group Input", "Geometry"), )),
            "SP - Isolate Segment from Flat List": ("GeometryNodeGroup", (590.41, -361.49), "Frame.003", (("Segment", "Reroute.003", "Output"), ("Wires", "SP - Rebuild Contour Control Geom", "Prepared Wires"), )),
            "SP - Isolate Segment from Flat List.003": ("GeometryNodeGroup", (884.37, -30.4), "Frame.003", (("Segment CP", "SP - Rebuild Contour Control Geom.001", "Selection"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (3624.83, -80.48), None, (("All", "Reroute.007", "Output"), ("Geom", "Group.008", "Self"), )),
            "SP - Rebuild Contour Control Geom": ("GeometryNodeGroup", (51.94, -475.2), "Frame", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "SP - Rebuild Contour Control Geom.001": ("GeometryNodeGroup", (556.94, -171.93), "Frame.003", (("Control Grid", "SP - Rebuild Contour Control Geom.003", "Mesh"), ("Side", "Integer Math.001", "Value"), ("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "SP - Rebuild Contour Control Geom.003": ("GeometryNodeGroup", (215.82, -271.96), "Frame.003", (("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "SP - Rebuild Contour Control Geom.004": ("GeometryNodeGroup", (95.1, -29.91), "Frame", (("Meshed Geom", "Object Info", "Geometry"), )),
            "SP - Rebuild Patch Control Geom": ("GeometryNodeGroup", (30.19, -159.93), "Frame", (("Meshed Patch", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), )),
            "Separate Bundle": ("NodeSeparateBundle", (30.27, -184.12), "Frame.003", (("Bundle", "Reroute.010", "Output"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (285.18, -116.26), "Frame.001", (("Bundle", "Group.001", "Geom Info"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (111.22, -272.75), None, (("Bundle", "Reroute.018", "Output"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (30.02, -45.5), "Frame.002", (("Bundle", "Switch.005", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1080.18, -251.6), "Frame.003", (("False", "SP - Rebuild Contour Control Geom.001", "Selection"), ("Switch", "SP - Rebuild Contour Control Geom.004", "Has Trim"), ("True", "SP - Isolate Segment from Flat List", "Segment"), )),
            "Switch.001": ("GeometryNodeSwitch", (1072.39, -412.18), "Frame.003", (("False", "SP - Isolate Segment from Flat List.003", "Segment Info"), ("Switch", "SP - Rebuild Contour Control Geom.004", "Has Trim"), ("True", "SP - Isolate Segment from Flat List", "Segment Info"), )),
            "Switch.002": ("GeometryNodeSwitch", (718.29, -464.24), "Frame.001", (("Switch", "Boolean Math", "Boolean"), ("True", "Integer Math", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (2620.88, -556.68), None, (("False", "Combine Bundle", "Bundle"), ("Switch", "Boolean Math", "Boolean"), ("True", "Reroute.001", "Output"), )),
            "Warning": ("GeometryNodeWarning", (1613.49, -1018.57), None, (("Show", "Boolean Math.002", "Boolean"), )),
        }