from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Max_int(CustomGeometryGroup):
    _name = ".max_int"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 110}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        maximum = tree.outputs.integer("Maximum")

        integer = g.Integer(2147483647)

        integer >> maximum

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-440.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (300.0, 0.0), None, (("Maximum", "Integer", "Integer"), )),
            "Integer": ("FunctionNodeInputInt", (-60.0, -20.0), None, ()),
        }