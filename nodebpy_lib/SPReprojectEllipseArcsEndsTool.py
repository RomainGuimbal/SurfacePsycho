from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReprojectEllipseArcsEnds import SPReprojectEllipseArcsEnds


class SPReprojectEllipseArcsEndsTool(CustomGeometryGroup):
    _name = "SP - Reproject Ellipse Arcs Ends [Tool]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_reproject_ellipse_arcs_ends", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        ellipse_arc_cp = tree.inputs.geometry("Ellipse Arc CP")
        geometry = tree.outputs.geometry("Geometry")

        (
            SPReprojectEllipseArcsEnds(**{"Ellipse Arc CP": ellipse_arc_cp}).props(width=300.41)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (1379.18, 487.97), None, ()),
            "Group Output": ("NodeGroupOutput", (1936.33, 497.48), None, (("Geometry", "Group.002", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (1572.18, 501.43), None, (("Ellipse Arc CP", "Group Input", "Ellipse Arc CP"), )),
        }