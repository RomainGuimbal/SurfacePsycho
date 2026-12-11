from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNURBSToBezierCurveOrFlatPatch import SPNURBSToBezierCurveOrFlatPatch


class SPNURBSToBezierCurveOrFlatPatchTool(CustomGeometryGroup):
    _name = "SP - NURBS to Bezier Curve or FlatPatch [Tool]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_nurbs_to_bezier_curve_or_flatpatch", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        SPNURBSToBezierCurveOrFlatPatch(Geometry=geometry).props(width=160.0) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (609.21, -100.19), None, ()),
            "Group Output": ("NodeGroupOutput", (958.65, -86.87), None, (("Geometry", "Group.004", "Geometry"), )),
            "Group.004": ("GeometryNodeGroup", (768.54, -70.31), None, (("Geometry", "Group Input", "Geometry"), )),
        }