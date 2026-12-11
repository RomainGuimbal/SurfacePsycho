from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class HomogeneousPosition(CustomGeometryGroup):
    _name = "Homogeneous Position"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.homogeneous_position", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.outputs.vector("Vector")
        cartesian_x = tree.outputs.float("cartesian X")
        cartesian_y = tree.outputs.float("cartesian Y")

        position = g.Position()
        g.Reroute(input=position.o.position.x).props(label="xi", width=19.0) >> cartesian_x
        g.Reroute(input=position.o.position.y).props(label="yi", width=19.0) >> cartesian_y
        (
            g.Reroute(input=(position.o.position * (1.0, 1.0, 0.0) + (0.0, 0.0, 1.0)) * SPGetWeight().o.weights).props(label="P_i", width=19.0)
            >> vector
        )