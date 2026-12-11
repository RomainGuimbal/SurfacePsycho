from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.Arcsinh import Arcsinh
from nodebpy_lib.utils.math_utils.Cosh import Cosh
from nodebpy_lib.utils.math_utils.SPFindCatenary import SPFindCatenary
from nodebpy_lib.utils.math_utils.Sinh import Sinh


class SPCatenaryTroughPoints(CustomGeometryGroup):
    _name = "SP - Catenary Trough Points"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        parameter = tree.inputs.float("Parameter", 0.5, min_value=-10_000.0, max_value=10_000.0)
        first_point = tree.inputs.vector("First Point", (0.0, 0.0, 0.0), hide_value=True)
        last_point = tree.inputs.vector("Last Point", (0.0, 0.0, 0.0), hide_value=True)
        sagging = tree.inputs.float("Sagging", 0.0)
        iterations = tree.inputs.integer("Iterations", 5, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        vector = tree.outputs.vector("Vector")

        with g.Frame("z"):
            with g.Frame("Initial guess"):
                reroute = g.Reroute(input=sagging).props(width=19.0)
                math_1 = (2.0 * reroute).log()
                switch = (reroute <= 2.0).switch.float((math_1 + math_1.log()).props(hide=True), (6.0 * (reroute.o.output - 1.0)).sqrt())
            sp_find_catenary = SPFindCatenary(Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent}, K=reroute, **{"Initial Guess": switch}).props(width=283.83, warning_propagation="ERRORS")
        reroute_1 = g.Reroute(input=first_point).props(width=19.0)
        reroute_2 = g.Reroute(input=last_point).props(width=19.0)
        vector_1 = (reroute_2.o.output - reroute_1).props(hide=True)
        with g.Frame("x(t)"):
            math_2 = (reroute_1.o.output.x + (parameter * vector_1.x).props(hide=True)).props(hide=True)
        with g.Frame("y"):
            reroute_3 = g.Reroute(input=reroute_1.o.output.y).props(width=19.0)
            reroute_4 = g.Reroute(input=reroute_1.o.output.x).props(width=19.0)
            with g.Frame("a"):
                reroute_5 = g.Reroute(input=sp_find_catenary.o.parameter).props(width=19.0)
                math_3 = (vector_1.x / (reroute_5.o.output + reroute_5).props(width=100.0, hide=True)).props(label="a", width=141.42)
                reroute_6 = g.Reroute(input=math_3).props(label="a", width=19.0)
            reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=vector_1.y).props(width=19.0)
            with g.Frame("x0"):
                mix = g.Mix.float(0.5, g.Reroute(input=reroute_4.o.output).props(width=19.0), g.Reroute(input=reroute_2.o.output.x).props(width=19.0)).props(hide=True)
                reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                math_4 = (reroute_10.o.output * Sinh(Input=sp_find_catenary.o.parameter).props(width=130.05)).props(hide=True)
                arcsinh = Arcsinh(Value=(reroute_9.o.output / (math_4 + math_4).props(hide=True)).props(hide=True)).props(width=130.05)
                math_5 = (mix.o.result_float - (reroute_10.o.output * arcsinh).props(hide=True)).props(hide=True)
            with g.Frame("y0"):
                cosh = Cosh(Input=((reroute_4.o.output - math_5).props(hide=True) / reroute_7).props(hide=True))
                math_6 = (g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output - (reroute_8.o.output * cosh).props(hide=True)).props(hide=True)
            math_7 = Cosh(Input=((math_2 - math_5).props(hide=True) / reroute_8).props(hide=True)).o.result.mul_add(g.Reroute(input=reroute_8.o.output).props(width=19.0), math_6)
        combine_xyz = g.CombineXYZ(x=math_2, y=math_7)

        combine_xyz >> vector

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (2249.68, 565.41), None, (("X", "Math.004", "Value"), ("Y", "Math.031", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (556.48, -47.9), "Frame", (("A", "Reroute.002", "Output"), )),
            "Frame": ("NodeFrame", (30.18, -110.22), "Frame.006", ()),
            "Frame.002": ("NodeFrame", (1810.27, -267.35), "Frame.003", ()),
            "Frame.003": ("NodeFrame", (-644.91, 347.12), None, ()),
            "Frame.004": ("NodeFrame", (942.35, 571.06), None, ()),
            "Frame.005": ("NodeFrame", (495.61, -302.6), "Frame.003", ()),
            "Frame.006": ("NodeFrame", (-2200.03, 184.27), None, ()),
            "Frame.007": ("NodeFrame", (30.18, -146.44), "Frame.003", ()),
            "Group": ("GeometryNodeGroup", (2459.11, -57.38), "Frame.003", (("Input", "Math.014", "Value"), )),
            "Group Input": ("NodeGroupInput", (-2570.42, 605.61), None, ()),
            "Group Output": ("NodeGroupOutput", (2524.07, 486.82), None, (("Vector", "Combine XYZ", "Vector"), )),
            "Group.001": ("GeometryNodeGroup", (356.89, -72.09), "Frame.002", (("Input", "Math.021", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (1029.72, -35.85), "Frame.006", (("Initial Guess", "Switch.002", "Output"), ("Iterations", "Group Input", "Iterations"), ("K", "Reroute.002", "Output"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Math": ("ShaderNodeMath", (486.26, -418.34), "Frame", (("Value", "Math.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (314.47, -427.46), "Frame", (("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (138.2, -416.41), "Frame", (("Value", "Reroute.002", "Output"), )),
            "Math.004": ("ShaderNodeMath", (218.2, -40.07), "Frame.004", (("Value", "Separate XYZ.002", "X"), ("Value#1", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (30.44, -75.22), "Frame.004", (("Value", "Group Input", "Parameter"), ("Value#1", "Separate XYZ.004", "X"), )),
            "Math.006": ("ShaderNodeMath", (103.86, -200.97), "Frame", (("Value#1", "Reroute.002", "Output"), )),
            "Math.007": ("ShaderNodeMath", (271.15, -201.37), "Frame", (("Value", "Math.006", "Value"), )),
            "Math.008": ("ShaderNodeMath", (612.62, -227.81), "Frame", (("Value", "Math.007", "Value"), ("Value#1", "Math.010", "Value"), )),
            "Math.010": ("ShaderNodeMath", (439.66, -241.03), "Frame", (("Value", "Math.007", "Value"), )),
            "Math.011": ("ShaderNodeMath", (65.65, -195.95), "Frame.007", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.012": ("ShaderNodeMath", (226.63, -36.12), "Frame.007", (("Value", "Separate XYZ.004", "X"), ("Value#1", "Math.011", "Value"), )),
            "Math.013": ("ShaderNodeMath", (2280.15, -39.89), "Frame.003", (("Value", "Math.004", "Value"), ("Value#1", "Math.030", "Value"), )),
            "Math.014": ("ShaderNodeMath", (2273.89, -85.52), "Frame.003", (("Value", "Math.013", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Math.019": ("GeometryNodeGroup", (749.24, -247.14), "Frame.005", (("Value", "Math.025", "Value"), )),
            "Math.020": ("ShaderNodeMath", (925.02, -221.19), "Frame.005", (("Value", "Reroute.013", "Output"), ("Value#1", "Math.019", "Value"), )),
            "Math.021": ("ShaderNodeMath", (197.67, -101.16), "Frame.002", (("Value", "Math.024", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.022": ("ShaderNodeMath", (536.15, -39.86), "Frame.002", (("Value", "Reroute.016", "Output"), ("Value#1", "Math.023", "Value"), )),
            "Math.023": ("ShaderNodeMath", (536.57, -82.25), "Frame.002", (("Value", "Reroute.005", "Output"), ("Value#1", "Group.001", "Result"), )),
            "Math.024": ("ShaderNodeMath", (192.64, -61.47), "Frame.002", (("Value", "Reroute.012", "Output"), ("Value#1", "Math.030", "Value"), )),
            "Math.025": ("ShaderNodeMath", (555.0, -283.67), "Frame.005", (("Value", "Reroute.011", "Output"), ("Value#1", "Math.028", "Value"), )),
            "Math.026": ("GeometryNodeGroup", (30.33, -271.77), "Frame.005", (("Input", "Group.003", "Parameter"), )),
            "Math.027": ("ShaderNodeMath", (197.34, -272.78), "Frame.005", (("Value", "Reroute.013", "Output"), ("Value#1", "Math.026", "Result"), )),
            "Math.028": ("ShaderNodeMath", (371.48, -275.98), "Frame.005", (("Value", "Math.027", "Value"), ("Value#1", "Math.027", "Value"), )),
            "Math.030": ("ShaderNodeMath", (1100.93, -90.95), "Frame.005", (("Value", "Mix.001", "Result"), ("Value#1", "Math.020", "Value"), )),
            "Math.031": ("ShaderNodeMath", (2629.38, -134.07), "Frame.003", (("Value", "Group", "Result"), ("Value#1", "Reroute.018", "Output"), ("Value#2", "Math.022", "Value"), )),
            "Mix.001": ("ShaderNodeMix", (900.49, -78.66), "Frame.005", (("A", "Reroute.010", "Output"), ("B", "Reroute.019", "Output"), )),
            "Reroute.001": ("NodeReroute", (1056.35, -98.37), "Frame.003", (("Input", "Separate XYZ.002", "Y"), )),
            "Reroute.002": ("NodeReroute", (35.21, -41.06), "Frame", (("Input", "Group Input", "Sagging"), )),
            "Reroute.003": ("NodeReroute", (35.21, -207.25), "Frame.007", (("Input", "Group.003", "Parameter"), )),
            "Reroute.005": ("NodeReroute", (2170.03, -209.93), "Frame.003", (("Input", "Reroute.006", "Output"), )),
            "Reroute.006": ("NodeReroute", (1832.88, -215.69), "Frame.003", (("Input", "Reroute.007", "Output"), )),
            "Reroute.007": ("NodeReroute", (405.88, -72.71), "Frame.007", (("Input", "Math.012", "Value"), )),
            "Reroute.010": ("NodeReroute", (717.75, -41.06), "Frame.005", (("Input", "Reroute.012", "Output"), )),
            "Reroute.011": ("NodeReroute", (577.92, -147.76), "Frame.003", (("Input", "Separate XYZ.004", "Y"), )),
            "Reroute.012": ("NodeReroute", (1073.97, -79.78), "Frame.003", (("Input", "Separate XYZ.002", "X"), )),
            "Reroute.013": ("NodeReroute", (155.39, -209.51), "Frame.005", (("Input", "Reroute.007", "Output"), )),
            "Reroute.015": ("NodeReroute", (-1196.91, 487.37), None, (("Input", "Group Input", "First Point"), )),
            "Reroute.016": ("NodeReroute", (35.21, -42.38), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.018": ("NodeReroute", (2552.2, -210.33), "Frame.003", (("Input", "Reroute.005", "Output"), )),
            "Reroute.019": ("NodeReroute", (698.84, -52.08), "Frame.005", (("Input", "Separate XYZ.003", "X"), )),
            "Reroute.024": ("NodeReroute", (-1201.89, 455.53), None, (("Input", "Group Input", "Last Point"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (-817.39, 723.58), None, (("Vector", "Reroute.015", "Output"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (-818.28, 596.05), None, (("Vector", "Reroute.024", "Output"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (-817.94, 468.6), None, (("Vector", "Vector Math.002", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (768.73, -180.24), "Frame", (("False", "Math.008", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Math", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-1022.53, 430.02), None, (("Vector", "Reroute.024", "Output"), ("Vector#1", "Reroute.015", "Output"), )),
        }