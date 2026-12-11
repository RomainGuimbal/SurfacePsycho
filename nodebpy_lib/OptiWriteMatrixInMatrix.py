from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class OptiWriteMatrixInMatrix(CustomGeometryGroup):
    _name = "Opti Write Matrix in Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        big_size = tree.inputs.integer("Big Size", 0, structure_type="SINGLE", force_non_field=True)
        small_matrix = tree.inputs.bundle("Small Matrix")
        row_offset = tree.inputs.integer("Row Offset", 0)
        column_offset = tree.inputs.integer("Column Offset", 0)
        index_u = tree.inputs.integer("Index U", 0)
        index_v = tree.inputs.integer("Index V", 0)
        where = tree.outputs.boolean("Where")
        what = tree.outputs.float("What")

        reroute = g.Reroute(input=g.Reroute(input=index_v).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=column_offset).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=row_offset).props(width=19.0).o.output).props(width=19.0)
        integer_math = (reroute.o.output - reroute_2).props(hide=True)
        reroute_3 = g.Reroute(input=g.Reroute(input=index_u).props(width=19.0).o.output).props(width=19.0)
        integer_math_1 = (reroute_3.o.output - reroute_1).props(hide=True)
        separate_bundle = g.SeparateBundle(small_matrix)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        rows = separate_bundle.items.integer("Rows", structure_type="SINGLE")
        collumns = separate_bundle.items.integer("Collumns", structure_type="SINGLE")
        values = separate_bundle.items.float("Values", structure_type="LIST")
        with g.Frame("Reindex"):
            reroute_4 = g.Reroute(input=big_size).props(width=19.0)
            integer_math_2 = (integer_math * (reroute_4.o.output - collumns.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            integer_math_3 = (integer_math_2 + (row_offset * reroute_4).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            integer_math_4 = (integer_math_3 + g.Reroute(input=column_offset).props(width=19.0)).props(width=100.0, hide=True)
            (
                values.output[(g.Index().props(width=100.0, hide=True).o.index - integer_math_4).props(hide=True)]
                >> what
            )
        with g.Frame("mixing"):
            boolean_math = ((reroute_3 >= reroute_1).props(hide=True) & (integer_math_1 < g.Reroute(input=collumns.output).props(width=19.0)).props(hide=True)).props(hide=True)
            boolean_math_1 = ((reroute >= reroute_2).props(hide=True) & (integer_math < g.Reroute(input=rows.output).props(width=19.0)).props(hide=True)).props(hide=True)
            (boolean_math_1 & boolean_math).props(hide=True) >> where

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (274.1, -114.94), "Frame.001", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (274.1, -79.75), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (274.1, -150.13), "Frame.001", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Compare": ("FunctionNodeCompare", (107.47, -212.3), "Frame.001", (("A", "Integer Math.004", "Value"), ("B", "Reroute.009", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (107.47, -76.3), "Frame.001", (("A", "Integer Math.003", "Value"), ("B", "Reroute.010", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (107.47, -39.83), "Frame.001", (("A", "Reroute.005", "Output"), ("B", "Reroute.003", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (107.47, -176.5), "Frame.001", (("A", "Reroute.001", "Output"), ("B", "Reroute.006", "Output"), )),
            "Frame": ("NodeFrame", (307.33, -226.67), None, ()),
            "Frame.001": ("NodeFrame", (562.53, 116.82), None, ()),
            "Get List Item.027": ("GeometryNodeListGetItem", (521.54, -55.9), "Frame", (("Index", "Integer Math.036", "Value"), ("List", "Separate Bundle.001", "Values"), )),
            "Group Input": ("NodeGroupInput", (-449.2, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1139.19, -144.55), None, (("What", "Get List Item.027", "Value"), ("Where", "Boolean Math", "Boolean"), )),
            "Index.013": ("GeometryNodeInputIndex", (230.92, -149.85), "Frame", ()),
            "Integer Math.003": ("FunctionNodeIntegerMath", (231.73, 26.26), None, (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (239.19, -116.99), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (336.91, -262.04), "Frame", (("Value", "Integer Math.039", "Value"), ("Value#1", "Integer Math.040", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (77.72, -216.02), "Frame", (("Value", "Reroute.011", "Output"), ("Value#1", "Separate Bundle.001", "Collumns"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (347.84, -364.51), "Frame", (("Value", "Integer Math.005", "Value"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.036": ("FunctionNodeIntegerMath", (349.56, -200.03), "Frame", (("Value", "Index.013", "Index"), ("Value#1", "Integer Math.007", "Value"), )),
            "Integer Math.039": ("FunctionNodeIntegerMath", (209.8, -230.52), "Frame", (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.040": ("FunctionNodeIntegerMath", (206.74, -279.24), "Frame", (("Value", "Group Input", "Row Offset"), ("Value#1", "Reroute.011", "Output"), )),
            "Reroute": ("NodeReroute", (117.87, -383.86), "Frame", (("Input", "Group Input", "Column Offset"), )),
            "Reroute.001": ("NodeReroute", (207.45, -86.74), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.003": ("NodeReroute", (197.97, 36.01), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.004": ("NodeReroute", (125.0, 18.46), None, (("Input", "Group Input", "Index V"), )),
            "Reroute.005": ("NodeReroute", (197.69, 49.28), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.006": ("NodeReroute", (205.26, -110.35), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.007": ("NodeReroute", (148.15, -102.73), None, (("Input", "Group Input", "Column Offset"), )),
            "Reroute.008": ("NodeReroute", (144.87, -82.81), None, (("Input", "Group Input", "Row Offset"), )),
            "Reroute.009": ("NodeReroute", (48.38, -288.12), "Frame.001", (("Input", "Separate Bundle.001", "Collumns"), )),
            "Reroute.010": ("NodeReroute", (35.21, -268.27), "Frame.001", (("Input", "Separate Bundle.001", "Rows"), )),
            "Reroute.011": ("NodeReroute", (35.21, -274.85), "Frame", (("Input", "Group Input", "Big Size"), )),
            "Reroute.012": ("NodeReroute", (125.0, 32.78), None, (("Input", "Group Input", "Index U"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-171.22, -182.46), None, (("Bundle", "Group Input", "Small Matrix"), )),
        }