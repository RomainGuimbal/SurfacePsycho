from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSideSelectorGizmo(CustomGeometryGroup):
    _name = "SP - Side Selector Gizmo"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_side_selector_gizmo", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        side = tree.inputs.integer("Side", 0, min_value=0, max_value=3)
        sensitivity = tree.inputs.float("Sensitivity", 2.0, min_value=-10_000.0, max_value=10_000.0)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), subtype="TRANSLATION")
        direction = tree.inputs.vector("Direction", (0.0, 0.0, 1.0), subtype="XYZ")
        transform = tree.outputs.geometry("Transform")

        linear_gizmo = g.LinearGizmo(value=(side / sensitivity,), position=position, direction=direction, draw_style="BOX")

        linear_gizmo >> transform

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-288.62, 5.36), None, ()),
            "Group Output": ("NodeGroupOutput", (497.33, 59.33), None, (("Transform", "Linear Gizmo", "Transform"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (310.16, 45.12), None, (("Direction", "Group Input", "Direction"), ("Position", "Group Input", "Position"), ("Value", "Math", "Value"), )),
            "Math": ("ShaderNodeMath", (74.79, 84.53), None, (("Value", "Group Input", "Side"), ("Value#1", "Group Input", "Sensitivity"), )),
        }