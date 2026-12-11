from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPPivotAndFlatten(CustomGeometryGroup):
    _name = "SP - Pivot and Flatten"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), default_input="POSITION")
        anchor_point_index = tree.inputs.integer("Anchor Point Index", 0, min_value=0)
        line_point_1 = tree.inputs.vector("Line Point 1", (0.0, 0.0, 0.0), hide_value=True)
        line_point_2 = tree.inputs.vector("Line Point 2", (0.0, 0.0, 0.0), hide_value=True)
        vector = tree.outputs.vector("Vector")

        with g.Frame("Pivot"):
            reroute = g.Reroute(input=position).props(width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output.point.at(anchor_point_index)).props(width=19.0)
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            vector_math = (g.Reroute(input=line_point_1).props(width=19.0).o.output - reroute_1).cross(g.Reroute(input=line_point_2).props(width=19.0).o.output - reroute_1)
            reroute_3 = g.Reroute(input=g.AlignRotationToVector(vector=vector_math).props(width=149.91).o.rotation).props(width=19.0)
            vector_math_1 = (reroute.o.output - reroute_2).props(hide=True).rotate(reroute_3.o.output.invert()) * (1.0, 1.0, 0.0)
            (
                (reroute_2.o.output + vector_math_1.rotate(reroute_3)).props(hide=True)
                >> vector
            )