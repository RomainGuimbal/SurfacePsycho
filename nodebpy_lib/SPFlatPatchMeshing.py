from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFlatPatchOverlays import SPFlatPatchOverlays
from nodebpy_lib.SPMeshContour import SPMeshContour
from nodebpy_lib.SPMeshFlatPatch import SPMeshFlatPatch
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareFlatPatchCP import SPPrepareFlatPatchCP
from nodebpy_lib.SPStoreFlatPatchAttributes import SPStoreFlatPatchAttributes


class SPFlatPatchMeshing(CustomGeometryGroup):
    _name = "SP - FlatPatch Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_flatpatch_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution = tree.inputs.integer("Resolution", 32, min_value=1, structure_type="SINGLE", force_non_field=True)
        control_polygon = tree.inputs.boolean("Control Polygon", False)
        flip_normal = tree.inputs.boolean("Flip Normal", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        orient = tree.inputs.boolean("Orient", False, description="Enabled : patch at mean plane. Disabled : object XY plane ", structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Combs", default_closed=True):
            combs = tree.inputs.boolean("Combs", False, is_panel_toggle=True)
            scale = tree.inputs.float("Scale", 0.01, min_value=0.0, max_value=10_000.0)
            outer_curve = tree.inputs.boolean("Outer Curve", True)
            compress = tree.inputs.boolean("Compress", False)
        with tree.inputs.panel("Advanced", default_closed=True):
            segment_index = tree.inputs.boolean("Segment Index", False, structure_type="SINGLE", force_non_field=True)
            auto_knot_method = tree.inputs.menu("Auto Knot Method", "Uniform", optional_label=True, structure_type="SINGLE", force_non_field=True)
            force_density = tree.inputs.boolean("Force Density", False, description="Add vertices inside the patch")
        geometry_1 = tree.outputs.geometry("Geometry")

        combine_bundle = g.CombineBundle()
        combine_bundle.items.boolean(combs, "Combs")
        combine_bundle.items.float(scale, "Scale")
        combine_bundle.items.boolean(outer_curve, "Outer Curve")
        combine_bundle.items.boolean(compress, "Compress")
        sp_prepare_flatpatch_cp = SPPrepareFlatPatchCP(Geometry=geometry, Orient=orient).props(width=239.14)
        menu_switch = g.MenuSwitch.integer(auto_knot_method, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3})
        sp_mesh_contour = SPMeshContour(**{"Contour Control Points": sp_prepare_flatpatch_cp.o.cp_flat}, Resolution=resolution, **{"Auto Close": True, "Auto Knot Method": menu_switch.o.output, "Lines as 2 points": (~force_density).props(width=100.0, hide=True), "Combs Parameters": combine_bundle.o.bundle}).props(width=272.49)
        reroute = g.Reroute(input=flip_normal).props(width=19.0)
        reroute_1 = g.Reroute(input=sp_prepare_flatpatch_cp.o.transform).props(width=19.0)
        reroute_2 = g.Reroute(input=orient).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        sp_mesh_flatpatch = SPMeshFlatPatch(Geometry=sp_mesh_contour.o.meshed_2d_contour, Orient=reroute_2, Transform=reroute_1, **{"Flip Normal": reroute, "Force Interior Density": g.Reroute(input=force_density).props(width=19.0, hide=True)}, Resolution=resolution).props(width=187.43)
        reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=segment_index).props(width=19.0).o.output).props(width=19.0)
        sp_flat_patch_overlays = SPFlatPatchOverlays(**{"Force Density": g.Reroute(input=control_polygon).props(width=19.0)}, Geometry=sp_prepare_flatpatch_cp.o.cp_flat_oriented, Orient=reroute_3, Transform=reroute_4, **{"Segment Index": reroute_5, "Visual Segment Midpoints": g.Reroute(input=sp_mesh_contour.o.visual_segment_midpoints).props(width=19.0)}, _named_links=[("Combs", g.Reroute(input=combs).props(width=19.0)), ("Combs", g.Reroute(input=sp_mesh_contour.o.combs).props(width=19.0))]).props(width=192.96)
        sp_store_flatpatch_attributes = SPStoreFlatPatchAttributes(Geometry=g.Reroute(input=sp_mesh_flatpatch.o.output).props(width=19.0), Orient=reroute_3, Transform=reroute_4, **{"Flip Normal": g.Reroute(input=reroute.o.output).props(width=19.0), "Contour Attributes": sp_mesh_contour.o.attributes}).props(width=244.92)
        with g.Frame():
            sp_pass_trough = SPPassTrough(Geom=sp_store_flatpatch_attributes, All=geometry, **{"Meshed SP shapes": False}).props(width=188.73)
            join_geometry = g.JoinGeometry((sp_pass_trough, sp_flat_patch_overlays))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (2028.31, -986.55), None, (("Boolean", "Group Input.007", "Force Density"), )),
            "Combine Bundle": ("NodeCombineBundle", (1991.02, -1250.87), None, (("Combs", "Group Input.007", "Combs"), ("Compress", "Group Input.007", "Compress"), ("Outer Curve", "Group Input.007", "Outer Curve"), ("Scale", "Group Input.007", "Scale"), )),
            "Frame.002": ("NodeFrame", (3711.71, -684.53), None, ()),
            "Group": ("GeometryNodeGroup", (3447.63, -689.2), None, (("Contour Attributes", "Group.014", "Attributes"), ("Flip Normal", "Reroute", "Output"), ("Geometry", "Reroute.014", "Output"), ("Orient", "Reroute.007", "Output"), ("Transform", "Reroute.011", "Output"), )),
            "Group Input.007": ("NodeGroupInput", (1470.91, -657.63), None, ()),
            "Group Output.001": ("NodeGroupOutput", (633.35, -34.48), "Frame.002", (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (3461.54, -312.95), None, (("Combs", "Reroute.003", "Output"), ("Combs#1", "Reroute.002", "Output"), ("Force Density", "Reroute.009", "Output"), ("Geometry", "Group.003", "CP Flat Oriented"), ("Orient", "Reroute.007", "Output"), ("Segment Index", "Reroute.012", "Output"), ("Transform", "Reroute.011", "Output"), ("Visual Segment Midpoints", "Reroute.010", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (2829.26, -522.99), None, (("Flip Normal", "Reroute.001", "Output"), ("Force Interior Density", "Reroute.008", "Output"), ("Geometry", "Group.014", "Meshed 2D Contour"), ("Orient", "Reroute.006", "Output"), ("Resolution", "Group Input.007", "Resolution"), ("Transform", "Reroute.004", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1811.1, -374.43), None, (("Geometry", "Group Input.007", "Geometry"), ("Orient", "Group Input.007", "Orient"), )),
            "Group.004": ("GeometryNodeGroup", (196.54, -37.72), "Frame.002", (("All", "Group Input.009", "Geometry"), ("Geom", "Group", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (2209.35, -849.14), None, (("Auto Knot Method", "Menu Switch.001", "Output"), ("Combs Parameters", "Combine Bundle", "Bundle"), ("Contour Control Points", "Group.003", "CP Flat"), ("Lines as 2 points", "Boolean Math", "Boolean"), ("Resolution", "Group Input.007", "Resolution"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (451.99, -29.92), "Frame.002", (("Geometry", "Group.001", "Geometry"), ("Geometry", "Group.004", "Geom"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (1991.02, -1022.79), None, (("Menu", "Group Input.007", "Auto Knot Method"), )),
            "Reroute": ("NodeReroute", (3374.18, -768.52), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (2721.38, -765.7), None, (("Input", "Group Input.007", "Flip Normal"), )),
            "Reroute.002": ("NodeReroute", (3224.08, -845.04), None, (("Input", "Group.014", "Combs"), )),
            "Reroute.003": ("NodeReroute", (3227.83, -804.59), None, (("Input", "Group Input.007", "Combs"), )),
            "Reroute.004": ("NodeReroute", (2620.32, -458.72), None, (("Input", "Group.003", "Transform"), )),
            "Reroute.006": ("NodeReroute", (2649.39, -783.86), None, (("Input", "Group Input.007", "Orient"), )),
            "Reroute.007": ("NodeReroute", (3214.1, -786.52), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.008": ("NodeReroute", (1997.18, -689.51), None, (("Input", "Group Input.007", "Force Density"), )),
            "Reroute.009": ("NodeReroute", (3211.65, -745.7), None, (("Input", "Group Input.007", "Control Polygon"), )),
            "Reroute.010": ("NodeReroute", (3261.31, -857.73), None, (("Input", "Group.014", "Visual Segment Midpoints"), )),
            "Reroute.011": ("NodeReroute", (3117.29, -460.31), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.012": ("NodeReroute", (3262.52, -826.14), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.013": ("NodeReroute", (1723.64, -822.14), None, (("Input", "Group Input.007", "Segment Index"), )),
            "Reroute.014": ("NodeReroute", (3248.4, -557.79), None, (("Input", "Group.002", "Output"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.009",
                "location": (30.16, -135.18),
                "parent": "Frame.002",
                "links": [
                    ("Geometry", "Group.004", "All"),
                ],
            },
        ]