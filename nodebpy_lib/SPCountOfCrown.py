from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCountOfCrown(CustomGeometryGroup):
    _name = "SP - Count of Crown"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        ratio = tree.inputs.float("Ratio", 0.0)
        spread = tree.inputs.float("Spread", 0.0)
        value = tree.outputs.integer("Value")
        has_spread = tree.outputs.boolean("Has Spread")

        with g.Frame("Ratio 0"):
            compare = g.Compare.float.equal(ratio, 0.0, 0.0)
        boolean_math = ~compare.o.result
        with g.Frame("No spread : Degree 2"):
            compare_1 = g.Compare.float.equal(spread, 0.0, 0.0)
        ~compare_1.o.result >> has_spread
        integer_math = g.IntegerMath(value=boolean_math, value_001=boolean_math & ~compare_1.o.result)

        integer_math >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (14.14, -0.73), None, (("Boolean", "Compare.002", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (14.73, 38.82), None, (("Boolean", "Compare.001", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (190.74, 0.88), None, (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (185.93, -85.92), None, (("Boolean", "Compare.002", "Result"), )),
            "Compare.001": ("FunctionNodeCompare", (30.15, -44.98), "Frame.012", (("A", "Group Input", "Ratio"), )),
            "Compare.002": ("FunctionNodeCompare", (30.06, -45.04), "Frame.004", (("A", "Group Input", "Spread"), )),
            "Frame.004": ("NodeFrame", (-237.18, -38.56), None, ()),
            "Frame.012": ("NodeFrame", (-233.47, 74.21), None, ()),
            "Group Input": ("NodeGroupInput", (-437.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (398.7, 22.62), None, (("Has Spread", "Boolean Math.004", "Boolean"), ("Value", "Integer Math", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (189.57, 40.55), None, (("Value", "Boolean Math.002", "Boolean"), ("Value#1", "Boolean Math.003", "Boolean"), )),
        }