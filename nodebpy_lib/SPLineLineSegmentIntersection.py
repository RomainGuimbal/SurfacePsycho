from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLineLineIntersection import SPLineLineIntersection
from nodebpy_lib.utils.SPIntersectsInRange import SPIntersectsInRange


class SPLineLineSegmentIntersection(CustomGeometryGroup):
    _name = "SP - Line-Line Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        seg1 = tree.inputs.geometry("Seg1")
        seg2 = tree.inputs.geometry("Seg2")
        t1 = tree.outputs.float("t1")
        t2 = tree.outputs.float("t2")
        boolean = tree.outputs.boolean("Boolean")

        sp_line_line_intersection = SPLineLineIntersection(Seg1=seg1, Seg2=seg2).props(width=263.61)
        (
            SPIntersectsInRange(t1=sp_line_line_intersection.o.t1, t2=sp_line_line_intersection.o.t2).props(width=220.0)
            >> boolean
        )

        sp_line_line_intersection >> t1
        sp_line_line_intersection.o.t2 >> t2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-360.28, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (430.28, 0.0), None, (("Boolean", "Group.009", "Boolean"), ("t1", "Group.011", "t1"), ("t2", "Group.011", "t2"), )),
            "Group.009": ("GeometryNodeGroup", (160.28, -40.65), None, (("t1", "Group.011", "t1"), ("t2", "Group.011", "t2"), )),
            "Group.011": ("GeometryNodeGroup", (-160.28, 40.65), None, (("Seg1", "Group Input", "Seg1"), ("Seg2", "Group Input", "Seg2"), )),
        }