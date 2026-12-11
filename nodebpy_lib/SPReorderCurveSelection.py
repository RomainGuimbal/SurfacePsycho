from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPReorderCurveSelection(CustomGeometryGroup):
    _name = "SP - Reorder Curve Selection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_reorder_curve_selection", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.point(geometry, g.Selection().o.boolean)
        curve_to_mesh = ((separate_geometry >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        join_geometry = g.JoinGeometry((separate_geometry.o.inverted, curve_to_mesh))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (299.71, -30.18), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-283.89, 51.85), None, ()),
            "Group Output": ("NodeGroupOutput", (689.74, 76.52), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (514.35, 73.01), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (134.51, -28.24), None, (("Mesh", "Separate Geometry", "Selection"), )),
            "Selection": ("GeometryNodeToolSelection", (-262.87, -47.36), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-67.55, 99.93), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Selection", "Boolean"), )),
        }