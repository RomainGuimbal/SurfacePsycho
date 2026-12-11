from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPSelectGridSide(CustomGeometryGroup):
    _name = "SP - Select Grid Side"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_select_patch_side", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        side = tree.inputs.integer("Side", 0, min_value=0, max_value=3)
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        selection = tree.outputs.boolean("Selection")

        sp_grid_coordinates = SPGridCoordinates(**{"U Count": u_count}, Index=g.Index()).props(width=153.69)
        (
            g.IndexSwitch.boolean(side, (g.Compare.integer.equal(sp_grid_coordinates.o.index_v, 0), g.Compare.integer.equal(sp_grid_coordinates.o.index_u, u_count - 1), g.Compare.integer.equal(sp_grid_coordinates.o.index_v, v_count - 1), g.Compare.integer.equal(sp_grid_coordinates.o.index_u, 0)))
            >> selection
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (134.12, -81.1), None, (("A", "Group.002", "Index V"), ("B", "Integer Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (129.95, 244.76), None, (("A", "Group.002", "Index V"), )),
            "Compare.002": ("FunctionNodeCompare", (122.66, -260.79), None, (("A", "Group.002", "Index U"), )),
            "Compare.003": ("FunctionNodeCompare", (133.46, 82.11), None, (("A", "Group.002", "Index U"), ("B", "Integer Math.001", "Value"), )),
            "Group Input": ("NodeGroupInput", (-379.91, -13.44), None, ()),
            "Group Output": ("NodeGroupOutput", (542.77, 123.18), None, (("Selection", "Index Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-108.48, 260.79), None, (("Index", "Index", "Index"), ("U Count", "Group Input", "U Count"), )),
            "Index": ("GeometryNodeInputIndex", (-362.01, 134.18), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (368.66, 170.71), None, (("0", "Compare.001", "Result"), ("1", "Compare.003", "Result"), ("2", "Compare", "Result"), ("3", "Compare.002", "Result"), ("Index", "Group Input", "Side"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-121.32, -165.09), None, (("Value", "Group Input", "V Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-121.32, -40.05), None, (("Value", "Group Input", "U Count"), )),
        }