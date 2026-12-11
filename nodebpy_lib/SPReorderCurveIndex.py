from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough


class SPReorderCurveIndex(CustomGeometryGroup):
    _name = "SP - Reorder Curve Index"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_reorder_curve_index", "show_modifier_manage_panel": False, "is_modifier": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        SPPassTrough(Geom=curve_to_mesh, All=geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (18.41, 3.17), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-180.85, -5.15), None, ()),
            "Group Output": ("NodeGroupOutput", (320.49, 16.31), None, (("Geometry", "Group.004", "Geom"), )),
            "Group.004": ("GeometryNodeGroup", (143.65, 14.26), None, (("All", "Group Input", "Geometry"), ("Geom", "Curve to Mesh", "Mesh"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (16.37, 60.99), None, (("Mesh", "Group Input", "Geometry"), )),
        }