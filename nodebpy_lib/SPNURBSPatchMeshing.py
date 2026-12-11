from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchViewers import SPBezierPatchViewers
from nodebpy_lib.SPEvaluateNURBSPatch import SPEvaluateNURBSPatch
from nodebpy_lib.SPInitNURBSPatch import SPInitNURBSPatch
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.SPSetNURBSPatchNormals import SPSetNURBSPatchNormals
from nodebpy_lib.SPStoreNURBSPatchAttributes import SPStoreNURBSPatchAttributes
from nodebpy_lib.SPUVSpaceMesh import SPUVSpaceMesh


class SPNURBSPatchMeshing(CustomGeometryGroup):
    _name = "SP - NURBS Patch Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_nurbs_patch_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=2, max_value=1000, structure_type="SINGLE", force_non_field=True)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000, structure_type="SINGLE", force_non_field=True)
        degree_u = tree.inputs.integer("Degree U", 3, min_value=1, max_value=20, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 3, min_value=1, max_value=20, structure_type="SINGLE", force_non_field=True)
        control_polygon = tree.inputs.boolean("Control Polygon", False, description="Show or Hide Control Geometry", structure_type="SINGLE", force_non_field=True)
        flip_normals = tree.inputs.boolean("Flip Normals", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        exact_normals = tree.inputs.boolean("Exact Normals", False, description="Slow !", structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Trim Contour", default_closed=True):
            trim_contour = tree.inputs.boolean("Trim Contour", True, is_panel_toggle=True)
            with tree.inputs.panel("Combs"):
                combs = tree.inputs.boolean("Combs", False, structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
                scale = tree.inputs.float("Scale", 0.1, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
                outer_curve = tree.inputs.boolean("Outer Curve", False, structure_type="SINGLE", force_non_field=True)
                compress = tree.inputs.boolean("Compress", False, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Advanced", default_closed=True):
            segment_index = tree.inputs.boolean("Segment Index", False, structure_type="SINGLE", force_non_field=True)
            clamp_u = tree.inputs.boolean("Clamp U", True, structure_type="SINGLE", force_non_field=True)
            clamp_v = tree.inputs.boolean("Clamp V", True, structure_type="SINGLE", force_non_field=True)
            cyclic_u = tree.inputs.boolean("Cyclic U", False, structure_type="SINGLE", force_non_field=True)
            cyclic_v = tree.inputs.boolean("Cyclic V", False, structure_type="SINGLE", force_non_field=True)
            store_attributes = tree.inputs.boolean("Store Attributes", True, hide_in_modifier=True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=segment_index).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=combs).props(width=19.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.boolean(reroute_2, "Combs")
        combine_bundle.items.float(scale, "Scale")
        combine_bundle.items.boolean(outer_curve, "Outer Curve")
        combine_bundle.items.boolean(compress, "Compress")
        reroute_3 = g.Reroute(input=flip_normals).props(width=19.0)
        separate_components = g.SeparateComponents(geometry).props(width=140.0, hide_outputs=["Curve", "Grease Pencil", "Point Cloud", "Volume"])
        sp_init_nurbs_patch = SPInitNURBSPatch(**{"Control Geometry": separate_components.o.mesh, "Degree U": degree_u, "Degree V": degree_v, "Trim Contour": trim_contour, "Clamped U": clamp_u, "Clamped V": clamp_v, "Cyclic U": cyclic_u, "Cyclic V": cyclic_v}).props(width=208.8)
        sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": sp_init_nurbs_patch.o.geom_info}).props(width=222.8)
        reroute_4 = g.Reroute(input=sp_init_nurbs_patch.o.geom_info).props(width=19.0)
        domain_size = (g.Reroute(input=sp_init_nurbs_patch.o.trim_contour).props(width=19.0) >> g.DomainSize()).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_uv_space_mesh = SPUVSpaceMesh(**{"Grid or Trim": g.Reroute(input=sp_init_nurbs_patch.o.has_trim).props(width=19.0), "Res U": g.Reroute(input=resolution_u).props(width=19.0), "Res V": g.Reroute(input=resolution_v).props(width=19.0), "Trim Contour": g.Reroute(input=sp_init_nurbs_patch.o.trim_contour).props(width=19.0), "Combs Parameters": combine_bundle.o.bundle, "Min U": sp_prepare_patch_knots.o.min_u, "Max U": sp_prepare_patch_knots.o.max_u, "Min V": sp_prepare_patch_knots.o.min_v, "Max V": sp_prepare_patch_knots.o.max_v, "Clamp Range": True}).props(width=256.84)
        with g.Frame():
            reroute_5 = g.Reroute(input=sp_uv_space_mesh.o.uv_mesh).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.boolean(sp_uv_space_mesh.o.visual_segment_midpoints, name="Segment Index Viewer", value=True).props(width=100.0, hide=True)
            switch = reroute.o.output.switch.geometry(reroute_5, g.JoinGeometry((reroute_5, store_named_attribute)).props(hide=True)).props(hide=True)
        separate_bundle = g.SeparateBundle(sp_init_nurbs_patch.o.geom_info)
        grid = separate_bundle.items.geometry("Grid")
        separate_bundle.items.integer("Degree U")
        separate_bundle.items.integer("Degree V")
        u_count = separate_bundle.items.integer("U Count")
        separate_bundle.items.integer("V Count")
        separate_bundle.items.boolean("Clamped U")
        separate_bundle.items.boolean("Clamped V")
        separate_bundle.items.boolean("Cyclic U")
        separate_bundle.items.boolean("Cyclic V")
        sp_evaluate_nurbs_patch = SPEvaluateNURBSPatch(**{"Geom Info": reroute_4, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "UV Mesh": switch, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=241.21)
        with g.Frame():
            reroute_6 = g.Reroute(input=sp_evaluate_nurbs_patch.o.geometry).props(width=19.0)
            separate_geometry = g.SeparateGeometry.point(reroute_6, g.NamedAttribute.boolean("Segment Index Viewer").props(hide=True).o.attribute).props(hide=True)
            switch_1 = reroute_1.o.output.switch.geometry(reroute_6, separate_geometry.o.inverted).props(hide=True)
        sp_bezier_patch_viewers = SPBezierPatchViewers(**{"Enable Control Polygon": control_polygon, "Enable UV Contour Combs": reroute_2, "Control Grid": grid.output, "Trim Contour CVs": sp_uv_space_mesh.o.uv_cp, "Has Trim": sp_init_nurbs_patch.o.has_trim, "UV Meshed Contour": sp_uv_space_mesh.o.uv_meshed_contour, "UV Contour Combs": sp_uv_space_mesh.o.uv_contour_combs, "Inherited Viewers": g.Reroute(input=separate_components.o.instances).props(width=19.0), "U Count": u_count.output, "Segment Index": reroute_1, "Visual Segment Midpoints UV": sp_uv_space_mesh.o.visual_segment_midpoints, "Visual Segment Midpoints 3D": separate_geometry.o.selection}).props(width=239.15)
        sp_set_nurbs_patch_normals = SPSetNURBSPatchNormals(Geometry=switch_1, Flip=reroute_3, Input=g.Reroute(input=exact_normals).props(width=19.0), **{"Geom Info": reroute_4, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "UV Evaluation Points": sp_uv_space_mesh.o.uv_mesh, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=252.32)
        sp_store_nurbs_patch_attributes = SPStoreNURBSPatchAttributes(Geometry=sp_set_nurbs_patch_normals, **{"Geom Info": reroute_4, "Has Trim": g.Reroute(input=sp_init_nurbs_patch.o.has_trim).props(width=19.0), "Flipped Normals": reroute_3, "Trim Contour Count": domain_size.o.point_count, "Knot U": sp_prepare_patch_knots.o.unique_knot_u, "Multiplicity U": sp_prepare_patch_knots.o.multiplicity_u, "Knot V": sp_prepare_patch_knots.o.unique_knot_v, "Multiplicity V": sp_prepare_patch_knots.o.multiplicity_v, "Contour Attributes": sp_uv_space_mesh.o.attributes}).props(width=272.23)
        switch_2 = store_attributes.switch.geometry(sp_set_nurbs_patch_normals, sp_store_nurbs_patch_attributes)
        sp_pass_trough = SPPassTrough(Geom=switch_2, All=g.Reroute(input=separate_components.o.mesh).props(width=19.0)).props(width=224.75)
        (
            (g.JoinGeometry((sp_pass_trough, sp_bezier_patch_viewers)) >> g.RemoveNamedAttribute(name="Degree")).props(width=170.0, warning_propagation="NONE")
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle.001": ("NodeCombineBundle", (440.99, -1335.83), None, (("Combs", "Reroute.010", "Output"), ("Compress", "Group Input", "Compress"), ("Outer Curve", "Group Input", "Outer Curve"), ("Scale", "Group Input", "Scale"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1793.89, -880.17), None, (("Geometry", "Reroute.002", "Output"), )),
            "Frame": ("NodeFrame", (1238.29, -1142.95), None, ()),
            "Frame.001": ("NodeFrame", (1435.65, -346.45), None, ()),
            "Group": ("GeometryNodeGroup", (1172.25, -331.52), None, (("Geom Info", "Reroute.001", "Output"), ("Knot U", "Group.005", "Knot U"), ("Knot V", "Group.005", "Knot V"), ("Max U", "Group.005", "Max U"), ("Max V", "Group.005", "Max V"), ("UV Mesh", "Switch.002", "Output"), )),
            "Group Input": ("NodeGroupInput", (-682.59, -71.48), None, ()),
            "Group Output": ("NodeGroupOutput", (3664.29, -341.33), None, (("Geometry", "Remove Named Attribute.001", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (2959.37, -371.5), None, (("All", "Reroute.003", "Output"), ("Geom", "Switch.001", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (2315.37, -730.57), None, (("Contour Attributes", "Group.013", "Attributes"), ("Flipped Normals", "Reroute.078", "Output"), ("Geom Info", "Reroute.001", "Output"), ("Geometry", "Group.004", "Output"), ("Has Trim", "Reroute.086", "Output"), ("Knot U", "Group.005", "Unique Knot U"), ("Knot V", "Group.005", "Unique Knot V"), ("Multiplicity U", "Group.005", "Multiplicity U"), ("Multiplicity V", "Group.005", "Multiplicity V"), ("Trim Contour Count", "Domain Size.001", "Point Count"), )),
            "Group.004": ("GeometryNodeGroup", (2002.26, -455.42), None, (("Flip", "Reroute.078", "Output"), ("Geom Info", "Reroute.001", "Output"), ("Geometry", "Switch.003", "Output"), ("Input", "Reroute.079", "Output"), ("Knot U", "Group.005", "Knot U"), ("Knot V", "Group.005", "Knot V"), ("Max U", "Group.005", "Max U"), ("Max V", "Group.005", "Max V"), ("UV Evaluation Points", "Group.013", "UV Mesh"), )),
            "Group.005": ("GeometryNodeGroup", (459.27, -828.87), None, (("Geom Info", "Group.009", "Geom Info"), )),
            "Group.009": ("GeometryNodeGroup", (-180.05, -196.54), None, (("Clamped U", "Group Input", "Clamp U"), ("Clamped V", "Group Input", "Clamp V"), ("Control Geometry", "Separate Components", "Mesh"), ("Cyclic U", "Group Input", "Cyclic U"), ("Cyclic V", "Group Input", "Cyclic V"), ("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("Trim Contour", "Group Input", "Trim Contour"), )),
            "Group.010": ("GeometryNodeGroup", (2082.94, -45.73), None, (("Control Grid", "Separate Bundle", "Grid"), ("Enable Control Polygon", "Group Input", "Control Polygon"), ("Enable UV Contour Combs", "Reroute.010", "Output"), ("Has Trim", "Group.009", "Has Trim"), ("Inherited Viewers", "Reroute.007", "Output"), ("Segment Index", "Reroute.004", "Output"), ("Trim Contour CVs", "Group.013", "UV CP"), ("U Count", "Separate Bundle", "U Count"), ("UV Contour Combs", "Group.013", "UV Contour Combs"), ("UV Meshed Contour", "Group.013", "UV Meshed Contour"), ("Visual Segment Midpoints 3D", "Separate Geometry", "Selection"), ("Visual Segment Midpoints UV", "Group.013", "Visual Segment Midpoints"), )),
            "Group.013": ("GeometryNodeGroup", (850.62, -1055.73), None, (("Combs Parameters", "Combine Bundle.001", "Bundle"), ("Grid or Trim", "Reroute.011", "Output"), ("Max U", "Group.005", "Max U"), ("Max V", "Group.005", "Max V"), ("Min U", "Group.005", "Min U"), ("Min V", "Group.005", "Min V"), ("Res U", "Reroute.025", "Output"), ("Res V", "Reroute.015", "Output"), ("Trim Contour", "Reroute", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3284.16, -344.83), None, (("Geometry", "Group.002", "Geom"), ("Geometry", "Group.010", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (153.26, -87.29), "Frame", (("Geometry", "Reroute.013", "Output"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (67.36, -34.36), "Frame.001", ()),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (3464.1, -334.94), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Reroute": ("NodeReroute", (448.0, -1280.0), None, (("Input", "Group.009", "Trim Contour"), )),
            "Reroute.001": ("NodeReroute", (788.32, -533.82), None, (("Input", "Group.009", "Geom Info"), )),
            "Reroute.002": ("NodeReroute", (1606.12, -249.87), None, (("Input", "Group.009", "Trim Contour"), )),
            "Reroute.003": ("NodeReroute", (1334.36, -77.88), None, (("Input", "Separate Components", "Mesh"), )),
            "Reroute.004": ("NodeReroute", (1460.85, -318.48), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.005": ("NodeReroute", (869.11, -313.56), None, (("Input", "Group Input", "Segment Index"), )),
            "Reroute.007": ("NodeReroute", (1350.6, -106.51), None, (("Input", "Separate Components", "Instances"), )),
            "Reroute.010": ("NodeReroute", (-181.93, -672.67), None, (("Input", "Group Input", "Combs"), )),
            "Reroute.011": ("NodeReroute", (455.83, -1215.75), None, (("Input", "Group.009", "Has Trim"), )),
            "Reroute.013": ("NodeReroute", (117.45, -48.27), "Frame", (("Input", "Group.013", "UV Mesh"), )),
            "Reroute.015": ("NodeReroute", (452.32, -1255.61), None, (("Input", "Group Input", "Resolution V"), )),
            "Reroute.016": ("NodeReroute", (35.21, -89.36), "Frame.001", (("Input", "Group", "Geometry"), )),
            "Reroute.025": ("NodeReroute", (452.32, -1235.97), None, (("Input", "Group Input", "Resolution U"), )),
            "Reroute.078": ("NodeReroute", (790.69, -568.97), None, (("Input", "Group Input", "Flip Normals"), )),
            "Reroute.079": ("NodeReroute", (790.69, -585.81), None, (("Input", "Group Input", "Exact Normals"), )),
            "Reroute.086": ("NodeReroute", (790.69, -552.13), None, (("Input", "Group.009", "Has Trim"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1861.33, -159.79), None, (("Bundle", "Group.009", "Geom Info"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-448.89, -63.52), None, (("Geometry", "Group Input", "Geometry"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (65.95, -74.53), "Frame.001", (("Geometry", "Reroute.016", "Output"), ("Selection", "Named Attribute", "Attribute"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (30.27, -118.1), "Frame", (("Geometry", "Group.013", "Visual Segment Midpoints"), )),
            "Switch.001": ("GeometryNodeSwitch", (2625.95, -433.83), None, (("False", "Group.004", "Output"), ("Switch", "Group Input", "Store Attributes"), ("True", "Group.003", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (312.4, -39.08), "Frame", (("False", "Reroute.013", "Output"), ("Switch", "Reroute.005", "Output"), ("True", "Join Geometry.001", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (64.99, -114.78), "Frame.001", (("False", "Reroute.016", "Output"), ("Switch", "Reroute.004", "Output"), ("True", "Separate Geometry", "Inverted"), )),
        }