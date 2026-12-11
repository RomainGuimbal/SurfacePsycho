from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPDeterminant2x2Matrix(CustomGeometryGroup):
    _name = "SP - Determinant 2x2 Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_determinant_2x2_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        a = tree.inputs.float("a", 0.5, min_value=-10_000.0, max_value=10_000.0)
        b = tree.inputs.float("b", 0.5, min_value=-10_000.0, max_value=10_000.0)
        c_ = tree.inputs.float("c", 0.5, min_value=-10_000.0, max_value=10_000.0)
        d = tree.inputs.float("d", 0.5, min_value=-10_000.0, max_value=10_000.0)
        value = tree.outputs.float("Value")

        with g.Frame("Determinant"):
            a * d - b * c_ >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.003": ("NodeFrame", (-100.47, 39.93), None, ()),
            "Group Input": ("NodeGroupInput", (-300.47, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (320.6, 0.0), None, (("Value", "Math.012", "Value"), )),
            "Math.010": ("ShaderNodeMath", (30.41, -41.3), "Frame.003", (("Value", "Group Input", "a"), ("Value#1", "Group Input", "d"), )),
            "Math.011": ("ShaderNodeMath", (30.41, -79.88), "Frame.003", (("Value", "Group Input", "b"), ("Value#1", "Group Input", "c"), )),
            "Math.012": ("ShaderNodeMath", (200.94, -61.66), "Frame.003", (("Value", "Math.010", "Value"), ("Value#1", "Math.011", "Value"), )),
        }