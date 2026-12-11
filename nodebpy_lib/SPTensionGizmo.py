from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPTensionGizmo(CustomGeometryGroup):
    _name = "SP - Tension Gizmo"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_tension_gizmo", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tension = tree.inputs.float("Tension", 0.0)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), subtype="TRANSLATION")
        sensitivity = tree.inputs.float("Sensitivity", 30.0, min_value=-10_000.0, max_value=10_000.0)
        direction = tree.inputs.vector("Direction", (0.0, 1.0, 0.0), subtype="XYZ")

        _linear_gizmo = g.LinearGizmo(value=(tension / sensitivity,), position=position, direction=direction)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-162.85, -211.47), None, ()),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (460.49, -174.41), None, (("Direction", "Group Input", "Direction"), ("Position", "Group Input", "Position"), ("Value", "Math", "Value"), )),
            "Math": ("ShaderNodeMath", (113.27, -139.79), None, (("Value", "Group Input", "Tension"), ("Value#1", "Group Input", "Sensitivity"), )),
        }