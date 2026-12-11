from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPG0BezierCP(CustomGeometryGroup):
    _name = "SP - G0 Bezier CP"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_g0_bezier_cp", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0))
        target_position = tree.inputs.vector("Target Position", (0.0, 0.0, 0.0), hide_value=True)
        index = tree.inputs.integer("Index", 0, hide_value=True)
        position_1 = tree.outputs.vector("Position")

        (
            g.Compare.integer.equal(g.Index(), index.point.at()).o.result.switch.vector(position, target_position.point.at())
            >> position_1
        )