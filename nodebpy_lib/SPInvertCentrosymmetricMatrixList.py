from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInvertMatrixLUGaussianEliminationList import SPInvertMatrixLUGaussianEliminationList
from nodebpy_lib.utils.index_utils.GridCoordinatesToIndex import GridCoordinatesToIndex
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPInvertCentrosymmetricMatrixList(CustomGeometryGroup):
    _name = "SP - Invert Centrosymmetric Matrix [List]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_invert_centrosymmetric_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        size = tree.inputs.integer("Size", 4)
        matrix = tree.inputs.float("Matrix", 0.0, hide_value=True, structure_type="LIST")
        already_sorted_for_pivot = tree.inputs.boolean("Already sorted for pivot", True, structure_type="SINGLE", force_non_field=True)
        pivot = tree.inputs.boolean("Pivot", True, structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.float("Output")

        reroute = g.Reroute(input=pivot).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=size).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=(size // 2).props(hide=True)).props(label="m", width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=(size % 2).props(hide=True)).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=size).props(label="n", width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=g.Reroute(input=matrix).props(width=19.0).o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=(reroute_3.o.output * reroute_3).props(hide=True)).props(label="m*m", width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=already_sorted_for_pivot).props(width=19.0)
        reroute_13 = g.Reroute(input=(reroute_2.o.output * reroute_2).props(hide=True)).props(label="n*n", width=19.0)
        reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        with g.Frame("Even").props(color=(0.1803, 0.1803, 0.1803)):
            reroute_15 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            with g.Frame("Recompose coordinate"):
                integer_math = g.IntegerMath.divide(reroute_16, 2)
                integer_math_1 = ((g.Index().o.index // integer_math).props(hide=True) % 2).props(hide=True)
                reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
                sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_17})
                with g.Frame("Rotated half index"):
                    reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
                    integer_math_2 = (reroute_18.o.output - 1).props(hide=True)
                    integer_math_3 = (integer_math_2 - sp_grid_coordinates.o.index_v).props(hide=True).mul_add(reroute_18, (integer_math_2 - sp_grid_coordinates.o.index_u).props(hide=True)).props(hide=True)
                with g.Frame("2nd quarter index"):
                    reroute_19 = g.Reroute(input=integer_math.o.value).props(width=19.0)
                    reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
                    reroute_21 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
                    integer_math_4 = ((reroute_20.o.output - 1).props(hide=True) - (sp_grid_coordinates.o.index_u - reroute_20).props(hide=True)).props(hide=True)
                    reroute_22 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)
                    integer_math_5 = (reroute_21.o.output * (reroute_22.o.output * integer_math_1).props(hide=True)).props(hide=True)
                    integer_math_6 = (sp_grid_coordinates.o.index_v.mul_add(reroute_18, integer_math_4).props(hide=True) - integer_math_5).props(hide=True)
                with g.Frame("1st qarter index"):
                    reroute_23 = g.Reroute(input=integer_math.o.value).props(width=19.0)
                    integer_math_7 = (reroute_23.o.output * ((1 - integer_math_1).props(hide=True) * reroute_22).props(hide=True)).props(hide=True)
                    integer_math_8 = g.Index().o.index - integer_math_7
            with g.Frame("Sub grid coord"):
                reroute_24 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
                sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": reroute_24})
                grid_coordinates_to_index = GridCoordinatesToIndex(**{"U Count": reroute_5}, U=sp_grid_coordinates_1.o.index_u, V=sp_grid_coordinates_1.o.index_v).props(width=180.0)
                reroute_25 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
                integer_math_9 = ((reroute_25.o.output - 1).props(hide=True) - sp_grid_coordinates_1.o.index_u).props(hide=True)
                integer_math_10 = (grid_coordinates_to_index.o.value + (reroute_25.o.output + reroute_4).props(hide=True)).props(hide=True)
                grid_coordinates_to_index_1 = GridCoordinatesToIndex(**{"U Count": g.Reroute(input=reroute_25.o.output).props(width=19.0)}, U=integer_math_9, V=sp_grid_coordinates_1.o.index_v).props(width=180.0)
            reroute_26 = g.Reroute(input=g.Reroute(input=reroute_24.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_27 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            reroute_28 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            field_to_list = g.FieldToList(count=reroute_28, items={"Value": reroute_27.o.output[integer_math_10].props(label="BJ")})
            field_to_list_1 = g.FieldToList(count=reroute_28, items={"Value": reroute_27.o.output[grid_coordinates_to_index].props(label="A"), "Value.001": field_to_list.o.value[grid_coordinates_to_index_1].props(label="B")})
            reroute_29 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            reroute_30 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            sp_invert_matrix_lu_gaussian_elimination_list = SPInvertMatrixLUGaussianEliminationList(Size=reroute_26, Matrix=(field_to_list_1.o.value + field_to_list_1.o.value_001).props(label="A+B", hide=True), **{"Already sorted for pivot": reroute_30}, Pivot=reroute_15).props(width=313.13)
            sp_invert_matrix_lu_gaussian_elimination_list_1 = SPInvertMatrixLUGaussianEliminationList(Size=reroute_26, Matrix=(field_to_list_1.o.value - field_to_list_1.o.value_001).props(label="A-B", hide=True), **{"Already sorted for pivot": reroute_30}, Pivot=reroute_15).props(width=313.13)
            math_1 = sp_invert_matrix_lu_gaussian_elimination_list.o.inverted_matrix + sp_invert_matrix_lu_gaussian_elimination_list_1
            math_2 = sp_invert_matrix_lu_gaussian_elimination_list.o.inverted_matrix - sp_invert_matrix_lu_gaussian_elimination_list_1
            switch = (sp_grid_coordinates.o.index_u >= reroute_23).switch.float((math_1 / 2.0).props(label="C")[integer_math_8].props(label="C"), (math_2 / 2.0).props(label="D")[integer_math_6].props(label="DJ"))
            get_list_item = g.FieldToList(count=reroute_29, items={"Input": switch}).o.input[(reroute_22 >= reroute_21).switch.integer(g.Index(), integer_math_3)]
            field_to_list_2 = g.FieldToList(count=reroute_29, items={"Input": get_list_item})
        reroute_31 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        with g.Frame("Odd is not worth it"):
            sp_invert_matrix_lu_gaussian_elimination_list_2 = SPInvertMatrixLUGaussianEliminationList(Size=reroute_7, Matrix=reroute_9, **{"Already sorted for pivot": reroute_31}, Pivot=reroute_1).props(width=313.13)
        switch_1 = g.Switch.float(reroute_4, field_to_list_2, sp_invert_matrix_lu_gaussian_elimination_list_2).props(label="Even/Odd")

        switch_1 >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (3304.18, -509.54), "Frame.004", (("A", "Group.007", "Index U"), ("B", "Reroute.001", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (3354.03, -800.41), "Frame.004", (("A", "Reroute.030", "Output"), ("B", "Reroute.033", "Output"), )),
            "Field to List.001": ("GeometryNodeFieldToList", (1790.94, -285.35), "Frame.004", (("Count", "Reroute.032", "Output"), ("Value", "Get List Item.003", "Value"), ("Value.001", "Get List Item.004", "Value"), )),
            "Field to List.002": ("GeometryNodeFieldToList", (192.07, -55.69), "Frame.002", (("Count", "Reroute.032", "Output"), ("Value", "Get List Item.002", "Value"), )),
            "Field to List.003": ("GeometryNodeFieldToList", (3934.32, -794.73), "Frame.004", (("Count", "Reroute.004", "Output"), ("Input", "Switch.001", "Output"), )),
            "Field to List.004": ("GeometryNodeFieldToList", (4286.12, -967.3), "Frame.004", (("Count", "Reroute.004", "Output"), ("Input", "Get List Item.013", "Value"), )),
            "Frame": ("NodeFrame", (30.18, -993.18), "Frame.004", ()),
            "Frame.001": ("NodeFrame", (713.55, -36.04), "Frame.007", ()),
            "Frame.002": ("NodeFrame", (1275.44, -422.51), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (1437.44, -36.04), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-2242.15, 2724.92), None, ()),
            "Frame.005": ("NodeFrame", (673.7, -574.13), "Frame.007", ()),
            "Frame.006": ("NodeFrame", (673.29, -304.7), "Frame.007", ()),
            "Frame.007": ("NodeFrame", (1500.01, -688.73), "Frame.004", ()),
            "Frame.008": ("NodeFrame", (2008.06, 986.86), None, ()),
            "Get List Item": ("GeometryNodeListGetItem", (1570.8, -36.7), "Frame.003", (("Index", "Integer Math.026", "Value"), ("List", "Math.020", "Value"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (1735.22, -32.73), "Frame.002", (("Index", "Integer Math.022", "Value"), ("List", "Math.022", "Value"), )),
            "Get List Item.002": ("GeometryNodeListGetItem", (29.97, -52.11), "Frame.002", (("Index", "Integer Math.005", "Value"), ("List", "Reroute.009", "Output"), )),
            "Get List Item.003": ("GeometryNodeListGetItem", (29.93, -81.49), "Frame.003", (("Index", "Group.011", "Value"), ("List", "Reroute.009", "Output"), )),
            "Get List Item.004": ("GeometryNodeListGetItem", (351.71, -36.57), "Frame.002", (("Index", "Group.006", "Value"), ("List", "Field to List.002", "Value"), )),
            "Get List Item.013": ("GeometryNodeListGetItem", (4097.33, -821.35), "Frame.004", (("Index", "Switch.002", "Output"), ("List", "Field to List.003", "Input"), )),
            "Group Input": ("NodeGroupInput", (-3169.24, 1028.67), None, ()),
            "Group Output": ("NodeGroupOutput", (2766.39, 1063.28), None, (("Output", "Switch", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (154.59, -77.7), "Frame", (("U Count", "Reroute.026", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (29.96, -35.84), "Frame.008", (("Already sorted for pivot", "Reroute.060", "Output"), ("Matrix", "Reroute.029", "Output"), ("Pivot", "Reroute.007", "Output"), ("Size", "Reroute.002", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (633.9, -278.48), "Frame", (("U", "Integer Math.001", "Value"), ("U Count", "Reroute.013", "Output"), ("V", "Group.003", "Index V"), )),
            "Group.007": ("GeometryNodeGroup", (266.9, -418.29), "Frame.007", (("U Count", "Reroute.034", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (801.72, -60.57), "Frame.003", (("Already sorted for pivot", "Reroute.084", "Output"), ("Matrix", "Math.014", "Value"), ("Pivot", "Reroute.015", "Output"), ("Size", "Reroute.005", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (934.46, -38.15), "Frame.002", (("Already sorted for pivot", "Reroute.084", "Output"), ("Matrix", "Math.018", "Value"), ("Pivot", "Reroute.015", "Output"), ("Size", "Reroute.005", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (415.9, -35.77), "Frame", (("U", "Group.003", "Index U"), ("U Count", "Reroute.008", "Output"), ("V", "Group.003", "Index V"), )),
            "Index.002": ("GeometryNodeInputIndex", (251.09, -84.23), "Frame.007", ()),
            "Index.003": ("GeometryNodeInputIndex", (3335.14, -959.95), "Frame.004", ()),
            "Index.008": ("GeometryNodeInputIndex", (357.59, -172.33), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-2861.59, 1084.61), None, (("Value", "Group Input", "Size"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (350.61, -382.54), "Frame", (("Value", "Integer Math.002", "Value"), ("Value#1", "Group.003", "Index U"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (348.52, -347.98), "Frame", (("Value", "Reroute.017", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (489.05, -230.13), "Frame", (("Value", "Reroute.017", "Output"), ("Value#1", "Reroute.023", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (656.11, -215.71), "Frame", (("Value", "Group.011", "Value"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (162.72, -196.55), "Frame.005", (("Value", "Reroute.020", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (342.69, -40.01), "Frame.005", (("Value", "Integer Math.009", "Value"), ("Value#1", "Group.007", "Index V"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (339.43, -176.98), "Frame.005", (("Value", "Integer Math.009", "Value"), ("Value#1", "Group.007", "Index U"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (245.92, -146.57), "Frame.007", (("Value", "Reroute.003", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (79.62, -193.39), "Frame.006", (("Value", "Group.007", "Index U"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (554.33, -98.66), "Frame.005", (("Value", "Integer Math.010", "Value"), ("Value#1", "Reroute.020", "Output"), ("Value#2", "Integer Math.011", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (424.83, -135.86), "Frame.006", (("Value", "Group.007", "Index V"), ("Value#1", "Reroute.020", "Output"), ("Value#2", "Integer Math.017", "Value"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (79.78, -159.53), "Frame.006", (("Value", "Reroute.018", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (249.74, -177.55), "Frame.006", (("Value", "Integer Math.016", "Value"), ("Value#1", "Integer Math.013", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (467.66, -121.53), "Frame.007", (("Value", "Index.002", "Index"), ("Value#1", "Integer Math.012", "Value"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (469.76, -160.51), "Frame.007", (("Value", "Integer Math.018", "Value"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (253.13, -86.25), "Frame.006", (("Value", "Reroute.030", "Output"), ("Value#1", "Integer Math.019", "Value"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (429.76, -86.72), "Frame.006", (("Value", "Reroute.033", "Output"), ("Value#1", "Integer Math.020", "Value"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (589.2, -83.38), "Frame.006", (("Value", "Integer Math.015", "Value"), ("Value#1", "Integer Math.021", "Value"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (30.41, -147.01), "Frame.001", (("Value#1", "Integer Math.019", "Value"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (206.25, -143.63), "Frame.001", (("Value", "Integer Math.023", "Value"), ("Value#1", "Reroute.030", "Output"), )),
            "Integer Math.025": ("FunctionNodeIntegerMath", (368.6, -112.68), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Integer Math.024", "Value"), )),
            "Integer Math.026": ("FunctionNodeIntegerMath", (527.01, -36.15), "Frame.001", (("Value", "Index.008", "Index"), ("Value#1", "Integer Math.025", "Value"), )),
            "Integer Math.027": ("FunctionNodeIntegerMath", (-2861.59, 1052.82), None, (("Value", "Group Input", "Size"), )),
            "Integer Math.029": ("FunctionNodeIntegerMath", (-2601.18, 1143.91), None, (("Value", "Reroute.006", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.030": ("FunctionNodeIntegerMath", (-2861.59, 1022.04), None, (("Value", "Reroute.011", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Math.014": ("ShaderNodeMath", (556.9, -106.37), "Frame.003", (("Value", "Field to List.001", "Value"), ("Value#1", "Field to List.001", "Value.001"), )),
            "Math.018": ("ShaderNodeMath", (718.55, -82.77), "Frame.002", (("Value", "Field to List.001", "Value"), ("Value#1", "Field to List.001", "Value.001"), )),
            "Math.019": ("ShaderNodeMath", (1168.67, -29.92), "Frame.003", (("Value", "Group.009", "Inverted Matrix"), ("Value#1", "Group.010", "Inverted Matrix"), )),
            "Math.020": ("ShaderNodeMath", (1336.44, -30.61), "Frame.003", (("Value", "Math.019", "Value"), )),
            "Math.022": ("ShaderNodeMath", (1483.87, -30.35), "Frame.002", (("Value", "Math.023", "Value"), )),
            "Math.023": ("ShaderNodeMath", (1314.61, -34.47), "Frame.002", (("Value", "Group.009", "Inverted Matrix"), ("Value#1", "Group.010", "Inverted Matrix"), )),
            "Reroute": ("NodeReroute", (35.21, -59.65), "Frame.006", (("Input", "Integer Math.012", "Value"), )),
            "Reroute.001": ("NodeReroute", (289.75, -52.92), "Frame.001", (("Input", "Integer Math.012", "Value"), )),
            "Reroute.002": ("NodeReroute", (1869.87, 1102.05), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.003": ("NodeReroute", (1174.65, -1456.84), "Frame.004", (("Input", "Reroute.014", "Output"), )),
            "Reroute.004": ("NodeReroute", (3880.07, -1017.43), "Frame.004", (("Input", "Reroute.031", "Output"), )),
            "Reroute.005": ("NodeReroute", (1989.29, -340.16), "Frame.004", (("Input", "Reroute.012", "Output"), )),
            "Reroute.006": ("NodeReroute", (-2629.96, 1133.11), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.007": ("NodeReroute", (1927.02, 911.12), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.008": ("NodeReroute", (-2157.09, 1101.56), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.009": ("NodeReroute", (1223.27, -560.12), "Frame.004", (("Input", "Reroute.022", "Output"), )),
            "Reroute.010": ("NodeReroute", (-445.62, 907.57), None, (("Input", "Group Input", "Pivot"), )),
            "Reroute.011": ("NodeReroute", (-2889.24, 1011.31), None, (("Input", "Group Input", "Size"), )),
            "Reroute.012": ("NodeReroute", (537.79, -338.3), "Frame.004", (("Input", "Reroute.026", "Output"), )),
            "Reroute.013": ("NodeReroute", (572.62, -314.44), "Frame", (("Input", "Reroute.017", "Output"), )),
            "Reroute.014": ("NodeReroute", (-1175.71, 1104.88), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.015": ("NodeReroute", (848.31, -183.25), "Frame.002", (("Input", "Reroute.010", "Output"), )),
            "Reroute.016": ("NodeReroute", (-1252.21, 1128.98), None, (("Input", "Reroute.035", "Output"), )),
            "Reroute.017": ("NodeReroute", (270.04, -293.25), "Frame", (("Input", "Reroute.026", "Output"), )),
            "Reroute.018": ("NodeReroute", (43.33, -149.12), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.019": ("NodeReroute", (-2701.09, 1076.59), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.020": ("NodeReroute", (35.21, -188.87), "Frame.005", (("Input", "Reroute.034", "Output"), )),
            "Reroute.022": ("NodeReroute", (-1556.05, 978.04), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.023": ("NodeReroute", (-2033.45, 1043.58), None, (("Input", "Integer Math.027", "Value"), )),
            "Reroute.025": ("NodeReroute", (-2910.34, 1103.77), None, (("Input", "Group Input", "Size"), )),
            "Reroute.026": ("NodeReroute", (35.21, -294.64), "Frame", (("Input", "Reroute.006", "Output"), )),
            "Reroute.027": ("NodeReroute", (-2899.17, 971.62), None, (("Input", "Group Input", "Matrix"), )),
            "Reroute.029": ("NodeReroute", (1954.63, 956.41), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.030": ("NodeReroute", (177.52, -41.06), "Frame.006", (("Input", "Group.007", "Index V"), )),
            "Reroute.031": ("NodeReroute", (1062.72, 994.66), None, (("Input", "Reroute.042", "Output"), )),
            "Reroute.032": ("NodeReroute", (1326.77, -864.96), "Frame.004", (("Input", "Reroute.016", "Output"), )),
            "Reroute.033": ("NodeReroute", (412.4, -62.43), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.034": ("NodeReroute", (35.21, -764.45), "Frame.007", (("Input", "Reroute.003", "Output"), )),
            "Reroute.035": ("NodeReroute", (-2418.79, 1127.36), None, (("Input", "Integer Math.029", "Value"), )),
            "Reroute.036": ("NodeReroute", (-463.56, 951.56), None, (("Input", "Group Input", "Already sorted for pivot"), )),
            "Reroute.042": ("NodeReroute", (-2702.32, 1012.19), None, (("Input", "Integer Math.030", "Value"), )),
            "Reroute.060": ("NodeReroute", (1945.01, 939.72), None, (("Input", "Reroute.036", "Output"), )),
            "Reroute.084": ("NodeReroute", (830.67, -161.22), "Frame.002", (("Input", "Reroute.036", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (2571.16, 1102.57), None, (("False", "Field to List.004", "Input"), ("Switch", "Reroute.023", "Output"), ("True", "Group.004", "Inverted Matrix"), )),
            "Switch.001": ("GeometryNodeSwitch", (3530.91, -321.1), "Frame.004", (("False", "Get List Item", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Get List Item.001", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (3578.11, -882.86), "Frame.004", (("False", "Index.003", "Index"), ("Switch", "Compare.003", "Result"), ("True", "Integer Math.014", "Value"), )),
        }