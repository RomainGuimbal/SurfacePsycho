from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.StringToList import StringToList


class SimAttributes(CustomGeometryGroup):
    _name = "Sim Attributes"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        extra = tree.inputs.string("Extra", "")
        sim_attributes = tree.outputs.string("Sim Attributes")

        join_strings = g.JoinStrings((g.String("position, rotation, velocity, angular_velocity, sim:*").props(width=320.0), extra), delimiter=",")
        StringToList(String=join_strings).props(width=120.0) >> sim_attributes

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-380.0, -80.0), None, ()),
            "Group Output": ("NodeGroupOutput", (140.0, 0.0), None, (("Sim Attributes", "String to Tag List", "List"), )),
            "Join Strings": ("GeometryNodeStringJoin", (-200.0, 0.0), None, (("Strings", "Group Input", "Extra"), ("Strings", "String", "String"), )),
            "String": ("FunctionNodeInputString", (-560.0, 0.0), None, ()),
            "String to Tag List": ("GeometryNodeGroup", (-20.0, 0.0), None, (("String", "Join Strings", "String"), )),
        }