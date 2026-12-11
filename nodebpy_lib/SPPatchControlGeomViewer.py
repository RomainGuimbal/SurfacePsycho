from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPUAndVLettersOnGrid import SPUAndVLettersOnGrid
from nodebpy_lib.SPUVSpaceViewer import SPUVSpaceViewer


class SPPatchControlGeomViewer(CustomGeometryGroup):
    _name = "SP - Patch Control Geom Viewer"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_patch_control_geom_viewer", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        enable_control_polygon = tree.inputs.boolean("Enable Control Polygon", False)
        control_grid = tree.inputs.geometry("Control Grid")
        trim_contour = tree.inputs.geometry("Trim Contour")
        has_trim = tree.inputs.boolean("Has Trim", False)
        uv_meshed_contour = tree.inputs.geometry("UV Meshed Contour")
        enable_uv_contour_combs = tree.inputs.boolean("Enable UV Contour Combs", False)
        uv_contour_combs = tree.inputs.geometry("UV Contour Combs")
        u_count = tree.inputs.integer("U Count", 0, description="Which element to retrieve a value from on the geometry")
        geometry = tree.outputs.geometry("Geometry")

        boolean_math = (enable_control_polygon & has_trim).props(hide=True)
        join_geometry = g.JoinGeometry((control_grid, trim_contour))
        join_geometry_1 = g.JoinGeometry((boolean_math.switch.geometry(true=uv_meshed_contour).props(hide=True), enable_uv_contour_combs.switch.geometry(true=uv_contour_combs).props(hide=True), g.DeleteGeometry.only_faces(join_geometry, domain="FACE"), g.MeshToPoints(mesh=join_geometry, radius=0.0)))
        store_named_attribute = g.StoreNamedAttribute.point.boolean(join_geometry_1, name="Control Poly", value=True).props(width=140.0)
        join_geometry_2 = g.JoinGeometry((enable_control_polygon.switch.geometry(true=store_named_attribute).props(hide=True), SPUVSpaceViewer(Enable=boolean_math).props(width=224.87), SPUAndVLettersOnGrid(Grid=control_grid, **{"U Count": u_count}).props(width=244.75)))

        join_geometry_2 >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.004": ("FunctionNodeBooleanMath", (-138.37, 156.63), None, (("Boolean", "Group Input", "Enable Control Polygon"), ("Boolean#1", "Group Input", "Has Trim"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (20.32, -68.94), None, (("Geometry", "Join Geometry.007", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-668.04, 115.55), None, ()),
            "Group Output": ("NodeGroupOutput", (1035.19, 126.12), None, (("Geometry", "Join Geometry.005", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (-48.42, -442.91), None, (("Grid", "Group Input", "Control Grid"), ("U Count", "Group Input", "U Count"), )),
            "Group.004": ("GeometryNodeGroup", (514.55, 203.53), None, (("Enable", "Boolean Math.004", "Boolean"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (236.27, -75.75), None, (("Geometry", "Delete Geometry.001", "Geometry"), ("Geometry", "Mesh to Points.001", "Points"), ("Geometry", "Switch.005", "Output"), ("Geometry", "Switch.008", "Output"), )),
            "Join Geometry.005": ("GeometryNodeJoinGeometry", (865.42, 133.57), None, (("Geometry", "Group.003", "Geometry"), ("Geometry", "Group.004", "Output"), ("Geometry", "Switch.009", "Output"), )),
            "Join Geometry.007": ("GeometryNodeJoinGeometry", (-168.71, -185.9), None, (("Geometry", "Group Input", "Control Grid"), ("Geometry", "Group Input", "Trim Contour"), )),
            "Mesh to Points.001": ("GeometryNodeMeshToPoints", (14.42, -243.37), None, (("Mesh", "Join Geometry.007", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (409.31, -17.38), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (31.53, -12.48), None, (("Switch", "Group Input", "Enable UV Contour Combs"), ("True", "Group Input", "UV Contour Combs"), )),
            "Switch.008": ("GeometryNodeSwitch", (33.97, 30.43), None, (("Switch", "Boolean Math.004", "Boolean"), ("True", "Group Input", "UV Meshed Contour"), )),
            "Switch.009": ("GeometryNodeSwitch", (588.31, 72.05), None, (("Switch", "Group Input", "Enable Control Polygon"), ("True", "Store Named Attribute", "Geometry"), )),
        }