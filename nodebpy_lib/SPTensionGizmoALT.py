from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPTensionGizmoALT(CustomGeometryGroup):
    _name = "SP - Tension Gizmo ALT"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_tension_gizmo", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        a = tree.inputs.float("A", 0.0)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), subtype="TRANSLATION")
        sensitivity = tree.inputs.float("Sensitivity", 30.0, min_value=-10_000.0, max_value=10_000.0)
        pointing_toward = tree.inputs.vector("Pointing toward", (0.0, 1.0, 0.0), subtype="XYZ")

        _linear_gizmo = g.LinearGizmo(value=(a / sensitivity,), position=position, direction=pointing_toward - position).props(pin_gizmo=True)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-162.85, -211.47), None, ()),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (460.49, -174.41), None, (("Direction", "Vector Math", "Vector"), ("Position", "Group Input", "Position"), ("Value", "Math", "Value"), )),
            "Math": ("ShaderNodeMath", (113.27, -139.79), None, (("Value", "Group Input", "A"), ("Value#1", "Group Input", "Sensitivity"), )),
            "Vector Math": ("ShaderNodeVectorMath", (164.6, -314.52), None, (("Vector", "Group Input", "Pointing toward"), ("Vector#1", "Group Input", "Position"), )),
        }