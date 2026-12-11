from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.utils.SPEllipseDerivatives import SPEllipseDerivatives


class SPUnfoldCircleArc(CustomGeometryGroup):
    _name = "SP - Unfold Circle Arc"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cvs = tree.inputs.geometry("Segment CVs")
        factor = tree.inputs.float("Factor", 0.0, description="Amount of mixing between the A and B inputs", min_value=0.0, max_value=1.0, subtype="FACTOR")
        segment_cvs_1 = tree.outputs.geometry("Segment CVs")

        compare = g.Compare.float.equal(factor, 1.0, 0.000001)
        math_1 = (1.0 - factor).props(label="Reverse", width=117.36, hide=True)
        sp_arc_info = SPArcInfo(Geometry=segment_cvs).props(width=180.0)
        with g.Frame("Unfold"):
            reroute = g.Reroute(input=math_1).props(width=9.5)
            combine_transform = g.CombineTransform(scale=(1.0 / reroute).props(hide=True)).props(hide_inputs=["Translation", "Rotation"])
            math_2 = (sp_arc_info.o.radius * sp_arc_info.o.angle_range).props(label="Arc length")
            reroute_1 = g.Reroute(input=sp_arc_info.o.scaled_basis).props(width=9.5)
            multiply_matrices = g.MultiplyMatrices(matrix=reroute_1, matrix_001=combine_transform)
            reroute_2 = g.Reroute(input=sp_arc_info.o.start_angle).props(width=9.5)
            math_3 = ((reroute.o.output * sp_arc_info.o.angle_range).props(hide=True) + reroute_2).props(hide=True)
            reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=9.5)
        with g.Frame("Arc cp from arc info"):
            reroute_4 = g.Reroute(input=segment_cvs).props(width=9.5)
            reroute_5 = g.Reroute(input=math_3).props(width=9.5)
            reroute_6 = g.Reroute(input=reroute_3.o.output).props(width=9.5)
            index_switch = g.IndexSwitch.float(g.Index().props(hide=True), (reroute_6, g.Mix.float(0.5, reroute_6, reroute_5).props(width=100.0, hide=True).o.result_float, reroute_5))
            rotate_vector = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=index_switch).o.vector.euler_to_rotation())
            sample_index = g.SampleIndex.point.vector(reroute_4, g.Position())
            with g.Frame("Straight line"):
                sp_ellipse_derivatives = SPEllipseDerivatives(Parameter=reroute_3, **{"Scaled Basis": reroute_1}).props(width=244.56)
                vector_math = sp_ellipse_derivatives.o.tangent.normalize().props(width=100.0, hide=True) * g.Reroute(input=math_2).props(width=9.5)
                mesh_line = g.MeshLine(start_location=sample_index, offset=vector_math, count=2)
            transform_point = rotate_vector.transform(g.Reroute(input=multiply_matrices.o.matrix).props(width=9.5))
            set_position = g.SetPosition(geometry=reroute_4, position=transform_point, offset=sample_index.o.value - transform_point.point.at())
            compare.o.result.switch.geometry(set_position, mesh_line) >> segment_cvs_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Transform": ("FunctionNodeCombineTransform", (285.7, -35.54), "Frame.004", (("Scale", "Math.006", "Value"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (396.12, -186.43), "Frame", ()),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (383.89, -334.61), "Frame", (("Z", "Index Switch.002", "Output"), )),
            "Compare": ("FunctionNodeCompare", (426.33, 295.11), None, (("A", "Group Input", "Factor"), )),
            "Euler to Rotation": ("FunctionNodeEulerToRotation", (558.17, -295.62), "Frame", (("Euler", "Combine XYZ.003", "Vector"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1054.71, -179.53), "Frame", (("Value", "Transform Point", "Vector"), )),
            "Frame": ("NodeFrame", (-467.47, -56.08), None, ()),
            "Frame.004": ("NodeFrame", (-1222.57, -295.38), None, ()),
            "Frame.005": ("NodeFrame", (246.97, -771.88), "Frame", ()),
            "Group Input": ("NodeGroupInput", (-2175.89, -162.65), None, ()),
            "Group Output": ("NodeGroupOutput", (1679.71, -107.64), None, (("Segment CVs", "Switch", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (36.39, -48.83), "Frame.005", (("Parameter", "Reroute.007", "Output"), ("Scaled Basis", "Reroute.003", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (29.86, -397.18), "Frame", ()),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (204.18, -352.05), "Frame", (("0", "Reroute.001", "Output"), ("1", "Mix", "Result"), ("2", "Reroute.002", "Output"), ("Index", "Index", "Index"), )),
            "Math": ("ShaderNodeMath", (147.44, -305.72), "Frame.004", (("Value", "SP - Arc Info", "Radius"), ("Value#1", "SP - Arc Info", "Angle Range"), )),
            "Math.001": ("ShaderNodeMath", (-1470.91, -326.18), None, (("Value#1", "Group Input", "Factor"), )),
            "Math.003": ("ShaderNodeMath", (102.47, -122.57), "Frame.004", (("Value", "Reroute.006", "Output"), ("Value#1", "SP - Arc Info", "Angle Range"), )),
            "Math.004": ("ShaderNodeMath", (413.37, -296.36), "Frame.004", (("Value", "Math.003", "Value"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.006": ("ShaderNodeMath", (97.8, -74.48), "Frame.004", (("Value#1", "Reroute.006", "Output"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (660.47, -36.36), "Frame.005", (("Offset", "Vector Math.003", "Vector"), ("Start Location", "Sample Index", "Value"), )),
            "Mix": ("ShaderNodeMix", (79.49, -467.45), "Frame", (("A", "Reroute.001", "Output"), ("B", "Reroute.002", "Output"), )),
            "Multiply Matrices": ("FunctionNodeMatrixMultiply", (495.07, -81.92), "Frame.004", (("Matrix", "Reroute.003", "Output"), ("Matrix#1", "Combine Transform", "Transform"), )),
            "Position": ("GeometryNodeInputPosition", (402.96, -667.79), "Frame", ()),
            "Reroute": ("NodeReroute", (68.51, -177.23), "Frame", (("Input", "Multiply Matrices", "Matrix"), )),
            "Reroute.001": ("NodeReroute", (39.37, -446.13), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.002": ("NodeReroute", (39.14, -511.66), "Frame", (("Input", "Math.004", "Value"), )),
            "Reroute.003": ("NodeReroute", (434.22, -195.61), "Frame.004", (("Input", "SP - Arc Info", "Scaled Basis"), )),
            "Reroute.004": ("NodeReroute", (266.93, -231.21), "Frame.004", (("Input", "SP - Arc Info", "Start Angle"), )),
            "Reroute.005": ("NodeReroute", (404.71, -98.53), "Frame", (("Input", "Group Input", "Segment CVs"), )),
            "Reroute.006": ("NodeReroute", (35.21, -87.53), "Frame.004", (("Input", "Math.001", "Value"), )),
            "Reroute.007": ("NodeReroute", (482.45, -207.49), "Frame.004", (("Input", "Reroute.004", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -178.11), "Frame.005", (("Input", "Math", "Value"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (705.75, -227.88), "Frame", (("Rotation", "Euler to Rotation", "Rotation"), ("Vector", "Combine XYZ", "Vector"), )),
            "SP - Arc Info": ("GeometryNodeGroup", (-1595.43, -447.34), None, (("Geometry", "Group Input", "Segment CVs"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (618.53, -534.21), "Frame", (("Geometry", "Reroute.005", "Output"), ("Value", "Position", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (1584.95, -70.84), "Frame", (("Geometry", "Reroute.005", "Output"), ("Offset", "Vector Math", "Vector"), ("Position", "Transform Point", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (1836.34, -36.05), "Frame", (("False", "Set Position", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Mesh Line.001", "Mesh"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (880.25, -120.69), "Frame", (("Transform", "Reroute", "Output"), ("Vector", "Rotate Vector", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1229.93, -234.28), "Frame", (("Vector", "Sample Index", "Value"), ("Vector#1", "Evaluate at Index", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (314.16, -88.05), "Frame.005", (("Vector", "Group.019", "Tangent"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (463.43, -74.61), "Frame.005", (("Scale", "Reroute.008", "Output"), ("Vector", "Vector Math.002", "Vector"), )),
        }