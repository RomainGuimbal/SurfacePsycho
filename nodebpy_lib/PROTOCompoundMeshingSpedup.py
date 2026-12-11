from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchMeshing import SPBezierPatchMeshing
from nodebpy_lib.SPConicalMeshing import SPConicalMeshing
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPCylindricalMeshing import SPCylindricalMeshing
from nodebpy_lib.SPFlatPatchMeshing import SPFlatPatchMeshing
from nodebpy_lib.SPInstanceMesherIterator import SPInstanceMesherIterator
from nodebpy_lib.SPNURBSPatchMeshing import SPNURBSPatchMeshing
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.SPSphericalMeshing import SPSphericalMeshing
from nodebpy_lib.SPSurfaceOfExtrusionMeshing import SPSurfaceOfExtrusionMeshing
from nodebpy_lib.SPSurfaceOfRevolutionMeshing import SPSurfaceOfRevolutionMeshing
from nodebpy_lib.SPToroidalMeshing import SPToroidalMeshing


class PROTOCompoundMeshingSpedup(CustomGeometryGroup):
    _name = "PROTO Compound Meshing spedup"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_compound_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=1)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000, structure_type="SINGLE", force_non_field=True)
        auto_knot_method = tree.inputs.menu("Auto Knot Method", "Uniform", optional_label=True, structure_type="SINGLE", force_non_field=True)
        control_polygon = tree.inputs.boolean("Control Polygon", False)
        exact_normals = tree.inputs.boolean("Exact Normals", False)
        with tree.inputs.panel("Combs"):
            combs = tree.inputs.boolean("Combs", False, structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
            scale = tree.inputs.float("Scale", 0.001, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        combine_bundle = g.CombineBundle()
        combine_bundle.items.integer(resolution_u, "Resolution U")
        combine_bundle.items.integer(resolution_v, "Resolution V")
        combine_bundle.items.boolean(control_polygon, "Control Polygon")
        combine_bundle.items.boolean(exact_normals, "Exact Normals")
        combine_bundle.items.boolean(combs, "Combs")
        combine_bundle.items.float(scale, "Scale")
        with g.Frame():
            closure_zone = g.ClosureZone()
            geometry_2 = closure_zone.inputs.geometry("Geometry")
            flip_normals = closure_zone.inputs.boolean("Flip normals")
            bundle = closure_zone.inputs.bundle("Bundle")
            geometry_3 = closure_zone.outputs.geometry("Geometry")
            closure_zone.outputs.string("Strings")
            separate_bundle = g.SeparateBundle(bundle.output)
            resolution_u_1 = separate_bundle.items.integer("Resolution U")
            separate_bundle.items.integer("Resolution V")
            control_polygon_1 = separate_bundle.items.boolean("Control Polygon")
            separate_bundle.items.boolean("Exact Normals")
            combs_1 = separate_bundle.items.boolean("Combs")
            scale_1 = separate_bundle.items.float("Scale")
            sp_flatpatch_meshing = SPFlatPatchMeshing(Geometry=geometry_2.output, Resolution=resolution_u_1.output, **{"Control Polygon": control_polygon_1.output, "Flip Normal": flip_normals.output}, Orient=True, Combs=combs_1.output, Scale=scale_1.output, **{"Auto Knot Method": auto_knot_method}).props(width=239.32)
            sp_flatpatch_meshing >> geometry_3.input
            sp_instance_mesher_iterator = SPInstanceMesherIterator(**{"All instances": geometry}, Closure=closure_zone.closure, Parameters=combine_bundle.o.bundle)
        with g.Frame():
            closure_zone_1 = g.ClosureZone()
            geometry_4 = closure_zone_1.inputs.geometry("Geometry")
            flip_normals_1 = closure_zone_1.inputs.boolean("Flip normals")
            bundle_1 = closure_zone_1.inputs.bundle("Bundle")
            geometry_5 = closure_zone_1.outputs.geometry("Geometry")
            closure_zone_1.outputs.string("Strings")
            separate_bundle_1 = g.SeparateBundle(bundle_1.output)
            resolution_u_2 = separate_bundle_1.items.integer("Resolution U")
            resolution_v_1 = separate_bundle_1.items.integer("Resolution V")
            control_polygon_2 = separate_bundle_1.items.boolean("Control Polygon")
            separate_bundle_1.items.boolean("Exact Normals")
            separate_bundle_1.items.boolean("Combs")
            separate_bundle_1.items.float("Scale")
            sp_cylindrical_meshing = SPCylindricalMeshing(Geometry=geometry_4.output, **{"Resolution U": resolution_u_2.output, "Resolution V": resolution_v_1.output, "Control Geometry": control_polygon_2.output, "Flip Normals": flip_normals_1.output}).props(width=239.32)
            sp_cylindrical_meshing >> geometry_5.input
            sp_instance_mesher_iterator_1 = SPInstanceMesherIterator(**{"All instances": geometry}, Type=1, Closure=closure_zone_1.closure, Parameters=combine_bundle.o.bundle)
        with g.Frame():
            closure_zone_2 = g.ClosureZone()
            geometry_6 = closure_zone_2.inputs.geometry("Geometry")
            flip_normals_2 = closure_zone_2.inputs.boolean("Flip normals")
            bundle_2 = closure_zone_2.inputs.bundle("Bundle")
            geometry_7 = closure_zone_2.outputs.geometry("Geometry")
            closure_zone_2.outputs.string("Strings")
            separate_bundle_2 = g.SeparateBundle(bundle_2.output)
            resolution_u_3 = separate_bundle_2.items.integer("Resolution U")
            resolution_v_2 = separate_bundle_2.items.integer("Resolution V")
            control_polygon_3 = separate_bundle_2.items.boolean("Control Polygon")
            separate_bundle_2.items.boolean("Exact Normals")
            separate_bundle_2.items.boolean("Combs")
            separate_bundle_2.items.float("Scale")
            sp_surface_of_extrusion_meshing = SPSurfaceOfExtrusionMeshing(Geometry=geometry_6.output, **{"Resolution U": resolution_u_3.output, "Resolution V": resolution_v_2.output, "Control Geometry": control_polygon_3.output, "Flip Normals": flip_normals_2.output}).props(width=231.63)
            sp_surface_of_extrusion_meshing >> geometry_7.input
            sp_instance_mesher_iterator_2 = SPInstanceMesherIterator(**{"All instances": geometry}, Type=8, Closure=closure_zone_2.closure, Parameters=combine_bundle.o.bundle)
        with g.Frame():
            closure_zone_3 = g.ClosureZone()
            geometry_8 = closure_zone_3.inputs.geometry("Geometry")
            flip_normals_3 = closure_zone_3.inputs.boolean("Flip normals")
            bundle_3 = closure_zone_3.inputs.bundle("Bundle")
            geometry_9 = closure_zone_3.outputs.geometry("Geometry")
            closure_zone_3.outputs.string("Strings")
            separate_bundle_3 = g.SeparateBundle(bundle_3.output)
            resolution_u_4 = separate_bundle_3.items.integer("Resolution U")
            resolution_v_3 = separate_bundle_3.items.integer("Resolution V")
            control_polygon_4 = separate_bundle_3.items.boolean("Control Polygon")
            separate_bundle_3.items.boolean("Exact Normals")
            separate_bundle_3.items.boolean("Combs")
            separate_bundle_3.items.float("Scale")
            sp_conical_meshing = SPConicalMeshing(Geometry=geometry_8.output, **{"Resolution U": resolution_u_4.output, "Resolution V": resolution_v_3.output, "Control Geometry": control_polygon_4.output, "Flip Normals": flip_normals_3.output}).props(width=242.21)
            sp_conical_meshing >> geometry_9.input
            sp_instance_mesher_iterator_3 = SPInstanceMesherIterator(**{"All instances": geometry}, Type=2, Closure=closure_zone_3.closure, Parameters=combine_bundle.o.bundle)
        for_each = g.ForEachGeometryElementZone.instance(geometry=geometry)
        attribute = for_each.items.integer(g.NamedAttribute.integer("SP_type").o.attribute, "Attribute")
        flip_normals_4 = for_each.items.boolean(g.NamedAttribute.boolean("Flip_Normal").o.attribute, "Flip normals")
        flat_patches = for_each.generated_items.geometry(name="Flat Patches")
        realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)
        sp_reorder_grid_index = SPReorderGridIndex(Geometry=realize_instances).props(width=186.39)
        reroute = g.Reroute(input=scale).props(width=19.0)
        reroute_1 = g.Reroute(input=exact_normals).props(width=19.0)
        reroute_2 = g.Reroute(input=control_polygon).props(width=19.0)
        reroute_3 = g.Reroute(input=resolution_v).props(width=19.0)
        reroute_4 = g.Reroute(input=resolution_u).props(width=19.0)
        sp_nurbs_patch_meshing = SPNURBSPatchMeshing(Geometry=sp_reorder_grid_index, **{"Resolution U": reroute_4, "Resolution V": reroute_3, "Control Polygon": reroute_2, "Exact Normals": reroute_1, "Store Attributes": False}).props(width=239.32)
        sp_curve_meshing = SPCurveMeshing(Geometry=realize_instances, Resolution=reroute_4, **{"Control Polygon": reroute_2}, Combs=g.Reroute(input=combs).props(width=19.0), Scale=reroute).props(width=231.63)
        reroute_5 = g.Reroute(input=flip_normals_4.output).props(width=19.0)
        sp_bezier_patch_meshing = SPBezierPatchMeshing(Geometry=sp_reorder_grid_index, **{"Resolution U": reroute_4, "Resolution V": reroute_3, "Control Polygon": reroute_2, "Flip Normals": reroute_5, "Exact Normals": reroute_1}, Scale=reroute, **{"Store Attributes": False}).props(width=242.21)
        sp_toroidal_meshing = SPToroidalMeshing(Geometry=realize_instances, **{"Resolution U": reroute_4, "Resolution V": reroute_3, "Flip Normals": reroute_5}).props(width=242.21)
        sp_spherical_meshing = SPSphericalMeshing(Geometry=realize_instances, **{"Resolution U": reroute_4, "Resolution V": reroute_3, "Flip Normals": reroute_5}).props(width=242.21)
        sp_surface_of_revolution_meshing = SPSurfaceOfRevolutionMeshing(Geometry=realize_instances, **{"Resolution U": reroute_4, "Resolution V": reroute_3, "Control Geometry": reroute_2, "Flip Normals": reroute_5}).props(width=231.63)
        with g.Frame("Horrible compromise"):
            separate_components = g.SeparateComponents(geometry).props(width=140.0, hide_outputs=["Mesh", "Curve", "Grease Pencil", "Point Cloud", "Volume"])
            points_to_vertices = g.PointsToVertices(g.InstancesToPoints(instances=separate_components.o.instances, radius=0.0))
        join_geometry = g.JoinGeometry((sp_instance_mesher_iterator, sp_instance_mesher_iterator_1, sp_instance_mesher_iterator_3, sp_instance_mesher_iterator_2, points_to_vertices))
        set_geometry_name = (
            g.IndexSwitch.geometry(attribute.output, (None, None, None, sp_spherical_meshing, sp_toroidal_meshing, sp_bezier_patch_meshing, sp_nurbs_patch_meshing, sp_surface_of_revolution_meshing, None, None, None, None, sp_curve_meshing))
            >> g.SetGeometryName(name=for_each.index.to_string())
        )
        g.GeometryToInstance(set_geometry_name) >> flat_patches.input
        g.Frame().props(width=1110.41, height=75.09)
        g.Frame().props(width=1110.41, height=75.09)
        g.Frame().props(width=1110.41, height=75.09)
        g.Frame().props(width=1110.41, height=75.09)

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (30.0, -105.36), "Frame", ()),
            "Closure Input.001": ("NodeClosureInput", (30.1, -70.49), "Frame.003", ()),
            "Closure Input.002": ("NodeClosureInput", (30.03, -92.11), "Frame.004", ()),
            "Closure Input.003": ("NodeClosureInput", (30.29, -50.47), "Frame.009", ()),
            "Closure Output": ("NodeClosureOutput", (897.89, -235.2), "Frame", (("Geometry", "Group.004", "Geometry"), )),
            "Closure Output.001": ("NodeClosureOutput", (897.99, -200.34), "Frame.003", (("Geometry", "Group.005", "Geometry"), )),
            "Closure Output.002": ("NodeClosureOutput", (687.99, -162.86), "Frame.004", (("Geometry", "Group.020", "Geometry"), )),
            "Closure Output.003": ("NodeClosureOutput", (841.48, -58.16), "Frame.009", (("Geometry", "Group.016", "Geometry"), )),
            "Combine Bundle": ("NodeCombineBundle", (1308.69, 376.79), None, (("Combs", "Group Input", "Combs"), ("Control Polygon", "Group Input", "Control Polygon"), ("Exact Normals", "Group Input", "Exact Normals"), ("Resolution U", "Group Input", "Resolution U"), ("Resolution V", "Group Input", "Resolution V"), ("Scale", "Group Input", "Scale"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (1258.15, -1707.76), None, (("Attribute", "Named Attribute.001", "Attribute"), ("Flip normals", "Named Attribute.004", "Attribute"), ("Geometry", "Group Input", "Geometry"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (3957.68, -1617.45), None, (("Flat Patches", "Geometry to Instance.001", "Instances"), )),
            "Frame": ("NodeFrame", (2363.82, 1092.18), None, ()),
            "Frame.001": ("NodeFrame", (4752.53, -746.96), None, ()),
            "Frame.003": ("NodeFrame", (2403.0, 657.0), None, ()),
            "Frame.004": ("NodeFrame", (2472.35, -685.59), None, ()),
            "Frame.005": ("NodeFrame", (2500.79, -164.41), None, ()),
            "Frame.006": ("NodeFrame", (2480.8, -297.74), None, ()),
            "Frame.007": ("NodeFrame", (2496.79, -423.08), None, ()),
            "Frame.008": ("NodeFrame", (2503.46, -539.08), None, ()),
            "Frame.009": ("NodeFrame", (2387.65, 237.71), None, ()),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (3741.79, -1654.8), None, (("Geometry", "Set Geometry Name.001", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (1136.92, -114.34), "Frame", (("All instances", "Group Input", "Geometry"), ("Closure", "Closure Output", "Closure"), ("Parameters", "Combine Bundle", "Bundle"), )),
            "Group Input": ("NodeGroupInput", (591.44, -268.34), None, ()),
            "Group Output": ("NodeGroupOutput", (5702.09, -342.66), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1149.91, -67.7), "Frame.003", (("All instances", "Group Input", "Geometry"), ("Closure", "Closure Output.001", "Closure"), ("Parameters", "Combine Bundle", "Bundle"), )),
            "Group.002": ("GeometryNodeGroup", (939.9, -30.22), "Frame.004", (("All instances", "Group Input", "Geometry"), ("Closure", "Closure Output.002", "Closure"), ("Parameters", "Combine Bundle", "Bundle"), )),
            "Group.003": ("GeometryNodeGroup", (1150.1, -47.67), "Frame.009", (("All instances", "Group Input", "Geometry"), ("Closure", "Closure Output.003", "Closure"), ("Parameters", "Combine Bundle", "Bundle"), )),
            "Group.004": ("GeometryNodeGroup", (595.18, -30.29), "Frame", (("Auto Knot Method", "Group Input", "Auto Knot Method"), ("Combs", "Separate Bundle", "Combs"), ("Control Polygon", "Separate Bundle", "Control Polygon"), ("Flip Normal", "Closure Input", "Flip normals"), ("Geometry", "Closure Input", "Geometry"), ("Resolution", "Separate Bundle", "Resolution U"), ("Scale", "Separate Bundle", "Scale"), )),
            "Group.005": ("GeometryNodeGroup", (518.26, -30.27), "Frame.003", (("Control Geometry", "Separate Bundle.001", "Control Polygon"), ("Flip Normals", "Closure Input.001", "Flip normals"), ("Geometry", "Closure Input.001", "Geometry"), ("Resolution U", "Separate Bundle.001", "Resolution U"), ("Resolution V", "Separate Bundle.001", "Resolution V"), )),
            "Group.012": ("GeometryNodeGroup", (2582.34, -1934.68), None, (("Control Polygon", "Reroute.004", "Output"), ("Exact Normals", "Reroute.003", "Output"), ("Flip Normals", "Reroute.014", "Output"), ("Geometry", "Group.013", "Geometry"), ("Resolution U", "Reroute.008", "Output"), ("Resolution V", "Reroute.005", "Output"), ("Scale", "Reroute.001", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (2062.91, -2030.15), None, (("Geometry", "Realize Instances.001", "Geometry"), )),
            "Group.015": ("GeometryNodeGroup", (2586.92, -2255.16), None, (("Control Polygon", "Reroute.004", "Output"), ("Exact Normals", "Reroute.003", "Output"), ("Geometry", "Group.013", "Geometry"), ("Resolution U", "Reroute.008", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (501.13, -124.33), "Frame.009", (("Control Geometry", "Separate Bundle.003", "Control Polygon"), ("Flip Normals", "Closure Input.003", "Flip normals"), ("Geometry", "Closure Input.003", "Geometry"), ("Resolution U", "Separate Bundle.003", "Resolution U"), ("Resolution V", "Separate Bundle.003", "Resolution V"), )),
            "Group.017": ("GeometryNodeGroup", (2586.94, -1719.07), None, (("Flip Normals", "Reroute.014", "Output"), ("Geometry", "Realize Instances.001", "Geometry"), ("Resolution U", "Reroute.008", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (2579.83, -1457.0), None, (("Flip Normals", "Reroute.014", "Output"), ("Geometry", "Realize Instances.001", "Geometry"), ("Resolution U", "Reroute.008", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (2600.05, -2713.04), None, (("Control Geometry", "Reroute.004", "Output"), ("Flip Normals", "Reroute.014", "Output"), ("Geometry", "Realize Instances.001", "Geometry"), ("Resolution U", "Reroute.008", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (441.16, -107.2), "Frame.004", (("Control Geometry", "Separate Bundle.002", "Control Polygon"), ("Flip Normals", "Closure Input.002", "Flip normals"), ("Geometry", "Closure Input.002", "Geometry"), ("Resolution U", "Separate Bundle.002", "Resolution U"), ("Resolution V", "Separate Bundle.002", "Resolution V"), )),
            "Group.021": ("GeometryNodeGroup", (2591.26, -3102.0), None, (("Combs", "Reroute.002", "Output"), ("Control Polygon", "Reroute.004", "Output"), ("Geometry", "Realize Instances.001", "Geometry"), ("Resolution", "Reroute.008", "Output"), ("Scale", "Reroute.001", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (3289.03, -1536.23), None, (("12", "Group.021", "Geometry"), ("3", "Group.018", "Geometry"), ("4", "Group.017", "Geometry"), ("5", "Group.012", "Geometry"), ("6", "Group.015", "Geometry"), ("7", "Group.019", "Geometry"), ("Index", "For Each Geometry Element Input.002", "Attribute"), )),
            "Instances to Points": ("GeometryNodeInstancesToPoints", (188.27, -36.25), "Frame.001", (("Instances", "Separate Components", "Instances"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5516.31, -299.44), None, (("Geometry", "Group", "Flat Patches"), ("Geometry", "Group.001", "Flat Patches"), ("Geometry", "Group.002", "Flat Patches"), ("Geometry", "Group.003", "Flat Patches"), ("Geometry", "Points to Vertices", "Mesh"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (1028.98, -1803.26), None, ()),
            "Named Attribute.004": ("GeometryNodeInputNamedAttribute", (1024.01, -1940.74), None, ()),
            "Points to Vertices": ("GeometryNodePointsToVertices", (343.44, -60.54), "Frame.001", (("Points", "Instances to Points", "Points"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (1514.98, -1771.63), None, (("Geometry", "For Each Geometry Element Input.002", "Element"), )),
            "Reroute.001": ("NodeReroute", (931.06, -2636.99), None, (("Input", "Group Input", "Scale"), )),
            "Reroute.002": ("NodeReroute", (938.1, -2617.39), None, (("Input", "Group Input", "Combs"), )),
            "Reroute.003": ("NodeReroute", (945.16, -2597.72), None, (("Input", "Group Input", "Exact Normals"), )),
            "Reroute.004": ("NodeReroute", (952.25, -2577.96), None, (("Input", "Group Input", "Control Polygon"), )),
            "Reroute.005": ("NodeReroute", (965.7, -2538.95), None, (("Input", "Group Input", "Resolution V"), )),
            "Reroute.008": ("NodeReroute", (971.18, -2521.74), None, (("Input", "Group Input", "Resolution U"), )),
            "Reroute.014": ("NodeReroute", (1814.75, -2255.0), None, (("Input", "For Each Geometry Element Input.002", "Flip normals"), )),
            "Separate Bundle": ("NodeSeparateBundle", (234.16, -141.32), "Frame", (("Bundle", "Closure Input", "Bundle"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (256.66, -60.87), "Frame.003", (("Bundle", "Closure Input.001", "Bundle"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (235.36, -170.23), "Frame.004", (("Bundle", "Closure Input.002", "Bundle"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (256.86, -40.85), "Frame.009", (("Bundle", "Closure Input.003", "Bundle"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (30.29, -59.71), "Frame.001", (("Geometry", "Group Input", "Geometry"), )),
            "Set Geometry Name.001": ("GeometryNodeSetGeometryName", (3576.42, -1629.46), None, (("Geometry", "Index Switch.001", "Output"), ("Name", "Value to String.001", "String"), )),
            "Value to String.001": ("FunctionNodeValueToString", (3281.1, -1404.66), None, (("Value", "For Each Geometry Element Input.002", "Index"), )),
        }