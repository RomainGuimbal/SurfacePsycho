from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReorderCurveIndex import SPReorderCurveIndex


class SPReorderCurveIndexTool(CustomGeometryGroup):
    _name = "SP - Reorder Curve Index [Tool]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_reorder_curve_index", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        SPReorderCurveIndex(Geometry=geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-43.16, 2.16), None, ()),
            "Group Output": ("NodeGroupOutput", (320.49, 16.31), None, (("Geometry", "Group.005", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (142.53, 14.26), None, (("Geometry", "Group Input", "Geometry"), )),
        }