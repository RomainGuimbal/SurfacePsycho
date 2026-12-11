from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurvatureFromDerivatives(CustomGeometryGroup):
    _name = "SP - Curvature From Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_curvature_from_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tangent = tree.inputs.vector("Tangent", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), hide_value=True)
        curvature = tree.outputs.vector("Curvature")

        reroute = g.Reroute(input=g.Reroute(input=acceleration).props(width=9.5).o.output).props(width=9.5)
        vector_math = tangent.dot(tangent).props(hide=True)
        vector_math_1 = g.Reroute(input=g.Reroute(input=tangent).props(width=9.5).o.output).props(width=9.5).o.output * (tangent.dot(acceleration) / vector_math)
        (
            (reroute.o.output - vector_math_1) / g.Reroute(input=vector_math).props(width=9.5)
            >> curvature
        )