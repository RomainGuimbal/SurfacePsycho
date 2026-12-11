from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPEllipseParameterOfPoint import SPEllipseParameterOfPoint


class SPEllipseComb(CustomGeometryGroup):
    _name = "SP - Ellipse Comb"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_ellipse_comb", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed = tree.inputs.geometry("Meshed")
        basis = tree.inputs.matrix("Basis", structure_type="SINGLE", force_non_field=True)
        scaled_basis = tree.inputs.matrix("Scaled Basis", structure_type="SINGLE", force_non_field=True)
        a = tree.inputs.float("a", 0.0, structure_type="SINGLE", force_non_field=True)
        b = tree.inputs.float("b", 0.0, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.5, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        outer_curve = tree.inputs.boolean("Outer Curve", False, structure_type="SINGLE", force_non_field=True)
        compress = tree.inputs.boolean("Compress", True, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame():
            sp_ellipse_parameter_of_point = SPEllipseParameterOfPoint(Vector=g.Position(), **{"Scaled Basis": scaled_basis}).props(width=208.09)
        with g.Frame("Curvature"):
            reroute = g.Reroute(input=a).props(label="a", width=19.0)
            reroute_1 = g.Reroute(input=b).props(label="b", width=19.0)
            reroute_2 = g.Reroute(input=sp_ellipse_parameter_of_point.o.parameter_angle).props(width=19.0)
            math_1 = reroute_2.o.output.sin().props(hide=True)
            math_2 = reroute_2.o.output.cos().props(hide=True)
            math_3 = ((reroute.o.output * reroute).props(hide=True) * (math_1 * math_1).props(hide=True)).props(hide=True)
            math_4 = ((math_2 * math_2).props(hide=True) * (reroute_1.o.output * reroute_1).props(hide=True)).props(hide=True)
            math_5 = (math_3 + math_4).props(hide=True).sqrt().props(hide=True)
            math_6 = (g.Reroute(input=(reroute.o.output * reroute_1).props(hide=True)).props(width=19.0).o.output / math_5 ** 3.0).props(hide=True)
        with g.Frame("Normal"):
            reroute_3 = g.Reroute(input=sp_ellipse_parameter_of_point.o.parameter_angle).props(width=19.0)
            math_7 = (reroute_3.o.output.cos().props(hide=True) * g.Reroute(input=b).props(width=19.0)).props(hide=True)
            math_8 = (reroute_3.o.output.sin().props(hide=True) * g.Reroute(input=a).props(width=19.0)).props(hide=True)
            transform_point = g.CombineXYZ(x=math_7, y=math_8).o.vector.transform(g.CombineTransform(rotation=basis.rotation).props(hide_inputs=["Translation", "Scale"]))
            vector_math = (transform_point / math_5).props(label="just normalizes")
        reroute_4 = g.Reroute(input=meshed).props(width=19.0)
        with g.Frame("Scale"):
            math_9 = (compress.switch.float(math_6, math_6.atan().props(hide=True)) * scale).props(hide=True)
        vector_math_1 = vector_math * math_9
        instance_on_points = g.InstanceOnPoints(points=reroute_4, instance=g.CurveLine().props(hide=True), rotation=g.AlignRotationToVector(vector=vector_math_1), scale=math_9)
        set_spline_type = (
            g.SetPosition(geometry=reroute_4, offset=vector_math_1)
            >> g.MeshToCurve()
            >> g.SetSplineType.catmull_rom()
        )
        switch = g.Reroute(input=outer_curve).props(width=19.0).o.output.switch.geometry(true=set_spline_type)
        join_geometry = g.JoinGeometry((switch, instance_on_points))

        join_geometry >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (1537.46, 89.59), None, (("Vector", "Vector Math.011", "Vector"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (367.02, -196.62), "Frame.003", (("Rotation", "Separate Transform", "Rotation"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (367.0, -36.42), "Frame.003", (("X", "Math.021", "Value"), ("Y", "Math.022", "Value"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (1539.63, 132.7), None, ()),
            "Frame": ("NodeFrame", (-1525.24, 421.94), None, ()),
            "Frame.002": ("NodeFrame", (-1348.93, -169.59), None, ()),
            "Frame.003": ("NodeFrame", (-475.41, 432.88), None, ()),
            "Frame.004": ("NodeFrame", (383.29, 33.71), None, ()),
            "Group": ("GeometryNodeGroup", (210.42, -30.37), "Frame", (("Scaled Basis", "Group Input", "Scaled Basis"), ("Vector", "Position.004", "Position"), )),
            "Group Input": ("NodeGroupInput", (-1807.58, 184.86), None, ()),
            "Group Output": ("NodeGroupOutput", (2244.47, 180.6), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (1721.57, 219.58), None, (("Instance", "Curve Line", "Curve"), ("Points", "Reroute.012", "Output"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Math.015", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1939.44, 310.52), None, (("Geometry", "Instance on Points", "Instances"), ("Geometry", "Switch.002", "Output"), )),
            "Math.001": ("ShaderNodeMath", (76.36, -151.53), "Frame.002", (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.002": ("ShaderNodeMath", (1514.63, -40.09), "Frame.002", (("Value", "Reroute.004", "Output"), ("Value#1", "Math.005", "Value"), )),
            "Math.003": ("ShaderNodeMath", (195.17, -117.91), "Frame.003", (("Value", "Reroute.017", "Output"), )),
            "Math.005": ("ShaderNodeMath", (1335.85, -62.4), "Frame.002", (("Value", "Math.007", "Value"), )),
            "Math.006": ("ShaderNodeMath", (76.6, -108.5), "Frame.002", (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.007": ("ShaderNodeMath", (1117.1, -158.12), "Frame.002", (("Value", "Math.014", "Value"), )),
            "Math.008": ("ShaderNodeMath", (75.0, -196.26), "Frame.002", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.009": ("ShaderNodeMath", (798.03, -106.73), "Frame.002", (("Value", "Math.006", "Value"), ("Value#1", "Math.019", "Value"), )),
            "Math.012": ("ShaderNodeMath", (196.76, -80.27), "Frame.003", (("Value", "Reroute.017", "Output"), )),
            "Math.013": ("ShaderNodeMath", (790.54, -199.63), "Frame.002", (("Value", "Math.020", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.014": ("ShaderNodeMath", (958.44, -158.01), "Frame.002", (("Value", "Math.009", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.015": ("ShaderNodeMath", (198.18, -39.86), "Frame.004", (("Value", "Switch.004", "Output"), ("Value#1", "Group Input", "Scale"), )),
            "Math.016": ("ShaderNodeMath", (30.28, -205.29), "Frame.004", (("Value", "Math.002", "Value"), )),
            "Math.017": ("ShaderNodeMath", (419.63, -134.58), "Frame.002", (("Value", "Reroute.016", "Output"), )),
            "Math.018": ("ShaderNodeMath", (417.45, -173.0), "Frame.002", (("Value", "Reroute.016", "Output"), )),
            "Math.019": ("ShaderNodeMath", (611.01, -134.74), "Frame.002", (("Value", "Math.017", "Value"), ("Value#1", "Math.017", "Value"), )),
            "Math.020": ("ShaderNodeMath", (607.25, -173.16), "Frame.002", (("Value", "Math.018", "Value"), ("Value#1", "Math.018", "Value"), )),
            "Math.021": ("ShaderNodeMath", (201.8, -40.01), "Frame.003", (("Value", "Math.012", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.022": ("ShaderNodeMath", (197.95, -170.65), "Frame.003", (("Value", "Math.003", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1367.28, 452.69), None, (("Mesh", "Set Position", "Geometry"), )),
            "Position.004": ("GeometryNodeInputPosition", (30.33, -68.99), "Frame", ()),
            "Reroute": ("NodeReroute", (1282.06, 26.81), None, (("Input", "Group Input", "Outer Curve"), )),
            "Reroute.002": ("NodeReroute", (35.21, -142.6), "Frame.002", (("Input", "Group Input", "a"), )),
            "Reroute.003": ("NodeReroute", (38.62, -178.82), "Frame.002", (("Input", "Group Input", "b"), )),
            "Reroute.004": ("NodeReroute", (364.73, -49.44), "Frame.002", (("Input", "Math.001", "Value"), )),
            "Reroute.005": ("NodeReroute", (36.37, -127.45), "Frame.003", (("Input", "Group Input", "a"), )),
            "Reroute.006": ("NodeReroute", (35.21, -149.21), "Frame.003", (("Input", "Group Input", "b"), )),
            "Reroute.012": ("NodeReroute", (1115.93, 153.09), None, (("Input", "Group Input", "Meshed"), )),
            "Reroute.016": ("NodeReroute", (395.82, -161.8), "Frame.002", (("Input", "Group", "Parameter Angle"), )),
            "Reroute.017": ("NodeReroute", (150.62, -104.26), "Frame.003", (("Input", "Group", "Parameter Angle"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (202.86, -210.73), "Frame.003", (("Transform", "Group Input", "Basis"), )),
            "Set Position": ("GeometryNodeSetPosition", (1196.85, 449.59), None, (("Geometry", "Reroute.012", "Output"), ("Offset", "Vector Math.011", "Vector"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (1520.15, 456.82), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Switch.002": ("GeometryNodeSwitch", (1718.57, 407.14), None, (("Switch", "Reroute", "Output"), ("True", "Set Spline Type", "Curve"), )),
            "Switch.004": ("GeometryNodeSwitch", (194.62, -82.5), "Frame.004", (("False", "Math.002", "Value"), ("Switch", "Group Input", "Compress"), ("True", "Math.016", "Value"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (590.94, -69.94), "Frame.003", (("Transform", "Combine Transform", "Transform"), ("Vector", "Combine XYZ.001", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (767.83, -95.39), "Frame.003", (("Vector", "Transform Point", "Vector"), ("Vector#1", "Math.007", "Value"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (968.34, 340.7), None, (("Scale", "Math.015", "Value"), ("Vector", "Vector Math", "Vector"), )),
        }