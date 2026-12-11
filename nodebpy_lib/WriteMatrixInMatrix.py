from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class WriteMatrixInMatrix(CustomGeometryGroup):
    _name = "Write Matrix in Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        big_matrix = tree.inputs.bundle("Big Matrix")
        small_matrix = tree.inputs.bundle("Small Matrix")
        row_offset = tree.inputs.integer("Row Offset", 0)
        column_offset = tree.inputs.integer("Column Offset", 0)
        big_matrix_1 = tree.outputs.bundle("Big Matrix")

        reroute = g.Reroute(input=g.Reroute(input=column_offset).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=row_offset).props(width=19.0).o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(big_matrix)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        rows = separate_bundle.items.integer("Rows", structure_type="SINGLE")
        collumns = separate_bundle.items.integer("Collumns", structure_type="SINGLE")
        values = separate_bundle.items.float("Values", structure_type="LIST")
        get_list_item = values.output[g.Index().props(hide=True)].props(hide=True)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": collumns.output})
        reroute_2 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        integer_math = (reroute_2.o.output - reroute).props(hide=True)
        reroute_3 = g.Reroute(input=rows.output).props(width=19.0)
        reroute_4 = g.Reroute(input=collumns.output).props(width=19.0)
        integer_math_1 = (reroute_3.o.output * reroute_4).props(hide=True)
        _get_list_item_1 = g.FieldToList(count=integer_math_1, items={"Value": 0.0}).o.value[g.Index()]
        reroute_5 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)
        integer_math_2 = (reroute_5.o.output - reroute_1).props(hide=True)
        separate_bundle_1 = g.SeparateBundle(small_matrix)
        separate_bundle_1.items.string("Type", structure_type="SINGLE")
        rows_1 = separate_bundle_1.items.integer("Rows", structure_type="SINGLE")
        collumns_1 = separate_bundle_1.items.integer("Collumns", structure_type="SINGLE")
        values_1 = separate_bundle_1.items.float("Values", structure_type="LIST")
        with g.Frame("Reindex"):
            reroute_6 = g.Reroute(input=collumns.output).props(width=19.0)
            integer_math_3 = (integer_math_2 * (reroute_6.o.output - collumns_1.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            integer_math_4 = (integer_math_3 + (row_offset * reroute_6).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            integer_math_5 = (integer_math_4 + g.Reroute(input=column_offset).props(width=19.0)).props(width=100.0, hide=True)
            integer_math_6 = (g.Index().props(width=100.0, hide=True).o.index - integer_math_5).props(hide=True)
            get_list_item_2 = values_1.output[integer_math_6]
        with g.Frame("mixing"):
            boolean_math = ((reroute_2 >= reroute).props(hide=True) & (integer_math < g.Reroute(input=collumns_1.output).props(width=19.0)).props(hide=True)).props(hide=True)
            boolean_math_1 = ((reroute_5 >= reroute_1).props(hide=True) & (integer_math_2 < g.Reroute(input=rows_1.output).props(width=19.0)).props(hide=True)).props(hide=True)
            switch = (boolean_math_1 & boolean_math).props(hide=True).switch.float(get_list_item, get_list_item_2).props(hide=True)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_3, "n (col count)": reroute_4}, Matrix=integer_math_6)
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.string("MatrixFloat", "Type")
        combine_bundle.items.integer(reroute_3, "Rows")
        combine_bundle.items.integer(reroute_4, "Collumns")
        combine_bundle.items.float(g.FieldToList(count=integer_math_1, items={"Value": switch}).o.value, "Values")
        _viewer = g.Viewer()

        combine_bundle.o.bundle >> big_matrix_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (274.1, -114.94), "Frame.001", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (274.1, -79.75), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (274.1, -150.13), "Frame.001", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Combine Bundle.006": ("NodeCombineBundle", (1757.51, 205.31), None, (("Collumns", "Reroute.004", "Output"), ("Rows", "Reroute.002", "Output"), ("Values", "Field to List.014", "Value"), )),
            "Compare": ("FunctionNodeCompare", (107.47, -212.3), "Frame.001", (("A", "Integer Math.004", "Value"), ("B", "Reroute.009", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (107.47, -76.3), "Frame.001", (("A", "Integer Math.003", "Value"), ("B", "Reroute.010", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (107.47, -39.83), "Frame.001", (("A", "Reroute.005", "Output"), ("B", "Reroute.003", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (107.47, -176.5), "Frame.001", (("A", "Reroute.001", "Output"), ("B", "Reroute.006", "Output"), )),
            "Field to List.014": ("GeometryNodeFieldToList", (1473.62, 74.63), None, (("Count", "Integer Math.001", "Value"), ("Value", "Switch", "Output"), )),
            "Field to List.015": ("GeometryNodeFieldToList", (1606.45, -436.64), None, (("Count", "Integer Math.001", "Value"), )),
            "Frame": ("NodeFrame", (231.93, -266.79), None, ()),
            "Frame.001": ("NodeFrame", (562.53, 116.82), None, ()),
            "Get List Item.010": ("GeometryNodeListGetItem", (1771.07, -452.52), None, (("Index", "Index.002", "Index"), ("List", "Field to List.015", "Value"), )),
            "Get List Item.012": ("GeometryNodeListGetItem", (754.25, 217.78), None, (("Index", "Index.001", "Index"), ("List", "Separate Bundle", "Values"), )),
            "Get List Item.027": ("GeometryNodeListGetItem", (521.54, -35.93), "Frame", (("Index", "Integer Math.036", "Value"), ("List", "Separate Bundle.001", "Values"), )),
            "Group Input": ("NodeGroupInput", (-449.2, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1993.6, 28.01), None, (("Big Matrix", "Combine Bundle.006", "Bundle"), )),
            "Group.008": ("GeometryNodeGroup", (1131.69, -320.94), None, (("Matrix", "Integer Math.036", "Value"), ("m (row count)", "Reroute.002", "Output"), ("n (col count)", "Reroute.004", "Output"), )),
            "Group.024": ("GeometryNodeGroup", (-24.86, 87.01), None, (("U Count", "Separate Bundle", "Collumns"), )),
            "Index.001": ("GeometryNodeInputIndex", (758.08, 180.0), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (1595.08, -541.83), None, ()),
            "Index.013": ("GeometryNodeInputIndex", (230.92, -129.88), "Frame", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1472.69, 115.21), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.004", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (231.73, 26.26), None, (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (239.19, -116.99), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (336.91, -242.07), "Frame", (("Value", "Integer Math.039", "Value"), ("Value#1", "Integer Math.040", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (77.72, -196.06), "Frame", (("Value", "Reroute.011", "Output"), ("Value#1", "Separate Bundle.001", "Collumns"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (347.84, -344.55), "Frame", (("Value", "Integer Math.005", "Value"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.036": ("FunctionNodeIntegerMath", (349.56, -180.07), "Frame", (("Value", "Index.013", "Index"), ("Value#1", "Integer Math.007", "Value"), )),
            "Integer Math.039": ("FunctionNodeIntegerMath", (209.8, -210.55), "Frame", (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.040": ("FunctionNodeIntegerMath", (206.74, -259.28), "Frame", (("Value", "Group Input", "Row Offset"), ("Value#1", "Reroute.011", "Output"), )),
            "Reroute": ("NodeReroute", (117.87, -363.89), "Frame", (("Input", "Group Input", "Column Offset"), )),
            "Reroute.001": ("NodeReroute", (207.45, -86.74), None, (("Input", "Group.024", "Index U"), )),
            "Reroute.002": ("NodeReroute", (1220.95, 258.36), None, (("Input", "Separate Bundle", "Rows"), )),
            "Reroute.003": ("NodeReroute", (197.97, 36.01), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.004": ("NodeReroute", (1219.25, 237.28), None, (("Input", "Separate Bundle", "Collumns"), )),
            "Reroute.005": ("NodeReroute", (197.69, 49.28), None, (("Input", "Group.024", "Index V"), )),
            "Reroute.006": ("NodeReroute", (205.26, -110.35), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.007": ("NodeReroute", (148.15, -102.73), None, (("Input", "Group Input", "Column Offset"), )),
            "Reroute.008": ("NodeReroute", (144.87, -82.81), None, (("Input", "Group Input", "Row Offset"), )),
            "Reroute.009": ("NodeReroute", (48.38, -288.12), "Frame.001", (("Input", "Separate Bundle.001", "Collumns"), )),
            "Reroute.010": ("NodeReroute", (35.21, -268.27), "Frame.001", (("Input", "Separate Bundle.001", "Rows"), )),
            "Reroute.011": ("NodeReroute", (35.21, -254.88), "Frame", (("Input", "Separate Bundle", "Collumns"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-263.87, 319.94), None, (("Bundle", "Group Input", "Big Matrix"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-130.78, -242.31), None, (("Bundle", "Group Input", "Small Matrix"), )),
            "Switch": ("GeometryNodeSwitch", (458.12, -107.81), "Frame.001", (("False", "Get List Item.012", "Value"), ("Switch", "Boolean Math", "Boolean"), ("True", "Get List Item.027", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (1347.77, -337.92), None, ()),
        }