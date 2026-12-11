from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchMeshing import SPBezierPatchMeshing
from nodebpy_lib.SPConicalMeshing import SPConicalMeshing
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPCylindricalMeshing import SPCylindricalMeshing
from nodebpy_lib.SPFlatPatchMeshing import SPFlatPatchMeshing
from nodebpy_lib.SPNURBSPatchMeshing import SPNURBSPatchMeshing
from nodebpy_lib.SPSphericalMeshing import SPSphericalMeshing
from nodebpy_lib.SPSurfaceOfExtrusionMeshing import SPSurfaceOfExtrusionMeshing
from nodebpy_lib.SPSurfaceOfRevolutionMeshing import SPSurfaceOfRevolutionMeshing
from nodebpy_lib.SPToroidalMeshing import SPToroidalMeshing


class SPCompoundMeshing(CustomGeometryGroup):
    _name = "SP - Compound Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_compound_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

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

        named_attribute = g.NamedAttribute.integer("SP_type")
        for_each = g.ForEachGeometryElementZone.instance(geometry=geometry)
        attribute = for_each.items.integer(named_attribute.o.attribute, "Attribute")
        flip_normals = for_each.items.boolean(g.NamedAttribute.boolean("Flip_Normal").o.attribute, "Flip normals")
        flat_patches = for_each.generated_items.geometry(name="Flat Patches")
        realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)
        reroute = g.Reroute(input=resolution_u).props(width=19.0)
        reroute_1 = g.Reroute(input=scale).props(width=19.0)
        reroute_2 = g.Reroute(input=resolution_v).props(width=19.0)
        reroute_3 = g.Reroute(input=geometry).props(width=19.0)
        with g.Frame("Empty"):
            delete_geometry = g.DeleteGeometry.only_faces(g.Cube((0.2, 0.2, 0.2)), domain="FACE")
            compare = g.Compare.integer.equal(g.DomainSize(geometry=reroute_3, component="INSTANCES").o.instance_count, 0)
        reroute_4 = g.Reroute(input=flip_normals.output).props(width=19.0)
        sp_toroidal_meshing = SPToroidalMeshing(Geometry=realize_instances, **{"Resolution U": reroute, "Resolution V": reroute_2, "Flip Normals": reroute_4}).props(width=242.21)
        sp_spherical_meshing = SPSphericalMeshing(Geometry=realize_instances, **{"Resolution U": reroute, "Resolution V": reroute_2, "Flip Normals": reroute_4}).props(width=242.21)
        reroute_5 = g.Reroute(input=exact_normals).props(width=19.0)
        reroute_6 = g.Reroute(input=control_polygon).props(width=19.0)
        sp_bezier_patch_meshing = SPBezierPatchMeshing(Geometry=realize_instances, **{"Resolution U": reroute, "Resolution V": reroute_2, "Control Polygon": reroute_6, "Flip Normals": reroute_4, "Exact Normals": reroute_5}, Scale=reroute_1).props(width=242.21)
        sp_surface_of_extrusion_meshing = SPSurfaceOfExtrusionMeshing(Geometry=realize_instances, **{"Resolution U": reroute, "Resolution V": reroute_2, "Control Geometry": reroute_6, "Flip Normals": reroute_4}).props(width=231.63)
        sp_flatpatch_meshing = SPFlatPatchMeshing(Geometry=realize_instances, Resolution=reroute, **{"Control Polygon": reroute_6, "Flip Normal": reroute_4}, Orient=True, Scale=reroute_1, **{"Auto Knot Method": g.Reroute(input=auto_knot_method).props(width=19.0)}).props(width=239.32)
        sp_nurbs_patch_meshing = SPNURBSPatchMeshing(Geometry=realize_instances, **{"Resolution U": reroute, "Resolution V": reroute_2, "Control Polygon": reroute_6, "Flip Normals": reroute_4, "Exact Normals": reroute_5}).props(width=239.32)
        sp_conical_meshing = SPConicalMeshing(Geometry=realize_instances, **{"Resolution U": reroute, "Resolution V": reroute_2, "Control Geometry": reroute_6, "Flip Normals": reroute_4}).props(width=242.21)
        sp_surface_of_revolution_meshing = SPSurfaceOfRevolutionMeshing(Geometry=realize_instances, **{"Resolution U": reroute, "Resolution V": reroute_2, "Control Geometry": reroute_6, "Flip Normals": reroute_4}).props(width=231.63)
        sp_cylindrical_meshing = SPCylindricalMeshing(Geometry=realize_instances, **{"Resolution U": reroute, "Resolution V": reroute_2, "Control Geometry": reroute_6, "Flip Normals": reroute_4}).props(width=242.21)
        sp_curve_meshing = SPCurveMeshing(Geometry=realize_instances, Resolution=reroute, **{"Control Polygon": reroute_6}, Combs=g.Reroute(input=combs).props(width=19.0), Scale=reroute_1).props(width=231.63)
        with g.Frame("Horrible compromise"):
            separate_components = g.SeparateComponents(reroute_3).props(width=140.0, hide_outputs=["Mesh", "Curve", "Grease Pencil", "Point Cloud", "Volume"])
            points_to_vertices = g.PointsToVertices(g.InstancesToPoints(instances=separate_components.o.instances, radius=0.0))
        set_geometry_name = (
            g.IndexSwitch.geometry(attribute.output, (sp_flatpatch_meshing, sp_cylindrical_meshing, sp_conical_meshing, sp_spherical_meshing, sp_toroidal_meshing, sp_bezier_patch_meshing, sp_nurbs_patch_meshing, sp_surface_of_revolution_meshing, sp_surface_of_extrusion_meshing, None, sp_curve_meshing, None, None))
            >> g.SetGeometryName(name=for_each.index.to_string())
        )
        g.GeometryToInstance(set_geometry_name) >> flat_patches.input
        store_named_attribute = g.StoreNamedAttribute.instance.integer(flat_patches.output, name="SP_type", value=g.SampleIndex.instance.integer(geometry, named_attribute.o.attribute, g.Index())).props(width=140.0)
        (
            compare.o.result.switch.geometry(g.JoinGeometry((store_named_attribute, points_to_vertices)), delete_geometry)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (191.98, -35.87), "Frame", (("A", "Domain Size", "Instance Count"), )),
            "Cube": ("GeometryNodeMeshCube", (30.14, -196.75), "Frame", ()),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (204.66, -227.72), "Frame", (("Geometry", "Cube", "Mesh"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (40.61, -72.4), "Frame", (("Geometry", "Reroute.006", "Output"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (1050.42, -510.4), None, (("Attribute", "Named Attribute", "Attribute"), ("Flip normals", "Named Attribute.003", "Attribute"), ("Geometry", "Group Input", "Geometry"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (3785.32, -438.58), None, (("Flat Patches", "Geometry to Instance", "Instances"), )),
            "Frame": ("NodeFrame", (3799.06, 437.86), None, ()),
            "Frame.001": ("NodeFrame", (3693.71, -44.02), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (3534.05, -457.43), None, (("Geometry", "Set Geometry Name", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (2379.75, -713.05), None, (("Control Polygon", "Reroute.009", "Output"), ("Exact Normals", "Reroute.008", "Output"), ("Flip Normals", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.005", "Output"), ("Scale", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (591.44, -268.34), None, ()),
            "Group Output": ("NodeGroupOutput", (5074.33, -492.68), None, (("Geometry", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (2385.36, -1542.63), None, (("Control Geometry", "Reroute.009", "Output"), ("Flip Normals", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (2389.81, 501.68), None, (("Auto Knot Method", "Reroute", "Output"), ("Control Polygon", "Reroute.009", "Output"), ("Flip Normal", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution", "Reroute.001", "Output"), ("Scale", "Reroute.004", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (2380.88, -1052.65), None, (("Control Polygon", "Reroute.009", "Output"), ("Exact Normals", "Reroute.008", "Output"), ("Flip Normals", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (2377.15, -21.84), None, (("Control Geometry", "Reroute.009", "Output"), ("Flip Normals", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (2374.79, -503.17), None, (("Flip Normals", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (2372.1, -259.64), None, (("Flip Normals", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (2385.81, -1295.39), None, (("Control Geometry", "Reroute.009", "Output"), ("Flip Normals", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (2383.82, 230.17), None, (("Control Geometry", "Reroute.009", "Output"), ("Flip Normals", "Reroute.007", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.005", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (2388.49, -1835.41), None, (("Combs", "Reroute.002", "Output"), ("Control Polygon", "Reroute.009", "Output"), ("Geometry", "Realize Instances", "Geometry"), ("Resolution", "Reroute.001", "Output"), ("Scale", "Reroute.004", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (800.21, -1094.73), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (3081.3, -338.86), None, (("0", "Group.003", "Geometry"), ("1", "Group.009", "Geometry"), ("10", "Group.010", "Geometry"), ("2", "Group.005", "Geometry"), ("3", "Group.007", "Geometry"), ("4", "Group.006", "Geometry"), ("5", "Group", "Geometry"), ("6", "Group.004", "Geometry"), ("7", "Group.008", "Geometry"), ("8", "Group.002", "Geometry"), ("Index", "For Each Geometry Element Input.001", "Attribute"), )),
            "Instances to Points": ("GeometryNodeInstancesToPoints", (188.07, -56.12), "Frame.001", (("Instances", "Separate Components", "Instances"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (4510.8, -482.92), None, (("Geometry", "Points to Vertices", "Mesh"), ("Geometry", "Store Named Attribute", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (821.25, -605.89), None, ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (820.85, -727.81), None, ()),
            "Points to Vertices": ("GeometryNodePointsToVertices", (343.24, -80.41), "Frame.001", (("Points", "Instances to Points", "Points"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (1330.95, -549.71), None, (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (1920.93, -93.0), None, (("Input", "Group Input", "Auto Knot Method"), )),
            "Reroute.001": ("NodeReroute", (1920.93, -50.31), None, (("Input", "Group Input", "Resolution U"), )),
            "Reroute.002": ("NodeReroute", (1920.93, -157.02), None, (("Input", "Group Input", "Combs"), )),
            "Reroute.004": ("NodeReroute", (1920.93, -178.37), None, (("Input", "Group Input", "Scale"), )),
            "Reroute.005": ("NodeReroute", (1920.93, -71.66), None, (("Input", "Group Input", "Resolution V"), )),
            "Reroute.006": ("NodeReroute", (3616.75, -182.37), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.007": ("NodeReroute", (1430.98, -792.14), None, (("Input", "For Each Geometry Element Input.001", "Flip normals"), )),
            "Reroute.008": ("NodeReroute", (1920.93, -135.68), None, (("Input", "Group Input", "Exact Normals"), )),
            "Reroute.009": ("NodeReroute", (1920.93, -114.34), None, (("Input", "Group Input", "Control Polygon"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1048.64, -955.18), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Index", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (30.1, -79.58), "Frame.001", (("Geometry", "Reroute.006", "Output"), )),
            "Set Geometry Name": ("GeometryNodeSetGeometryName", (3368.69, -432.09), None, (("Geometry", "Index Switch", "Output"), ("Name", "Value to String", "String"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (4009.08, -671.35), None, (("Geometry", "For Each Geometry Element Output.001", "Flat Patches"), ("Value", "Sample Index", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (4808.41, -354.25), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Delete Geometry", "Geometry"), )),
            "Value to String": ("FunctionNodeValueToString", (3073.37, -207.29), None, (("Value", "For Each Geometry Element Input.001", "Index"), )),
        }