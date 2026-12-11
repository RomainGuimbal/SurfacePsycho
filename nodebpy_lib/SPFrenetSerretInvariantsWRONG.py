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