from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurvatureDerivative import SPCurvatureDerivative
from nodebpy_lib.SPCurvatureSecondDerivative import SPCurvatureSecondDerivative
from nodebpy_lib.SPCurveCurvature import SPCurveCurvature
from nodebpy_lib.SPCurveTorsionFromDerivatives import SPCurveTorsionFromDerivatives
from nodebpy_lib.SPTorsionDerivative import SPTorsionDerivative


class SPFrenetSerretInvariantsWRONG(CustomGeometryGroup):
    _name = "SP - Frenet-Serret Invariants WRONG"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 230, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), hide_value=True)
        jerk = tree.inputs.vector("Jerk", (0.0, 0.0, 0.0), hide_value=True)
        snap = tree.inputs.vector("Snap", (0.0, 0.0, 0.0), hide_value=True)
        tangent = tree.outputs.vector("Tangent")
        normal = tree.outputs.vector("Normal")
        binormal = tree.outputs.vector("Binormal")
        k = tree.outputs.float("k")
        dk_ds = tree.outputs.float("dk/ds")
        d2k_ds2 = tree.outputs.float("d²k/ds²")
        node = tree.outputs.float("τ")
        d_ds = tree.outputs.float("dτ/ds")

        reroute = g.Reroute(input=snap).props(width=19.0)
        reroute_1 = g.Reroute(input=jerk).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=velocity).props(width=19.0)
        reroute_4 = g.Reroute(input=acceleration).props(width=19.0)
        with g.Frame():
            reroute_5 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            sp_curve_curvature = SPCurveCurvature(Velocity=reroute_5, Acceleration=reroute_6).props(width=160.0)
            sp_curve_torsion_from_derivatives = SPCurveTorsionFromDerivatives(Velocity=reroute_5, Acceleration=reroute_6, Jerk=g.Reroute(input=reroute_1.o.output).props(width=19.0)).props(width=160.0)
        with g.Frame("Frenet frame"):
            reroute_7 = g.Reroute(input=velocity).props(width=19.0)
            reroute_8 = g.Reroute(input=acceleration).props(width=19.0)
            reroute_9 = g.Reroute(input=reroute_7.o.output.normalize()).props(label="T", width=19.0)
            with g.Frame("Unit Normal"):
                reroute_10 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
                reroute_11 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
                reroute_12 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
                vector_math = (reroute_10.o.output - reroute_12.o.output * reroute_10.o.output.dot(reroute_12)) / (sp_curve_curvature.o.k * reroute_11.o.output.dot(reroute_11))
            reroute_13 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            g.Reroute(input=reroute_13.o.output).props(width=19.0) >> tangent
            reroute_14 = g.Reroute(input=vector_math).props(label="N", width=19.0)
            with g.Frame("Binormal"):
                vector_math_1 = reroute_13.o.output.cross(vector_math)
            g.Reroute(input=vector_math_1).props(label="B", width=19.0) >> binormal
        reroute_15 = g.Reroute(input=sp_curve_curvature.o.k).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        with g.Frame():
            reroute_18 = g.Reroute(input=jerk).props(width=19.0)
            reroute_19 = g.Reroute(input=velocity).props(width=19.0)
            reroute_20 = g.Reroute(input=acceleration).props(width=19.0)
            with g.Frame("v"):
                reroute_21 = g.Reroute(input=reroute_19.o.output.length()).props(label="v", width=19.0)
            reroute_22 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            with g.Frame("v'"):
                reroute_23 = g.Reroute(input=reroute_19.o.output.dot(reroute_20) / reroute_21).props(label="v'", width=19.0)
            with g.Frame("v''"):
                reroute_24 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
                math_1 = (reroute_24.o.output.dot(reroute_24) + reroute_19.o.output.dot(reroute_18)).props(hide=True)
                math_2 = (math_1 - (reroute_23.o.output * reroute_23).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                reroute_25 = g.Reroute(input=math_2 / reroute_21).props(label="v''", width=19.0)
            reroute_26 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
            reroute_27 = g.Reroute(input=reroute_25.o.output).props(width=19.0)
        (
            g.Reroute(input=g.Reroute(input=sp_curve_torsion_from_derivatives.o._).props(width=19.0).o.output).props(width=19.0)
            >> node
        )
        _vector_math_2 = reroute_2.o.output.dot(reroute_14)
        reroute_28 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        sp_curvature_derivative = SPCurvatureDerivative(k=sp_curve_curvature, v=reroute_22, **{"v'": reroute_26}, N=reroute_14, Velocity=reroute_17, Acceleration=reroute_16, Jerk=reroute_2).props(width=180.0)
        math_3 = reroute_15.o.output * reroute_26
        reroute_29 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        sp_torsion_derivative = SPTorsionDerivative(τ=sp_curve_torsion_from_derivatives, k=sp_curve_curvature, **{"dk/dt": sp_curvature_derivative}, v=reroute_28, **{"v'": reroute_29}, Velocity=reroute_17, Acceleration=reroute_16, Jerk=reroute_2, Snap=reroute).props(width=180.0)
        sp_torsion_derivative.o.d_dt / reroute_28 >> d_ds
        reroute_30 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
        sp_curvature_second_derivative = SPCurvatureSecondDerivative(k=reroute_15, **{"k'": sp_curvature_derivative}, v=reroute_28, **{"v'": reroute_29, "v''": reroute_30}, Velocity=reroute_17, Acceleration=reroute_16, Jerk=reroute_2, Snap=reroute).props(width=220.0)
        _reroute_31 = g.Reroute(input=sp_curvature_second_derivative.o.d2k_dt2).props(label="d²k/dt²", width=19.0)
        reroute_32 = g.Reroute(input=sp_curvature_derivative.o.dk_dt).props(label="dk/dt", width=19.0)
        with g.Frame("d²k/ds²"):
            reroute_33 = g.Reroute(input=g.Reroute(input=sp_curve_curvature.o.k).props(width=19.0).o.output).props(width=19.0)
            reroute_34 = g.Reroute(input=g.Reroute(input=reroute_28.o.output).props(width=19.0).o.output).props(width=19.0)
            math_4 = reroute_34.o.output ** 3.0
            math_5 = g.Reroute(input=math_3).props(label="d²k/dt²", width=19.0).o.output / (reroute_34.o.output * reroute_34).props(hide=True)
            reroute_35 = g.Reroute(input=g.Reroute(input=reroute_29.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_36 = g.Reroute(input=reroute_35.o.output).props(width=19.0)
            math_6 = 3.0 * (reroute_36.o.output * reroute_36) * reroute_33 / reroute_34.o.output ** 4.0 - g.Reroute(input=reroute_30.o.output).props(width=19.0).o.output * reroute_33 / math_4
            math_7 = (3.0 * reroute_35 * g.Reroute(input=reroute_32.o.output).props(label="dk/dt", width=19.0)).props(hide=True)
            math_8 = math_5 - math_7 / math_4 + math_6
        with g.Frame("d²k/ds²"):
            reroute_37 = g.Reroute(input=reroute_28.o.output).props(width=19.0)
            math_9 = g.Reroute(input=reroute_32.o.output).props(label="k'", width=19.0).o.output * g.Reroute(input=reroute_29.o.output).props(width=19.0)
            _math_10 = (g.Reroute(input=math_3).props(label="k''", width=19.0).o.output * reroute_37 - math_9) / reroute_37.o.output ** 3.0
        reroute_32.o.output / reroute_28 >> dk_ds
        reroute_38 = g.Reroute(input=math_8).props(width=19.0)
        viewer = g.Viewer()
        viewer.items.float(reroute_38, "Value")
        g.Frame("s is the arc length parametrization").props(width=70.41, height=76.27)

        reroute_14 >> normal
        sp_curve_curvature >> k
        reroute_38 >> d2k_ds2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-1712.29, -30.14), None, ()),
            "Frame.001": ("NodeFrame", (-1227.05, 735.35), None, ()),
            "Frame.002": ("NodeFrame", (427.94, -115.41), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (1626.25, 1732.8), None, ()),
            "Frame.004": ("NodeFrame", (-1724.95, 1524.21), None, ()),
            "Frame.005": ("NodeFrame", (316.76, -30.18), "Frame", ()),
            "Frame.006": ("NodeFrame", (316.76, -209.65), "Frame", ()),
            "Frame.007": ("NodeFrame", (319.01, -447.88), "Frame", ()),
            "Frame.009": ("NodeFrame", (1394.06, -463.76), "Frame.004", ()),
            "Frame.010": ("NodeFrame", (3614.25, 575.2), None, ()),
            "Frame.011": ("NodeFrame", (1631.39, 2561.86), None, ()),
            "Group": ("GeometryNodeGroup", (120.38, -205.91), "Frame.001", (("Acceleration", "Reroute.009", "Output"), ("Velocity", "Reroute.011", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2099.5, 286.91), None, ()),
            "Group Output": ("NodeGroupOutput", (3830.89, 73.04), None, (("Binormal", "Reroute.025", "Output"), ("Normal", "Reroute.018", "Output"), ("Tangent", "Reroute.017", "Output"), ("dk/ds", "Math.012", "Value"), ("d²k/ds²", "Reroute.006", "Output"), ("dτ/ds", "Math.029", "Value"), ("k", "Group", "k"), ("τ", "Reroute.016", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (119.68, -30.23), "Frame.001", (("Acceleration", "Reroute.009", "Output"), ("Jerk", "Reroute.012", "Output"), ("Velocity", "Reroute.011", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (178.76, 560.81), None, (("Acceleration", "Reroute.023", "Output"), ("Jerk", "Reroute.008", "Output"), ("N", "Reroute.018", "Output"), ("Velocity", "Reroute.024", "Output"), ("k", "Group", "k"), ("v", "Reroute.045", "Output"), ("v'", "Reroute.027", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (628.4, 53.2), None, (("Acceleration", "Reroute.023", "Output"), ("Jerk", "Reroute.008", "Output"), ("Snap", "Reroute", "Output"), ("Velocity", "Reroute.024", "Output"), ("k", "Reroute.002", "Output"), ("k'", "Group.003", "dk/dt"), ("v", "Reroute.022", "Output"), ("v'", "Reroute.010", "Output"), ("v''", "Reroute.030", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (550.56, 659.72), None, (("Acceleration", "Reroute.023", "Output"), ("Jerk", "Reroute.008", "Output"), ("Snap", "Reroute", "Output"), ("Velocity", "Reroute.024", "Output"), ("dk/dt", "Group.003", "dk/dt"), ("k", "Group", "k"), ("v", "Reroute.022", "Output"), ("v'", "Reroute.010", "Output"), ("τ", "Group.002", "τ"), )),
            "Math": ("ShaderNodeMath", (392.34, -116.69), "Frame.007", (("Value", "Reroute.031", "Output"), ("Value#1", "Reroute.031", "Output"), )),
            "Math.001": ("ShaderNodeMath", (510.56, -181.73), "Frame.002", (("Value", "Group", "k"), ("Value#1", "Vector Math.023", "Value"), )),
            "Math.002": ("ShaderNodeMath", (516.17, -88.99), "Frame.007", (("Value", "Math.003", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.003": ("ShaderNodeMath", (360.52, -71.86), "Frame.007", (("Value", "Vector Math.024", "Value"), ("Value#1", "Vector Math.025", "Value"), )),
            "Math.004": ("ShaderNodeMath", (710.86, -112.65), "Frame.007", (("Value", "Math.002", "Value"), ("Value#1", "Reroute.032", "Output"), )),
            "Math.005": ("ShaderNodeMath", (1613.66, 782.08), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.027", "Output"), )),
            "Math.008": ("ShaderNodeMath", (224.14, -36.26), "Frame.006", (("Value", "Vector Math.037", "Value"), ("Value#1", "Reroute.032", "Output"), )),
            "Math.012": ("ShaderNodeMath", (1730.91, 149.29), None, (("Value", "Reroute.050", "Output"), ("Value#1", "Reroute.022", "Output"), )),
            "Math.013": ("ShaderNodeMath", (403.04, -36.13), "Frame.003", (("Value", "Reroute.037", "Output"), ("Value#1", "Math.014", "Value"), )),
            "Math.014": ("ShaderNodeMath", (191.82, -178.75), "Frame.003", (("Value", "Reroute.029", "Output"), ("Value#1", "Reroute.029", "Output"), )),
            "Math.015": ("ShaderNodeMath", (909.18, -47.03), "Frame.003", (("Value", "Math.013", "Value"), ("Value#1", "Math.018", "Value"), )),
            "Math.016": ("ShaderNodeMath", (399.87, -196.43), "Frame.003", (("Value#1", "Reroute.033", "Output"), )),
            "Math.017": ("ShaderNodeMath", (574.03, -247.3), "Frame.003", (("Value", "Math.016", "Value"), ("Value#1", "Reroute.044", "Output"), )),
            "Math.018": ("ShaderNodeMath", (733.39, -210.91), "Frame.003", (("Value", "Math.017", "Value"), ("Value#1", "Math.019", "Value"), )),
            "Math.019": ("ShaderNodeMath", (399.46, -355.56), "Frame.003", (("Value", "Reroute.029", "Output"), )),
            "Math.020": ("ShaderNodeMath", (1286.93, -343.16), "Frame.003", (("Value", "Math.024", "Value"), ("Value#1", "Math.023", "Value"), )),
            "Math.021": ("ShaderNodeMath", (1522.49, -109.13), "Frame.003", (("Value", "Math.015", "Value"), ("Value#1", "Math.020", "Value"), )),
            "Math.022": ("ShaderNodeMath", (752.62, -400.55), "Frame.003", (("Value", "Reroute.042", "Output"), ("Value#1", "Reroute.036", "Output"), )),
            "Math.023": ("ShaderNodeMath", (993.54, -366.39), "Frame.003", (("Value", "Math.022", "Value"), ("Value#1", "Math.019", "Value"), )),
            "Math.024": ("ShaderNodeMath", (981.72, -539.44), "Frame.003", (("Value", "Math.028", "Value"), ("Value#1", "Math.025", "Value"), )),
            "Math.025": ("ShaderNodeMath", (375.7, -700.8), "Frame.003", (("Value", "Reroute.029", "Output"), )),
            "Math.026": ("ShaderNodeMath", (560.03, -546.62), "Frame.003", (("Value#1", "Math.027", "Value"), )),
            "Math.027": ("ShaderNodeMath", (390.69, -528.24), "Frame.003", (("Value", "Reroute.034", "Output"), ("Value#1", "Reroute.034", "Output"), )),
            "Math.028": ("ShaderNodeMath", (767.81, -568.79), "Frame.003", (("Value", "Math.026", "Value"), ("Value#1", "Reroute.036", "Output"), )),
            "Math.029": ("ShaderNodeMath", (1713.82, -72.15), None, (("Value", "Group.005", "dτ/dt"), ("Value#1", "Reroute.022", "Output"), )),
            "Math.030": ("ShaderNodeMath", (592.99, -36.02), "Frame.011", (("Value", "Reroute.047", "Output"), ("Value#1", "Reroute.049", "Output"), )),
            "Math.031": ("ShaderNodeMath", (586.8, -203.67), "Frame.011", (("Value", "Reroute.052", "Output"), ("Value#1", "Reroute.048", "Output"), )),
            "Math.032": ("ShaderNodeMath", (830.76, -83.1), "Frame.011", (("Value", "Math.030", "Value"), ("Value#1", "Math.031", "Value"), )),
            "Math.038": ("ShaderNodeMath", (1091.3, -94.11), "Frame.011", (("Value", "Math.032", "Value"), ("Value#1", "Math.042", "Value"), )),
            "Math.042": ("ShaderNodeMath", (835.73, -268.2), "Frame.011", (("Value", "Reroute.049", "Output"), )),
            "Reroute": ("NodeReroute", (-247.82, 170.32), None, (("Input", "Group Input", "Snap"), )),
            "Reroute.001": ("NodeReroute", (35.21, -423.76), "Frame.004", (("Input", "Group Input", "Velocity"), )),
            "Reroute.002": ("NodeReroute", (301.51, 92.33), None, (("Input", "Group", "k"), )),
            "Reroute.003": ("NodeReroute", (46.56, -447.69), "Frame.004", (("Input", "Group Input", "Acceleration"), )),
            "Reroute.004": ("NodeReroute", (-1398.16, 202.27), None, (("Input", "Group Input", "Jerk"), )),
            "Reroute.005": ("NodeReroute", (1374.53, -63.65), "Frame.004", (("Input", "Reroute.007", "Output"), )),
            "Reroute.006": ("NodeReroute", (3635.68, 1226.77), None, (("Input", "Math.021", "Value"), )),
            "Reroute.007": ("NodeReroute", (369.48, -71.04), "Frame.004", (("Input", "Vector Math.019", "Vector"), )),
            "Reroute.008": ("NodeReroute", (-239.65, 194.89), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.009": ("NodeReroute", (35.21, -229.55), "Frame.001", (("Input", "Reroute.014", "Output"), )),
            "Reroute.010": ("NodeReroute", (287.4, -126.85), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.011": ("NodeReroute", (35.21, -195.55), "Frame.001", (("Input", "Reroute.013", "Output"), )),
            "Reroute.012": ("NodeReroute", (35.21, -263.55), "Frame.001", (("Input", "Reroute.004", "Output"), )),
            "Reroute.013": ("NodeReroute", (-1402.46, 255.97), None, (("Input", "Group Input", "Velocity"), )),
            "Reroute.014": ("NodeReroute", (-1402.01, 228.83), None, (("Input", "Group Input", "Acceleration"), )),
            "Reroute.015": ("NodeReroute", (35.21, -118.76), "Frame.007", (("Input", "Reroute.055", "Output"), )),
            "Reroute.016": ("NodeReroute", (1724.34, -34.49), None, (("Input", "Reroute.056", "Output"), )),
            "Reroute.017": ("NodeReroute", (1640.16, -490.34), "Frame.004", (("Input", "Reroute.005", "Output"), )),
            "Reroute.018": ("NodeReroute", (1640.16, -524.34), "Frame.004", (("Input", "Vector Math.022", "Vector"), )),
            "Reroute.019": ("NodeReroute", (35.21, -331.53), "Frame.002", (("Input", "Reroute.003", "Output"), )),
            "Reroute.020": ("NodeReroute", (47.78, -238.73), "Frame.002", (("Input", "Reroute.007", "Output"), )),
            "Reroute.021": ("NodeReroute", (35.64, -307.12), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.022": ("NodeReroute", (267.06, -98.42), None, (("Input", "Reroute.045", "Output"), )),
            "Reroute.023": ("NodeReroute", (-231.48, 219.46), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.024": ("NodeReroute", (-223.31, 244.03), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.025": ("NodeReroute", (1640.16, -558.34), "Frame.004", (("Input", "Vector Math.026", "Vector"), )),
            "Reroute.026": ("NodeReroute", (145.15, -777.49), "Frame.003", (("Input", "Group", "k"), )),
            "Reroute.027": ("NodeReroute", (1437.56, -170.62), "Frame", (("Input", "Reroute.031", "Output"), )),
            "Reroute.028": ("NodeReroute", (1437.56, -204.62), "Frame", (("Input", "Reroute.046", "Output"), )),
            "Reroute.029": ("NodeReroute", (138.49, -197.9), "Frame.003", (("Input", "Reroute.041", "Output"), )),
            "Reroute.030": ("NodeReroute", (298.57, -164.03), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.031": ("NodeReroute", (407.1, -83.27), "Frame.006", (("Input", "Math.008", "Value"), )),
            "Reroute.032": ("NodeReroute", (186.66, -76.14), "Frame.005", (("Input", "Vector Math.036", "Value"), )),
            "Reroute.033": ("NodeReroute", (127.28, -348.22), "Frame.003", (("Input", "Reroute.038", "Output"), )),
            "Reroute.034": ("NodeReroute", (354.93, -636.38), "Frame.003", (("Input", "Reroute.033", "Output"), )),
            "Reroute.036": ("NodeReroute", (702.82, -762.2), "Frame.003", (("Input", "Reroute.026", "Output"), )),
            "Reroute.037": ("NodeReroute", (193.16, -841.81), "Frame.003", (("Input", "Math.005", "Value"), )),
            "Reroute.038": ("NodeReroute", (35.21, -528.54), "Frame.003", (("Input", "Reroute.010", "Output"), )),
            "Reroute.039": ("NodeReroute", (895.19, 23.33), None, (("Input", "Group.004", "d²k/dt²"), )),
            "Reroute.041": ("NodeReroute", (35.21, -494.54), "Frame.003", (("Input", "Reroute.022", "Output"), )),
            "Reroute.042": ("NodeReroute", (35.21, -562.54), "Frame.003", (("Input", "Reroute.030", "Output"), )),
            "Reroute.044": ("NodeReroute", (170.78, -808.56), "Frame.003", (("Input", "Reroute.050", "Output"), )),
            "Reroute.045": ("NodeReroute", (1437.56, -136.62), "Frame", (("Input", "Reroute.032", "Output"), )),
            "Reroute.046": ("NodeReroute", (880.34, -126.43), "Frame.007", (("Input", "Math.004", "Value"), )),
            "Reroute.047": ("NodeReroute", (191.3, -582.04), "Frame.011", (("Input", "Math.005", "Value"), )),
            "Reroute.048": ("NodeReroute", (35.21, -380.74), "Frame.011", (("Input", "Reroute.010", "Output"), )),
            "Reroute.049": ("NodeReroute", (35.21, -346.74), "Frame.011", (("Input", "Reroute.022", "Output"), )),
            "Reroute.050": ("NodeReroute", (794.49, 210.08), None, (("Input", "Group.003", "dk/dt"), )),
            "Reroute.051": ("NodeReroute", (35.21, -488.27), "Frame", (("Input", "Group Input", "Jerk"), )),
            "Reroute.052": ("NodeReroute", (168.91, -548.79), "Frame.011", (("Input", "Reroute.050", "Output"), )),
            "Reroute.053": ("NodeReroute", (35.21, -420.27), "Frame", (("Input", "Group Input", "Velocity"), )),
            "Reroute.055": ("NodeReroute", (35.21, -454.27), "Frame", (("Input", "Group Input", "Acceleration"), )),
            "Reroute.056": ("NodeReroute", (737.92, 681.9), None, (("Input", "Group.002", "τ"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1160.29, 768.03), None, (("Vector", "Reroute.008", "Output"), ("Vector#1", "Reroute.018", "Output"), )),
            "Vector Math.018": ("ShaderNodeVectorMath", (513.47, -36.06), "Frame.002", (("Vector", "Reroute.019", "Output"), ("Vector#1", "Vector Math.021", "Vector"), )),
            "Vector Math.019": ("ShaderNodeVectorMath", (181.48, -36.3), "Frame.004", (("Vector", "Reroute.001", "Output"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (127.54, -161.98), "Frame.002", (("Vector", "Reroute.019", "Output"), ("Vector#1", "Reroute.020", "Output"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (320.71, -148.54), "Frame.002", (("Scale", "Vector Math.020", "Value"), ("Vector", "Reroute.020", "Output"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (700.69, -72.01), "Frame.002", (("Vector", "Vector Math.018", "Vector"), ("Vector#1", "Math.001", "Value"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (129.56, -294.88), "Frame.002", (("Vector", "Reroute.021", "Output"), ("Vector#1", "Reroute.021", "Output"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (101.03, -35.99), "Frame.007", (("Vector", "Reroute.015", "Output"), ("Vector#1", "Reroute.015", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (83.88, -192.68), "Frame.007", (("Vector", "Reroute.053", "Output"), ("Vector#1", "Reroute.051", "Output"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (30.14, -36.26), "Frame.009", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Vector Math.022", "Vector"), )),
            "Vector Math.036": ("ShaderNodeVectorMath", (30.04, -35.88), "Frame.005", (("Vector", "Reroute.053", "Output"), )),
            "Vector Math.037": ("ShaderNodeVectorMath", (30.09, -37.83), "Frame.006", (("Vector", "Reroute.053", "Output"), ("Vector#1", "Reroute.055", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (3661.88, 1314.39), None, (("Value", "Reroute.006", "Output"), )),
        }