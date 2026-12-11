from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.index_utils.SPRotateGridIndex90 import SPRotateGridIndex90


class SPRotateGridIndex(CustomGeometryGroup):
    _name = "SP - Rotate Grid index"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_rotate_grid_index", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        index = tree.inputs.integer("Index", 0, min_value=0, default_input="INDEX")
        side_offset = tree.inputs.integer("Side offset", 0, min_value=-3, max_value=3)
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        index_1 = tree.outputs.integer("Index")
        u_count_1 = tree.outputs.integer("U Count")
        v_count_1 = tree.outputs.integer("V Count")

        integer_math = side_offset % 2
        integer_math_1 = (side_offset % 4).props(label="the 4 orientations")
        reroute = g.Reroute(input=index).props(width=19.0)
        reroute_1 = g.Reroute(input=u_count).props(width=19.0, hide=True)
        reroute_2 = g.Reroute(input=v_count).props(width=19.0, hide=True)
        sp_rotate_grid_index_90 = SPRotateGridIndex90(Index=reroute, **{"U Count": reroute_1, "V Count": reroute_2}).props(width=262.13)
        sp_rotate_grid_index_90_1 = SPRotateGridIndex90(Index=sp_rotate_grid_index_90, **{"U Count": reroute_2, "V Count": reroute_1}).props(width=249.48)
        sp_rotate_grid_index_90_2 = SPRotateGridIndex90(Index=sp_rotate_grid_index_90_1, **{"U Count": reroute_1, "V Count": reroute_2}).props(width=253.91)
        switch = (integer_math_1 > 1).switch.integer((integer_math_1 > 0).switch.integer(reroute, sp_rotate_grid_index_90), sp_rotate_grid_index_90_1)
        (integer_math_1 > 2).switch.integer(switch, sp_rotate_grid_index_90_2) >> index_1
        switch_1 = g.Switch.integer(integer_math, u_count, v_count)
        switch_2 = g.Switch.integer(integer_math, v_count, u_count)

        switch_1 >> u_count_1
        switch_2 >> v_count_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-662.31, -256.1), None, (("A", "Integer Math.001", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (-501.38, -344.41), None, (("A", "Integer Math.001", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (-337.14, -428.41), None, (("A", "Integer Math.001", "Value"), )),
            "Group Input": ("NodeGroupInput", (-1248.75, -268.89), None, ()),
            "Group Output": ("NodeGroupOutput", (479.52, -211.27), None, (("Index", "Switch.002", "Output"), ("U Count", "Switch.003", "Output"), ("V Count", "Switch.004", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-854.31, 50.88), None, (("Index", "Reroute", "Output"), ("U Count", "Reroute.001", "Output"), ("V Count", "Reroute.003", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-568.01, 57.2), None, (("Index", "Group.002", "Index"), ("U Count", "Reroute.003", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-297.42, 54.71), None, (("Index", "Group.003", "Index"), ("U Count", "Reroute.001", "Output"), ("V Count", "Reroute.003", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-55.52, -357.15), None, (("Value", "Group Input", "Side offset"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-850.11, -411.47), None, (("Value", "Group Input", "Side offset"), )),
            "Reroute": ("NodeReroute", (-988.7, -207.67), None, (("Input", "Group Input", "Index"), )),
            "Reroute.001": ("NodeReroute", (-929.46, -180.83), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.003": ("NodeReroute", (-914.03, -192.21), None, (("Input", "Group Input", "V Count"), )),
            "Switch": ("GeometryNodeSwitch", (-382.1, -110.3), None, (("False", "Reroute", "Output"), ("Switch", "Compare", "Result"), ("True", "Group.002", "Index"), )),
            "Switch.001": ("GeometryNodeSwitch", (-190.9, -98.65), None, (("False", "Switch", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Group.003", "Index"), )),
            "Switch.002": ("GeometryNodeSwitch", (3.54, -98.23), None, (("False", "Switch.001", "Output"), ("Switch", "Compare.002", "Result"), ("True", "Group.004", "Index"), )),
            "Switch.003": ("GeometryNodeSwitch", (150.6, -388.59), None, (("False", "Group Input", "U Count"), ("Switch", "Integer Math", "Value"), ("True", "Group Input", "V Count"), )),
            "Switch.004": ("GeometryNodeSwitch", (148.91, -531.81), None, (("False", "Group Input", "V Count"), ("Switch", "Integer Math", "Value"), ("True", "Group Input", "U Count"), )),
        }