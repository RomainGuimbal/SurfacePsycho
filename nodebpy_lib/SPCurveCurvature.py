from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurveCurvature(CustomGeometryGroup):
    _name = "SP - Curve Curvature"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0))
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0))
        k = tree.outputs.float("k")

        (
            (velocity.cross(acceleration).props(hide=True).length().props(hide=True) / velocity.length().props(hide=True) ** 3.0).props(hide=True)
            >> k
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-385.4, 44.32), None, ()),
            "Group Output": ("NodeGroupOutput", (392.35, 0.0), None, (("k", "Math.015", "Value"), )),
            "Math.011": ("ShaderNodeMath", (23.92, 11.88), None, (("Value", "Vector Math.024", "Value"), )),
            "Math.015": ("ShaderNodeMath", (202.35, 7.87), None, (("Value", "Vector Math.023", "Value"), ("Value#1", "Math.011", "Value"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (17.35, 51.43), None, (("Vector", "Vector Math.028", "Vector"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (-161.71, -51.43), None, (("Vector", "Group Input", "Velocity"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (-159.34, 49.79), None, (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Acceleration"), )),
        }