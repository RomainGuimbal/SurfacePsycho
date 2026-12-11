from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPAutoSelectSideFromMeshed import SPAutoSelectSideFromMeshed
from nodebpy_lib.SPContinuityParametersCompare import SPContinuityParametersCompare
from nodebpy_lib.SPG0Graph import SPG0Graph
from nodebpy_lib.SPG1Graph import SPG1Graph
from nodebpy_lib.SPG2Graph import SPG2Graph
from nodebpy_lib.SPPatchMeshedContour import SPPatchMeshedContour
from nodebpy_lib.SPPrincipalDirectionOfCloseGeom import SPPrincipalDirectionOfCloseGeom
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType


class SPContinuityAnalysis(CustomGeometryGroup):
    _name = "SP - Continuity Analysis"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_continuity_analysis", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", optional_label=True)
        resolution = tree.inputs.integer("Resolution", 128, min_value=1, structure_type="SINGLE", force_non_field=True)
        angle_tolerance = tree.inputs.float("Angle Tolerance", 0.0017453292, min_value=0.0, max_value=0.1745329, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        normal_scale = tree.inputs.float("Normal Scale", 5.0, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        plot_g0_error = tree.inputs.boolean("Plot G0 Error", False)
        plot_g1_error = tree.inputs.boolean("Plot G1 Error", True, structure_type="SINGLE", force_non_field=True)
        plot_g2_error = tree.inputs.boolean("Plot G2 Error", True, structure_type="SINGLE", force_non_field=True)
        self_resolution_multiplier = tree.inputs.integer("Self Resolution Multiplier", 1, min_value=1, max_value=1000)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            object_info = g.ObjectInfo(object=target, transform_space="RELATIVE")
            sp_object_type = SPObjectType(**{"Object Geometry": geometry})
            sp_object_type_1 = SPObjectType(**{"Object Geometry": object_info.o.geometry})
            separate_components = g.SeparateComponents(object_info.o.geometry).props(width=140.0)
            sp_auto_select_side_from_meshed = SPAutoSelectSideFromMeshed(Target=separate_components.o.mesh, Self=geometry, Auto=True).props(width=278.12, warning_propagation="NONE")
            sp_patch_meshed_contour = SPPatchMeshedContour(**{"Meshed Patch": separate_components.o.mesh}, Resolution=resolution, Segment=sp_auto_select_side_from_meshed.o.taget_segment, **{"Object Transform": object_info.o.transform, "Object Type": sp_object_type_1}).props(width=273.0, warning_propagation="NONE")
            sp_principal_direction_of_close_geom = SPPrincipalDirectionOfCloseGeom(**{"Geom Info": sp_patch_meshed_contour.o.geom_info, "Meshed UV": sp_patch_meshed_contour.o.meshed_uv_segment, "Meshed 3D": sp_patch_meshed_contour.o.meshed_3d_segment, "Knot U": sp_patch_meshed_contour.o[3], "Knot V": sp_patch_meshed_contour.o[4], "Flipped Normal": sp_patch_meshed_contour.o.flipped_normals, "Max U": sp_patch_meshed_contour.o.max_u, "Max V": sp_patch_meshed_contour.o.max_v}, Type=sp_object_type_1).props(width=242.9)
            sp_patch_meshed_contour_1 = SPPatchMeshedContour(**{"Meshed Patch": geometry}, Resolution=resolution * self_resolution_multiplier, Segment=sp_auto_select_side_from_meshed.o.value, **{"Object Transform": g.ObjectInfo(object=g.SelfObject(), transform_space="RELATIVE").o.transform, "Object Type": sp_object_type}).props(width=273.0, warning_propagation="NONE")
            sp_principal_direction_of_close_geom_1 = SPPrincipalDirectionOfCloseGeom(**{"Geom Info": sp_patch_meshed_contour_1.o.geom_info, "Meshed UV": sp_patch_meshed_contour_1.o.meshed_uv_segment, "Meshed 3D": sp_patch_meshed_contour_1.o.meshed_3d_segment, "Knot U": sp_patch_meshed_contour_1.o[3], "Knot V": sp_patch_meshed_contour_1.o[4], "Flipped Normal": sp_patch_meshed_contour_1.o.flipped_normals, "Max U": sp_patch_meshed_contour_1.o.max_u, "Max V": sp_patch_meshed_contour_1.o.max_v}, Type=sp_object_type).props(width=242.11)
        reroute = g.Reroute(input=normal_scale).props(width=19.0)
        sp_continuity_parameters_compare = SPContinuityParametersCompare(**{"Edge 1": sp_principal_direction_of_close_geom, "Edge 2": sp_principal_direction_of_close_geom_1, "Target Resolution Factor": self_resolution_multiplier}, _named_links=[("Fundamental Forms", sp_principal_direction_of_close_geom.o.fundamental_forms), ("Fundamental Forms", sp_principal_direction_of_close_geom_1.o.fundamental_forms)]).props(width=280.1)
        reroute_1 = g.Reroute(input=sp_principal_direction_of_close_geom_1.o.edge).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_principal_direction_of_close_geom.o.edge).props(width=19.0)
        sp_g1_graph = SPG1Graph(**{"Mesh 1": reroute_2, "Mesh 2": reroute_1, "Normal Deviation Angle": sp_continuity_parameters_compare.o.normal_deviation_angle, "Mean Normal": sp_continuity_parameters_compare.o.mean_normal, "Normal 1": sp_continuity_parameters_compare.o.normal_1_on_2, "Normal 2": sp_continuity_parameters_compare.o.normal_2_on_1, "Normal 1 Other index": sp_continuity_parameters_compare.o[9], "Normal 2 Other index": sp_continuity_parameters_compare.o[10], "Angle Tolerance": angle_tolerance, "Normal Scale": reroute, "Diamond relative scale": 0.05}).props(width=203.9)
        sp_g2_graph = SPG2Graph(**{"Mesh 1": reroute_2, "Mesh 2": reroute_1, "Principal Direction Deviation Angle": sp_continuity_parameters_compare.o.principal_direction_deviation_angle, "Principal Direction Diff a": sp_continuity_parameters_compare.o.curature_difference_a, "Principal Direction Diff b": sp_continuity_parameters_compare.o.curature_difference_b, "Max Curvature": sp_continuity_parameters_compare.o.max_curvature_deviation, "Min Curvature": sp_continuity_parameters_compare.o.min_curvature_deviation, "Normal Scale": reroute}, _named_links=[("Normal", sp_continuity_parameters_compare.o.mean_normal), ("Normal", sp_continuity_parameters_compare.o[9])]).props(width=204.84)
        switch = g.Reroute(input=plot_g0_error).props(width=19.0).o.output.switch.geometry(true=SPG0Graph(**{"Mesh 1": reroute_2, "Mesh 2": reroute_1}, Scale=100.0).props(width=189.84).o.combs).props(hide=True)
        switch_1 = g.Reroute(input=plot_g1_error).props(width=19.0).o.output.switch.geometry(true=sp_g1_graph).props(hide=True)
        switch_2 = g.Reroute(input=plot_g2_error).props(width=19.0).o.output.switch.geometry(true=sp_g2_graph).props(hide=True)
        join_geometry = g.JoinGeometry((geometry, g.GeometryToInstance(g.JoinGeometry((switch_1, switch_2, switch)))))
        g.IsViewport().o.is_viewport.switch.geometry(geometry, join_geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.005": ("NodeFrame", (-2860.41, 344.53), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (826.58, -133.72), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (-882.24, 107.39), None, (("Edge 1", "Group.003", "Edge"), ("Edge 2", "Group.005", "Edge"), ("Fundamental Forms", "Group.003", "Fundamental Forms"), ("Fundamental Forms#1", "Group.005", "Fundamental Forms"), ("Target Resolution Factor", "Group Input", "Self Resolution Multiplier"), )),
            "Group Input": ("NodeGroupInput", (30.3, -691.4), "Frame.005", ()),
            "Group Output": ("NodeGroupOutput", (1443.14, -289.54), None, (("Geometry", "Switch.003", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-7.81, 374.15), None, (("Mesh 1", "Reroute.006", "Output"), ("Mesh 2", "Reroute.005", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-12.19, 115.08), None, (("Angle Tolerance", "Group Input", "Angle Tolerance"), ("Mean Normal", "Group", "Mean normal"), ("Mesh 1", "Reroute.006", "Output"), ("Mesh 2", "Reroute.005", "Output"), ("Normal 1", "Group", "Normal 1 on 2 ?"), ("Normal 1 Other index", "Group", "Normal"), ("Normal 2", "Group", "Normal 2 on 1 ?"), ("Normal 2 Other index", "Group", "Normal#1"), ("Normal Deviation Angle", "Group", "Normal Deviation Angle"), ("Normal Scale", "Reroute.002", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1405.94, -49.94), "Frame.005", (("Flipped Normal", "Group.008", "Flipped Normals"), ("Geom Info", "Group.008", "Geom Info"), ("Knot U", "Group.008", "Knot"), ("Knot V", "Group.008", "Knot#1"), ("Max U", "Group.008", "Max U"), ("Max V", "Group.008", "Max V"), ("Meshed 3D", "Group.008", "Meshed 3D Segment"), ("Meshed UV", "Group.008", "Meshed UV Segment"), ("Type", "SP - Object Type.001", "Type"), )),
            "Group.004": ("GeometryNodeGroup", (533.63, -488.55), "Frame.005", (("Self", "Group Input", "Geometry"), ("Target", "Separate Components.001", "Mesh"), )),
            "Group.005": ("GeometryNodeGroup", (1414.94, -731.35), "Frame.005", (("Flipped Normal", "Group.010", "Flipped Normals"), ("Geom Info", "Group.010", "Geom Info"), ("Knot U", "Group.010", "Knot"), ("Knot V", "Group.010", "Knot#1"), ("Max U", "Group.010", "Max U"), ("Max V", "Group.010", "Max V"), ("Meshed 3D", "Group.010", "Meshed 3D Segment"), ("Meshed UV", "Group.010", "Meshed UV Segment"), ("Type", "SP - Object Type", "Type"), )),
            "Group.006": ("GeometryNodeGroup", (-14.52, -225.51), None, (("Max Curvature", "Group", "Max Curvature Deviation"), ("Mesh 1", "Reroute.006", "Output"), ("Mesh 2", "Reroute.005", "Output"), ("Min Curvature", "Group", "Min Curvature Deviation"), ("Normal", "Group", "Mean normal"), ("Normal Scale", "Reroute.002", "Output"), ("Normal#1", "Group", "Normal"), ("Principal Direction Deviation Angle", "Group", "Principal Direction Deviation Angle"), ("Principal Direction Diff a", "Group", "Curature Difference a"), ("Principal Direction Diff b", "Group", "Curature Difference b"), )),
            "Group.008": ("GeometryNodeGroup", (1076.83, -221.22), "Frame.005", (("Meshed Patch", "Separate Components.001", "Mesh"), ("Object Transform", "Object Info.001", "Transform"), ("Object Type", "SP - Object Type.001", "Type"), ("Resolution", "Group Input", "Resolution"), ("Segment", "Group.004", "Taget Segment"), )),
            "Group.010": ("GeometryNodeGroup", (1047.99, -909.7), "Frame.005", (("Meshed Patch", "Group Input", "Geometry"), ("Object Transform", "Object Info.002", "Transform"), ("Object Type", "SP - Object Type", "Type"), ("Resolution", "Integer Math", "Value"), ("Segment", "Group.004", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (556.87, -1078.29), "Frame.005", (("Value", "Group Input", "Resolution"), ("Value#1", "Group Input", "Self Resolution Multiplier"), )),
            "Is Viewport": ("GeometryNodeIsViewport", (1052.23, -147.16), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (622.75, -108.66), None, (("Geometry", "Switch.013", "Output"), ("Geometry", "Switch.014", "Output"), ("Geometry", "Switch.015", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1040.56, -265.75), None, (("Geometry", "Geometry to Instance", "Instances"), ("Geometry", "Group Input", "Geometry"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (183.65, -374.2), "Frame.005", (("Object", "Group Input", "Target"), )),
            "Object Info.002": ("GeometryNodeObjectInfo", (722.63, -1201.43), "Frame.005", (("Object", "Self Object", "Self Object"), )),
            "Reroute": ("NodeReroute", (228.02, -567.97), None, (("Input", "Group Input", "Plot G2 Error"), )),
            "Reroute.001": ("NodeReroute", (220.15, -548.88), None, (("Input", "Group Input", "Plot G1 Error"), )),
            "Reroute.002": ("NodeReroute", (-260.83, -407.69), None, (("Input", "Group Input", "Normal Scale"), )),
            "Reroute.003": ("NodeReroute", (212.68, -529.88), None, (("Input", "Group Input", "Plot G0 Error"), )),
            "Reroute.005": ("NodeReroute", (-263.36, -384.7), None, (("Input", "Group.005", "Edge"), )),
            "Reroute.006": ("NodeReroute", (-264.14, 205.51), None, (("Input", "Group.003", "Edge"), )),
            "SP - Object Type": ("GeometryNodeGroup", (361.05, -1212.48), "Frame.005", (("Object Geometry", "Group Input", "Geometry"), )),
            "SP - Object Type.001": ("GeometryNodeGroup", (476.16, -100.2), "Frame.005", (("Object Geometry", "Object Info.001", "Geometry"), )),
            "Self Object": ("GeometryNodeSelfObject", (542.44, -1311.93), "Frame.005", ()),
            "Separate Components.001": ("GeometryNodeSeparateComponents", (348.17, -381.52), "Frame.005", (("Geometry", "Object Info.001", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (1211.73, -276.52), None, (("False", "Group Input", "Geometry"), ("Switch", "Is Viewport", "Is Viewport"), ("True", "Join Geometry.001", "Geometry"), )),
            "Switch.013": ("GeometryNodeSwitch", (308.25, 231.52), None, (("Switch", "Reroute.003", "Output"), ("True", "Group.001", "Combs"), )),
            "Switch.014": ("GeometryNodeSwitch", (314.02, 10.94), None, (("Switch", "Reroute.001", "Output"), ("True", "Group.002", "Output"), )),
            "Switch.015": ("GeometryNodeSwitch", (320.06, -157.21), None, (("Switch", "Reroute", "Output"), ("True", "Group.006", "Output"), )),
        }