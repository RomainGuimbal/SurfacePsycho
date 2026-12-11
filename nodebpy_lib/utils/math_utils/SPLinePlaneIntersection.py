from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPLinePlaneIntersection(CustomGeometryGroup):
    _name = "SP - Line-Plane Intersection"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        with tree.inputs.panel("Line"):
            first_point = tree.inputs.vector("First Point", (0.0, 0.0, 0.0), hide_value=True)
            last_point = tree.inputs.vector("Last Point", (0.0, 0.0, 0.0), hide_value=True)
        with tree.inputs.panel("Plane"):
            normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
            point = tree.inputs.vector("Point", (0.0, 0.0, 0.0), hide_value=True)
        vector = tree.outputs.vector("Vector")

        reroute = g.Reroute(input=g.Reroute(input=normal).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=first_point).props(width=19.0).o.output).props(width=19.0)
        math_1 = ((first_point - point).props(hide=True).dot(reroute).props(hide=True) / (first_point - last_point).dot(reroute).props(hide=True)).props(hide=True)
        vector_math = (g.Reroute(input=last_point - first_point).props(width=19.0).o.output * math_1).props(hide=True)
        reroute_1.o.output + vector_math >> vector