import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSteinmetzCurve(CustomGeometryGroup):
    _name = "SP - Steinmetz Curve"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tilt = tree.inputs.float("Tilt", 0.0, min_value=-math.pi, max_value=math.pi, subtype="ANGLE")
        r1 = tree.inputs.float("R1", 0.0)
        r2 = tree.inputs.float("R2", 0.0)
        resolution = tree.inputs.integer("Resolution", 0, structure_type="SINGLE", force_non_field=True)
        tolerence = tree.inputs.float("Tolerence", 0.000001)
        t = tree.outputs.float("t")
        sol_1 = tree.outputs.float("Sol 1")
        zero_1 = tree.outputs.float("Zero 1")
        n_2_separate_curves = tree.outputs.boolean("2 Separate Curves")
        sol_2 = tree.outputs.float("Sol 2")
        zero_2 = tree.outputs.float("Zero 2")

        with g.Frame("t"):
            math_1 = (g.Index().o.index / resolution).props(label="t", hide=True)
            math_2 = math_1 * math.tau
        _compare = math_1 > 0.5
        math_2 - math.pi >> t
        reroute = g.Reroute(input=math_2).props(width=19.0)
        reroute_1 = g.Reroute(input=r2).props(label="R2", width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=tilt).props(label="Theta", width=19.0)
        reroute_4 = g.Reroute(input=r1).props(label="R1", width=19.0)
        with g.Frame("2 curves"):
            reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            compare_1 = (abs((reroute_6.o.output - reroute_5).props(hide=True)).props(hide=True) > tolerence).props(hide=True)
            (
                (compare_1 & (reroute_6 > reroute_5).props(hide=True)).props(hide=True)
                >> n_2_separate_curves
            )
        reroute_7 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        with g.Frame("Steinmetz Curve"):
            math_3 = reroute.o.output.sin().props(hide=True)
            reroute_8 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            math_4 = ((reroute_9.o.output * reroute_9).props(width=100.0, hide=True) * (math_3 * math_3).props(width=100.0, hide=True)).props(hide=True)
            math_5 = ((reroute_8.o.output * reroute_8).props(width=100.0, hide=True) - math_4).props(hide=True)
            math_6 = math_5.sqrt().props(hide=True)
        with g.Frame("Angled"):
            reroute_10 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            math_7 = reroute_11.o.output.sin().props(hide=True)
            math_8 = (reroute_11.o.output.cos().props(hide=True) * g.Reroute(input=reroute_7.o.output).props(width=19.0)).props(width=100.0, hide=True)
            with g.Frame("at zero"):
                reroute_12 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
                reroute_13 = g.Reroute(input=math_8).props(width=19.0)
                (
                    ((reroute_13.o.output + reroute_12).props(hide=True) / math_7).props(hide=True)
                    >> zero_1
                )
                (
                    ((reroute_13.o.output - reroute_12).props(hide=True) / math_7).props(hide=True)
                    >> zero_2
                )
            math_9 = (math_8 * g.Reroute(input=reroute.o.output).props(width=19.0).o.output.cos().props(hide=True)).props(width=100.0, hide=True)
            reroute_14 = g.Reroute(input=math_6).props(width=19.0)
            ((math_9 + reroute_14).props(hide=True) / math_7).props(hide=True) >> sol_1
            ((math_9 - reroute_14).props(hide=True) / math_7).props(hide=True) >> sol_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (589.72, -39.94), "Frame", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Compare": ("FunctionNodeCompare", (386.01, -111.46), "Frame", (("A", "Reroute.010", "Output"), ("B", "Reroute.009", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (-760.8, 784.47), None, (("A", "Math.018", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (403.15, -48.26), "Frame", (("A", "Math.001", "Value"), ("B", "Group Input", "Tolerence"), )),
            "Frame": ("NodeFrame", (-432.29, 375.71), None, ()),
            "Frame.001": ("NodeFrame", (-258.88, 185.65), None, ()),
            "Frame.002": ("NodeFrame", (-1141.94, 601.98), None, ()),
            "Frame.003": ("NodeFrame", (190.86, -17.12), None, ()),
            "Frame.005": ("NodeFrame", (361.59, -203.42), "Frame.003", ()),
            "Group Input": ("NodeGroupInput", (-1619.65, 490.03), None, ()),
            "Group Output": ("NodeGroupOutput", (1486.18, 273.51), None, (("2 Separate Curves", "Boolean Math", "Boolean"), ("Sol 1", "Math.007", "Value"), ("Sol 2", "Math.016", "Value"), ("Zero 1", "Math.034", "Value"), ("Zero 2", "Math.036", "Value"), ("t", "Math.020", "Value"), )),
            "Index.004": ("GeometryNodeInputIndex", (30.41, -67.1), "Frame.002", ()),
            "Math": ("ShaderNodeMath", (75.51, -70.7), "Frame", (("Value", "Reroute.010", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Math.001": ("ShaderNodeMath", (241.4, -77.19), "Frame", (("Value", "Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (74.44, -58.29), "Frame.003", (("Value", "Reroute.012", "Output"), )),
            "Math.005": ("ShaderNodeMath", (74.44, -94.43), "Frame.003", (("Value", "Reroute.004", "Output"), )),
            "Math.006": ("ShaderNodeMath", (433.31, -40.3), "Frame.003", (("Value", "Math.022", "Value"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.007": ("ShaderNodeMath", (694.47, -89.62), "Frame.003", (("Value", "Math.006", "Value"), ("Value#1", "Math.023", "Value"), )),
            "Math.008": ("ShaderNodeMath", (211.49, -39.97), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.009": ("ShaderNodeMath", (537.28, -51.42), "Frame.001", (("Value", "Math.008", "Value"), ("Value#1", "Math.012", "Value"), )),
            "Math.010": ("ShaderNodeMath", (706.26, -52.95), "Frame.001", (("Value", "Math.009", "Value"), )),
            "Math.011": ("ShaderNodeMath", (210.59, -83.07), "Frame.001", (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.012": ("ShaderNodeMath", (372.44, -99.25), "Frame.001", (("Value", "Math.011", "Value"), ("Value#1", "Math.014", "Value"), )),
            "Math.013": ("ShaderNodeMath", (30.33, -130.02), "Frame.001", (("Value", "Reroute.008", "Output"), )),
            "Math.014": ("ShaderNodeMath", (210.54, -129.69), "Frame.001", (("Value", "Math.013", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.015": ("ShaderNodeMath", (433.79, -74.91), "Frame.003", (("Value", "Math.022", "Value"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.016": ("ShaderNodeMath", (694.47, -123.41), "Frame.003", (("Value", "Math.015", "Value"), ("Value#1", "Math.023", "Value"), )),
            "Math.018": ("ShaderNodeMath", (206.5, -117.63), "Frame.002", (("Value", "Index.004", "Index"), ("Value#1", "Group Input", "Resolution"), )),
            "Math.019": ("ShaderNodeMath", (386.66, -35.79), "Frame.002", (("Value", "Math.018", "Value"), )),
            "Math.020": ("ShaderNodeMath", (618.42, 636.96), None, (("Value", "Math.019", "Value"), )),
            "Math.021": ("ShaderNodeMath", (261.95, -88.67), "Frame.003", (("Value", "Math.005", "Value"), ("Value#1", "Reroute", "Output"), )),
            "Math.022": ("ShaderNodeMath", (261.96, -46.46), "Frame.003", (("Value", "Math.021", "Value"), ("Value#1", "Math.004", "Value"), )),
            "Math.023": ("ShaderNodeMath", (413.84, -145.25), "Frame.003", (("Value", "Reroute.004", "Output"), )),
            "Math.033": ("ShaderNodeMath", (87.78, -56.08), "Frame.005", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.034": ("ShaderNodeMath", (273.25, -59.96), "Frame.005", (("Value", "Math.033", "Value"), ("Value#1", "Math.023", "Value"), )),
            "Math.035": ("ShaderNodeMath", (85.86, -93.11), "Frame.005", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.036": ("ShaderNodeMath", (276.7, -97.91), "Frame.005", (("Value", "Math.035", "Value"), ("Value#1", "Math.023", "Value"), )),
            "Reroute": ("NodeReroute", (35.21, -243.29), "Frame.003", (("Input", "Reroute.005", "Output"), )),
            "Reroute.001": ("NodeReroute", (174.47, -47.82), "Frame.001", (("Input", "Reroute.015", "Output"), )),
            "Reroute.002": ("NodeReroute", (174.47, -92.46), "Frame.001", (("Input", "Reroute.005", "Output"), )),
            "Reroute.003": ("NodeReroute", (49.89, -41.06), "Frame.005", (("Input", "Math.021", "Value"), )),
            "Reroute.004": ("NodeReroute", (35.21, -209.29), "Frame.003", (("Input", "Reroute.019", "Output"), )),
            "Reroute.005": ("NodeReroute", (-624.83, 87.96), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -101.65), "Frame.005", (("Input", "Reroute.011", "Output"), )),
            "Reroute.007": ("NodeReroute", (407.35, -82.3), "Frame.003", (("Input", "Math.010", "Value"), )),
            "Reroute.008": ("NodeReroute", (-411.54, 55.94), None, (("Input", "Math.019", "Value"), )),
            "Reroute.009": ("NodeReroute", (35.21, -140.17), "Frame", (("Input", "Reroute.013", "Output"), )),
            "Reroute.010": ("NodeReroute", (38.05, -109.2), "Frame", (("Input", "Reroute.022", "Output"), )),
            "Reroute.011": ("NodeReroute", (35.21, -277.29), "Frame.003", (("Input", "Reroute.015", "Output"), )),
            "Reroute.012": ("NodeReroute", (35.21, -175.29), "Frame.003", (("Input", "Reroute.008", "Output"), )),
            "Reroute.013": ("NodeReroute", (-1065.48, 237.33), None, (("Input", "Group Input", "R2"), )),
            "Reroute.015": ("NodeReroute", (-778.35, 123.15), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.019": ("NodeReroute", (-1065.48, 285.13), None, (("Input", "Group Input", "Tilt"), )),
            "Reroute.022": ("NodeReroute", (-1065.48, 261.23), None, (("Input", "Group Input", "R1"), )),
        }