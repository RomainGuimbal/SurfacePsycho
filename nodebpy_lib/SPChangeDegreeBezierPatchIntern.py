from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRaiseOrLowerBezierPatchSingleDirection import SPRaiseOrLowerBezierPatchSingleDirection


class SPChangeDegreeBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Change Degree Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_change_degree_bezier_patch_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        grid = tree.inputs.geometry("Grid")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        u_iteration = tree.inputs.integer("U Iteration", 0)
        v_iteration = tree.inputs.integer("V Iteration", 0)
        grid_1 = tree.outputs.geometry("Grid")
        u_count_1 = tree.outputs.integer("U Count", min_value=0)
        v_count_1 = tree.outputs.integer("V Count")

        sp_raise_or_lower_bezier_patch_single_direction = SPRaiseOrLowerBezierPatchSingleDirection(Input=grid, **{"U Count": u_count, "V Count": v_count}, Iteration=u_iteration).props(width=367.76)
        sp_raise_or_lower_bezier_patch_single_direction_1 = SPRaiseOrLowerBezierPatchSingleDirection(Input=sp_raise_or_lower_bezier_patch_single_direction, **{"U Count": sp_raise_or_lower_bezier_patch_single_direction.o.u_count, "V Count": sp_raise_or_lower_bezier_patch_single_direction.o.v_count}, Iteration=v_iteration, **{"U|V": True}).props(width=361.91)
        viewer = g.Viewer()
        viewer.items.geometry(grid, "Grid")
        viewer.items.integer(sp_raise_or_lower_bezier_patch_single_direction.o.v_count, "V Count")

        sp_raise_or_lower_bezier_patch_single_direction_1 >> grid_1
        sp_raise_or_lower_bezier_patch_single_direction_1.o.u_count >> u_count_1
        sp_raise_or_lower_bezier_patch_single_direction_1.o.v_count >> v_count_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-511.63, -62.69), None, ()),
            "Group Output": ("NodeGroupOutput", (611.85, 0.0), None, (("Grid", "Group.004", "Output"), ("U Count", "Group.004", "U Count"), ("V Count", "Group.004", "V Count"), )),
            "Group.003": ("GeometryNodeGroup", (-199.94, -0.43), None, (("Input", "Group Input", "Grid"), ("Iteration", "Group Input", "U Iteration"), ("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Group.004": ("GeometryNodeGroup", (199.94, 0.43), None, (("Input", "Group.003", "Output"), ("Iteration", "Group Input", "V Iteration"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Viewer": ("GeometryNodeViewer", (583.21, 124.94), None, (("Grid", "Group Input", "Grid"), ("V Count", "Group.003", "V Count"), )),
        }