from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPContinuitySelectorGizmo(CustomGeometryGroup):
    _name = "SP - Continuity Selector Gizmo"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_continuity_selctor_gizmo", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        continuity_level = tree.inputs.integer("Continuity Level", 3, min_value=0, max_value=4)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), subtype="TRANSLATION")
        sensitivity = tree.inputs.float("Sensitivity", 30.0, min_value=-10_000.0, max_value=10_000.0)

        _dial_gizmo = g.DialGizmo(value=((continuity_level / sensitivity).props(hide=True),), position=position, radius=0.2).props(pin_gizmo=True)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Dial Gizmo": ("GeometryNodeGizmoDial", (396.9, -188.12), None, (("Position", "Group Input", "Position"), ("Value", "Math", "Value"), )),
            "Group Input": ("NodeGroupInput", (-162.85, -211.47), None, ()),
            "Math": ("ShaderNodeMath", (139.85, -211.63), None, (("Value", "Group Input", "Continuity Level"), ("Value#1", "Group Input", "Sensitivity"), )),
        }