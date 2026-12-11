from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.attribute_utils.SPInputFromNURBSAttributes import SPInputFromNURBSAttributes


class SPPrepareIntersectionTarget(CustomGeometryGroup):
    _name = "SP - Prepare Intersection Target"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target_transform = tree.inputs.matrix("Target Transform")
        geom = tree.inputs.geometry("Geom")
        meshed = tree.inputs.boolean("Meshed", False, structure_type="SINGLE", force_non_field=True)
        grid = tree.outputs.bundle("Grid")
        trim_contour = tree.outputs.geometry("Trim Contour")

        reroute = g.Reroute(input=meshed).props(width=19.0)
        reroute_1 = g.Reroute(input=geom).props(width=19.0)
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": target_transform, "Meshed Patch": reroute_1}).props(width=220.0)
        realize_instances = (
            SPRebuildContourControlGeom(**{"Target meshed Curve": reroute_1, "Keep Position Global": True, "Degree Name": "Contour Degree", "IsClamped Name": "IsClamped_trim_contour"}).props(width=315.0)
            >> g.RealizeInstances()
        )
        separate_geometry = g.SeparateGeometry.point(geom, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=198.67)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(separate_geometry.o.inverted, "Grid")
        combine_bundle.items.integer(name="Degree U")
        combine_bundle.items.integer(name="Degree V")
        combine_bundle.items.integer(sp_retrieve_grid_size.o.u_count, "U Count")
        combine_bundle.items.integer(sp_retrieve_grid_size.o.v_count, "V Count")
        combine_bundle.items.boolean(True, "Clamped U")
        combine_bundle.items.boolean(True, "Clamped V")
        combine_bundle.items.boolean(name="Cyclic U")
        combine_bundle.items.boolean(name="Cyclic V")
        (
            reroute.o.output.switch.geometry(separate_geometry.o.selection, realize_instances)
            >> trim_contour
        )
        (
            reroute.o.output.switch.bundle(SPInputFromNURBSAttributes(**{"Geom Info": combine_bundle.o.bundle}).props(width=240.0), sp_rebuild_patch_control_geom.o.geom_info)
            >> grid
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle.001": ("NodeCombineBundle", (623.24, -393.47), None, (("Grid", "Separate Geometry.001", "Inverted"), ("U Count", "Group.002", "U Count"), ("V Count", "Group.002", "V Count"), )),
            "Group Input": ("NodeGroupInput", (-352.91, -25.03), None, ()),
            "Group Output": ("NodeGroupOutput", (1626.85, -438.01), None, (("Grid", "Switch.002", "Output"), ("Trim Contour", "Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (353.93, -500.49), None, (("Mesh Grid", "Separate Geometry.001", "Inverted"), )),
            "Group.006": ("GeometryNodeGroup", (832.09, -160.16), None, (("Geom Info", "Combine Bundle.001", "Bundle"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-95.74, -433.84), None, ()),
            "Realize Instances.003": ("GeometryNodeRealizeInstances", (343.21, -1111.03), None, (("Geometry", "SP - Rebuild Patch Control Geom.003", "Prepared Wires"), )),
            "Reroute": ("NodeReroute", (1247.51, -114.66), None, (("Input", "Group Input", "Meshed"), )),
            "Reroute.001": ("NodeReroute", (-87.59, -1135.35), None, (("Input", "Group Input", "Geom"), )),
            "SP - Rebuild Patch Control Geom": ("GeometryNodeGroup", (-4.67, -722.72), None, (("Meshed Patch", "Reroute.001", "Output"), ("Object Transform", "Group Input", "Target Transform"), )),
            "SP - Rebuild Patch Control Geom.003": ("GeometryNodeGroup", (-0.37, -1088.36), None, (("Target meshed Curve", "Reroute.001", "Output"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (82.73, -362.75), None, (("Geometry", "Group Input", "Geom"), ("Selection", "Named Attribute", "Attribute"), )),
            "Switch.001": ("GeometryNodeSwitch", (1364.29, -540.97), None, (("False", "Separate Geometry.001", "Selection"), ("Switch", "Reroute", "Output"), ("True", "Realize Instances.003", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (1358.45, -384.94), None, (("False", "Group.006", "Bundle"), ("Switch", "Reroute", "Output"), ("True", "SP - Rebuild Patch Control Geom", "Geom Info"), )),
        }