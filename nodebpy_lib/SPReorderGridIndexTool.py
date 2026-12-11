from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex


class SPReorderGridIndexTool(CustomGeometryGroup):
    _name = "SP - Reorder Grid Index [Tool]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_reorder_grid_index", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        with tree.inputs.panel("Advanced", default_closed=True):
            rotate_uv = tree.inputs.menu("Rotate UV", "0°", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
            flip_uv = tree.inputs.boolean("Flip UV", False, structure_type="SINGLE", force_non_field=True)
            orientation_from_mesh = tree.inputs.boolean("Orientation from Mesh", True, description="Preserve the normal orientation of the grid mesh rather than following the indices", structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")
        u_count = tree.outputs.integer("U Count")
        v_count = tree.outputs.integer("V Count")

        sp_reorder_grid_index = SPReorderGridIndex(Geometry=geometry, **{"Rotate UV": rotate_uv, "Flip UV": flip_uv, "Orientation from Mesh": orientation_from_mesh}).props(width=160.0)

        sp_reorder_grid_index >> geometry_1
        sp_reorder_grid_index.o.u_count >> u_count
        sp_reorder_grid_index.o.v_count >> v_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (226.51, 265.27), None, ()),
            "Group Output": ("NodeGroupOutput", (637.67, 286.6), None, (("Geometry", "SP - Reorder Grid Index", "Geometry"), ("U Count", "SP - Reorder Grid Index", "U Count"), ("V Count", "SP - Reorder Grid Index", "V Count"), )),
            "SP - Reorder Grid Index": ("GeometryNodeGroup", (423.85, 318.78), None, (("Flip UV", "Group Input", "Flip UV"), ("Geometry", "Group Input", "Geometry"), ("Orientation from Mesh", "Group Input", "Orientation from Mesh"), ("Rotate UV", "Group Input", "Rotate UV"), )),
        }