from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPInvertSideGizmo(CustomGeometryGroup):
    _name = "SP - Invert Side Gizmo"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_invert_side_gizmo", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        invert = tree.inputs.boolean("Invert", False)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), subtype="TRANSLATION")
        sensitivity = tree.inputs.float("Sensitivity", 30.0, min_value=-10_000.0, max_value=10_000.0)
        direction = tree.inputs.vector("Direction", (0.0, 0.0, 1.0), subtype="XYZ")

        _linear_gizmo = g.LinearGizmo(value=(invert / sensitivity,), position=position, direction=direction, draw_style="BOX")
        _rotate_vector = g.RotateVector(rotation=g.ObjectInfo(g.SelfObject()).o.rotation.invert(), vector=(0.0, 0.0, 1.0))

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-162.85, -211.47), None, ()),
            "Invert Rotation": ("FunctionNodeInvertRotation", (346.71, -368.51), None, (("Rotation", "Object Info", "Rotation"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (716.01, -173.29), None, (("Direction", "Group Input", "Direction"), ("Position", "Group Input", "Position"), ("Value", "Math", "Value"), )),
            "Math": ("ShaderNodeMath", (82.14, -140.63), None, (("Value", "Group Input", "Invert"), ("Value#1", "Group Input", "Sensitivity"), )),
            "Object Info": ("GeometryNodeObjectInfo", (168.23, -333.19), None, (("Object", "Self Object", "Self Object"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (541.72, -332.16), None, (("Rotation", "Invert Rotation", "Rotation"), )),
            "Self Object": ("GeometryNodeSelfObject", (-9.76, -410.69), None, ()),
        }