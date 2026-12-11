from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection


class SPSwitchCurveDirectionTool(CustomGeometryGroup):
    _name = "SP - Switch Curve Direction [Tool]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_switch_curve_direction", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        SPSwitchCurveDirection(Geometry=geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (890.19, -288.77), None, ()),
            "Group Output": ("NodeGroupOutput", (1231.49, -298.38), None, (("Geometry", "SP - Switch Curve Direction", "Geometry"), )),
            "SP - Switch Curve Direction": ("GeometryNodeGroup", (1056.0, -276.9), None, (("Geometry", "Group Input", "Geometry"), )),
        }