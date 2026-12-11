from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInvertMatrixLUGaussianElimination import SPInvertMatrixLUGaussianElimination
from nodebpy_lib.SPMatrixMultiplication import SPMatrixMultiplication
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class ParabolaFrom3Samples(CustomGeometryGroup):
    _name = "Parabola from 3 samples"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.parabola_from_3_samples", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        x1 = tree.inputs.float("x1", 0.0)
        x2 = tree.inputs.float("x2", 0.0)
        x3 = tree.inputs.float("x3", 0.0)
        y1 = tree.inputs.float("y1", 0.0)
        y2 = tree.inputs.float("y2", 0.0)
        y3 = tree.inputs.float("y3", 1.0)
        a = tree.outputs.float("a")
        b = tree.outputs.float("b")
        c_ = tree.outputs.float("c")
        x_b_2a = tree.outputs.float("x = -b/2a")
        y_min = tree.outputs.float("y = Min")

        with g.Frame("X"):
            reroute = g.Reroute(input=x1).props(width=19.0)
            reroute_1 = g.Reroute(input=x2).props(width=19.0)
            reroute_2 = g.Reroute(input=x3).props(width=19.0)
            index_switch = g.IndexSwitch.float(g.Index(), ((reroute.o.output * reroute).props(hide=True), reroute, 1.0, (reroute_1.o.output * reroute_1).props(hide=True), reroute_1, 1.0, (reroute_2.o.output * reroute_2).props(hide=True), reroute_2, 1.0))
        with g.Frame("Y"):
            index_switch_1 = g.IndexSwitch.float(g.Index(), (y1, y2, y3))
        sp_invert_matrix_lu_gaussian_elimination = SPInvertMatrixLUGaussianElimination(Size=3, Matrix=index_switch).props(width=313.13)
        sp_matrix_multiplication = SPMatrixMultiplication(l=1, m=3, n=3, **{"Matrix m*n": sp_invert_matrix_lu_gaussian_elimination, "Matrix n*l": index_switch_1}).props(width=244.54)
        _sp_matrix_viewer = SPMatrixViewer(Matrix=sp_invert_matrix_lu_gaussian_elimination)
        reroute_3 = g.Reroute(input=sp_matrix_multiplication.o.matrix_m_l).props(width=19.0)
        with g.Frame():
            reroute_4 = g.Reroute(input=reroute_3.o.output.point.at()).props(label="a", width=19.0)
            reroute_5 = g.Reroute(input=reroute_3.o.output.point.at(1)).props(label="b", width=19.0)
            reroute_6 = g.Reroute(input=reroute_3.o.output.point.at(2)).props(label="c", width=19.0)
        (0.0 - reroute_5) / (reroute_4.o.output * 2.0) >> x_b_2a
        math_1 = (reroute_5.o.output * reroute_5).props(hide=True) / (reroute_4.o.output * 4.0).props(hide=True)
        0.0 - math_1 + reroute_6 >> y_min

        reroute_4 >> a
        reroute_5 >> b
        reroute_6 >> c_

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (42.84, -30.35), "Frame", (("Value", "Reroute", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (38.29, -187.96), "Frame", (("Value", "Reroute", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (30.1, -357.4), "Frame", (("Value", "Reroute", "Output"), )),
            "Frame": ("NodeFrame", (358.41, 222.88), None, ()),
            "Frame.001": ("NodeFrame", (-968.38, 542.15), None, ()),
            "Frame.002": ("NodeFrame", (-874.06, 26.51), None, ()),
            "Group Input": ("NodeGroupInput", (-1287.6, 137.18), None, ()),
            "Group Output": ("NodeGroupOutput", (1619.14, 109.01), None, (("a", "Reroute.001", "Output"), ("b", "Reroute.002", "Output"), ("c", "Reroute.003", "Output"), ("x = -b/2a", "Math.009", "Value"), ("y = Min", "Math.005", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (-71.26, 183.82), None, (("Matrix m*n", "Group.008", "Inverted Matrix"), ("Matrix n*l", "Index Switch.002", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (-57.87, 520.98), None, (("Matrix", "Group.008", "Inverted Matrix"), )),
            "Group.008": ("GeometryNodeGroup", (-454.83, 260.31), None, (("Matrix", "Index Switch", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (257.41, -118.26), "Frame.001", (("0", "Math", "Value"), ("1", "Reroute.005", "Output"), ("3", "Math.003", "Value"), ("4", "Reroute.006", "Output"), ("6", "Math.007", "Value"), ("7", "Reroute.007", "Output"), ("Index", "Index.002", "Index"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (33.54, -119.38), "Frame.002", (("0", "Group Input", "y1"), ("1", "Group Input", "y2"), ("2", "Group Input", "y3"), ("Index", "Index.003", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (239.74, -35.99), "Frame.001", ()),
            "Index.003": ("GeometryNodeInputIndex", (30.44, -35.81), "Frame.002", ()),
            "Math": ("ShaderNodeMath", (50.87, -193.67), "Frame.001", (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Math.001": ("ShaderNodeMath", (800.46, -224.26), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.002": ("ShaderNodeMath", (789.32, -312.65), None, (("Value", "Reroute.001", "Output"), )),
            "Math.003": ("ShaderNodeMath", (54.26, -287.52), "Frame.001", (("Value", "Reroute.006", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.004": ("ShaderNodeMath", (1147.46, -179.94), None, (("Value#1", "Math.011", "Value"), )),
            "Math.005": ("ShaderNodeMath", (1310.75, -178.96), None, (("Value", "Math.004", "Value"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.007": ("ShaderNodeMath", (58.78, -370.82), "Frame.001", (("Value", "Reroute.007", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.008": ("ShaderNodeMath", (881.32, 477.92), None, (("Value#1", "Reroute.002", "Output"), )),
            "Math.009": ("ShaderNodeMath", (1058.88, 417.37), None, (("Value", "Math.008", "Value"), ("Value#1", "Math.010", "Value"), )),
            "Math.010": ("ShaderNodeMath", (879.63, 316.85), None, (("Value", "Reroute.001", "Output"), )),
            "Math.011": ("ShaderNodeMath", (990.27, -177.08), None, (("Value", "Math.001", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Reroute": ("NodeReroute", (280.43, 50.21), None, (("Input", "Group.003", "Matrix m*l"), )),
            "Reroute.001": ("NodeReroute", (243.36, -49.43), "Frame", (("Input", "Evaluate at Index", "Value"), )),
            "Reroute.002": ("NodeReroute", (238.37, -236.98), "Frame", (("Input", "Evaluate at Index.001", "Value"), )),
            "Reroute.003": ("NodeReroute", (244.02, -418.79), "Frame", (("Input", "Evaluate at Index.002", "Value"), )),
            "Reroute.005": ("NodeReroute", (35.21, -204.8), "Frame.001", (("Input", "Group Input", "x1"), )),
            "Reroute.006": ("NodeReroute", (45.59, -296.54), "Frame.001", (("Input", "Group Input", "x2"), )),
            "Reroute.007": ("NodeReroute", (51.18, -385.32), "Frame.001", (("Input", "Group Input", "x3"), )),
        }