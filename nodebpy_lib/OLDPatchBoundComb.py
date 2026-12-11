from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.EvaluateBezierFromVector import EvaluateBezierFromVector
from nodebpy_lib.OLDNotPatchBezierDerivative import OLDNotPatchBezierDerivative


class OLDPatchBoundComb(CustomGeometryGroup):
    _name = "OLD Patch bound comb"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_patch_bound_comb", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp_geom = tree.inputs.geometry("CP Geom")
        cp = tree.inputs.vector("CP", (0.0, 0.0, 0.0))
        outer_curve = tree.inputs.boolean("Outer Curve", False)
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0)
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        resolution = tree.inputs.integer("Resolution", 0)
        compress = tree.inputs.boolean("Compress", False)
        geometry = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=resolution).props(width=19.0)
        reroute_1 = g.Reroute(input=cp_geom).props(width=19.0)
        reroute_2 = g.Reroute(input=cp).props(width=19.0)
        reroute_3 = g.Reroute(input=u_count).props(width=19.0)
        reroute_4 = g.Reroute(input=v_count).props(width=19.0)
        old_not_patch_bezier_derivative = OLDNotPatchBezierDerivative(Input=reroute_2, **{"U Count": reroute_3, "V Count": reroute_4}).props(width=277.14)
        old_not_patch_bezier_derivative_1 = OLDNotPatchBezierDerivative(Input=old_not_patch_bezier_derivative.o.vector, **{"U Count": old_not_patch_bezier_derivative.o.cp_count_1, "V Count": reroute_4}).props(width=277.14)
        reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute.o.output).props(width=19.0)
        evaluate_bezier_from_vector = EvaluateBezierFromVector(CP=reroute_2, **{"CP Count": reroute_3}, Resolution=reroute_6, Mesh=reroute_1).props(width=204.6)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        evaluate_bezier_from_vector_1 = EvaluateBezierFromVector(CP=old_not_patch_bezier_derivative.o.vector, **{"CP Count": old_not_patch_bezier_derivative.o.cp_count_1}, Resolution=reroute_7, Mesh=reroute_5).props(width=211.14)
        evaluate_bezier_from_vector_2 = EvaluateBezierFromVector(CP=old_not_patch_bezier_derivative_1.o.vector, **{"CP Count": old_not_patch_bezier_derivative_1.o.cp_count_1}, Resolution=g.Reroute(input=reroute_7.o.output).props(width=19.0), Mesh=g.Reroute(input=reroute_5.o.output).props(width=19.0)).props(width=218.4)
        reroute_8 = g.Reroute(input=evaluate_bezier_from_vector_2.o.curve_points).props(width=19.0)
        reroute_9 = g.Reroute(input=evaluate_bezier_from_vector_1.o.curve_points).props(width=19.0)
        with g.Frame("normal"):
            reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            vector_math = reroute_8.o.output.cross(reroute_10).props(hide=True).cross(reroute_10).props(hide=True).normalize().props(hide=True)
        reroute_11 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        set_position = g.SetPosition(geometry=g.MeshLine(count=reroute, offset=(0.0, 0.0, 0.3000001)).props(hide=True), position=evaluate_bezier_from_vector).props(hide_inputs=["Selection", "Offset"])
        math_1 = (reroute_8.o.output.cross(reroute_11).props(hide=True).length().props(hide=True) / (reroute_11.o.output.length().props(hide=True) ** 3.0).props(hide=True)).props(hide=True)
        math_2 = (compress.switch.float(math_1, math_1.atan().props(hide=True)) * scale).props(hide=True)
        vector_math_1 = (vector_math * math_2).props(hide=True)
        instance_on_points = g.InstanceOnPoints(points=set_position, instance=g.CurveLine().props(hide=True), rotation=g.AlignRotationToVector(vector=vector_math_1), scale=math_2)
        set_spline_type = (
            g.SetPosition(geometry=set_position, offset=vector_math_1).props(hide_inputs=["Selection", "Position"])
            >> g.MeshToCurve()
            >> g.SetSplineType.catmull_rom()
        )
        (
            g.GeometryToInstance(g.JoinGeometry((outer_curve.switch.geometry(true=set_spline_type), instance_on_points)))
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (928.17, 32.83), None, (("Vector", "Vector Math.009", "Vector"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (926.87, 120.98), None, ()),
            "Frame.008": ("NodeFrame", (-279.43, -288.71), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1570.07, 220.11), None, (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1555.41, 528.05), None, ()),
            "Group Output": ("NodeGroupOutput", (1558.48, 375.94), None, (("Geometry", "Geometry to Instance", "Instances"), )),
            "Group.016": ("GeometryNodeGroup", (-750.06, -214.59), None, (("CP", "Group.020", "Vector"), ("CP Count", "Group.020", "CP count -1"), ("Mesh", "Reroute.007", "Output"), ("Resolution", "Reroute.008", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (-1123.91, -29.55), None, (("Input", "Reroute.002", "Output"), ("U Count", "Reroute.004", "Output"), ("V Count", "Reroute.005", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (-744.51, 13.65), None, (("CP", "Group.018", "Vector"), ("CP Count", "Group.018", "CP count -1"), ("Mesh", "Reroute.006", "Output"), ("Resolution", "Reroute.003", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (-1128.97, -253.26), None, (("Input", "Group.018", "Vector"), ("U Count", "Group.018", "CP count -1"), ("V Count", "Reroute.005", "Output"), )),
            "Group.022": ("GeometryNodeGroup", (-740.26, 241.9), None, (("CP", "Reroute.002", "Output"), ("CP Count", "Reroute.004", "Output"), ("Mesh", "Reroute.001", "Output"), ("Resolution", "Reroute.009", "Output"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (1124.43, 226.78), None, (("Instance", "Curve Line", "Curve"), ("Points", "Set Position.003", "Geometry"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Math.016", "Value"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (1348.17, 377.93), None, (("Geometry", "Instance on Points", "Instances"), ("Geometry", "Switch.003", "Output"), )),
            "Math.014": ("ShaderNodeMath", (-223.91, -104.47), None, (("Value", "Vector Math.024", "Value"), )),
            "Math.015": ("ShaderNodeMath", (-52.25, -72.59), None, (("Value", "Vector Math.023", "Value"), ("Value#1", "Math.014", "Value"), )),
            "Math.016": ("ShaderNodeMath", (121.76, 113.99), None, (("Value", "Switch.002", "Output"), ("Value#1", "Group Input", "Scale"), )),
            "Math.017": ("ShaderNodeMath", (-53.27, -27.04), None, (("Value", "Math.015", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (-166.29, 358.32), None, (("Count", "Reroute", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (750.38, 389.87), None, (("Mesh", "Set Position.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (-804.81, 359.8), None, (("Input", "Group Input", "Resolution"), )),
            "Reroute.001": ("NodeReroute", (-777.5, 93.72), None, (("Input", "Group Input", "CP Geom"), )),
            "Reroute.002": ("NodeReroute", (-1187.96, 174.58), None, (("Input", "Group Input", "CP"), )),
            "Reroute.003": ("NodeReroute", (-799.95, -111.96), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.004": ("NodeReroute", (-1270.99, 145.27), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.005": ("NodeReroute", (-1273.61, 117.72), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.006": ("NodeReroute", (-777.5, -132.96), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.007": ("NodeReroute", (-774.67, -359.38), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.008": ("NodeReroute", (-796.87, -333.01), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.009": ("NodeReroute", (-799.95, 114.94), None, (("Input", "Reroute", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -94.98), "Frame.008", (("Input", "Reroute.020", "Output"), )),
            "Reroute.019": ("NodeReroute", (-490.11, -177.13), None, (("Input", "Group.016", "Curve Points"), )),
            "Reroute.020": ("NodeReroute", (-484.2, -117.5), None, (("Input", "Group.019", "Curve Points"), )),
            "Reroute.021": ("NodeReroute", (-448.37, -127.7), None, (("Input", "Reroute.020", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (580.86, 383.9), None, (("Geometry", "Set Position.003", "Geometry"), ("Offset", "Vector Math.009", "Vector"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (-163.01, 308.26), None, (("Geometry", "Mesh Line.001", "Mesh"), ("Position", "Group.022", "Curve Points"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (915.48, 396.72), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Switch.002": ("GeometryNodeSwitch", (111.08, 71.61), None, (("False", "Math.015", "Value"), ("Switch", "Group Input", "Compress"), ("True", "Math.017", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (1119.25, 506.49), None, (("Switch", "Group Input", "Outer Curve"), ("True", "Set Spline Type", "Curve"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (363.19, 168.22), None, (("Scale", "Math.016", "Value"), ("Vector", "Vector Math.033", "Vector"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (-237.25, -29.03), None, (("Vector", "Vector Math.028", "Vector"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (-393.29, -182.35), None, (("Vector", "Reroute.021", "Output"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (-413.94, -30.68), None, (("Vector", "Reroute.019", "Output"), ("Vector#1", "Reroute.021", "Output"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (65.72, -40.28), "Frame.008", (("Vector", "Reroute.019", "Output"), ("Vector#1", "Reroute.018", "Output"), )),
            "Vector Math.032": ("ShaderNodeVectorMath", (62.89, -83.63), "Frame.008", (("Vector", "Vector Math.030", "Vector"), ("Vector#1", "Reroute.018", "Output"), )),
            "Vector Math.033": ("ShaderNodeVectorMath", (62.89, -125.63), "Frame.008", (("Vector", "Vector Math.032", "Vector"), )),
        }