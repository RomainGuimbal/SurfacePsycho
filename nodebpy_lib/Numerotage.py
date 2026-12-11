from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.NumérotationDePoints import NumérotationDePoints


class Numerotage(CustomGeometryGroup):
    _name = "numerotage"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.numerotage", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        index_value = tree.inputs.boolean("Index/Value", False)
        custom_value = tree.inputs.integer("Custom Value", 0, min_value=-100000, max_value=100000)
        custom_value_from_float = tree.inputs.float("Custom Value from float", 0.24, min_value=0.0, subtype="DISTANCE")
        size = tree.inputs.float("Size", 0.08, min_value=0.0, subtype="DISTANCE")
        geometry_1 = tree.outputs.geometry("Geometry")

        numerotation_de_points = NumérotationDePoints(Input=geometry, Size=size, Fill=False, **{"Custom index": index_value.switch.integer(g.Index(), custom_value + custom_value_from_float * 100.0)}).props(width=215.62)
        join_geometry = g.JoinGeometry((geometry, numerotation_de_points)).props(hide=True)

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (30.55, -22.26), None, (("Custom index", "Switch", "Output"), ("Input", "Group Input", "Geometry"), ("Size", "Group Input", "Size"), )),
            "Group Input": ("NodeGroupInput", (-747.75, -3.26), None, ()),
            "Group Output": ("NodeGroupOutput", (479.82, 54.58), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-350.71, -212.62), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (299.44, 33.43), None, (("Geometry", "Group", "Geometry"), ("Geometry", "Group Input", "Geometry"), )),
            "Math": ("ShaderNodeMath", (-353.09, -280.54), None, (("Value", "Group Input", "Custom Value"), ("Value#1", "Math.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-562.74, -323.14), None, (("Value", "Group Input", "Custom Value from float"), )),
            "Switch": ("GeometryNodeSwitch", (-145.49, -125.84), None, (("False", "Index", "Index"), ("Switch", "Group Input", "Index/Value"), ("True", "Math", "Value"), )),
        }