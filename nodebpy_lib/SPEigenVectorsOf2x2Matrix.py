from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEigenVectorsOf2x2Matrix(CustomGeometryGroup):
    _name = "SP - Eigen Vectors of 2x2 Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_eigen_vectors_of_2x2_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        n_1 = tree.inputs.float("λ1", 0.5, min_value=-10_000.0, max_value=10_000.0)
        n_2 = tree.inputs.float("λ2", 0.5, min_value=-10_000.0, max_value=10_000.0)
        a = tree.inputs.float("a", 0.5, min_value=-10_000.0, max_value=10_000.0)
        b = tree.inputs.float("b", 0.0, min_value=-10_000.0, max_value=10_000.0)
        c_ = tree.inputs.float("c", 0.0)
        d = tree.inputs.float("d", 0.5, min_value=-10_000.0, max_value=10_000.0)
        x1 = tree.outputs.float("x1")
        y1 = tree.outputs.float("y1")
        x2 = tree.outputs.float("x2")
        y2 = tree.outputs.float("y2")

        reroute = g.Reroute(input=c_).props(width=19.0)
        boolean_math = (g.Compare.float.equal(reroute, 0.0, 0.000001).o.result & g.Compare.float.equal(n_2, d, 0.0000001)).props(hide=True)
        reroute_1 = g.Reroute(input=b).props(width=19.0)
        boolean_math_1 = (g.Compare.float.equal(reroute_1, 0.0, 0.0000001).o.result & g.Compare.float.equal(n_1, a, 0.0000001)).props(hide=True)
        with g.Frame():
            math_1 = (g.Reroute(input=n_2).props(width=19.0).o.output - g.Reroute(input=d).props(width=19.0)).props(hide=True)
            math_2 = (g.Reroute(input=n_1).props(width=19.0).o.output - g.Reroute(input=a).props(width=19.0)).props(hide=True)
            reroute_2 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(label="x1", width=19.0)
            reroute_3 = g.Reroute(input=math_2).props(label="y1", width=19.0)
            reroute_4 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(label="y2", width=19.0)
            reroute_5 = g.Reroute(input=math_1).props(label="x2", width=19.0)
        boolean_math_1.switch.float(reroute_2, 1.0) >> x1
        boolean_math_1.switch.float(reroute_3) >> y1
        boolean_math.switch.float(reroute_5) >> x2
        boolean_math.switch.float(reroute_4, 1.0) >> y2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-107.21, 207.66), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-93.03, -388.65), None, (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Compare": ("FunctionNodeCompare", (-280.73, 343.35), None, (("A", "Reroute.001", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (-284.0, 163.26), None, (("A", "Group Input", "λ1"), ("B", "Group Input", "a"), )),
            "Compare.002": ("FunctionNodeCompare", (-281.57, -249.79), None, (("A", "Reroute", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (-284.84, -429.89), None, (("A", "Group Input", "λ2"), ("B", "Group Input", "d"), )),
            "Frame": ("NodeFrame", (-639.25, -17.55), None, ()),
            "Group Input": ("NodeGroupInput", (-1046.27, -37.9), None, ()),
            "Group Output": ("NodeGroupOutput", (710.67, -25.84), None, (("x1", "Switch", "Output"), ("x2", "Switch.002", "Output"), ("y1", "Switch.001", "Output"), ("y2", "Switch.003", "Output"), )),
            "Math.007": ("ShaderNodeMath", (67.09, -87.16), "Frame", (("Value", "Reroute.009", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Math.008": ("ShaderNodeMath", (64.94, -132.82), "Frame", (("Value", "Reroute.010", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Reroute": ("NodeReroute", (-751.62, -170.45), None, (("Input", "Group Input", "c"), )),
            "Reroute.001": ("NodeReroute", (-754.1, -142.73), None, (("Input", "Group Input", "b"), )),
            "Reroute.006": ("NodeReroute", (35.21, -200.21), "Frame", (("Input", "Group Input", "d"), )),
            "Reroute.007": ("NodeReroute", (35.21, -167.21), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -68.21), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.009": ("NodeReroute", (35.21, -35.21), "Frame", (("Input", "Group Input", "λ1"), )),
            "Reroute.010": ("NodeReroute", (35.21, -134.21), "Frame", (("Input", "Group Input", "λ2"), )),
            "Reroute.011": ("NodeReroute", (35.21, -101.21), "Frame", (("Input", "Group Input", "a"), )),
            "Reroute.014": ("NodeReroute", (251.35, -67.59), "Frame", (("Input", "Reroute.008", "Output"), )),
            "Reroute.016": ("NodeReroute", (251.35, -100.59), "Frame", (("Input", "Math.007", "Value"), )),
            "Reroute.017": ("NodeReroute", (251.35, -166.59), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.018": ("NodeReroute", (251.35, -133.59), "Frame", (("Input", "Math.008", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (271.55, 275.05), None, (("False", "Reroute.014", "Output"), ("Switch", "Boolean Math", "Boolean"), )),
            "Switch.001": ("GeometryNodeSwitch", (265.37, 117.0), None, (("False", "Reroute.016", "Output"), ("Switch", "Boolean Math", "Boolean"), )),
            "Switch.002": ("GeometryNodeSwitch", (282.59, -217.36), None, (("False", "Reroute.018", "Output"), ("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.003": ("GeometryNodeSwitch", (276.41, -375.41), None, (("False", "Reroute.017", "Output"), ("Switch", "Boolean Math.001", "Boolean"), )),
        }