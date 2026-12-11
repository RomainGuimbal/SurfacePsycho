from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SplineSimplify import SplineSimplify


class SPCubicBezierComb(CustomGeometryGroup):
    _name = "SP - Cubic bezier comb"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_cubic_bezier_comb", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        p0 = tree.inputs.vector("P0", (0.0, 0.0, 0.0), hide_value=True, hide_in_modifier=True)
        p1 = tree.inputs.vector("P1", (0.0, 0.0, 0.0), hide_value=True, hide_in_modifier=True)
        p2 = tree.inputs.vector("P2", (0.0, 0.0, 0.0), hide_value=True, hide_in_modifier=True)
        p3 = tree.inputs.vector("P3", (0.0, 0.0, 0.0), hide_value=True, hide_in_modifier=True)
        scale = tree.inputs.float("Scale", 0.7000006, min_value=-10_000.0, max_value=10_000.0)
        simplify = tree.inputs.float("Simplify", -44.8, min_value=0.0001, max_value=1000.0)
        outer_curve = tree.inputs.boolean("Outer Curve", False)
        compress = tree.inputs.boolean("Compress", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        spline_simplify = SplineSimplify(Geometry=geometry, **{"Simplify factor": simplify}).props(width=186.1)
        with g.Frame("factor t"):
            resample_curve = g.ResampleCurve(curve=spline_simplify, mode="Evaluated", count=1, keep_last_segment=False)
            math_1 = g.Index().o.index / (g.DomainSize(geometry=resample_curve, component="CURVE").o.point_count - 1.0)
        reroute = g.Reroute(input=p3).props(width=19.0)
        reroute_1 = g.Reroute(input=spline_simplify.o.geometry).props(width=19.0)
        reroute_2 = g.Reroute(input=p1).props(width=19.0)
        reroute_3 = g.Reroute(input=p0).props(width=19.0)
        reroute_4 = g.Reroute(input=p2).props(width=19.0)
        with g.Frame("Derivative"):
            reroute_5 = g.Reroute(input=reroute_2.o.output).props(label="P1", width=19.0)
            reroute_6 = g.Reroute(input=reroute_4.o.output).props(label="P2", width=19.0)
            reroute_7 = g.Reroute(input=math_1).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_7.o.output).props(label="t", width=19.0)
            math_2 = 1.0 - reroute_8
            vector_math = ((reroute_6.o.output - reroute_5).props(hide=True) * (6.0 * math_2 * reroute_8).props(hide=True)).props(hide=True)
            vector_math_1 = (reroute_5.o.output - g.Reroute(input=reroute_3.o.output).props(label="P0", width=19.0)).props(hide=True)
            vector_math_2 = ((vector_math_1 * (3.0 * math_2 ** 2.0)).props(hide=True) + vector_math).props(hide=True)
            vector_math_3 = (g.Reroute(input=reroute.o.output).props(label="P3", width=19.0).o.output - reroute_6).props(hide=True)
            vector_math_4 = (vector_math_2 + (vector_math_3 * (3.0 * reroute_8.o.output ** 2.0)).props(hide=True)).props(hide=True)
        with g.Frame("second derivative"):
            reroute_9 = g.Reroute(input=reroute_2.o.output).props(label="P1", width=19.0)
            reroute_10 = g.Reroute(input=reroute_4.o.output).props(label="P2", width=19.0)
            reroute_11 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            vector_math_5 = (g.Reroute(input=reroute_3.o.output).props(label="P0", width=19.0).o.output - reroute_9.o.output * 2.0).props(hide=True)
            vector_math_6 = (vector_math_5 + reroute_10).props(hide=True) * (1.0 - reroute_11).props(label="1-t", hide=True)
            vector_math_7 = ((reroute_9.o.output - reroute_10.o.output * 2.0).props(hide=True) + g.Reroute(input=reroute.o.output).props(label="P3", width=19.0)).props(hide=True)
            vector_math_8 = (vector_math_6 + vector_math_7 * reroute_11).props(hide=True) * 6.0
        reroute_12 = g.Reroute(input=vector_math_4).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=vector_math_8).props(width=19.0)
        with g.Frame("normal"):
            reroute_15 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            vector_math_9 = reroute_14.o.output.cross(reroute_15).props(hide=True).cross(reroute_15).props(hide=True)
            vector_math_10 = vector_math_9.normalize().props(hide=True)
        math_3 = (reroute_14.o.output.cross(reroute_13).props(hide=True).length().props(hide=True) / reroute_13.o.output.length().props(hide=True) ** 3.0).props(hide=True)
        math_4 = (compress.switch.float(math_3, math_3.atan().props(hide=True)) * scale).props(hide=True)
        vector_math_11 = (vector_math_10 * math_4).props(hide=True)
        instance_on_points = g.InstanceOnPoints(points=g.ResampleCurve(curve=reroute_1, mode="Evaluated", keep_last_segment=False), instance=g.CurveLine().props(hide=True), rotation=g.AlignRotationToVector(vector=vector_math_11), scale=math_4)
        delete_geometry = (
            g.ResampleCurve(curve=reroute_1, mode="Evaluated", keep_last_segment=False)
            >> g.SetPosition(offset=vector_math_11)
            >> g.DeleteGeometry.point(selection=~outer_curve)
        )
        join_geometry = g.JoinGeometry((geometry, delete_geometry, instance_on_points))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (1593.21, 216.95), None, (("Vector", "Vector Math.009", "Vector"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (1577.89, 675.74), None, (("Boolean", "Group Input", "Outer Curve"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (1587.86, 252.09), None, ()),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1759.04, 569.17), None, (("Geometry", "Set Position.001", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (190.24, -111.73), "Frame.003", (("Geometry", "Resample Curve.002", "Curve"), )),
            "Frame": ("NodeFrame", (-1097.26, 378.56), None, ()),
            "Frame.001": ("NodeFrame", (-1098.01, -240.85), None, ()),
            "Frame.002": ("NodeFrame", (783.46, -58.41), None, ()),
            "Frame.003": ("NodeFrame", (-1833.35, -50.26), None, ()),
            "Group Input": ("NodeGroupInput", (-2344.14, 513.77), None, ()),
            "Group Output": ("NodeGroupOutput", (2205.72, 544.41), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-2022.35, 207.13), None, (("Geometry", "Group Input", "Geometry"), ("Simplify factor", "Group Input", "Simplify"), )),
            "Index": ("GeometryNodeInputIndex", (355.19, -36.28), "Frame.003", ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (1762.78, 401.86), None, (("Instance", "Curve Line", "Curve"), ("Points", "Resample Curve.001", "Curve"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Math.012", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2002.82, 527.57), None, (("Geometry", "Delete Geometry", "Geometry"), ("Geometry", "Group Input", "Geometry"), ("Geometry", "Instance on Points", "Instances"), )),
            "Math": ("ShaderNodeMath", (680.17, -181.19), "Frame.001", (("Value#1", "Reroute.001", "Output"), )),
            "Math.001": ("ShaderNodeMath", (521.48, -96.51), "Frame.003", (("Value", "Index", "Index"), ("Value#1", "Math.005", "Value"), )),
            "Math.002": ("ShaderNodeMath", (267.24, -54.42), "Frame", (("Value#1", "Reroute.014", "Output"), )),
            "Math.003": ("ShaderNodeMath", (659.84, -36.12), "Frame", (("Value", "Math.002", "Value"), )),
            "Math.004": ("ShaderNodeMath", (847.34, -36.12), "Frame", (("Value#1", "Math.003", "Value"), )),
            "Math.005": ("ShaderNodeMath", (351.14, -97.9), "Frame.003", (("Value", "Domain Size", "Point Count"), )),
            "Math.006": ("ShaderNodeMath", (1012.57, 181.48), None, (("Value", "Math.015", "Value"), )),
            "Math.008": ("ShaderNodeMath", (468.5, -191.55), "Frame", (("Value#1", "Math.002", "Value"), )),
            "Math.010": ("ShaderNodeMath", (706.46, -239.81), "Frame", (("Value", "Math.008", "Value"), ("Value#1", "Reroute.014", "Output"), )),
            "Math.011": ("ShaderNodeMath", (840.83, 96.0), None, (("Value", "Vector Math.024", "Value"), )),
            "Math.012": ("ShaderNodeMath", (1177.19, 330.66), None, (("Value", "Switch", "Output"), ("Value#1", "Group Input", "Scale"), )),
            "Math.013": ("ShaderNodeMath", (694.81, -426.41), "Frame", (("Value", "Reroute.014", "Output"), )),
            "Math.014": ("ShaderNodeMath", (865.34, -427.6), "Frame", (("Value#1", "Math.013", "Value"), )),
            "Math.015": ("ShaderNodeMath", (1014.44, 136.84), None, (("Value", "Vector Math.023", "Value"), ("Value#1", "Math.011", "Value"), )),
            "Reroute": ("NodeReroute", (-1475.32, 9.75), None, (("Input", "Group Input", "P3"), )),
            "Reroute.001": ("NodeReroute", (643.21, -382.81), "Frame.001", (("Input", "Reroute.016", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.21, -218.99), "Frame.001", (("Input", "Reroute.019", "Output"), )),
            "Reroute.003": ("NodeReroute", (35.21, -249.99), "Frame.001", (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -156.99), "Frame.001", (("Input", "Reroute.018", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -187.99), "Frame.001", (("Input", "Reroute.017", "Output"), )),
            "Reroute.006": ("NodeReroute", (60.35, -435.1), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.007": ("NodeReroute", (60.35, -342.1), "Frame", (("Input", "Reroute.018", "Output"), )),
            "Reroute.008": ("NodeReroute", (532.04, -65.7), None, (("Input", "Vector Math.021", "Vector"), )),
            "Reroute.009": ("NodeReroute", (35.21, -76.94), "Frame.002", (("Input", "Reroute.011", "Output"), )),
            "Reroute.010": ("NodeReroute", (640.38, 47.8), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.011": ("NodeReroute", (531.22, -113.82), None, (("Input", "Vector Math.003", "Vector"), )),
            "Reroute.012": ("NodeReroute", (60.35, -404.1), "Frame", (("Input", "Reroute.019", "Output"), )),
            "Reroute.013": ("NodeReroute", (60.35, -373.1), "Frame", (("Input", "Reroute.017", "Output"), )),
            "Reroute.014": ("NodeReroute", (201.42, -218.78), "Frame", (("Input", "Reroute.016", "Output"), )),
            "Reroute.015": ("NodeReroute", (1314.35, 392.3), None, (("Input", "Group.001", "Geometry"), )),
            "Reroute.016": ("NodeReroute", (35.21, -547.4), "Frame", (("Input", "Math.001", "Value"), )),
            "Reroute.017": ("NodeReroute", (-1475.32, 71.75), None, (("Input", "Group Input", "P1"), )),
            "Reroute.018": ("NodeReroute", (-1475.32, 102.75), None, (("Input", "Group Input", "P0"), )),
            "Reroute.019": ("NodeReroute", (-1475.32, 40.75), None, (("Input", "Group Input", "P2"), )),
            "Resample Curve": ("GeometryNodeResampleCurve", (1403.9, 571.96), None, (("Curve", "Reroute.015", "Output"), )),
            "Resample Curve.001": ("GeometryNodeResampleCurve", (1585.74, 396.04), None, (("Curve", "Reroute.015", "Output"), )),
            "Resample Curve.002": ("GeometryNodeResampleCurve", (30.16, -116.58), "Frame.003", (("Curve", "Group.001", "Geometry"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1584.13, 558.06), None, (("Geometry", "Resample Curve", "Curve"), ("Offset", "Vector Math.009", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (1176.54, 294.12), None, (("False", "Math.015", "Value"), ("Switch", "Group Input", "Compress"), ("True", "Math.006", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (965.89, -279.36), "Frame", (("Vector", "Reroute.012", "Output"), ("Vector#1", "Reroute.013", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1148.39, -279.36), "Frame", (("Scale", "Math.010", "Value"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1394.13, -258.17), "Frame", (("Vector", "Vector Math.005", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1402.01, -319.38), "Frame", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (968.44, -217.48), "Frame", (("Vector", "Reroute.013", "Output"), ("Vector#1", "Reroute.007", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1153.11, -220.14), "Frame", (("Scale", "Math.004", "Value"), ("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (1145.33, -340.94), "Frame", (("Scale", "Math.014", "Value"), ("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (958.31, -336.91), "Frame", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.012", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (692.2, -36.0), "Frame.001", (("Scale", "Math", "Value"), ("Vector", "Vector Math.029", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (1378.19, 338.08), None, (("Scale", "Math.012", "Value"), ("Vector", "Vector Math.033", "Vector"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (1126.46, -185.06), "Frame.001", (("Vector", "Vector Math.022", "Vector"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (923.06, -223.79), "Frame.001", (("Vector", "Vector Math.008", "Vector"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (840.96, 131.0), None, (("Vector", "Vector Math.028", "Vector"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (671.97, 3.44), None, (("Vector", "Reroute.010", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (693.96, -268.16), "Frame.001", (("Scale", "Reroute.001", "Output"), ("Vector", "Vector Math.034", "Vector"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (285.25, -64.94), "Frame.001", (("Vector", "Reroute.005", "Output"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (515.24, -67.65), "Frame.001", (("Vector", "Reroute.004", "Output"), ("Vector#1", "Vector Math.026", "Vector"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (678.53, 131.74), None, (("Vector", "Reroute.008", "Output"), ("Vector#1", "Reroute.010", "Output"), )),
            "Vector Math.029": ("ShaderNodeVectorMath", (514.2, -113.34), "Frame.001", (("Vector", "Vector Math.027", "Vector"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (59.39, -40.22), "Frame.002", (("Vector", "Reroute.008", "Output"), ("Vector#1", "Reroute.009", "Output"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (278.85, -273.04), "Frame.001", (("Vector", "Reroute.002", "Output"), )),
            "Vector Math.032": ("ShaderNodeVectorMath", (56.57, -83.57), "Frame.002", (("Vector", "Vector Math.030", "Vector"), ("Vector#1", "Reroute.009", "Output"), )),
            "Vector Math.033": ("ShaderNodeVectorMath", (56.57, -125.57), "Frame.002", (("Vector", "Vector Math.032", "Vector"), )),
            "Vector Math.034": ("ShaderNodeVectorMath", (479.54, -342.04), "Frame.001", (("Vector", "Vector Math.035", "Vector"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.035": ("ShaderNodeVectorMath", (480.58, -296.35), "Frame.001", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Vector Math.031", "Vector"), )),
        }