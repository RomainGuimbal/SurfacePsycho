from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNumbering import SPNumbering
from nodebpy_lib.utils.SPOrientBackMatrix import SPOrientBackMatrix


class SPFlatPatchOverlays(CustomGeometryGroup):
    _name = "SP - Flat Patch Overlays"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_flat_patch_overlays", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        force_density = tree.inputs.boolean("Force Density", False, structure_type="SINGLE", force_non_field=True)
        geometry = tree.inputs.geometry("Geometry", description="Geometry to delete elements from")
        orient = tree.inputs.boolean("Orient", False, structure_type="SINGLE", force_non_field=True)
        transform = tree.inputs.matrix("Transform")
        combs = tree.inputs.boolean("Combs", False, structure_type="SINGLE", force_non_field=True)
        combs_1 = tree.inputs.geometry("Combs")
        segment_index = tree.inputs.boolean("Segment Index", False, structure_type="SINGLE", force_non_field=True)
        visual_segment_midpoints = tree.inputs.geometry("Visual Segment Midpoints", description="Points to instance on")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_numbering = SPNumbering(Enable=segment_index, All=geometry, Points=visual_segment_midpoints, Scale=0.04).props(width=180.0)
        join_geometry = g.JoinGeometry((combs.switch.geometry(true=combs_1).props(label="Combs", hide=True), sp_numbering))
        sp_orient_back_matrix = SPOrientBackMatrix(Input=join_geometry, Orient=orient, Transform=transform).props(width=179.81)
        switch = force_density.switch.geometry(true=g.DeleteGeometry.only_faces(geometry, domain="FACE"))
        join_geometry_1 = g.JoinGeometry((g.MeshToPoints(mesh=switch, radius=0.0).props(hide=True), switch, sp_orient_back_matrix))
        (
            (g.GeometryToInstance(g.SetGeometryName(geometry=join_geometry_1, name="Viewers")) >> g.StoreNamedAttribute.instance.boolean(name="Viewers", value=True)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Delete Geometry.002": ("GeometryNodeDeleteGeometry", (-329.01, 72.96), None, (("Geometry", "Group Input", "Geometry"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (745.13, -15.31), None, (("Geometry", "Set Geometry Name.002", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (-356.19, -199.5), None, (("All", "Group Input", "Geometry"), ("Enable", "Group Input", "Segment Index"), ("Points", "Group Input", "Visual Segment Midpoints"), )),
            "Group Input": ("NodeGroupInput", (-836.94, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1168.41, -51.97), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Group.015": ("GeometryNodeGroup", (169.82, 37.27), None, (("Input", "Join Geometry.004", "Geometry"), ("Orient", "Group Input", "Orient"), ("Transform", "Group Input", "Transform"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (393.03, 161.9), None, (("Geometry", "Group.015", "Output"), ("Geometry", "Mesh to Points.001", "Points"), ("Geometry", "Switch.005", "Output"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (-2.58, -136.33), None, (("Geometry", "Group", "Output"), ("Geometry", "Switch", "Output"), )),
            "Mesh to Points.001": ("GeometryNodeMeshToPoints", (136.12, 224.77), None, (("Mesh", "Switch.005", "Output"), )),
            "Set Geometry Name.002": ("GeometryNodeSetGeometryName", (592.6, -15.76), None, (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (922.47, -13.95), None, (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Switch": ("GeometryNodeSwitch", (-173.73, -125.85), None, (("Switch", "Group Input", "Combs"), ("True", "Group Input", "Combs#1"), )),
            "Switch.005": ("GeometryNodeSwitch", (-148.64, 160.05), None, (("Switch", "Group Input", "Force Density"), ("True", "Delete Geometry.002", "Geometry"), )),
        }