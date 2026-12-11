from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInvertMatrixLUGaussianElimination import SPInvertMatrixLUGaussianElimination
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPInvertCentrosymmetricMatrix(CustomGeometryGroup):
    _name = "SP - Invert Centrosymmetric Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_invert_centrosymmetric_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        size = tree.inputs.integer("Size", 4)
        matrix = tree.inputs.float("Matrix", 0.0, hide_value=True)
        output = tree.outputs.float("Output")

        reroute = g.Reroute(input=size).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        with g.Frame("Even").props(color=(0.1803, 0.1803, 0.1803)):
            reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            integer_math = g.IntegerMath.divide(reroute_3, 2)
            integer_math_1 = ((g.Index().o.index // integer_math).props(hide=True) % 2).props(hide=True)
            reroute_4 = g.Reroute(input=g.Points(reroute_2.o.output * reroute_2).props(hide=True).o.points).props(width=19.0)
            reroute_5 = g.Reroute(input=matrix).props(width=19.0)
            reroute_6 = g.Reroute(input=size.divide_round(2)).props(width=19.0)
            reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_8}, Index=g.Index())
            integer_math_2 = ((reroute_8.o.output - 1).props(hide=True) - sp_grid_coordinates.o.index_u).props(hide=True)
            integer_math_3 = (sp_grid_coordinates.o.index_u + (reroute_3.o.output * sp_grid_coordinates.o.index_v).props(hide=True)).props(hide=True)
            reroute_9 = g.Reroute(input=g.Points(reroute_7.o.output * reroute_7).props(hide=True).o.points).props(width=19.0)
            reroute_10 = g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": reroute_11}, Index=g.Index())
            with g.Frame("Rotated half index"):
                reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
                integer_math_4 = (reroute_12.o.output - 1).props(hide=True)
                integer_math_5 = (integer_math_4 - sp_grid_coordinates_1.o.index_v).props(hide=True).mul_add(reroute_12, (integer_math_4 - sp_grid_coordinates_1.o.index_u).props(hide=True)).props(hide=True)
            reroute_13 = g.Reroute(input=sp_grid_coordinates_1.o.index_v).props(width=19.0)
            with g.Frame("1st qarter index"):
                reroute_14 = g.Reroute(input=integer_math.o.value).props(width=19.0)
                integer_math_6 = (reroute_14.o.output * ((1 - integer_math_1).props(hide=True) * reroute_13).props(hide=True)).props(hide=True)
                integer_math_7 = g.Index().o.index - integer_math_6
            with g.Frame("2nd quarter index"):
                reroute_15 = g.Reroute(input=integer_math.o.value).props(width=19.0)
                reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
                reroute_17 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
                integer_math_8 = ((reroute_16.o.output - 1).props(hide=True) - (sp_grid_coordinates_1.o.index_u - reroute_16).props(hide=True)).props(hide=True)
                integer_math_9 = (reroute_17.o.output * (reroute_13.o.output * integer_math_1).props(hide=True)).props(hide=True)
                integer_math_10 = (sp_grid_coordinates_1.o.index_v.mul_add(reroute_12, integer_math_8).props(hide=True) - integer_math_9).props(hide=True)
            reroute_18 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            integer_math_11 = ((sp_grid_coordinates.o.index_v * reroute_18).props(hide=True) + integer_math_2).props(hide=True)
            sample_index = g.SampleIndex.point.float(reroute_4, reroute_5, integer_math_3).props(label="A")
            sample_index_1 = g.SampleIndex.point.float(reroute_4, reroute_5, (integer_math_3 + reroute_18).props(hide=True)).props(label="BJ")
            evaluate_at_index = sample_index_1.o.value.point.at(integer_math_11).props(label="B")
            sp_invert_matrix_lu_gaussian_elimination = SPInvertMatrixLUGaussianElimination(Size=reroute_10, Matrix=(sample_index.o.value + evaluate_at_index).props(label="A+B")).props(width=313.13)
            sp_invert_matrix_lu_gaussian_elimination_1 = SPInvertMatrixLUGaussianElimination(Size=reroute_10, Matrix=(sample_index.o.value - evaluate_at_index).props(label="A-B")).props(width=313.13)
            math_1 = sp_invert_matrix_lu_gaussian_elimination.o.inverted_matrix + sp_invert_matrix_lu_gaussian_elimination_1
            math_2 = sp_invert_matrix_lu_gaussian_elimination.o.inverted_matrix - sp_invert_matrix_lu_gaussian_elimination_1
            sample_index_2 = g.SampleIndex.point.float(reroute_9, (math_1 / 2.0).props(label="C"), integer_math_7).props(label="C")
            sample_index_3 = g.SampleIndex.point.float(reroute_9, (math_2 / 2.0).props(label="D"), integer_math_10).props(label="DJ")
            switch = (sp_grid_coordinates_1.o.index_u >= reroute_14).switch.float(sample_index_2, sample_index_3)
            sample_index_4 = g.SampleIndex.point.float(reroute_4, switch, (reroute_13 >= reroute_17).switch.integer(g.Index(), integer_math_5)).props(hide=True)
        sp_invert_matrix_lu_gaussian_elimination_2 = SPInvertMatrixLUGaussianElimination(Size=reroute_1, Matrix=reroute_5).props(width=313.13)
        with g.Frame("Odd (TODO)").props(color=(0.1803, 0.1803, 0.1803)):
            _sp_invert_matrix_lu_gaussian_elimination_3 = SPInvertMatrixLUGaussianElimination(Size=reroute_1, Matrix=reroute_5).props(width=313.13)
        switch_1 = g.Switch.float(reroute_1.o.output % 2, sample_index_4, sp_invert_matrix_lu_gaussian_elimination_2).props(label="Even/Odd")

        switch_1 >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (3673.59, -605.92), "Frame.004", (("A", "Group.007", "Index U"), ("B", "Reroute.001", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (3684.05, -966.69), "Frame.004", (("A", "Reroute.030", "Output"), ("B", "Reroute.033", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (234.96, -58.42), "Frame.002", (("Index", "Integer Math.004", "Value"), ("Value", "Sample Index.004", "Value"), )),
            "Frame.001": ("NodeFrame", (2710.59, -767.65), "Frame.004", ()),
            "Frame.002": ("NodeFrame", (1637.47, -414.04), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (1636.94, -117.56), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-2225.65, 2746.62), None, ()),
            "Frame.005": ("NodeFrame", (2641.69, -1305.74), "Frame.004", ()),
            "Frame.006": ("NodeFrame", (2647.86, -1054.81), "Frame.004", ()),
            "Frame.007": ("NodeFrame", (-453.18, 321.92), None, ()),
            "Group Input": ("NodeGroupInput", (-2882.0, 1022.72), None, ()),
            "Group Output": ("NodeGroupOutput", (2841.13, 1090.9), None, (("Output", "Switch", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (375.98, -727.4), "Frame.004", (("Index", "Index.005", "Index"), ("U Count", "Reroute.017", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (1782.27, 394.48), None, (("Matrix", "Reroute.026", "Output"), ("Size", "Reroute.008", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (651.81, -82.86), "Frame.003", (("Matrix", "Math.014", "Value"), ("Size", "Reroute.029", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (660.13, -75.11), "Frame.002", (("Matrix", "Math.018", "Value"), ("Size", "Reroute.029", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (2205.34, -1149.83), "Frame.004", (("Index", "Index.009", "Index"), ("U Count", "Reroute.034", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (30.0, -36.12), "Frame.007", (("Matrix", "Reroute.026", "Output"), ("Size", "Reroute.008", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (1917.14, -815.76), "Frame.004", ()),
            "Index.003": ("GeometryNodeInputIndex", (3886.9, -774.71), "Frame.004", ()),
            "Index.005": ("GeometryNodeInputIndex", (159.65, -914.97), "Frame.004", ()),
            "Index.008": ("GeometryNodeInputIndex", (357.47, -172.26), "Frame.001", ()),
            "Index.009": ("GeometryNodeInputIndex", (2203.84, -1386.58), "Frame.004", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (30.29, -609.6), "Frame.004", (("Value", "Group Input", "Size"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (631.27, -892.67), "Frame.004", (("Value", "Integer Math.002", "Value"), ("Value#1", "Group.003", "Index U"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (378.27, -980.33), "Frame.004", (("Value", "Reroute.017", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1248.5, -737.61), "Frame.004", (("Value", "Group.003", "Index V"), ("Value#1", "Reroute.036", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1506.6, -745.62), "Frame.004", (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (1251.08, -622.29), "Frame.004", (("Value", "Integer Math.007", "Value"), ("Value#1", "Reroute.036", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (977.36, -404.45), "Frame.004", (("Value", "Reroute.002", "Output"), ("Value#1", "Group.003", "Index V"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (1193.62, -394.6), "Frame.004", (("Value", "Group.003", "Index U"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (2021.87, 1095.46), None, (("Value", "Reroute.008", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (162.72, -196.47), "Frame.005", (("Value", "Reroute.020", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (342.69, -39.94), "Frame.005", (("Value", "Integer Math.009", "Value"), ("Value#1", "Group.007", "Index V"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (339.43, -176.9), "Frame.005", (("Value", "Integer Math.009", "Value"), ("Value#1", "Group.007", "Index U"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (1911.97, -878.1), "Frame.004", (("Value", "Reroute.002", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (79.62, -174.81), "Frame.006", (("Value", "Group.007", "Index U"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (554.33, -98.58), "Frame.005", (("Value", "Integer Math.010", "Value"), ("Value#1", "Reroute.020", "Output"), ("Value#2", "Integer Math.011", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (424.83, -117.27), "Frame.006", (("Value", "Group.007", "Index V"), ("Value#1", "Reroute.020", "Output"), ("Value#2", "Integer Math.017", "Value"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (79.78, -140.94), "Frame.006", (("Value", "Reroute.018", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (249.74, -158.97), "Frame.006", (("Value", "Integer Math.016", "Value"), ("Value#1", "Integer Math.013", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (2141.42, -814.54), "Frame.004", (("Value", "Index.002", "Index"), ("Value#1", "Integer Math.012", "Value"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (2143.52, -853.53), "Frame.004", (("Value", "Integer Math.018", "Value"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (253.13, -67.66), "Frame.006", (("Value", "Reroute.030", "Output"), ("Value#1", "Integer Math.019", "Value"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (429.76, -68.14), "Frame.006", (("Value", "Reroute.033", "Output"), ("Value#1", "Integer Math.020", "Value"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (589.2, -64.8), "Frame.006", (("Value", "Integer Math.015", "Value"), ("Value#1", "Integer Math.021", "Value"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (30.29, -146.93), "Frame.001", (("Value#1", "Integer Math.019", "Value"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (206.14, -143.55), "Frame.001", (("Value", "Integer Math.023", "Value"), ("Value#1", "Reroute.030", "Output"), )),
            "Integer Math.025": ("FunctionNodeIntegerMath", (368.48, -112.6), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Integer Math.024", "Value"), )),
            "Integer Math.026": ("FunctionNodeIntegerMath", (526.89, -36.07), "Frame.001", (("Value", "Index.008", "Index"), ("Value#1", "Integer Math.025", "Value"), )),
            "Integer Math.027": ("FunctionNodeIntegerMath", (481.58, -497.87), "Frame.004", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Integer Math.028": ("FunctionNodeIntegerMath", (321.25, -36.28), "Frame.004", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.014": ("ShaderNodeMath", (263.82, -66.9), "Frame.003", (("Value", "Sample Index.003", "Value"), ("Value#1", "Evaluate at Index.002", "Value"), )),
            "Math.018": ("ShaderNodeMath", (436.49, -57.4), "Frame.002", (("Value", "Sample Index.003", "Value"), ("Value#1", "Evaluate at Index.002", "Value"), )),
            "Math.019": ("ShaderNodeMath", (1056.82, -65.29), "Frame.003", (("Value", "Group.005", "Inverted Matrix"), ("Value#1", "Group.006", "Inverted Matrix"), )),
            "Math.020": ("ShaderNodeMath", (1258.99, -65.29), "Frame.003", (("Value", "Math.019", "Value"), )),
            "Math.021": ("ShaderNodeMath", (1061.25, -57.4), "Frame.002", (("Value", "Group.005", "Inverted Matrix"), ("Value#1", "Group.006", "Inverted Matrix"), )),
            "Math.022": ("ShaderNodeMath", (1267.31, -57.4), "Frame.002", (("Value", "Math.021", "Value"), )),
            "Points": ("GeometryNodePoints", (637.16, -535.41), "Frame.004", (("Count", "Integer Math.027", "Value"), )),
            "Points.001": ("GeometryNodePoints", (476.83, -73.82), "Frame.004", (("Count", "Integer Math.028", "Value"), )),
            "Reroute": ("NodeReroute", (35.21, -41.06), "Frame.006", (("Input", "Integer Math.012", "Value"), )),
            "Reroute.001": ("NodeReroute", (289.63, -52.84), "Frame.001", (("Input", "Integer Math.012", "Value"), )),
            "Reroute.002": ("NodeReroute", (719.95, -1418.67), "Frame.004", (("Input", "Reroute.008", "Output"), )),
            "Reroute.003": ("NodeReroute", (443.62, -593.1), "Frame.004", (("Input", "Reroute.031", "Output"), )),
            "Reroute.004": ("NodeReroute", (283.28, -131.51), "Frame.004", (("Input", "Reroute.007", "Output"), )),
            "Reroute.007": ("NodeReroute", (-2202.1, 991.17), None, (("Input", "Group Input", "Size"), )),
            "Reroute.008": ("NodeReroute", (-1636.85, 998.4), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.017": ("NodeReroute", (335.05, -898.56), "Frame.004", (("Input", "Reroute.031", "Output"), )),
            "Reroute.018": ("NodeReroute", (43.33, -130.54), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.020": ("NodeReroute", (35.21, -188.79), "Frame.005", (("Input", "Reroute.034", "Output"), )),
            "Reroute.025": ("NodeReroute", (1263.35, -76.28), "Frame.004", (("Input", "Points.001", "Points"), )),
            "Reroute.026": ("NodeReroute", (1256.27, -98.54), "Frame.004", (("Input", "Group Input", "Matrix"), )),
            "Reroute.027": ("NodeReroute", (2960.24, -372.87), "Frame.004", (("Input", "Points", "Points"), )),
            "Reroute.029": ("NodeReroute", (557.53, -113.38), "Frame.003", (("Input", "Reroute.032", "Output"), )),
            "Reroute.030": ("NodeReroute", (2786.94, -1075.1), "Frame.004", (("Input", "Group.007", "Index V"), )),
            "Reroute.031": ("NodeReroute", (253.2, -648.22), "Frame.004", (("Input", "Integer Math", "Value"), )),
            "Reroute.032": ("NodeReroute", (578.24, -137.42), "Frame.004", (("Input", "Reroute.031", "Output"), )),
            "Reroute.033": ("NodeReroute", (412.4, -43.84), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.034": ("NodeReroute", (2015.65, -1449.44), "Frame.004", (("Input", "Reroute.002", "Output"), )),
            "Reroute.036": ("NodeReroute", (1096.48, -642.22), "Frame.004", (("Input", "Reroute.031", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (4475.85, -65.4), "Frame.004", (("Geometry", "Reroute.025", "Output"), ("Index", "Switch.002", "Output"), ("Value", "Switch.001", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (30.08, -30.35), "Frame.003", (("Geometry", "Reroute.025", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Reroute.026", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (29.98, -30.14), "Frame.002", (("Geometry", "Reroute.025", "Output"), ("Index", "Integer Math.005", "Value"), ("Value", "Reroute.026", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (1463.32, -38.27), "Frame.003", (("Geometry", "Reroute.027", "Output"), ("Index", "Integer Math.026", "Value"), ("Value", "Math.020", "Value"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (1471.2, -30.14), "Frame.002", (("Geometry", "Reroute.027", "Output"), ("Index", "Integer Math.022", "Value"), ("Value", "Math.022", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (2648.63, 1091.53), None, (("False", "Sample Index.001", "Value"), ("Switch", "Integer Math.008", "Value"), ("True", "Group.004", "Inverted Matrix"), )),
            "Switch.001": ("GeometryNodeSwitch", (4084.09, -243.54), "Frame.004", (("False", "Sample Index.007", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Sample Index.008", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (4096.62, -738.0), "Frame.004", (("False", "Index.003", "Index"), ("Switch", "Compare.003", "Result"), ("True", "Integer Math.014", "Value"), )),
        }