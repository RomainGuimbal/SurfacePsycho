from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class StringToList(CustomGeometryGroup):
    _name = "String to List"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        string = tree.inputs.string("String", "", optional_label=True)
        separator = tree.inputs.string("Separator", ",", optional_label=True)
        list = tree.outputs.string("List")

        string.split(separator).trim() >> list

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-500.0, -20.0), None, ()),
            "Group Output": ("NodeGroupOutput", (40.0, -20.0), None, (("List", "Trim String", "String"), )),
            "Split String": ("FunctionNodeSplitString", (-320.0, -20.0), None, (("Separator", "Group Input", "Separator"), ("String", "Group Input", "String"), )),
            "Trim String": ("FunctionNodeTrimString", (-140.0, -20.0), None, (("String", "Split String", "List"), )),
        }