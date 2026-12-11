from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPMatrixMultiplication(CustomGeometryGroup):
    _name = "SP - Matrix Multiplication"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_matrix_multiplication", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        l = tree.inputs.integer("l", 0, structure_type="SINGLE", force_non_field=True)
        m = tree.inputs.integer("m", 0, structure_type="SINGLE", force_non_field=True)
        n = tree.inputs.integer("n", 0, structure_type="SINGLE", force_non_field=True)
        matrix_m_n = tree.inputs.float("Matrix m*n", 0.0, hide_value=True)
        matrix_n_l = tree.inputs.float("Matrix n*l", 0.0, hide_value=True)
        sample_index = tree.inputs.boolean("Sample Index", True, structure_type="SINGLE", force_non_field=True)
        m_1 = tree.outputs.integer("m")
        l_1 = tree.outputs.integer("l")
        matrix_m_l = tree.outputs.float("Matrix m*l")

        reroute = g.Reroute(input=matrix_m_n).props(label="A", width=19.0)
        reroute_1 = g.Reroute(input=matrix_n_l).props(label="B", width=19.0)
        reroute_2 = g.Reroute(input=l).props(label="l", width=19.0)
        reroute_3 = g.Reroute(input=m).props(label="m", width=19.0)
        reroute_4 = g.Reroute(input=(reroute_2.o.output * reroute_3).props(label="res size")).props(label="m*l", width=19.0)
        reroute_5 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=n).props(label="n", width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        _reroute_12 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": g.Reroute(input=reroute_4.o.output).props(width=19.0)}, Index=g.Index()).props(width=168.44)
        reroute_13 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="col id ( I%(m*l) )", width=19.0)
        reroute_14 = g.Reroute(input=(reroute_13.o.output % reroute_11).props(hide=True)).props(label="J", width=19.0)
        reroute_15 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="k", width=19.0)
        with g.Frame("a index"):
            reroute_16 = g.Reroute(input=(reroute_13.o.output // reroute_10).props(hide=True)).props(label="i", width=19.0)
            integer_math = ((reroute_5.o.output * reroute_15).props(hide=True) + reroute_16).props(hide=True)
        with g.Frame("b index"):
            integer_math_1 = (reroute_14.o.output + (reroute_15.o.output * reroute_11).props(hide=True)).props(hide=True)
        (
            g.Reroute(input=g.Reroute(input=reroute_9.o.output).props(width=19.0).o.output).props(width=19.0)
            >> l_1
        )
        reroute_17 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        g.Reroute(input=reroute_17.o.output).props(width=19.0) >> m_1
        integer_math_2 = (g.Reroute(input=reroute_15.o.output).props(width=19.0).o.output * ((reroute_17.o.output * reroute_7).props(hide=True) - 1).props(hide=True)).props(hide=True)
        integer_math_3 = ((integer_math * reroute_7).props(hide=True) - integer_math_2).props(hide=True)
        with g.Frame("Process Values"):
            evaluate_at_index = g.Reroute(input=reroute.o.output).props(width=19.0).o.output.point.at(integer_math_3).props(width=157.23)
            math_1 = (evaluate_at_index * g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output.point.at(integer_math_1)).props(hide=True)
            accumulate_field = math_1.point.total(g.Reroute(input=reroute_13.o.output).props(width=19.0)).props(label="Sum per column")
        reroute_18 = g.Reroute(input=g.Reroute(input=reroute_4.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Format Output"):
            sample_index_1 = g.SampleIndex.point.float(g.Points((reroute_8.o.output * reroute_18).props(hide=True)).props(hide=True), accumulate_field, g.Index())
        sample_index.switch.float(accumulate_field, sample_index_1) >> matrix_m_l

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (513.83, -201.98), "Frame", (("Group ID", "Reroute.021", "Output"), ("Value", "Math.018", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (157.51, -35.9), "Frame", (("Index", "Integer Math.009", "Value"), ("Value", "Reroute.010", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (162.83, -198.41), "Frame", (("Index", "Integer Math.012", "Value"), ("Value", "Reroute.009", "Output"), )),
            "Frame": ("NodeFrame", (464.5, 159.39), None, ()),
            "Frame.001": ("NodeFrame", (1211.29, 140.86), None, ()),
            "Frame.002": ("NodeFrame", (-449.47, 101.47), None, ()),
            "Frame.003": ("NodeFrame", (-391.76, -371.82), None, ()),
            "Group Input": ("NodeGroupInput", (-1792.54, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1773.74, 136.65), None, (("Matrix m*l", "Switch", "Output"), ("l", "Reroute.030", "Output"), ("m", "Reroute.029", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-1098.69, -9.82), None, (("Index", "Index", "Index"), ("U Count", "Reroute.028", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-1313.68, -187.8), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (48.62, -224.53), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1384.81, 223.91), None, (("Value", "Reroute.014", "Output"), ("Value#1", "Reroute.015", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.39, -49.06), "Frame.001", (("Value", "Reroute.020", "Output"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-70.39, 394.9), None, (("Value", "Reroute.031", "Output"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (73.77, -31.08), None, (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (32.0, -41.68), "Frame.002", (("Value", "Reroute.013", "Output"), ("Value#1", "Reroute.023", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (285.4, -39.86), "Frame.002", (("Value", "Integer Math.004", "Value"), ("Value#1", "Reroute.008", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.11, -98.91), "Frame.002", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (98.54, 111.87), None, (("Value", "Integer Math.005", "Value"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (72.95, -71.8), None, (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (287.75, 13.62), None, (("Value", "Integer Math.007", "Value"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (-574.6, -240.96), None, (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (30.14, -44.88), "Frame.003", (("Value", "Reroute.023", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (201.96, -40.15), "Frame.003", (("Value", "Reroute.019", "Output"), ("Value#1", "Integer Math.011", "Value"), )),
            "Math.018": ("ShaderNodeMath", (349.53, -161.5), "Frame", (("Value", "Evaluate at Index.001", "Value"), ("Value#1", "Evaluate at Index.002", "Value"), )),
            "Points": ("GeometryNodePoints", (32.04, -101.11), "Frame.001", (("Count", "Integer Math.001", "Value"), )),
            "Reroute.001": ("NodeReroute", (-808.75, -14.73), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.003": ("NodeReroute", (-1558.7, -102.96), None, (("Input", "Group Input", "Matrix m*n"), )),
            "Reroute.004": ("NodeReroute", (-797.34, -205.27), None, (("Input", "Group.003", "Index U"), )),
            "Reroute.005": ("NodeReroute", (-619.15, -273.67), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.006": ("NodeReroute", (-1170.67, 270.95), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1561.15, -131.59), None, (("Input", "Group Input", "Matrix n*l"), )),
            "Reroute.008": ("NodeReroute", (238.03, -90.12), "Frame.002", (("Input", "Integer Math.006", "Value"), )),
            "Reroute.009": ("NodeReroute", (35.21, -332.64), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.010": ("NodeReroute", (36.8, -302.82), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.011": ("NodeReroute", (-1196.56, 189.9), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.012": ("NodeReroute", (1125.05, 241.45), None, (("Input", "Reroute.033", "Output"), )),
            "Reroute.013": ("NodeReroute", (-366.16, 311.62), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.014": ("NodeReroute", (-1450.5, 334.1), None, (("Input", "Group Input", "l"), )),
            "Reroute.015": ("NodeReroute", (-1450.5, 303.1), None, (("Input", "Group Input", "m"), )),
            "Reroute.016": ("NodeReroute", (-1450.5, 272.1), None, (("Input", "Group Input", "n"), )),
            "Reroute.018": ("NodeReroute", (-154.69, 283.88), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.019": ("NodeReroute", (-322.56, -253.33), None, (("Input", "Integer Math.010", "Value"), )),
            "Reroute.020": ("NodeReroute", (1131.26, 275.23), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.021": ("NodeReroute", (363.66, -375.41), "Frame", (("Input", "Reroute.004", "Output"), )),
            "Reroute.022": ("NodeReroute", (-921.23, 333.59), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.023": ("NodeReroute", (-699.91, -69.72), None, (("Input", "Group.003", "Index V"), )),
            "Reroute.024": ("NodeReroute", (-153.71, 338.4), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.027": ("NodeReroute", (-1174.76, -58.71), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.028": ("NodeReroute", (-1190.94, -76.86), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.029": ("NodeReroute", (1257.16, 310.96), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.030": ("NodeReroute", (1144.77, 336.41), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.031": ("NodeReroute", (-153.03, 312.96), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.032": ("NodeReroute", (9.25, -78.07), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.033": ("NodeReroute", (-153.17, 231.74), None, (("Input", "Reroute.011", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (224.72, -36.15), "Frame.001", (("Geometry", "Points", "Points"), ("Index", "Index.001", "Index"), ("Value", "Accumulate Field.001", "Total"), )),
            "Switch": ("GeometryNodeSwitch", (1719.48, -125.06), None, (("False", "Accumulate Field.001", "Total"), ("Switch", "Group Input", "Sample Index"), ("True", "Sample Index", "Value"), )),
        }