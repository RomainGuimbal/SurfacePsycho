from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchViewers import SPBezierPatchViewers
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPatchInfo import SPPatchInfo
from nodebpy_lib.SPSetBezierPatchNormals import SPSetBezierPatchNormals
from nodebpy_lib.SPStoreBezierPatchAttributes import SPStoreBezierPatchAttributes
from nodebpy_lib.SPUVSpaceMesh import SPUVSpaceMesh


class SPBezierPatchMeshing(CustomGeometryGroup):
    _name = "SP - Bezier Patch Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_bezier_patch_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=1)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=1)
        control_polygon = tree.inputs.boolean("Control Polygon", False)
        flip_normals = tree.inputs.boolean("Flip Normals", False, structure_type="SINGLE", force_non_field=True)
        exact_normals = tree.inputs.boolean("Exact Normals", False, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Trim Contour", default_closed=True):
            trim_contour = tree.inputs.boolean("Trim Contour", True, is_panel_toggle=True)
            with tree.inputs.panel("Combs", default_closed=True):
                combs = tree.inputs.boolean("Combs", False, structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
                scale = tree.inputs.float("Scale", 0.1, min_value=0.0, max_value=10_000.0)
                outer_curves = tree.inputs.boolean("Outer Curves", True, structure_type="SINGLE", force_non_field=True)
                compress = tree.inputs.boolean("Compress", False, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Advanced"):
            segment_index = tree.inputs.boolean("Segment Index", False, structure_type="SINGLE", force_non_field=True)
            store_attributes = tree.inputs.boolean("Store Attributes", True, hide_in_modifier=True, structure_type="SINGLE", force_non_field=True)
            evaluate = tree.inputs.boolean("Evaluate", True, description="Becomes the output value if it is chosen by the menu input", hide_in_modifier=True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=segment_index).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=store_attributes).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=flip_normals).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=g.Reroute(input=exact_normals).props(width=19.0).o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=combs).props(width=19.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.boolean(reroute_5, "Combs")
        combine_bundle.items.float(g.Reroute(input=scale).props(width=19.0), "Scale")
        combine_bundle.items.boolean(g.Reroute(input=outer_curves).props(width=19.0), "Outer Curve")
        combine_bundle.items.boolean(g.Reroute(input=compress).props(width=19.0), "Compress")
        separate_components = g.SeparateComponents(geometry).props(width=100.0, hide_outputs=["Curve", "Grease Pencil", "Point Cloud", "Volume"])
        sp_patch_info = SPPatchInfo(**{"Control Geom": separate_components.o.mesh, "Use Trim Contour": trim_contour}).props(width=172.72)
        reroute_6 = g.Reroute(input=sp_patch_info.o.has_and_uses_trim_contour).props(label="Has and Uses Trim Contour", width=19.0)
        sp_uv_space_mesh = SPUVSpaceMesh(**{"Grid or Trim": reroute_6, "Res U": g.Reroute(input=resolution_u).props(width=19.0), "Res V": g.Reroute(input=resolution_v).props(width=19.0), "Trim Contour": sp_patch_info.o.trim_contour_cp, "Combs Parameters": combine_bundle.o.bundle}).props(width=230.64)
        with g.Frame():
            reroute_7 = g.Reroute(input=sp_uv_space_mesh.o.uv_mesh).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.boolean(sp_uv_space_mesh.o.visual_segment_midpoints, name="Segment Index Viewer", value=True).props(width=100.0, hide=True)
            switch = reroute.o.output.switch.geometry(reroute_7, g.JoinGeometry((reroute_7, store_named_attribute)).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        reroute_8 = g.Reroute(input=sp_uv_space_mesh.o.uv_mesh).props(width=19.0)
        reroute_9 = g.Reroute(input=g.Reroute(input=sp_patch_info.o.v_count).props(label="V Count", width=19.0).o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=sp_patch_info.o.u_count).props(label="U Count", width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=sp_patch_info.o.control_grid).props(label="Control Grid", width=19.0)
        reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": reroute_13, "U Count": reroute_11, "V Count": reroute_9, "UV Mesh": switch}).props(width=261.62)
        with g.Frame():
            reroute_14 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=sp_evaluate_bezier_patch.o._3d_mesh).props(width=19.0)
            separate_geometry = (reroute_14.o.output.switch.geometry(true=reroute_15).props(hide=True) >> g.SeparateGeometry.point(selection=g.NamedAttribute.boolean("Segment Index Viewer").props(hide=True).o.attribute)).props(hide=True)
            switch_1 = reroute_14.o.output.switch.geometry(reroute_15, separate_geometry.o.inverted).props(hide=True)
        sp_bezier_patch_viewers = SPBezierPatchViewers(**{"Enable Control Polygon": g.Reroute(input=control_polygon).props(width=19.0), "Enable UV Contour Combs": reroute_5, "Control Grid": reroute_12, "Trim Contour CVs": sp_uv_space_mesh.o.uv_cp, "Has Trim": reroute_6, "UV Meshed Contour": sp_uv_space_mesh.o.uv_meshed_contour, "UV Contour Combs": sp_uv_space_mesh.o.uv_contour_combs, "Inherited Viewers": separate_components.o.instances, "U Count": reroute_10, "Segment Index": reroute_14, "Visual Segment Midpoints UV": sp_uv_space_mesh.o.visual_segment_midpoints, "Visual Segment Midpoints 3D": separate_geometry.o.selection}).props(width=185.02)
        sp_set_bezier_patch_normals = SPSetBezierPatchNormals(Mesh=switch_1, **{"Control Grid": reroute_13, "U Count": reroute_11, "V Count": reroute_9, "UV Mesh": reroute_8}, Flip=reroute_3, Exact=g.Reroute(input=reroute_4.o.output).props(width=19.0)).props(width=294.87)
        sp_store_bezier_patch_attributes = SPStoreBezierPatchAttributes(Meshing=sp_set_bezier_patch_normals, **{"Control Grid": reroute_13, "U Count": reroute_11, "V Count": reroute_9, "UV Mesh": reroute_8, "Use Trim": g.Reroute(input=reroute_6.o.output).props(width=19.0), "Flipped Normal": reroute_3, "Contour Attributes": sp_uv_space_mesh.o.attributes}, Evaluate=g.Reroute(input=evaluate).props(width=19.0)).props(width=265.02)
        switch_2 = reroute_1.o.output.switch.geometry(sp_set_bezier_patch_normals, sp_store_bezier_patch_attributes)
        sp_pass_trough = SPPassTrough(Geom=switch_2, All=g.Reroute(input=geometry).props(width=19.0), **{"Meshed SP shapes": False}).props(width=236.83)
        join_geometry = g.JoinGeometry((sp_pass_trough, sp_bezier_patch_viewers))
        with g.Frame():
            (
                (((join_geometry >> g.RemoveNamedAttribute(name="Degree")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Trim Contour")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Endpoints")).props(width=170.0, warning_propagation="NONE")
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (266.17, -1456.0), None, (("Combs", "Reroute.031", "Output"), ("Compress", "Reroute.044", "Output"), ("Outer Curve", "Reroute.045", "Output"), ("Scale", "Reroute.043", "Output"), )),
            "Frame": ("NodeFrame", (842.82, -1393.36), None, ()),
            "Frame.001": ("NodeFrame", (1513.67, -654.56), None, ()),
            "Frame.012": ("NodeFrame", (2804.82, -769.76), None, ()),
            "Group": ("GeometryNodeGroup", (1703.52, -1262.37), None, (("Contour Attributes", "Group.017", "Attributes"), ("Control Grid", "Reroute.005", "Output"), ("Evaluate", "Reroute.014", "Output"), ("Flipped Normal", "Reroute", "Output"), ("Meshing", "Group.006", "Output"), ("U Count", "Reroute.006", "Output"), ("UV Mesh", "Reroute.016", "Output"), ("Use Trim", "Reroute.009", "Output"), ("V Count", "Reroute.007", "Output"), )),
            "Group Input.001": ("NodeGroupInput", (-582.19, -480.73), None, ()),
            "Group Output": ("NodeGroupOutput", (3462.6, -823.6), None, (("Geometry", "Remove Named Attribute.006", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (1753.24, -151.22), None, (("Control Grid", "Reroute.057", "Output"), ("Enable Control Polygon", "Reroute.022", "Output"), ("Enable UV Contour Combs", "Reroute.031", "Output"), ("Has Trim", "Reroute.008", "Output"), ("Inherited Viewers", "Separate Components", "Instances"), ("Segment Index", "Reroute.018", "Output"), ("Trim Contour CVs", "Group.017", "UV CP"), ("U Count", "Reroute.028", "Output"), ("UV Contour Combs", "Group.017", "UV Contour Combs"), ("UV Meshed Contour", "Group.017", "UV Meshed Contour"), ("Visual Segment Midpoints 3D", "Separate Geometry", "Selection"), ("Visual Segment Midpoints UV", "Group.017", "Visual Segment Midpoints"), )),
            "Group.003": ("GeometryNodeGroup", (-111.46, -1015.54), None, (("Control Geom", "Separate Components", "Mesh"), ("Use Trim Contour", "Group Input.001", "Trim Contour"), )),
            "Group.004": ("GeometryNodeGroup", (1287.99, -895.79), None, (("Control Grid", "Reroute.005", "Output"), ("U Count", "Reroute.006", "Output"), ("UV Mesh", "Switch.001", "Output"), ("V Count", "Reroute.007", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1580.18, -999.1), None, (("Control Grid", "Reroute.005", "Output"), ("Exact", "Reroute.003", "Output"), ("Flip", "Reroute", "Output"), ("Mesh", "Switch.002", "Output"), ("U Count", "Reroute.006", "Output"), ("UV Mesh", "Reroute.016", "Output"), ("V Count", "Reroute.007", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (2215.06, -1104.1), None, (("All", "Reroute.011", "Output"), ("Geom", "Switch", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (556.48, -1195.44), None, (("Combs Parameters", "Combine Bundle", "Bundle"), ("Grid or Trim", "Reroute.008", "Output"), ("Res U", "Reroute.021", "Output"), ("Res V", "Reroute.001", "Output"), ("Trim Contour", "Group.003", "Trim Contour CP"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (154.2, -87.35), "Frame", (("Geometry", "Reroute.013", "Output"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (2629.61, -840.19), None, (("Geometry", "Group.002", "Geometry"), ("Geometry", "Group.013", "Geom"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (69.88, -34.2), "Frame.001", ()),
            "Remove Named Attribute.005": ("GeometryNodeRemoveAttribute", (224.12, -33.75), "Frame.012", (("Geometry", "Remove Named Attribute.007", "Geometry"), )),
            "Remove Named Attribute.006": ("GeometryNodeRemoveAttribute", (416.22, -32.49), "Frame.012", (("Geometry", "Remove Named Attribute.005", "Geometry"), )),
            "Remove Named Attribute.007": ("GeometryNodeRemoveAttribute", (30.14, -30.19), "Frame.012", (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Reroute": ("NodeReroute", (1068.82, -1153.65), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.001": ("NodeReroute", (73.22, -584.93), None, (("Input", "Group Input.001", "Resolution V"), )),
            "Reroute.002": ("NodeReroute", (73.22, -683.41), None, (("Input", "Group Input.001", "Store Attributes"), )),
            "Reroute.003": ("NodeReroute", (1068.82, -1172.02), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.004": ("NodeReroute", (757.29, -958.93), None, (("Input", "Group Input.001", "Segment Index"), )),
            "Reroute.005": ("NodeReroute", (1068.82, -1061.77), None, (("Input", "Reroute.057", "Output"), )),
            "Reroute.006": ("NodeReroute", (1068.82, -1080.15), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.007": ("NodeReroute", (1068.82, -1098.52), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.008": ("NodeReroute", (206.18, -1138.26), None, (("Input", "Group.003", "Has and Uses Trim Contour"), )),
            "Reroute.009": ("NodeReroute", (1068.82, -1135.27), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.010": ("NodeReroute", (1777.01, -610.21), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.011": ("NodeReroute", (1790.76, -564.27), None, (("Input", "Group Input.001", "Geometry"), )),
            "Reroute.012": ("NodeReroute", (350.03, -1165.54), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.013": ("NodeReroute", (118.38, -48.33), "Frame", (("Input", "Group.017", "UV Mesh"), )),
            "Reroute.014": ("NodeReroute", (73.22, -708.03), None, (("Input", "Group Input.001", "Evaluate"), )),
            "Reroute.015": ("NodeReroute", (48.76, -180.4), "Frame.001", (("Input", "Group.004", "3D Mesh"), )),
            "Reroute.016": ("NodeReroute", (1264.48, -1210.83), None, (("Input", "Group.017", "UV Mesh"), )),
            "Reroute.017": ("NodeReroute", (355.31, -1151.61), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -46.81), "Frame.001", (("Input", "Reroute.004", "Output"), )),
            "Reroute.019": ("NodeReroute", (73.22, -634.17), None, (("Input", "Group Input.001", "Flip Normals"), )),
            "Reroute.020": ("NodeReroute", (73.22, -658.79), None, (("Input", "Group Input.001", "Exact Normals"), )),
            "Reroute.021": ("NodeReroute", (73.22, -560.31), None, (("Input", "Group Input.001", "Resolution U"), )),
            "Reroute.022": ("NodeReroute", (73.22, -609.55), None, (("Input", "Group Input.001", "Control Polygon"), )),
            "Reroute.025": ("NodeReroute", (203.04, -1093.49), None, (("Input", "Group.003", "V Count"), )),
            "Reroute.028": ("NodeReroute", (201.68, -1073.7), None, (("Input", "Group.003", "U Count"), )),
            "Reroute.031": ("NodeReroute", (56.63, -761.57), None, (("Input", "Group Input.001", "Combs"), )),
            "Reroute.043": ("NodeReroute", (56.63, -782.84), None, (("Input", "Group Input.001", "Scale"), )),
            "Reroute.044": ("NodeReroute", (56.63, -825.4), None, (("Input", "Group Input.001", "Compress"), )),
            "Reroute.045": ("NodeReroute", (56.63, -804.12), None, (("Input", "Group Input.001", "Outer Curves"), )),
            "Reroute.057": ("NodeReroute", (200.31, -1053.92), None, (("Input", "Group.003", "Control Grid"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-260.36, -863.15), None, (("Geometry", "Group Input.001", "Geometry"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (69.26, -122.11), "Frame.001", (("Geometry", "Switch.003", "Output"), ("Selection", "Named Attribute", "Attribute"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (30.04, -92.22), "Frame", (("Geometry", "Group.017", "Visual Segment Midpoints"), )),
            "Switch": ("GeometryNodeSwitch", (2023.28, -1153.57), None, (("False", "Group.006", "Output"), ("Switch", "Reroute.010", "Output"), ("True", "Group", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (313.33, -39.14), "Frame", (("False", "Reroute.013", "Output"), ("Switch", "Reroute.004", "Output"), ("True", "Join Geometry", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (67.64, -163.73), "Frame.001", (("False", "Reroute.015", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Separate Geometry", "Inverted"), )),
            "Switch.003": ("GeometryNodeSwitch", (68.65, -78.71), "Frame.001", (("Switch", "Reroute.018", "Output"), ("True", "Reroute.015", "Output"), )),
        }