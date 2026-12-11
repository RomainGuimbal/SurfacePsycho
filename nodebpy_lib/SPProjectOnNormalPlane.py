from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPProjectOnNormalPlane(CustomGeometryGroup):
    _name = "SP - Project on normal plane"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_project_on_normal_plane", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), hide_value=True)
        normalized_vector = tree.outputs.vector("Normalized Vector")
        projected_vector = tree.outputs.vector("Projected Vector")

        reroute = g.Reroute(input=normal).props(width=19.0)
        vector_math = reroute.o.output.cross(reroute.o.output.cross(vector).normalize())
        vector_math * vector_math.dot(vector) >> projected_vector

        vector_math >> normalized_vector