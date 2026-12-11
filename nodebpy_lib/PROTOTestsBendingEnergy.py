from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierDerivatives import SPBezierDerivatives
from nodebpy_lib.SPCurvatureDerivative import SPCurvatureDerivative
from nodebpy_lib.SPCurvatureSecondDerivative import SPCurvatureSecondDerivative
from nodebpy_lib.SPCurveCurvature import SPCurveCurvature
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPCurveTorsionFromDerivatives import SPCurveTorsionFromDerivatives
from nodebpy_lib.SPFrenetSerretInvariantsWRONG import SPFrenetSerretInvariantsWRONG
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPTorsionDerivative import SPTorsionDerivative


class PROTOTestsBendingEnergy(CustomGeometryGroup):
    _name = "PROTO Tests bending energy"
    _tree_properties = {"default_group_node_width": 130, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        res = tree.inputs.integer("res", 16, description="Number of vertices on the line", min_value=1, max_value=10000)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_curvature_derivative = SPCurvatureDerivative().props(width=259.48)
        sp_curve_meshing = SPCurveMeshing(Geometry=geometry, Resolution=res, **{"Control Polygon": True}, Combs=True, Scale=0.03).props(width=258.68)
        _sp_frenet_serret_invariants_wrong = SPFrenetSerretInvariantsWRONG().props(width=259.48)
        mesh_line = g.MeshLine.end_points((res + 1).props(hide=True), offset=(1.0, 0.0, 0.0))
        domain_size = g.DomainSize(mesh_line).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry).props(hide=True)).props(hide=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh, "Fallback Resolution": res}).props(width=258.68)
        reroute = g.Reroute(input=g.Reroute(input=mesh_line.o.mesh).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(sp_segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        sp_bezier_derivatives = SPBezierDerivatives(**{"Bezier CP": curve_to_mesh}, Parameter=(g.Index().o.index / res).props(width=134.4, hide=True), **{"Sample Count": domain_size.o.point_count}, Rational=rational.output).props(width=221.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame("energy Favorizes short curves too much"):
                _special_characters = g.SpecialCharacters()
                transform_geometry = g.TransformGeometry(geometry=g.StringToCurves(string=g.String("Energy"), size=0.04).props(width=190.0), translation=(0.0, 0.07, 0.0)).props(width=140.0)
                reroute_3 = g.Reroute(input=sp_bezier_derivatives.o.acceleration.length()).props(width=19.0)
                math_1 = reroute_3.o.output * reroute_3
                join_strings = g.JoinStrings((g.String("Total :"), g.AttributeStatistic.point.float(reroute_2, attribute=math_1 / res).o.sum.to_string(3)), delimiter=" ")
                transform_geometry_1 = g.TransformGeometry(geometry=g.StringToCurves(string=join_strings, size=0.04).props(width=190.0), translation=(0.0, -0.05, 0.0)).props(width=140.0)
            extrude_mesh = g.ExtrudeMesh.vertices(reroute_2, offset=g.Vector((0.0, 1.0, 0.0)), offset_scale=math_1 / 100.0)
            transform_geometry_2 = g.TransformGeometry(geometry=g.JoinGeometry((extrude_mesh, transform_geometry, transform_geometry_1)), translation=(0.0, -0.38, 0.0)).props(width=140.0)
        with g.Frame():
            reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame():
                reroute_5 = g.Reroute(input=sp_bezier_derivatives.o.jerk.length()).props(width=19.0)
                math_2 = reroute_5.o.output * reroute_5
                join_strings_1 = g.JoinStrings((g.String("Total :"), g.AttributeStatistic.point.float(reroute_4, attribute=math_2 / res).o.sum.to_string(3)), delimiter=" ")
                transform_geometry_3 = g.TransformGeometry(geometry=g.StringToCurves(string=join_strings_1, size=0.04).props(width=190.0), translation=(0.0, -0.05, 0.0)).props(width=140.0)
            extrude_mesh_1 = g.ExtrudeMesh.vertices(reroute_4, offset=g.Vector((0.0, 1.0, 0.0)), offset_scale=math_2 / 500.0)
            transform_geometry_4 = g.TransformGeometry(geometry=g.JoinGeometry((extrude_mesh_1, transform_geometry_3)), translation=(0.0, -0.75, 0.0)).props(width=140.0)
        with g.Frame():
            reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame():
                reroute_7 = g.Reroute(input=sp_bezier_derivatives.o.snap.length()).props(width=19.0)
                math_3 = reroute_7.o.output * reroute_7
                join_strings_2 = g.JoinStrings((g.String("Total :"), g.AttributeStatistic.point.float(reroute_6, attribute=math_3 / res).o.sum.to_string(3)), delimiter=" ")
                transform_geometry_5 = g.TransformGeometry(geometry=g.StringToCurves(string=join_strings_2, size=0.04).props(width=190.0), translation=(0.0, -0.05, 0.0)).props(width=140.0)
            extrude_mesh_2 = g.ExtrudeMesh.vertices(reroute_6, offset=g.Vector((0.0, 1.0, 0.0)), offset_scale=math_3 / 100_000.0)
            transform_geometry_6 = g.TransformGeometry(geometry=g.JoinGeometry((extrude_mesh_2, transform_geometry_5)), translation=(0.0, -1.05, 0.0)).props(width=140.0)
        reroute_8 = g.Reroute(input=sp_bezier_derivatives.o.snap).props(width=19.0)
        reroute_9 = g.Reroute(input=sp_bezier_derivatives.o.jerk).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=sp_bezier_derivatives.o.tangent).props(width=19.0)
        reroute_12 = g.Reroute(input=sp_bezier_derivatives.o.acceleration).props(width=19.0)
        with g.Frame():
            reroute_13 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_14 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            sp_curve_curvature = SPCurveCurvature(Velocity=reroute_13, Acceleration=reroute_14).props(width=220.0)
            sp_curve_torsion_from_derivatives = SPCurveTorsionFromDerivatives(Velocity=reroute_13, Acceleration=reroute_14, Jerk=g.Reroute(input=reroute_9.o.output).props(width=19.0)).props(width=220.0)
        with g.Frame("Frenet frame"):
            reroute_15 = g.Reroute(input=sp_bezier_derivatives.o.tangent).props(width=19.0)
            reroute_16 = g.Reroute(input=sp_bezier_derivatives.o.acceleration).props(width=19.0)
            reroute_17 = g.Reroute(input=reroute_15.o.output.normalize()).props(label="T", width=19.0)
            with g.Frame("Unit Normal"):
                reroute_18 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
                reroute_19 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
                reroute_20 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
                vector_math = (reroute_18.o.output - reroute_20.o.output * reroute_18.o.output.dot(reroute_20)) / (sp_curve_curvature.o.k * reroute_19.o.output.dot(reroute_19))
            reroute_21 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
            _reroute_22 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            reroute_23 = g.Reroute(input=vector_math).props(label="N", width=19.0)
            with g.Frame("Binormal"):
                vector_math_1 = reroute_21.o.output.cross(vector_math)
            _reroute_24 = g.Reroute(input=vector_math_1).props(label="B", width=19.0)
        math_4 = SPCurveCurvature(Velocity=reroute_13, Acceleration=reroute_14).props(width=220.0).o.k * 0.18
        reroute_25 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        with g.Frame():
            reroute_27 = g.Reroute(input=sp_bezier_derivatives.o.jerk).props(width=19.0)
            reroute_28 = g.Reroute(input=sp_bezier_derivatives.o.tangent).props(width=19.0)
            reroute_29 = g.Reroute(input=sp_bezier_derivatives.o.acceleration).props(width=19.0)
            with g.Frame("v"):
                reroute_30 = g.Reroute(input=reroute_28.o.output.length()).props(label="v", width=19.0)
            reroute_31 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
            with g.Frame("v'"):
                reroute_32 = g.Reroute(input=reroute_28.o.output.dot(reroute_29) / reroute_30).props(label="v'", width=19.0)
            with g.Frame("v''"):
                reroute_33 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
                math_5 = (reroute_33.o.output.dot(reroute_33) + reroute_28.o.output.dot(reroute_27)).props(hide=True)
                math_6 = (math_5 - (reroute_32.o.output * reroute_32).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                reroute_34 = g.Reroute(input=math_6 / reroute_30).props(label="v''", width=19.0)
            reroute_35 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
            reroute_36 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
        _reroute_37 = g.Reroute(input=sp_curve_torsion_from_derivatives.o._).props(width=19.0)
        _string_to_curves = g.StringToCurves(string="Curvature derivative", size=0.05).props(width=190.0)
        reroute_38 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
        sp_curvature_derivative_1 = SPCurvatureDerivative(k=sp_curve_curvature, v=reroute_31, **{"v'": reroute_35}, N=reroute_23, Velocity=reroute_26, Acceleration=reroute_25, Jerk=reroute_10).props(width=180.0)
        index_switch = g.IndexSwitch.float(1, (math_4, sp_curvature_derivative_1.o.dk_dt * -0.01999998))
        with g.Frame():
            transform_geometry_7 = g.TransformGeometry(geometry=g.StringToCurves(string="Curvature derivative", size=0.04).props(width=190.0), translation=(0.0, 0.05, 0.0)).props(width=140.0)
            extrude_mesh_3 = g.ExtrudeMesh.vertices(reroute_1, offset=g.Vector((0.0, 1.0, 0.0)), offset_scale=index_switch)
            join_geometry = g.JoinGeometry((extrude_mesh_3, transform_geometry_7))
        reroute_39 = g.Reroute(input=reroute_35.o.output).props(width=19.0)
        _sp_torsion_derivative = SPTorsionDerivative(τ=sp_curve_torsion_from_derivatives, k=sp_curve_curvature, **{"dk/dt": sp_curvature_derivative_1}, v=reroute_38, **{"v'": reroute_39}, Velocity=reroute_26, Acceleration=reroute_25, Jerk=reroute_10, Snap=reroute_8).props(width=180.0)
        sp_curvature_second_derivative = SPCurvatureSecondDerivative(k=sp_curve_curvature, **{"k'": sp_curvature_derivative_1}, v=reroute_38, **{"v'": reroute_39, "v''": g.Reroute(input=reroute_36.o.output).props(width=19.0)}, Velocity=reroute_26, Acceleration=reroute_25, Jerk=reroute_10, Snap=reroute_8).props(width=220.0)
        _reroute_40 = g.Reroute(input=sp_curvature_second_derivative.o.d2k_dt2).props(label="d²k/dt²", width=19.0)
        _reroute_41 = g.Reroute(input=sp_curvature_derivative_1.o.dk_dt).props(label="dk/dt", width=19.0)
        join_geometry_1 = g.JoinGeometry((join_geometry, transform_geometry_2, transform_geometry_4, transform_geometry_6))
        transform_geometry_8 = g.TransformGeometry(geometry=join_geometry_1, translation=(0.1, 0.0, 0.0)).props(width=140.0)
        join_geometry_2 = g.JoinGeometry((sp_curve_meshing, transform_geometry_8))

        join_geometry_2 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (645.85, -107.06), "Frame.003", (("Attribute", "Math.010", "Value"), ("Geometry", "Reroute.026", "Output"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (645.62, -38.63), "Frame.011", (("Attribute", "Math.013", "Value"), ("Geometry", "Reroute.033", "Output"), )),
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (645.98, -38.7), "Frame.013", (("Attribute", "Math.016", "Value"), ("Geometry", "Reroute.037", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (98.41, 17.29), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (812.93, -116.51), None, (("Geometry", "Mesh Line", "Mesh"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (308.7, -30.11), "Frame.010", (("Mesh", "Reroute.002", "Output"), ("Offset", "Vector", "Vector"), ("Offset Scale", "Index Switch", "Output"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (738.85, -36.0), "Frame.008", (("Mesh", "Reroute.026", "Output"), ("Offset", "Vector.001", "Vector"), ("Offset Scale", "Math.011", "Value"), )),
            "Extrude Mesh.002": ("GeometryNodeExtrudeMesh", (738.61, -35.9), "Frame.012", (("Mesh", "Reroute.033", "Output"), ("Offset", "Vector.002", "Vector"), ("Offset Scale", "Math.014", "Value"), )),
            "Extrude Mesh.003": ("GeometryNodeExtrudeMesh", (738.98, -35.98), "Frame.014", (("Mesh", "Reroute.037", "Output"), ("Offset", "Vector.003", "Vector"), ("Offset Scale", "Math.017", "Value"), )),
            "Frame": ("NodeFrame", (1689.15, -1875.67), None, ()),
            "Frame.001": ("NodeFrame", (2141.74, -1395.53), None, ()),
            "Frame.002": ("NodeFrame", (427.94, -114.88), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (30.18, -341.44), "Frame.008", ()),
            "Frame.004": ("NodeFrame", (1678.94, -536.79), None, ()),
            "Frame.005": ("NodeFrame", (316.8, -30.18), "Frame", ()),
            "Frame.006": ("NodeFrame", (316.8, -210.18), "Frame", ()),
            "Frame.007": ("NodeFrame", (319.01, -448.41), "Frame", ()),
            "Frame.008": ("NodeFrame", (4771.06, -832.76), None, ()),
            "Frame.009": ("NodeFrame", (1393.77, -463.24), "Frame.004", ()),
            "Frame.010": ("NodeFrame", (5055.35, 17.47), None, ()),
            "Frame.011": ("NodeFrame", (30.18, -409.76), "Frame.012", ()),
            "Frame.012": ("NodeFrame", (4836.18, -2216.65), None, ()),
            "Frame.013": ("NodeFrame", (30.18, -409.76), "Frame.014", ()),
            "Frame.014": ("NodeFrame", (4762.06, -3194.47), None, ()),
            "Group": ("GeometryNodeGroup", (120.38, -205.72), "Frame.001", (("Acceleration", "Reroute.009", "Output"), ("Velocity", "Reroute.011", "Output"), )),
            "Group Input": ("NodeGroupInput", (-543.64, -28.23), None, ()),
            "Group Output": ("NodeGroupOutput", (7696.23, 31.53), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (119.68, -30.04), "Frame.001", (("Acceleration", "Reroute.009", "Output"), ("Jerk", "Reroute.012", "Output"), ("Velocity", "Reroute.011", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (554.22, -653.55), None, ()),
            "Group.004": ("GeometryNodeGroup", (239.42, -408.62), None, (("Fallback Resolution", "Group Input", "res"), ("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Group.005": ("GeometryNodeGroup", (454.91, 421.77), None, (("Geometry", "Group Input", "Geometry"), ("Resolution", "Group Input", "res"), )),
            "Group.006": ("GeometryNodeGroup", (841.02, -649.67), None, ()),
            "Group.007": ("GeometryNodeGroup", (3613.37, -1261.64), None, (("Acceleration", "Reroute.023", "Output"), ("Jerk", "Reroute.008", "Output"), ("N", "Reroute.018", "Output"), ("Velocity", "Reroute.024", "Output"), ("k", "Group", "k"), ("v", "Reroute.045", "Output"), ("v'", "Reroute.027", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (3931.48, -1885.41), None, (("Acceleration", "Reroute.023", "Output"), ("Jerk", "Reroute.008", "Output"), ("Snap", "Reroute", "Output"), ("Velocity", "Reroute.024", "Output"), ("k", "Group", "k"), ("k'", "Group.007", "dk/dt"), ("v", "Reroute.030", "Output"), ("v'", "Reroute.022", "Output"), ("v''", "Reroute.035", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (3928.44, -1400.76), None, (("Acceleration", "Reroute.023", "Output"), ("Jerk", "Reroute.008", "Output"), ("Snap", "Reroute", "Output"), ("Velocity", "Reroute.024", "Output"), ("dk/dt", "Group.007", "dk/dt"), ("k", "Group", "k"), ("v", "Reroute.030", "Output"), ("v'", "Reroute.022", "Output"), ("τ", "Group.002", "τ"), )),
            "Group.010": ("GeometryNodeGroup", (3515.68, -780.21), None, (("Acceleration", "Reroute.009", "Output"), ("Velocity", "Reroute.011", "Output"), )),
            "Group.024": ("GeometryNodeGroup", (1091.08, -104.61), None, (("Bezier CP", "Curve to Mesh", "Mesh"), ("Parameter", "Math.005", "Value"), ("Rational", "Separate Bundle", "Rational"), ("Sample Count", "Domain Size", "Point Count"), )),
            "Index": ("GeometryNodeInputIndex", (838.51, 142.78), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (4156.63, -609.82), None, (("0", "Math.006", "Value"), ("1", "Math.007", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-178.56, -97.54), None, (("Value", "Group Input", "res"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (7459.38, 37.72), None, (("Geometry", "Group.005", "Geometry"), ("Geometry", "Transform Geometry.003", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (612.28, -85.22), "Frame.010", (("Geometry", "Extrude Mesh", "Mesh"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (1643.93, -148.23), "Frame.008", (("Geometry", "Extrude Mesh.001", "Mesh"), ("Geometry", "Transform Geometry", "Geometry"), ("Geometry", "Transform Geometry.004", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (7570.93, -1541.85), None, (("Geometry", "Join Geometry.001", "Geometry"), ("Geometry", "Transform Geometry.002", "Geometry"), ("Geometry", "Transform Geometry.006", "Geometry"), ("Geometry", "Transform Geometry.008", "Geometry"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (1643.69, -148.12), "Frame.012", (("Geometry", "Extrude Mesh.002", "Mesh"), ("Geometry", "Transform Geometry.007", "Geometry"), )),
            "Join Geometry.005": ("GeometryNodeJoinGeometry", (1644.06, -148.2), "Frame.014", (("Geometry", "Extrude Mesh.003", "Mesh"), ("Geometry", "Transform Geometry.009", "Geometry"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (1055.85, -385.38), "Frame.003", (("Strings", "String.001", "String"), ("Strings", "Value to String", "String"), )),
            "Join Strings.002": ("GeometryNodeStringJoin", (1017.78, -104.31), "Frame.011", (("Strings", "String.003", "String"), ("Strings", "Value to String.001", "String"), )),
            "Join Strings.003": ("GeometryNodeStringJoin", (1018.15, -104.38), "Frame.013", (("Strings", "String.004", "String"), ("Strings", "Value to String.002", "String"), )),
            "Math": ("ShaderNodeMath", (392.34, -116.57), "Frame.007", (("Value", "Reroute.031", "Output"), ("Value#1", "Reroute.031", "Output"), )),
            "Math.001": ("ShaderNodeMath", (510.56, -181.75), "Frame.002", (("Value", "Group", "k"), ("Value#1", "Vector Math.023", "Value"), )),
            "Math.002": ("ShaderNodeMath", (516.18, -88.88), "Frame.007", (("Value", "Math.003", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.003": ("ShaderNodeMath", (360.52, -71.75), "Frame.007", (("Value", "Vector Math.024", "Value"), ("Value#1", "Vector Math.025", "Value"), )),
            "Math.004": ("ShaderNodeMath", (710.86, -112.54), "Frame.007", (("Value", "Math.002", "Value"), ("Value#1", "Reroute.032", "Output"), )),
            "Math.005": ("ShaderNodeMath", (840.81, 80.51), None, (("Value", "Index", "Index"), ("Value#1", "Group Input", "res"), )),
            "Math.006": ("ShaderNodeMath", (3737.29, -522.83), None, (("Value", "Group.010", "k"), )),
            "Math.007": ("ShaderNodeMath", (3911.6, -706.1), None, (("Value", "Group.007", "dk/dt"), )),
            "Math.008": ("ShaderNodeMath", (224.1, -36.14), "Frame.006", (("Value", "Vector Math.037", "Value"), ("Value#1", "Reroute.032", "Output"), )),
            "Math.009": ("ShaderNodeMath", (196.43, -320.99), "Frame.003", (("Value", "Reroute.016", "Output"), ("Value#1", "Reroute.016", "Output"), )),
            "Math.010": ("ShaderNodeMath", (426.27, -308.83), "Frame.003", (("Value", "Math.009", "Value"), ("Value#1", "Group Input", "res"), )),
            "Math.011": ("ShaderNodeMath", (510.03, -184.8), "Frame.008", (("Value", "Math.009", "Value"), )),
            "Math.012": ("ShaderNodeMath", (196.2, -252.55), "Frame.011", (("Value", "Reroute.029", "Output"), ("Value#1", "Reroute.029", "Output"), )),
            "Math.013": ("ShaderNodeMath", (426.03, -240.4), "Frame.011", (("Value", "Math.012", "Value"), ("Value#1", "Group Input", "res"), )),
            "Math.014": ("ShaderNodeMath", (509.8, -184.69), "Frame.012", (("Value", "Math.012", "Value"), )),
            "Math.015": ("ShaderNodeMath", (196.56, -252.63), "Frame.013", (("Value", "Reroute.036", "Output"), ("Value#1", "Reroute.036", "Output"), )),
            "Math.016": ("ShaderNodeMath", (426.4, -240.48), "Frame.013", (("Value", "Math.015", "Value"), ("Value#1", "Group Input", "res"), )),
            "Math.017": ("ShaderNodeMath", (510.16, -184.77), "Frame.014", (("Value", "Math.015", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-0.33, -91.31), None, (("Count", "Integer Math", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (98.36, 67.73), None, (("Mesh", "Group Input", "Geometry"), )),
            "Reroute": ("NodeReroute", (3444.59, -1852.47), None, (("Input", "Group.024", "Snap"), )),
            "Reroute.001": ("NodeReroute", (35.21, -423.25), "Frame.004", (("Input", "Group.024", "Tangent"), )),
            "Reroute.002": ("NodeReroute", (4170.07, -54.03), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.003": ("NodeReroute", (1068.48, -40.93), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.004": ("NodeReroute", (1978.67, -1824.4), None, (("Input", "Group.024", "Jerk"), )),
            "Reroute.005": ("NodeReroute", (1374.53, -63.13), "Frame.004", (("Input", "Reroute.007", "Output"), )),
            "Reroute.006": ("NodeReroute", (46.56, -447.17), "Frame.004", (("Input", "Group.024", "Acceleration"), )),
            "Reroute.007": ("NodeReroute", (369.48, -70.53), "Frame.004", (("Input", "Vector Math.019", "Vector"), )),
            "Reroute.008": ("NodeReroute", (3444.59, -1827.9), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.009": ("NodeReroute", (35.21, -229.37), "Frame.001", (("Input", "Reroute.014", "Output"), )),
            "Reroute.010": ("NodeReroute", (510.13, -40.93), None, (("Input", "Mesh Line", "Mesh"), )),
            "Reroute.011": ("NodeReroute", (35.21, -195.37), "Frame.001", (("Input", "Reroute.013", "Output"), )),
            "Reroute.012": ("NodeReroute", (35.21, -263.37), "Frame.001", (("Input", "Reroute.004", "Output"), )),
            "Reroute.013": ("NodeReroute", (1974.37, -1770.69), None, (("Input", "Group.024", "Tangent"), )),
            "Reroute.014": ("NodeReroute", (1974.82, -1797.83), None, (("Input", "Group.024", "Acceleration"), )),
            "Reroute.015": ("NodeReroute", (35.21, -118.65), "Frame.007", (("Input", "Reroute.055", "Output"), )),
            "Reroute.016": ("NodeReroute", (163.3, -404.07), "Frame.003", (("Input", "Vector Math.001", "Value"), )),
            "Reroute.017": ("NodeReroute", (1640.16, -489.83), "Frame.004", (("Input", "Reroute.005", "Output"), )),
            "Reroute.018": ("NodeReroute", (1640.16, -523.83), "Frame.004", (("Input", "Vector Math.022", "Vector"), )),
            "Reroute.019": ("NodeReroute", (35.21, -331.55), "Frame.002", (("Input", "Reroute.006", "Output"), )),
            "Reroute.020": ("NodeReroute", (47.78, -238.75), "Frame.002", (("Input", "Reroute.007", "Output"), )),
            "Reroute.021": ("NodeReroute", (35.64, -307.13), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.022": ("NodeReroute", (3683.53, -2129.71), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.023": ("NodeReroute", (3444.59, -1803.33), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.024": ("NodeReroute", (3444.59, -1778.76), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.025": ("NodeReroute", (1640.16, -557.83), "Frame.004", (("Input", "Vector Math.026", "Vector"), )),
            "Reroute.026": ("NodeReroute", (244.2, -175.29), "Frame.008", (("Input", "Reroute.002", "Output"), )),
            "Reroute.027": ("NodeReroute", (1437.56, -171.04), "Frame", (("Input", "Reroute.031", "Output"), )),
            "Reroute.028": ("NodeReroute", (1437.56, -205.04), "Frame", (("Input", "Reroute.046", "Output"), )),
            "Reroute.029": ("NodeReroute", (163.07, -335.64), "Frame.011", (("Input", "Vector Math.002", "Value"), )),
            "Reroute.030": ("NodeReroute", (3668.55, -2108.78), None, (("Input", "Reroute.045", "Output"), )),
            "Reroute.031": ("NodeReroute", (407.06, -83.16), "Frame.006", (("Input", "Math.008", "Value"), )),
            "Reroute.032": ("NodeReroute", (186.63, -76.55), "Frame.005", (("Input", "Vector Math.036", "Value"), )),
            "Reroute.033": ("NodeReroute", (243.97, -175.19), "Frame.012", (("Input", "Reroute.002", "Output"), )),
            "Reroute.035": ("NodeReroute", (3691.75, -2157.08), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.036": ("NodeReroute", (163.43, -335.71), "Frame.013", (("Input", "Vector Math.003", "Value"), )),
            "Reroute.037": ("NodeReroute", (244.33, -175.26), "Frame.014", (("Input", "Reroute.002", "Output"), )),
            "Reroute.039": ("NodeReroute", (4198.26, -1915.28), None, (("Input", "Group.008", "d²k/dt²"), )),
            "Reroute.045": ("NodeReroute", (1437.56, -137.04), "Frame", (("Input", "Reroute.032", "Output"), )),
            "Reroute.046": ("NodeReroute", (880.34, -126.32), "Frame.007", (("Input", "Math.004", "Value"), )),
            "Reroute.050": ("NodeReroute", (4198.37, -1850.41), None, (("Input", "Group.007", "dk/dt"), )),
            "Reroute.051": ("NodeReroute", (35.21, -488.68), "Frame", (("Input", "Group.024", "Jerk"), )),
            "Reroute.053": ("NodeReroute", (35.21, -420.68), "Frame", (("Input", "Group.024", "Tangent"), )),
            "Reroute.055": ("NodeReroute", (35.21, -454.68), "Frame", (("Input", "Group.024", "Acceleration"), )),
            "Reroute.056": ("NodeReroute", (4115.8, -1378.59), None, (("Input", "Group.002", "τ"), )),
            "Separate Bundle": ("NodeSeparateBundle", (701.85, -180.15), None, (("Bundle", "Group.004", "Segment Info"), )),
            "Special Characters": ("FunctionNodeInputSpecialCharacters", (836.34, -80.02), "Frame.003", ()),
            "String": ("FunctionNodeInputString", (839.86, -149.83), "Frame.003", ()),
            "String to Curves": ("GeometryNodeStringToCurves", (1253.58, -36.14), "Frame.003", (("String", "String", "String"), )),
            "String to Curves.001": ("GeometryNodeStringToCurves", (29.95, -383.24), "Frame.010", ()),
            "String to Curves.002": ("GeometryNodeStringToCurves", (4304.43, -1102.85), None, ()),
            "String to Curves.003": ("GeometryNodeStringToCurves", (1296.07, -415.53), "Frame.003", (("String", "Join Strings.001", "String"), )),
            "String to Curves.005": ("GeometryNodeStringToCurves", (1224.91, -74.25), "Frame.011", (("String", "Join Strings.002", "String"), )),
            "String to Curves.006": ("GeometryNodeStringToCurves", (1225.27, -74.33), "Frame.013", (("String", "Join Strings.003", "String"), )),
            "String.001": ("FunctionNodeInputString", (880.89, -404.22), "Frame.003", ()),
            "String.003": ("FunctionNodeInputString", (842.83, -123.15), "Frame.011", ()),
            "String.004": ("FunctionNodeInputString", (843.19, -123.22), "Frame.013", ()),
            "Transform Geometry": ("GeometryNodeTransform", (1452.65, -53.03), "Frame.003", (("Geometry", "String to Curves", "Curve Instances"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (248.54, -351.82), "Frame.010", (("Geometry", "String to Curves.001", "Curve Instances"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (1825.2, -147.39), "Frame.008", (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (7780.79, -1537.03), None, (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Transform Geometry.004": ("GeometryNodeTransform", (1495.14, -432.42), "Frame.003", (("Geometry", "String to Curves.003", "Curve Instances"), )),
            "Transform Geometry.006": ("GeometryNodeTransform", (1824.97, -147.29), "Frame.012", (("Geometry", "Join Geometry.004", "Geometry"), )),
            "Transform Geometry.007": ("GeometryNodeTransform", (1423.98, -91.14), "Frame.011", (("Geometry", "String to Curves.005", "Curve Instances"), )),
            "Transform Geometry.008": ("GeometryNodeTransform", (1825.33, -147.37), "Frame.014", (("Geometry", "Join Geometry.005", "Geometry"), )),
            "Transform Geometry.009": ("GeometryNodeTransform", (1424.35, -91.22), "Frame.013", (("Geometry", "String to Curves.006", "Curve Instances"), )),
            "Value to String": ("FunctionNodeValueToString", (891.21, -461.71), "Frame.003", (("Value", "Attribute Statistic", "Sum"), )),
            "Value to String.001": ("FunctionNodeValueToString", (853.15, -180.64), "Frame.011", (("Value", "Attribute Statistic.001", "Sum"), )),
            "Value to String.002": ("FunctionNodeValueToString", (853.51, -180.71), "Frame.013", (("Value", "Attribute Statistic.002", "Sum"), )),
            "Vector": ("FunctionNodeInputVector", (85.52, -190.76), "Frame.010", ()),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.25, -98.57), "Frame.003", (("Vector", "Group.024", "Acceleration"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (30.02, -30.14), "Frame.011", (("Vector", "Group.024", "Jerk"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (30.38, -30.21), "Frame.013", (("Vector", "Group.024", "Snap"), )),
            "Vector Math.018": ("ShaderNodeVectorMath", (513.47, -36.08), "Frame.002", (("Vector", "Reroute.019", "Output"), ("Vector#1", "Vector Math.021", "Vector"), )),
            "Vector Math.019": ("ShaderNodeVectorMath", (181.48, -35.78), "Frame.004", (("Vector", "Reroute.001", "Output"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (127.54, -161.99), "Frame.002", (("Vector", "Reroute.019", "Output"), ("Vector#1", "Reroute.020", "Output"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (320.71, -148.56), "Frame.002", (("Scale", "Vector Math.020", "Value"), ("Vector", "Reroute.020", "Output"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (700.69, -72.03), "Frame.002", (("Vector", "Vector Math.018", "Vector"), ("Vector#1", "Math.001", "Value"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (129.56, -294.9), "Frame.002", (("Vector", "Reroute.021", "Output"), ("Vector#1", "Reroute.021", "Output"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (101.03, -35.88), "Frame.007", (("Vector", "Reroute.015", "Output"), ("Vector#1", "Reroute.015", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (83.88, -192.56), "Frame.007", (("Vector", "Reroute.053", "Output"), ("Vector#1", "Reroute.051", "Output"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (30.44, -36.28), "Frame.009", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Vector Math.022", "Vector"), )),
            "Vector Math.036": ("ShaderNodeVectorMath", (30.0, -36.29), "Frame.005", (("Vector", "Reroute.053", "Output"), )),
            "Vector Math.037": ("ShaderNodeVectorMath", (30.06, -37.72), "Frame.006", (("Vector", "Reroute.053", "Output"), ("Vector#1", "Reroute.055", "Output"), )),
            "Vector.001": ("FunctionNodeInputVector", (499.53, -30.21), "Frame.008", ()),
            "Vector.002": ("FunctionNodeInputVector", (499.29, -30.11), "Frame.012", ()),
            "Vector.003": ("FunctionNodeInputVector", (499.66, -30.18), "Frame.014", ()),
        }