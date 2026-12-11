from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.Argmax import Argmax
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPInvertMatrixLUGaussianElimination(CustomGeometryGroup):
    _name = "SP - Invert Matrix (LU + Gaussian elimination)"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_invert_matrix_lu_gaussian_elimination_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        size = tree.inputs.integer("Size", 0)
        matrix = tree.inputs.float("Matrix", 0.0, hide_value=True)
        inverted_matrix = tree.outputs.float("Inverted Matrix")

        with g.Frame("Augmented matrix"):
            reroute = g.Reroute(input=size).props(width=19.0)
            integer_math = (reroute.o.output + reroute).props(hide=True)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": integer_math})
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            capture = g.CaptureAttribute.point(geometry=g.Grid(vertices_x=reroute_1, vertices_y=integer_math, size_y=2.0))
            value = capture.items.float(matrix, "Value")
            integer_math_1 = (reroute_1.o.output * integer_math).props(hide=True)
            reroute_2 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
            compare = g.Compare.integer.equal((sp_grid_coordinates.o.index_u - reroute_2).props(hide=True), sp_grid_coordinates.o.index_v)
            integer_math_2 = (g.Index().props(hide=True).o.index - (sp_grid_coordinates.o.index_v * reroute_2).props(hide=True)).props(hide=True)
            compare_1 = (SPGridUVMap(**{"U Count": integer_math, "V Count": reroute_1}).o.uv_map.x < 0.5).props(label="Half")
            switch = compare_1.switch.float(compare, value.output.point.at(integer_math_2))
        reroute_3 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=integer_math_1).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        capture_1 = g.CaptureAttribute.point(geometry=capture.o.geometry)
        value_1 = capture_1.items.float(switch, "Value")
        index_u = capture_1.items.integer(sp_grid_coordinates.o.index_u, "Index U")
        index_v = capture_1.items.integer(sp_grid_coordinates.o.index_v, "Index V")
        repeat_zone = g.RepeatZone(reroute_3)
        geometry = repeat_zone.items.geometry(capture_1.o.geometry, "Geometry")
        augmented_matrix = repeat_zone.items.float(value_1.output, "Augmented Matrix")
        reroute_9 = g.Reroute(input=index_u.output).props(width=19.0)
        reroute_10 = g.Reroute(input=index_v.output).props(width=19.0)
        reroute_11 = g.Reroute(input=geometry.current).props(width=19.0)
        reroute_12 = g.Reroute(input=repeat_zone.iteration).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        with g.Frame("Partial pivoting"):
            index = g.Index()
            reroute_21 = g.Reroute(input=augmented_matrix.current).props(width=19.0)
            reroute_22 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            reroute_23 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            reroute_24 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
            reroute_25 = g.Reroute(input=repeat_zone.iteration).props(width=19.0)
            boolean_math = ((reroute_10 < reroute_25).props(hide=True) | g.Compare.integer.not_equal(reroute_9, reroute_25).props(hide=True)).props(width=100.0, hide=True)
            argmax = Argmax(Geometry=reroute_11, Attribute=abs(boolean_math.switch.float(augmented_matrix.current)).props(hide=True), **{"Point Count": reroute_4})
            with g.Frame("Row index"):
                reroute_26 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
                integer_math_3 = (reroute_26.o.output + reroute_26).props(label="*2", hide=True)
                integer_math_4 = g.IntegerMath.divide((argmax.o.argmax - reroute_12).props(hide=True), integer_math_3).props(hide=True)
            integer_math_5 = ((reroute_13.o.output - integer_math_4).props(hide=True) * integer_math_3).props(hide=True)
            evaluate_at_index = reroute_22.o.output.point.at((index.o.index - integer_math_5).props(hide=True)).props(hide=True)
            evaluate_at_index_1 = reroute_22.o.output.point.at((index.o.index + integer_math_5).props(hide=True)).props(hide=True)
            reroute_27 = g.Reroute(input=integer_math_4.o.value).props(width=19.0)
            switch_1 = g.Compare.integer.equal(reroute_27, reroute_24).props(hide=True).o.result.switch.float(reroute_23, evaluate_at_index_1).props(hide=True)
            switch_2 = g.Compare.integer.equal(reroute_24, reroute_15).props(hide=True).o.result.switch.float(switch_1, evaluate_at_index).props(hide=True)
            switch_3 = g.Compare.integer.not_equal(reroute_16, reroute_27).props(hide=True).o.result.switch.float(reroute_23, switch_2)
        reroute_28 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        reroute_30 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
        reroute_31 = g.Reroute(input=reroute_28.o.output).props(width=19.0)
        reroute_32 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        _integer_math_6 = (reroute_32.o.output + 1).props(hide=True)
        reroute_33 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
        boolean_math_1 = (g.Compare.integer.not_equal(reroute_33, reroute_30).props(label="k != i", hide=True).o.result & (reroute_31 >= reroute_33).props(hide=True)).props(hide=True)
        reroute_34 = g.Reroute(input=switch_3).props(width=19.0)
        with g.Frame("M[k,k]"):
            reroute_35 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            boolean_math_2 = g.Compare.integer.equal(reroute_20, reroute_35).props(label="Row").o.result & g.Compare.integer.equal(reroute_28, reroute_35).props(label="Col")
            evaluate_at_index_2 = reroute_34.o.output.point.at(g.IntegerMath.multiply(boolean_math_2, g.Index()).o.value.point.total())
        with g.Frame("make the diagonal 1"):
            switch_4 = g.Compare.integer.equal(reroute_17, reroute_29).o.result.switch.float(reroute_34, reroute_34.o.output / evaluate_at_index_2)
        capture_2 = g.CaptureAttribute.point(geometry=reroute_11)
        value_2 = capture_2.items.float(switch_4, "Value")
        reroute_36 = g.Reroute(input=value_2.output).props(width=19.0)
        with g.Frame("M[i,k] Factor"):
            reroute_37 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
            with g.Frame():
                integer_math_7 = (reroute_37.o.output + ((reroute_8.o.output * 2).props(label="*2", hide=True) * reroute_30).props(hide=True)).props(hide=True)
            switch_5 = g.Compare.integer.equal(reroute_31, reroute_37).o.result.switch.float(true=reroute_36).props(hide=True)
            evaluate_at_index_3 = switch_5.point.at(integer_math_7).props(width=141.51, hide=True)
        reroute_38 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
        with g.Frame("k row"):
            integer_math_8 = (reroute_31.o.output + ((reroute_8.o.output * 2).props(label="*2", hide=True) * reroute_19).props(hide=True)).props(hide=True)
            evaluate_at_index_4 = reroute_38.o.output.point.at(integer_math_8).props(hide=True)
        reroute_39 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
        math_1 = (reroute_39.o.output - (evaluate_at_index_4 * evaluate_at_index_3).props(hide=True)).props(hide=True)
        capture_3 = g.CaptureAttribute.point(geometry=capture_2.o.geometry)
        value_3 = capture_3.items.float(boolean_math_1.switch.float(reroute_39, math_1), "Value")
        capture_3.o.geometry >> geometry.next
        value_3.output >> augmented_matrix.next
        with g.Frame():
            reroute_40 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            integer_math_9 = (SPGridCoordinates(**{"U Count": reroute_40}, Index=g.Index()).o.index_v + 1).props(hide=True)
            (
                geometry.result
                >> g.SampleIndex.point.float(value=augmented_matrix.result, index=(g.Index().o.index + (integer_math_9 * reroute_40).props(hide=True)).props(hide=True))
                >> inverted_matrix
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (634.6, -103.75), "Frame.003", (("Value", "Integer Math.018", "Value"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (282.04, -98.89), "Frame.003", (("Boolean", "Compare.007", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (242.73, -60.21), "Frame.002", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (189.45, -201.98), None, (("Boolean", "Compare.015", "Result"), ("Boolean#1", "Compare.018", "Result"), )),
            "Capture Attribute.006": ("GeometryNodeCaptureAttribute", (-4552.09, 303.91), None, (("Geometry", "Capture Attribute.009", "Geometry"), ("Index U", "Group", "Index U"), ("Index V", "Group", "Index V"), ("Value", "Switch", "Output"), )),
            "Capture Attribute.007": ("GeometryNodeCaptureAttribute", (586.87, 348.84), None, (("Geometry", "Capture Attribute.008", "Geometry"), ("Value", "Switch.007", "Output"), )),
            "Capture Attribute.008": ("GeometryNodeCaptureAttribute", (-908.76, 435.24), None, (("Geometry", "Reroute.015", "Output"), ("Value", "Switch.005", "Output"), )),
            "Capture Attribute.009": ("GeometryNodeCaptureAttribute", (498.93, -35.83), "Frame", (("Geometry", "Grid", "Mesh"), ("Value", "Group Input", "Matrix"), )),
            "Compare": ("FunctionNodeCompare", (895.05, -132.86), "Frame", (("A", "Separate XYZ", "X"), )),
            "Compare.001": ("FunctionNodeCompare", (896.83, -290.04), "Frame", (("A", "Integer Math", "Value"), ("B", "Group", "Index V"), )),
            "Compare.002": ("FunctionNodeCompare", (78.68, -40.08), "Frame.002", (("A", "Reroute.014", "Output"), ("B", "Reroute.031", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (1874.16, -54.62), "Frame.002", (("A", "Reroute.010", "Output"), ("B", "Reroute.012", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (1689.12, -222.86), "Frame.002", (("A", "Reroute.003", "Output"), ("B", "Reroute.018", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (1692.17, -140.96), "Frame.002", (("A", "Reroute.012", "Output"), ("B", "Reroute.003", "Output"), )),
            "Compare.006": ("FunctionNodeCompare", (80.36, -83.2), "Frame.002", (("A", "Reroute.011", "Output"), ("B", "Reroute.031", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (76.31, -36.24), "Frame.003", (("A", "Reroute.028", "Output"), ("B", "Reroute.013", "Output"), )),
            "Compare.008": ("FunctionNodeCompare", (80.23, -201.02), "Frame.003", (("A", "Reroute.029", "Output"), ("B", "Reroute.013", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (29.92, -36.19), "Frame.008", (("A", "Reroute.021", "Output"), ("B", "Reroute.030", "Output"), )),
            "Compare.015": ("FunctionNodeCompare", (4.19, -178.53), None, (("A", "Reroute.023", "Output"), ("B", "Reroute.032", "Output"), )),
            "Compare.016": ("FunctionNodeCompare", (83.33, -35.85), "Frame.009", (("A", "Reroute.039", "Output"), ("B", "Reroute.041", "Output"), )),
            "Compare.018": ("FunctionNodeCompare", (4.86, -224.08), None, (("A", "Reroute.039", "Output"), ("B", "Reroute.023", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (893.57, -451.49), "Frame", (("Index", "Integer Math.022", "Value"), ("Value", "Capture Attribute.009", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1692.06, -172.94), "Frame.002", (("Index", "Integer Math.007", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (1690.7, -255.53), "Frame.002", (("Index", "Integer Math.006", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (825.29, -112.98), "Frame.003", (("Index", "Accumulate Field", "Total"), ("Value", "Reroute.006", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (430.02, -99.3), "Frame.009", (("Index", "Integer Math.013", "Value"), ("Value", "Switch.006", "Output"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (361.91, -70.51), "Frame.007", (("Index", "Integer Math.011", "Value"), ("Value", "Reroute.037", "Output"), )),
            "Frame": ("NodeFrame", (-5919.41, 326.68), None, ()),
            "Frame.001": ("NodeFrame", (607.97, -94.76), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (-3772.38, 169.24), None, ()),
            "Frame.003": ("NodeFrame", (-2456.48, -242.96), None, ()),
            "Frame.006": ("NodeFrame", (1057.76, 526.24), None, ()),
            "Frame.007": ("NodeFrame", (-671.29, 25.76), None, ()),
            "Frame.008": ("NodeFrame", (-1435.24, 260.51), None, ()),
            "Frame.009": ("NodeFrame", (-719.47, -246.14), None, ()),
            "Frame.010": ("NodeFrame", (30.18, -228.42), "Frame.009", ()),
            "Grid": ("GeometryNodeMeshGrid", (302.06, -37.78), "Frame", (("Vertices X", "Reroute.033", "Output"), ("Vertices Y", "Integer Math.020", "Value"), )),
            "Group": ("GeometryNodeGroup", (303.99, -214.87), "Frame", (("U Count", "Integer Math.020", "Value"), )),
            "Group Input": ("NodeGroupInput", (-6111.23, 146.38), None, ()),
            "Group Output": ("NodeGroupOutput", (2024.22, 510.53), None, (("Inverted Matrix", "Sample Index", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (264.89, -749.17), "Frame", (("U Count", "Integer Math.020", "Value"), ("V Count", "Reroute.033", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (202.94, -163.2), "Frame.006", (("Index", "Index.009", "Index"), ("U Count", "Reroute.038", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (421.39, -150.48), "Frame.002", (("Attribute", "Math.016", "Value"), ("Geometry", "Reroute.015", "Output"), ("Point Count", "Reroute.009", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (1237.15, -130.31), "Frame.002", ()),
            "Index.004": ("GeometryNodeInputIndex", (275.73, -234.06), "Frame.003", ()),
            "Index.008": ("GeometryNodeInputIndex", (566.22, -499.69), "Frame", ()),
            "Index.009": ("GeometryNodeInputIndex", (30.29, -369.79), "Frame.006", ()),
            "Index.011": ("GeometryNodeInputIndex", (381.88, -152.17), "Frame.006", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (710.88, -304.78), "Frame", (("Value", "Group", "Index U"), ("Value#1", "Reroute.036", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (51.61, -39.98), "Frame.001", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.004", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (34.08, -123.07), "Frame.001", (("Value", "Group.004", "Argmax"), ("Value#1", "Reroute.017", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1042.42, -155.43), "Frame.002", (("Value", "Reroute.016", "Output"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (222.91, -122.23), "Frame.001", (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (1432.98, -193.68), "Frame.002", (("Value", "Index.003", "Index"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (1436.24, -155.81), "Frame.002", (("Value", "Index.003", "Index"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1227.38, -214.69), "Frame.002", (("Value", "Integer Math.004", "Value"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (30.37, -71.92), "Frame.010", (("Value", "Reroute.045", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (29.95, -45.74), "Frame.007", (("Value", "Reroute.045", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (195.27, -78.58), "Frame.007", (("Value", "Reroute.039", "Output"), ("Value#1", "Integer Math.012", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (196.48, -39.92), "Frame.007", (("Value", "Integer Math.010", "Value"), ("Value#1", "Reroute.025", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (217.68, -73.07), "Frame.010", (("Value", "Reroute.041", "Output"), ("Value#1", "Integer Math.014", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (218.88, -34.41), "Frame.010", (("Value", "Integer Math.009", "Value"), ("Value#1", "Reroute.032", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (380.38, -217.14), "Frame.006", (("Value", "Group.003", "Index V"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (378.18, -258.32), "Frame.006", (("Value", "Integer Math.015", "Value"), ("Value#1", "Reroute.038", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (556.79, -232.79), "Frame.006", (("Value", "Index.011", "Index"), ("Value#1", "Integer Math.016", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (457.4, -130.68), "Frame.003", (("Value", "Boolean Math", "Boolean"), ("Value#1", "Index.004", "Index"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (587.76, 197.01), None, (("Value", "Reroute.040", "Output"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (64.26, -165.61), "Frame", (("Value", "Reroute", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (568.8, -567.01), "Frame", (("Value", "Group", "Index V"), ("Value#1", "Reroute.036", "Output"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (733.0, -557.05), "Frame", (("Value", "Index.008", "Index"), ("Value#1", "Integer Math.021", "Value"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (338.24, -614.73), "Frame", (("Value", "Reroute.033", "Output"), ("Value#1", "Integer Math.020", "Value"), )),
            "Math.004": ("ShaderNodeMath", (34.84, -223.5), "Frame.008", (("Value", "Reroute.006", "Output"), ("Value#1", "Evaluate at Index.003", "Value"), )),
            "Math.016": ("ShaderNodeMath", (244.05, -245.61), "Frame.002", (("Value", "Switch.001", "Output"), )),
            "Math.022": ("ShaderNodeMath", (-57.84, -276.41), None, (("Value", "Evaluate at Index.006", "Value"), ("Value#1", "Evaluate at Index.005", "Value"), )),
            "Math.025": ("ShaderNodeMath", (109.17, -273.86), None, (("Value", "Reroute.044", "Output"), ("Value#1", "Math.022", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-4238.9, 390.67), None, (("Augmented Matrix", "Capture Attribute.006", "Value"), ("Geometry", "Capture Attribute.006", "Geometry"), ("Iterations", "Reroute.019", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (839.92, 367.92), None, (("Augmented Matrix", "Capture Attribute.007", "Value"), ("Geometry", "Capture Attribute.007", "Geometry"), )),
            "Reroute": ("NodeReroute", (35.21, -146.47), "Frame", (("Input", "Group Input", "Size"), )),
            "Reroute.002": ("NodeReroute", (1637.82, -213.73), "Frame.002", (("Input", "Reroute.005", "Output"), )),
            "Reroute.003": ("NodeReroute", (1647.66, -182.65), "Frame.002", (("Input", "Reroute.028", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -41.91), "Frame.001", (("Input", "Reroute.048", "Output"), )),
            "Reroute.005": ("NodeReroute", (1631.02, -108.53), "Frame.002", (("Input", "Repeat Input", "Augmented Matrix"), )),
            "Reroute.006": ("NodeReroute", (-1525.74, 56.37), None, (("Input", "Switch.004", "Output"), )),
            "Reroute.007": ("NodeReroute", (1845.4, -109.6), "Frame.002", (("Input", "Reroute.005", "Output"), )),
            "Reroute.008": ("NodeReroute", (-620.97, 102.84), None, (("Input", "Capture Attribute.008", "Value"), )),
            "Reroute.009": ("NodeReroute", (-3681.51, -294.68), None, (("Input", "Integer Math.023", "Value"), )),
            "Reroute.010": ("NodeReroute", (-1952.84, 293.18), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.011": ("NodeReroute", (-3842.59, -193.1), None, (("Input", "Capture Attribute.006", "Index U"), )),
            "Reroute.012": ("NodeReroute", (1688.64, -67.88), "Frame.002", (("Input", "Integer Math.005", "Value"), )),
            "Reroute.013": ("NodeReroute", (35.21, -231.47), "Frame.003", (("Input", "Reroute.020", "Output"), )),
            "Reroute.014": ("NodeReroute", (-3900.38, -176.43), None, (("Input", "Capture Attribute.006", "Index V"), )),
            "Reroute.015": ("NodeReroute", (-3518.27, 359.79), None, (("Input", "Repeat Input", "Geometry"), )),
            "Reroute.016": ("NodeReroute", (-2787.93, 293.18), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.017": ("NodeReroute", (-3317.09, 293.18), None, (("Input", "Repeat Input", "Iteration"), )),
            "Reroute.018": ("NodeReroute", (-2168.32, 293.18), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.019": ("NodeReroute", (-4314.29, 482.18), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.020": ("NodeReroute", (-2495.89, 294.21), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.021": ("NodeReroute", (-1426.49, 293.18), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.022": ("NodeReroute", (-702.81, 289.44), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.023": ("NodeReroute", (-49.96, -212.59), None, (("Input", "Reroute.040", "Output"), )),
            "Reroute.024": ("NodeReroute", (-759.02, 487.22), None, (("Input", "Reroute.048", "Output"), )),
            "Reroute.025": ("NodeReroute", (-497.96, 240.11), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.026": ("NodeReroute", (-5430.19, 482.18), None, (("Input", "Reroute", "Output"), )),
            "Reroute.028": ("NodeReroute", (-2397.91, -187.14), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.029": ("NodeReroute", (-2405.1, -217.19), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.030": ("NodeReroute", (-1515.22, -185.32), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.031": ("NodeReroute", (35.21, -48.98), "Frame.002", (("Input", "Repeat Input", "Iteration"), )),
            "Reroute.032": ("NodeReroute", (-728.68, -207.16), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.033": ("NodeReroute", (177.29, -144.1), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.034": ("NodeReroute", (167.23, -471.73), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.035": ("NodeReroute", (968.29, 478.6), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.036": ("NodeReroute", (505.29, -475.84), "Frame", (("Input", "Reroute.034", "Output"), )),
            "Reroute.037": ("NodeReroute", (-317.33, 96.94), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.038": ("NodeReroute", (124.09, -315.2), "Frame.006", (("Input", "Reroute.035", "Output"), )),
            "Reroute.039": ("NodeReroute", (-729.38, -229.46), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.040": ("NodeReroute", (-108.67, 188.43), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.041": ("NodeReroute", (48.38, -204.91), "Frame.009", (("Input", "Reroute.022", "Output"), )),
            "Reroute.044": ("NodeReroute", (-9.89, 92.59), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.045": ("NodeReroute", (-765.33, -340.59), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.048": ("NodeReroute", (-3382.11, 478.59), None, (("Input", "Reroute.019", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (717.81, -29.96), "Frame.006", (("Geometry", "Repeat Output", "Geometry"), ("Index", "Integer Math.017", "Value"), ("Value", "Repeat Output", "Augmented Matrix"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (648.27, -758.13), "Frame", (("Vector", "Group.001", "UV Map"), )),
            "Switch": ("GeometryNodeSwitch", (1150.74, -201.53), "Frame", (("False", "Compare.001", "Result"), ("Switch", "Compare", "Result"), ("True", "Evaluate at Index", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (66.66, -141.46), "Frame.002", (("False", "Repeat Input", "Augmented Matrix"), ("Switch", "Boolean Math.002", "Boolean"), )),
            "Switch.002": ("GeometryNodeSwitch", (1873.46, -163.99), "Frame.002", (("False", "Reroute.007", "Output"), ("Switch", "Compare.005", "Result"), ("True", "Evaluate at Index.001", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (1876.04, -211.86), "Frame.002", (("False", "Switch.002", "Output"), ("Switch", "Compare.004", "Result"), ("True", "Evaluate at Index.002", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (2054.69, -36.18), "Frame.002", (("False", "Reroute.007", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Switch.003", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (232.35, -88.23), "Frame.008", (("False", "Reroute.006", "Output"), ("Switch", "Compare.009", "Result"), ("True", "Math.004", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (258.69, -89.94), "Frame.009", (("Switch", "Compare.016", "Result"), ("True", "Reroute.008", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (356.47, -123.35), None, (("False", "Reroute.044", "Output"), ("Switch", "Boolean Math.006", "Boolean"), ("True", "Math.025", "Value"), )),
        }