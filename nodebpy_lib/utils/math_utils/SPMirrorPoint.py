from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMirrorPoint(CustomGeometryGroup):
    _name = "SP - Mirror Point"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_mirror_vector_relative", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        point = tree.inputs.vector("Point", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        with tree.inputs.panel("Mirror Plane"):
            plane_normal = tree.inputs.vector("Plane Normal", (0.0, 1.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
            plane_origin = tree.inputs.vector("Plane Origin", (0.0, 0.0, 0.0), hide_value=True)
        result = tree.outputs.vector("Result")

        (
            ((point - plane_origin).reflect(plane_normal) + plane_origin).props(hide=True)
            >> result
        )