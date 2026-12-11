from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPInvert2x2Matrix import SPInvert2x2Matrix


class SPLineLineIntersection2DImplicit(CustomGeometryGroup):
    _name = "SP - Line-Line Intersection [2D implicit]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 260}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        with tree.inputs.panel("Implicit line 1"):
            a1 = tree.inputs.float("a1", 0.0)
            b1 = tree.inputs.float("b1", 0.0)
            c1 = tree.inputs.float("c1", 0.0)
        with tree.inputs.panel("Implicit line 2"):
            a2 = tree.inputs.float("a2", 0.0)
            b2 = tree.inputs.float("b2", 0.0)
            c2 = tree.inputs.float("c2", 0.0)
        x = tree.outputs.float("X")
        y = tree.outputs.float("Y")

        sp_invert_2x2_matrix = SPInvert2x2Matrix(a=a1, b=b1, c=a2, d=b2).props(width=205.73)
        sp_invert_2x2_matrix.o.a * c1 + sp_invert_2x2_matrix.o.b * c2 >> x
        sp_invert_2x2_matrix.o.c * c1 + sp_invert_2x2_matrix.o.d * c2 >> y

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-545.43, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (543.24, 0.0), None, (("X", "Math.007", "Value"), ("Y", "Math.010", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (-226.3, 231.17), None, (("a", "Group Input", "a1"), ("b", "Group Input", "b1"), ("c", "Group Input", "a2"), ("d", "Group Input", "b2"), )),
            "Math.006": ("ShaderNodeMath", (98.83, 240.1), None, (("Value", "Group.002", "a"), ("Value#1", "Group Input", "c1"), )),
            "Math.007": ("ShaderNodeMath", (337.81, 202.57), None, (("Value", "Math.006", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.008": ("ShaderNodeMath", (101.16, 78.81), None, (("Value", "Group.002", "b"), ("Value#1", "Group Input", "c2"), )),
            "Math.009": ("ShaderNodeMath", (104.26, -99.55), None, (("Value", "Group.002", "c"), ("Value#1", "Group Input", "c1"), )),
            "Math.010": ("ShaderNodeMath", (343.24, -137.08), None, (("Value", "Math.009", "Value"), ("Value#1", "Math.011", "Value"), )),
            "Math.011": ("ShaderNodeMath", (106.58, -260.84), None, (("Value", "Group.002", "d"), ("Value#1", "Group Input", "c2"), )),
        }