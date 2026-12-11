from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPMatrixMultiplicationBundle(CustomGeometryGroup):
    _name = "SP - Matrix Multiplication [Bundle]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_matrix_multiplication", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        matrix_a = tree.inputs.bundle("Matrix A")
        matrix_b = tree.inputs.bundle("Matrix B")
        matrix = tree.outputs.bundle("Matrix")

        separate_bundle = g.SeparateBundle(matrix_a)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        rows = separate_bundle.items.integer("Rows", structure_type="SINGLE")
        collumns = separate_bundle.items.integer("Collumns", structure_type="SINGLE")
        values = separate_bundle.items.float("Values", structure_type="LIST")
        reroute = g.Reroute(input=values.output).props(label="A", width=19.0)
        reroute_1 = g.Reroute(input=rows.output).props(label="m", width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=collumns.output).props(label="n", width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        separate_bundle_1 = g.SeparateBundle(matrix_b)
        separate_bundle_1.items.string("Type", structure_type="SINGLE")
        rows_1 = separate_bundle_1.items.integer("Rows", structure_type="SINGLE")
        collumns_1 = separate_bundle_1.items.integer("Collumns", structure_type="SINGLE")
        values_1 = separate_bundle_1.items.float("Values", structure_type="LIST")
        reroute_5 = g.Reroute(input=values_1.output).props(label="B", width=19.0)
        reroute_6 = g.Reroute(input=collumns_1.output).props(label="l", width=19.0)
        reroute_7 = g.Reroute(input=(reroute_1.o.output * reroute_6).props(label="res size", hide=True)).props(label="m*l", width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        integer_math = (reroute_3.o.output * reroute_8).props(width=100.0, hide=True)
        reroute_9 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": g.Reroute(input=reroute_7.o.output).props(width=19.0)}).props(width=168.44)
        reroute_12 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="col id ( I%(m*l) )", width=19.0)
        reroute_13 = g.Reroute(input=(reroute_12.o.output % reroute_11).props(hide=True)).props(label="J", width=19.0)
        reroute_14 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="k", width=19.0)
        with g.Frame("a index"):
            reroute_15 = g.Reroute(input=(reroute_12.o.output // reroute_10).props(hide=True)).props(label="i", width=19.0)
            integer_math_1 = ((reroute_2.o.output * reroute_14).props(hide=True) + reroute_15).props(hide=True)
        with g.Frame("b index"):
            integer_math_2 = (reroute_13.o.output + (reroute_14.o.output * reroute_11).props(hide=True)).props(hide=True)
        reroute_16 = g.Reroute(input=g.Reroute(input=reroute_9.o.output).props(width=19.0).o.output).props(width=19.0)
        integer_math_3 = (g.Reroute(input=reroute_14.o.output).props(width=19.0).o.output * ((reroute_4.o.output * reroute_3).props(hide=True) - 1).props(hide=True)).props(hide=True)
        integer_math_4 = ((integer_math_1 * reroute_3).props(hide=True) - integer_math_3).props(hide=True)
        with g.Frame("Process Values"):
            math_1 = (g.Reroute(input=reroute.o.output).props(width=19.0).o.output[integer_math_4] * g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output[integer_math_2]).props(width=100.0, hide=True)
            accumulate_field = math_1.point.total(g.Reroute(input=reroute_12.o.output).props(width=19.0)).props(label="Sum per column")
        with g.Frame("TO REMOVE. LIST SUM NEEDED"):
            sample_index = g.SampleIndex.point.float(g.Points(count=integer_math, radius=0.0).props(hide=True), accumulate_field, g.Index()).props(hide=True)
        filter_list = g.FieldToList(count=integer_math, items={"Total": sample_index}).o.total.filter((g.Index() < reroute_8).props(hide=True))
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.string("MatrixFloat", "Type")
        combine_bundle.items.integer(g.Reroute(input=reroute_4.o.output).props(width=19.0), "Rows")
        combine_bundle.items.integer(reroute_16, "Collumns")
        combine_bundle.items.float(filter_list, "Values")
        _warning = g.Warning(show=g.Compare.integer.not_equal(collumns.output, rows_1.output), message="Wrong Matrix Sizes")

        combine_bundle.o.bundle >> matrix

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (494.41, -127.03), "Frame", (("Group ID", "Reroute.021", "Output"), ("Value", "Math.018", "Value"), )),
            "Combine Bundle": ("NodeCombineBundle", (1956.8, 348.0), None, (("Collumns", "Reroute.030", "Output"), ("Rows", "Reroute.029", "Output"), ("Values", "Filter List", "Selection"), )),
            "Compare": ("FunctionNodeCompare", (-1462.7, 585.72), None, (("A", "Separate Bundle", "Collumns"), ("B", "Separate Bundle.001", "Rows"), )),
            "Compare.001": ("FunctionNodeCompare", (1556.51, -27.43), None, (("A", "Index", "Index"), ("B", "Reroute", "Output"), )),
            "Field to List": ("GeometryNodeFieldToList", (1558.72, 174.75), None, (("Count", "Integer Math.001", "Value"), ("Total", "Sample Index", "Value"), )),
            "Filter List": ("GeometryNodeFilterList", (1735.04, 121.8), None, (("List", "Field to List", "Total"), ("Selection", "Compare.001", "Result"), )),
            "Frame": ("NodeFrame", (464.5, 104.33), None, ()),
            "Frame.001": ("NodeFrame", (1148.29, -72.97), None, ()),
            "Frame.002": ("NodeFrame", (-449.47, 101.47), None, ()),
            "Frame.003": ("NodeFrame", (-391.76, -371.82), None, ()),
            "Get List Item": ("GeometryNodeListGetItem", (143.42, -35.83), "Frame", (("Index", "Integer Math.009", "Value"), ("List", "Reroute.010", "Output"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (142.78, -167.42), "Frame", (("Index", "Integer Math.012", "Value"), ("List", "Reroute.009", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1960.28, 276.59), None, ()),
            "Group Output": ("NodeGroupOutput", (2206.32, 340.84), None, (("Matrix", "Combine Bundle", "Bundle"), )),
            "Group.003": ("GeometryNodeGroup", (-1098.69, -9.82), None, (("U Count", "Reroute.028", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1556.43, 34.14), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (30.27, -79.83), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1392.98, 200.55), None, (("Value", "Reroute.015", "Output"), ("Value#1", "Reroute.014", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (948.04, 276.42), None, (("Value", "Reroute.018", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (85.74, 27.79), None, (("Value", "Reroute.031", "Output"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (85.74, -10.32), None, (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (32.0, -41.68), "Frame.002", (("Value", "Reroute.013", "Output"), ("Value#1", "Reroute.023", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (285.4, -39.86), "Frame.002", (("Value", "Integer Math.004", "Value"), ("Value#1", "Reroute.008", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.11, -98.91), "Frame.002", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (85.74, 111.08), None, (("Value", "Integer Math.005", "Value"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (85.74, -48.42), None, (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (287.75, 13.62), None, (("Value", "Integer Math.007", "Value"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (-574.6, -240.96), None, (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (30.14, -44.88), "Frame.003", (("Value", "Reroute.023", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (201.96, -40.15), "Frame.003", (("Value", "Reroute.019", "Output"), ("Value#1", "Integer Math.011", "Value"), )),
            "Math.018": ("ShaderNodeMath", (318.88, -130.71), "Frame", (("Value", "Get List Item", "Value"), ("Value#1", "Get List Item.001", "Value"), )),
            "Points": ("GeometryNodePoints", (34.29, -45.26), "Frame.001", (("Count", "Integer Math.001", "Value"), )),
            "Reroute": ("NodeReroute", (890.6, 142.86), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.001": ("NodeReroute", (-808.75, -14.73), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.003": ("NodeReroute", (-1448.75, -133.93), None, (("Input", "Separate Bundle", "Values"), )),
            "Reroute.004": ("NodeReroute", (-797.34, -205.27), None, (("Input", "Group.003", "Index U"), )),
            "Reroute.005": ("NodeReroute", (-619.15, -273.67), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1451.2, -162.56), None, (("Input", "Separate Bundle.001", "Values"), )),
            "Reroute.008": ("NodeReroute", (238.03, -90.12), "Frame.002", (("Input", "Integer Math.006", "Value"), )),
            "Reroute.009": ("NodeReroute", (35.21, -277.58), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.010": ("NodeReroute", (36.8, -247.76), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.011": ("NodeReroute", (-1155.51, 189.9), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.013": ("NodeReroute", (-515.6, 311.62), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.014": ("NodeReroute", (-1448.45, 241.02), None, (("Input", "Separate Bundle.001", "Collumns"), )),
            "Reroute.015": ("NodeReroute", (-1450.5, 316.5), None, (("Input", "Separate Bundle", "Rows"), )),
            "Reroute.016": ("NodeReroute", (-1450.5, 277.73), None, (("Input", "Separate Bundle", "Collumns"), )),
            "Reroute.018": ("NodeReroute", (-24.19, 274.17), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.019": ("NodeReroute", (-322.56, -253.33), None, (("Input", "Integer Math.010", "Value"), )),
            "Reroute.021": ("NodeReroute", (361.89, -304.98), "Frame", (("Input", "Reroute.004", "Output"), )),
            "Reroute.022": ("NodeReroute", (-920.12, 237.68), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.023": ("NodeReroute", (-699.91, -69.72), None, (("Input", "Group.003", "Index V"), )),
            "Reroute.024": ("NodeReroute", (-152.61, 242.48), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.028": ("NodeReroute", (-1147.65, -48.96), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.029": ("NodeReroute", (1024.94, 310.96), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.030": ("NodeReroute", (852.47, 240.5), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.031": ("NodeReroute", (-22.53, 312.96), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.032": ("NodeReroute", (9.25, -78.07), None, (("Input", "Reroute.023", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (194.84, -68.23), "Frame.001", (("Geometry", "Points", "Points"), ("Index", "Index.001", "Index"), ("Value", "Accumulate Field.001", "Total"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1750.24, 424.19), None, (("Bundle", "Group Input", "Matrix A"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-1752.16, 253.99), None, (("Bundle", "Group Input", "Matrix B"), )),
            "Warning": ("GeometryNodeWarning", (-1297.93, 571.44), None, (("Show", "Compare", "Result"), )),
        }