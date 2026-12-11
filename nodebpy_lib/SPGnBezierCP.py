from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPProductOfKI import SPProductOfKI


class SPGnBezierCP(CustomGeometryGroup):
    _name = "SP - Gn Bezier CP"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_gn_bezier_cp", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True)
        target_position = tree.inputs.vector("Target position", (0.0, 0.0, 0.0), hide_value=True)
        index = tree.inputs.integer("Index", 0, hide_value=True, default_input="INDEX")
        k = tree.inputs.integer("k", 0)
        n = tree.inputs.integer("n", 0)
        continuity_level = tree.inputs.integer("Continuity Level", 0)
        position_1 = tree.outputs.vector("Position")

        sp_product_of_k_i = SPProductOfKI(k=k).props(width=268.05)
        sp_product_of_k_i_1 = SPProductOfKI(k=n).props(width=268.05)
        reroute = g.Reroute(input=index).props(width=19.0)
        reroute_1 = g.Reroute(input=target_position).props(width=19.0)
        evaluate_at_index = reroute_1.o.output.point.at(1).props(label="P11")
        evaluate_at_index_1 = reroute_1.o.output.point.at().props(label="P0")
        with g.Frame("P1"):
            reroute_2 = g.Reroute(input=n).props(label="n", width=19.0)
            reroute_3 = g.Reroute(input=k).props(label="k", width=19.0)
            vector_math = g.Reroute(input=evaluate_at_index).props(label="P11", width=19.0).o.output * (reroute_2.o.output / reroute_3).props(label="n/k")
            vector_math_1 = g.Reroute(input=evaluate_at_index_1).props(label="P0", width=19.0).o.output * ((reroute_3.o.output - reroute_2).props(label="k-n") / reroute_3).props(label="k_n/k")
            vector_math_2 = vector_math + vector_math_1
        reroute_4 = g.Reroute(input=evaluate_at_index_1).props(width=19.0)
        reroute_5 = g.Reroute(input=evaluate_at_index).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_1.o.output.point.at(2).props(label="P12")).props(width=19.0)
        with g.Frame("P2"):
            reroute_7 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            vector_math_3 = (g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output + g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output * -2.0).props(hide=True)
            vector_math_4 = ((vector_math_3 + reroute_7).props(hide=True) * (sp_product_of_k_i_1.o.k_1 / sp_product_of_k_i.o.k_1)).props(hide=True)
            vector_math_5 = ((vector_math_4 + vector_math_2 * 2.0).props(hide=True) - reroute_7).props(hide=True)
            _switch = (g.Compare.integer.equal(index, 2).o.result & (continuity_level > 1)).props(hide=True).switch.vector(position, vector_math_5)
        reroute_8 = g.Reroute(input=g.Reroute(input=reroute_1.o.output.point.at(3).props(label="P13")).props(width=19.0).o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=g.Reroute(input=reroute_1.o.output.point.at(4).props(label="P14")).props(width=19.0).o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        with g.Frame("P3"):
            reroute_13 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            vector_math_6 = g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output - g.Reroute(input=reroute_10.o.output).props(width=19.0).o.output * 3.0
            vector_math_7 = g.Reroute(input=reroute_12.o.output).props(width=19.0).o.output * 3.0 - reroute_13 + vector_math_6
            vector_math_8 = vector_math_7 * (sp_product_of_k_i_1.o.k_1_k_2 / sp_product_of_k_i.o.k_1_k_2) - vector_math_2 * 3.0
            vector_math_9 = vector_math_8 + vector_math_5 * 3.0 + reroute_13
        with g.Frame("P4"):
            reroute_14 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            vector_math_10 = g.Reroute(input=reroute_11.o.output).props(width=19.0).o.output - g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output * 4.0
            vector_math_11 = reroute_14.o.output - g.Reroute(input=reroute_12.o.output).props(width=19.0).o.output * 4.0
            vector_math_12 = vector_math_11 + vector_math_10 + g.Reroute(input=reroute_10.o.output).props(width=19.0).o.output * 6.0
            vector_math_13 = vector_math_12 * (sp_product_of_k_i_1.o.k_1_k_2_k_3 / sp_product_of_k_i.o.k_1_k_2_k_3) + vector_math_2 * 4.0
            vector_math_14 = vector_math_13 - vector_math_5 * 6.0 + vector_math_9 * 4.0 - reroute_14
        index_switch = g.IndexSwitch.vector(reroute, (position, vector_math_2, vector_math_5, vector_math_9, vector_math_14))
        (reroute > continuity_level).switch.vector(index_switch, position) >> position_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1035.26, -403.21), "Frame.003", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Compare": ("FunctionNodeCompare", (2989.75, 1130.08), None, (("A", "Reroute", "Output"), ("B", "Group Input", "Continuity Level"), )),
            "Compare.005": ("FunctionNodeCompare", (863.9, -274.71), "Frame.003", (("A", "Group Input", "Index"), )),
            "Compare.008": ("FunctionNodeCompare", (867.51, -436.76), "Frame.003", (("A", "Group Input", "Continuity Level"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (-499.43, -572.38), None, (("Value", "Reroute.031", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (-498.18, -423.14), None, (("Value", "Reroute.031", "Output"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (-500.77, -726.6), None, (("Value", "Reroute.031", "Output"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (-502.38, -877.78), None, (("Value", "Reroute.031", "Output"), )),
            "Evaluate at Index.008": ("GeometryNodeFieldAtIndex", (-505.13, -1033.28), None, (("Value", "Reroute.031", "Output"), )),
            "Frame": ("NodeFrame", (453.22, -314.44), None, ()),
            "Frame.003": ("NodeFrame", (682.64, 327.74), None, ()),
            "Frame.004": ("NodeFrame", (669.41, 849.21), None, ()),
            "Frame.009": ("NodeFrame", (883.04, 1402.45), None, ()),
            "Group": ("GeometryNodeGroup", (-294.74, 397.23), None, (("k", "Group Input", "k"), )),
            "Group Input": ("NodeGroupInput", (-700.23, -2.92), None, ()),
            "Group Output": ("NodeGroupOutput", (3733.36, 1224.0), None, (("Position", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-293.19, 563.74), None, (("k", "Group Input", "n"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (2955.52, 941.4), None, (("0", "Group Input", "Position"), ("1", "Vector Math.005", "Vector"), ("2", "Vector Math.009", "Vector"), ("3", "Vector Math.020", "Vector"), ("4", "Vector Math.033", "Vector"), ("Index", "Reroute", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (131.82, -230.76), "Frame", (("Value", "Reroute.007", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Math.004": ("ShaderNodeMath", (301.73, -36.12), "Frame.003", (("Value", "Group.001", "k-1"), ("Value#1", "Group", "k-1"), )),
            "Math.005": ("ShaderNodeMath", (325.31, -36.25), "Frame", (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.008": ("ShaderNodeMath", (320.07, -204.05), "Frame", (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.012": ("ShaderNodeMath", (485.48, -36.11), "Frame.004", (("Value", "Group.001", "(k-1)(k-2)"), ("Value#1", "Group", "(k-1)(k-2)"), )),
            "Math.017": ("ShaderNodeMath", (451.02, -39.34), "Frame.009", (("Value", "Group.001", "(k-1)(k-2)(k-3)"), ("Value#1", "Group", "(k-1)(k-2)(k-3)"), )),
            "Reroute": ("NodeReroute", (2870.91, 997.27), None, (("Input", "Group Input", "Index"), )),
            "Reroute.002": ("NodeReroute", (35.21, -63.26), "Frame", (("Input", "Evaluate at Index.005", "Value"), )),
            "Reroute.003": ("NodeReroute", (37.91, -101.23), "Frame", (("Input", "Evaluate at Index.004", "Value"), )),
            "Reroute.004": ("NodeReroute", (35.21, -263.62), "Frame.004", (("Input", "Reroute.019", "Output"), )),
            "Reroute.005": ("NodeReroute", (53.01, -215.52), "Frame", (("Input", "Group Input", "n"), )),
            "Reroute.006": ("NodeReroute", (35.21, -325.62), "Frame.004", (("Input", "Reroute.021", "Output"), )),
            "Reroute.007": ("NodeReroute", (56.47, -178.38), "Frame", (("Input", "Group Input", "k"), )),
            "Reroute.008": ("NodeReroute", (35.21, -294.62), "Frame.004", (("Input", "Reroute.028", "Output"), )),
            "Reroute.009": ("NodeReroute", (35.21, -519.51), "Frame.003", (("Input", "Reroute.015", "Output"), )),
            "Reroute.010": ("NodeReroute", (35.21, -457.51), "Frame.003", (("Input", "Reroute.013", "Output"), )),
            "Reroute.011": ("NodeReroute", (35.21, -488.51), "Frame.003", (("Input", "Reroute.014", "Output"), )),
            "Reroute.012": ("NodeReroute", (38.18, -358.35), "Frame.004", (("Input", "Reroute.018", "Output"), )),
            "Reroute.013": ("NodeReroute", (10.56, -46.32), None, (("Input", "Evaluate at Index.005", "Value"), )),
            "Reroute.014": ("NodeReroute", (10.56, -77.32), None, (("Input", "Evaluate at Index.004", "Value"), )),
            "Reroute.015": ("NodeReroute", (10.56, -108.32), None, (("Input", "Evaluate at Index.006", "Value"), )),
            "Reroute.017": ("NodeReroute", (10.56, -139.32), None, (("Input", "Evaluate at Index.007", "Value"), )),
            "Reroute.018": ("NodeReroute", (460.88, 473.33), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.019": ("NodeReroute", (460.88, 566.33), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.020": ("NodeReroute", (460.88, 442.33), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.021": ("NodeReroute", (460.88, 504.33), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.022": ("NodeReroute", (10.56, -170.32), None, (("Input", "Evaluate at Index.008", "Value"), )),
            "Reroute.023": ("NodeReroute", (35.21, -334.06), "Frame.009", (("Input", "Reroute.019", "Output"), )),
            "Reroute.024": ("NodeReroute", (35.21, -396.06), "Frame.009", (("Input", "Reroute.021", "Output"), )),
            "Reroute.025": ("NodeReroute", (35.21, -427.06), "Frame.009", (("Input", "Reroute.018", "Output"), )),
            "Reroute.026": ("NodeReroute", (35.21, -365.06), "Frame.009", (("Input", "Reroute.028", "Output"), )),
            "Reroute.027": ("NodeReroute", (35.21, -458.06), "Frame.009", (("Input", "Reroute.020", "Output"), )),
            "Reroute.028": ("NodeReroute", (460.88, 535.33), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.031": ("NodeReroute", (-534.74, -446.98), None, (("Input", "Group Input", "Target position"), )),
            "Switch": ("GeometryNodeSwitch", (3261.56, 1125.38), None, (("False", "Index Switch", "Output"), ("Switch", "Compare", "Result"), ("True", "Group Input", "Position"), )),
            "Switch.005": ("GeometryNodeSwitch", (1062.12, -220.56), "Frame.003", (("False", "Group Input", "Position"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Vector Math.009", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (481.43, -214.99), "Frame.003", (("Scale", "Math.004", "Value"), ("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (282.73, -264.58), "Frame.003", (("Vector", "Reroute.009", "Output"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (274.96, -313.11), "Frame.003", (("Vector", "Reroute.011", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (296.23, -213.12), "Frame.003", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Reroute.010", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (514.93, -66.2), "Frame", (("Scale", "Math.005", "Value"), ("Vector", "Reroute.003", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (689.89, -89.1), "Frame", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (511.13, -202.1), "Frame", (("Scale", "Math.008", "Value"), ("Vector", "Reroute.002", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (649.3, -214.08), "Frame.003", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.008", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (639.3, -252.07), "Frame.003", (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (866.69, -223.79), "Frame.003", (("Vector", "Vector Math.007", "Vector"), ("Vector#1", "Reroute.010", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (721.1, -47.77), "Frame.004", (("Scale", "Math.012", "Value"), ("Vector", "Vector Math.016", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (898.23, -47.79), "Frame.004", (("Vector", "Vector Math.010", "Vector"), ("Vector#1", "Vector Math.018", "Vector"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (300.46, -306.35), "Frame.004", (("Vector", "Reroute.012", "Output"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (123.3, -304.83), "Frame.004", (("Vector", "Reroute.006", "Output"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (124.11, -176.05), "Frame.004", (("Vector", "Reroute.008", "Output"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (302.47, -173.69), "Frame.004", (("Vector", "Vector Math.014", "Vector"), ("Vector#1", "Reroute.004", "Output"), )),
            "Vector Math.016": ("ShaderNodeVectorMath", (482.78, -206.09), "Frame.004", (("Vector", "Vector Math.015", "Vector"), ("Vector#1", "Vector Math.012", "Vector"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (1110.95, -189.81), "Frame.004", (("Vector", "Vector Math.009", "Vector"), )),
            "Vector Math.018": ("ShaderNodeVectorMath", (888.62, -184.25), "Frame.004", (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.019": ("ShaderNodeVectorMath", (1114.5, -54.15), "Frame.004", (("Vector", "Vector Math.011", "Vector"), ("Vector#1", "Vector Math.017", "Vector"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (1283.34, -60.91), "Frame.004", (("Vector", "Vector Math.019", "Vector"), ("Vector#1", "Reroute.004", "Output"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (639.38, -49.51), "Frame.009", (("Scale", "Math.017", "Value"), ("Vector", "Vector Math.026", "Vector"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (259.99, -331.34), "Frame.009", (("Vector", "Reroute.027", "Output"), ("Vector#1", "Vector Math.023", "Vector"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (91.17, -344.03), "Frame.009", (("Vector", "Reroute.025", "Output"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (442.93, -363.81), "Frame.009", (("Vector", "Reroute.024", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (453.78, -210.97), "Frame.009", (("Vector", "Vector Math.027", "Vector"), ("Vector#1", "Vector Math.022", "Vector"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (646.78, -226.28), "Frame.009", (("Vector", "Vector Math.025", "Vector"), ("Vector#1", "Vector Math.024", "Vector"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (251.75, -181.8), "Frame.009", (("Vector", "Reroute.023", "Output"), ("Vector#1", "Vector Math.028", "Vector"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (82.94, -194.49), "Frame.009", (("Vector", "Reroute.026", "Output"), )),
            "Vector Math.029": ("ShaderNodeVectorMath", (1191.58, -176.47), "Frame.009", (("Vector", "Vector Math.020", "Vector"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (1193.87, -41.9), "Frame.009", (("Vector", "Vector Math.032", "Vector"), ("Vector#1", "Vector Math.029", "Vector"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (1025.47, -179.87), "Frame.009", (("Vector", "Vector Math.009", "Vector"), )),
            "Vector Math.032": ("ShaderNodeVectorMath", (1027.67, -41.85), "Frame.009", (("Vector", "Vector Math.035", "Vector"), ("Vector#1", "Vector Math.031", "Vector"), )),
            "Vector Math.033": ("ShaderNodeVectorMath", (1382.13, -53.67), "Frame.009", (("Vector", "Vector Math.030", "Vector"), ("Vector#1", "Reroute.023", "Output"), )),
            "Vector Math.034": ("ShaderNodeVectorMath", (855.0, -170.58), "Frame.009", (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.035": ("ShaderNodeVectorMath", (857.29, -36.01), "Frame.009", (("Vector", "Vector Math.021", "Vector"), ("Vector#1", "Vector Math.034", "Vector"), )),
        }