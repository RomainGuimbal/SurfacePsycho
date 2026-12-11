from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCatenaryTroughPoints import SPCatenaryTroughPoints
from nodebpy_lib.SPInterpolateContour import SPInterpolateContour
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine


class SPCatenaryFromSegment(CustomGeometryGroup):
    _name = "SP - Catenary from Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        sample_count = tree.inputs.integer("Sample Count", 10, description="Number of vertices on the line", min_value=1, max_value=10000)
        output = tree.outputs.geometry("Output")

        position = g.Position()
        reroute = g.Reroute(input=input).props(width=19.0)
        reroute_1 = g.Reroute(input=sample_count).props(width=19.0)
        with g.Frame():
            math_1 = (g.Index().o.index / (reroute_1.o.output - 1).props(hide=True)).props(label="t", width=100.0, hide=True)
        sample_index = g.SampleIndex.point.vector(reroute, position)
        sample_index_1 = g.SampleIndex.point.vector(reroute, position, 2)
        mesh_line = g.MeshLine.end_points(2, g.Reroute(input=sample_index.o.value).props(width=19.0), g.Reroute(input=sample_index_1.o.value).props(width=19.0))
        sample_index_2 = g.SampleIndex.point.vector(reroute, position, 1)
        with g.Frame():
            reroute_2 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            mix = g.Mix.vector(0.5, sample_index, sample_index_1).props(hide=True)
            vector_math = (mix.o.result_vector - sample_index_2).props(hide=True)
            sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": reroute_2}, Point=mix.o.result_vector, Direction=vector_math)
            vector_math_1 = (sp_nearest_point_on_line.o.projected_position - reroute_2).props(hide=True).normalize().props(hide=True)
            vector_math_2 = vector_math.normalize().props(hide=True)
            vector = vector_math_1.cross(vector_math_2).props(hide=True)
            combine_matrix = g.CombineMatrix(column_1_row_1=vector_math_1.x, column_1_row_2=vector_math_1.y, column_1_row_3=vector_math_1.z, column_2_row_1=vector_math_2.x, column_2_row_2=vector_math_2.y, column_2_row_3=vector_math_2.z, column_3_row_1=vector.x, column_3_row_2=vector.y, column_3_row_3=vector.z, column_4_row_1=reroute_2.o.output.x, column_4_row_2=reroute_2.o.output.y, column_4_row_3=reroute_2.o.output.z)
        with g.Frame():
            reroute_3 = g.Reroute(input=combine_matrix.o.matrix.invert()).props(width=19.0)
            transform_point = sample_index.o.value.transform(reroute_3)
            transform_point_1 = sample_index_1.o.value.transform(reroute_3)
            compare = transform_point.x > transform_point_1.x
            switch = compare.switch.vector(transform_point, transform_point_1)
            switch_1 = compare.switch.vector(transform_point_1, transform_point)
            transform_point_2 = sample_index_2.o.value.transform(reroute_3)
            vector_math_3 = switch_1 - switch
        with g.Frame("Sagging factor"):
            with g.Frame("Length"):
                reroute_4 = g.Reroute(input=transform_point_2).props(width=19.0)
                math_2 = g.Reroute(input=transform_point).props(width=19.0).o.output.distance(reroute_4) + g.Reroute(input=transform_point_1).props(width=19.0).o.output.distance(reroute_4)
            reroute_5 = g.Reroute(input=vector_math_3.y).props(width=19.0)
            reroute_6 = g.Reroute(input=math_2).props(width=19.0)
            math_3 = (reroute_6.o.output * reroute_6 - reroute_5.o.output * reroute_5).sqrt() / vector_math_3.x
        sp_catenary_trough_points = SPCatenaryTroughPoints(Parameter=math_1, **{"First Point": switch, "Last Point": switch_1}, Sagging=math_3).props(width=246.97)
        transform_point_3 = sp_catenary_trough_points.o.vector.transform(g.Reroute(input=combine_matrix.o.matrix).props(width=19.0))
        set_position = g.SetPosition(geometry=g.MeshLine(count=reroute_1, offset=(0.0, 0.0, 0.0)).props(hide=True), position=transform_point_3)
        (
            g.Reroute(input=math_3 <= 1.0).props(width=19.0).o.output.switch.geometry(SPInterpolateContour(**{"Contour Control Points": set_position}).props(width=257.42), mesh_line)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (1070.47, -217.02), "Frame.002", (("Column 1 Row 1", "Separate XYZ.003", "X"), ("Column 1 Row 2", "Separate XYZ.003", "Y"), ("Column 1 Row 3", "Separate XYZ.003", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.004", "X"), ("Column 3 Row 2", "Separate XYZ.004", "Y"), ("Column 3 Row 3", "Separate XYZ.004", "Z"), ("Column 4 Row 1", "Separate XYZ.009", "X"), ("Column 4 Row 2", "Separate XYZ.009", "Y"), ("Column 4 Row 3", "Separate XYZ.009", "Z"), )),
            "Compare": ("FunctionNodeCompare", (1692.18, -28.84), None, (("A", "Math.033", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (781.56, -126.12), "Frame.003", (("A", "Separate XYZ", "X"), ("B", "Separate XYZ.007", "X"), )),
            "Frame": ("NodeFrame", (-15.15, 43.98), None, ()),
            "Frame.002": ("NodeFrame", (-2677.24, -201.82), None, ()),
            "Frame.003": ("NodeFrame", (-1387.59, 290.65), None, ()),
            "Frame.004": ("NodeFrame", (30.18, -209.65), "Frame", ()),
            "Frame.009": ("NodeFrame", (1231.94, 404.47), None, ()),
            "Group Input": ("NodeGroupInput", (-3543.38, 266.2), None, ()),
            "Group Output": ("NodeGroupOutput", (3334.41, 667.42), None, (("Output", "Switch.004", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1692.62, 323.53), None, (("First Point", "Switch.001", "Output"), ("Last Point", "Switch.003", "Output"), ("Parameter", "Math.003", "Value"), ("Sagging", "Math.033", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (366.25, -50.38), "Frame.002", (("Direction", "Vector Math", "Vector"), ("Point", "Mix.001", "Result#1"), ("Position to Project", "Reroute.006", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (30.08, -30.24), "Frame.009", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (34.71, -99.41), "Frame.009", (("Value", "Reroute.011", "Output"), )),
            "Invert Matrix.001": ("FunctionNodeInvertMatrix", (30.29, -247.55), "Frame.003", (("Matrix", "Combine Matrix", "Matrix"), )),
            "Math.003": ("ShaderNodeMath", (207.79, -70.63), "Frame.009", (("Value", "Index", "Index"), ("Value#1", "Integer Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (345.58, -85.36), "Frame.004", (("Value", "Vector Math.005", "Value"), ("Value#1", "Vector Math.008", "Value"), )),
            "Math.009": ("ShaderNodeMath", (809.01, -78.0), "Frame", (("Value", "Reroute.021", "Output"), ("Value#1", "Reroute.021", "Output"), )),
            "Math.018": ("ShaderNodeMath", (805.78, -249.77), "Frame", (("Value", "Reroute.020", "Output"), ("Value#1", "Reroute.020", "Output"), )),
            "Math.029": ("ShaderNodeMath", (985.98, -182.03), "Frame", (("Value", "Math.009", "Value"), ("Value#1", "Math.018", "Value"), )),
            "Math.032": ("ShaderNodeMath", (1139.95, -190.26), "Frame", (("Value", "Math.029", "Value"), )),
            "Math.033": ("ShaderNodeMath", (1324.21, -104.06), "Frame", (("Value", "Math.032", "Value"), ("Value#1", "Separate XYZ.008", "X"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (2130.04, 501.36), None, (("Count", "Reroute.011", "Output"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (1527.97, 773.67), None, (("Offset", "Reroute.009", "Output"), ("Start Location", "Reroute.008", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (30.27, -486.02), "Frame.002", (("A#1", "Sample Index", "Value"), ("B#1", "Sample Index.001", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (-3219.98, 134.52), None, ()),
            "Reroute": ("NodeReroute", (-3088.5, 265.93), None, (("Input", "Group Input", "Input"), )),
            "Reroute.001": ("NodeReroute", (35.21, -122.76), "Frame.004", (("Input", "Transform Point.003", "Vector"), )),
            "Reroute.002": ("NodeReroute", (209.34, -296.19), "Frame.003", (("Input", "Invert Matrix.001", "Matrix"), )),
            "Reroute.003": ("NodeReroute", (1314.85, -398.39), None, (("Input", "Combine Matrix", "Matrix"), )),
            "Reroute.004": ("NodeReroute", (69.36, -88.79), "Frame.004", (("Input", "Transform Point.001", "Vector"), )),
            "Reroute.005": ("NodeReroute", (52.12, -104.83), "Frame.004", (("Input", "Transform Point.002", "Vector"), )),
            "Reroute.006": ("NodeReroute", (211.74, -296.51), "Frame.002", (("Input", "Sample Index", "Value"), )),
            "Reroute.007": ("NodeReroute", (2524.53, -36.98), None, (("Input", "Compare", "Result"), )),
            "Reroute.008": ("NodeReroute", (-1585.06, 557.66), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.009": ("NodeReroute", (-1576.96, 536.15), None, (("Input", "Sample Index.001", "Value"), )),
            "Reroute.011": ("NodeReroute", (1059.84, 444.84), None, (("Input", "Group Input", "Sample Count"), )),
            "Reroute.020": ("NodeReroute", (739.78, -355.49), "Frame", (("Input", "Separate XYZ.008", "Y"), )),
            "Reroute.021": ("NodeReroute", (768.45, -203.87), "Frame", (("Input", "Math.004", "Value"), )),
            "SP - Interpolate Wire.002": ("GeometryNodeGroup", (2494.93, 547.13), None, (("Contour Control Points", "Set Position", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-2980.23, 473.9), None, (("Geometry", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-2978.83, 267.67), None, (("Geometry", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-2985.51, 36.47), None, (("Geometry", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (589.13, -80.77), "Frame.003", (("Vector", "Transform Point.001", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (822.37, -401.73), "Frame.002", (("Vector", "Vector Math.007", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (822.54, -271.35), "Frame.002", (("Vector", "Vector Math.006", "Vector"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (824.24, -529.26), "Frame.002", (("Vector", "Vector Math.001", "Vector"), )),
            "Separate XYZ.007": ("ShaderNodeSeparateXYZ", (587.49, -204.23), "Frame.003", (("Vector", "Transform Point.002", "Vector"), )),
            "Separate XYZ.008": ("ShaderNodeSeparateXYZ", (449.82, -36.16), "Frame", (("Vector", "Vector Math.004", "Vector"), )),
            "Separate XYZ.009": ("ShaderNodeSeparateXYZ", (824.18, -659.17), "Frame.002", (("Vector", "Reroute.006", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (2315.06, 516.69), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Transform Point", "Vector"), )),
            "Switch.001": ("GeometryNodeSwitch", (965.02, -30.08), "Frame.003", (("False", "Transform Point.001", "Vector"), ("Switch", "Compare.001", "Result"), ("True", "Transform Point.002", "Vector"), )),
            "Switch.003": ("GeometryNodeSwitch", (963.95, -182.7), "Frame.003", (("False", "Transform Point.002", "Vector"), ("Switch", "Compare.001", "Result"), ("True", "Transform Point.001", "Vector"), )),
            "Switch.004": ("GeometryNodeSwitch", (3019.86, 752.95), None, (("False", "SP - Interpolate Wire.002", "Sampled Contour"), ("Switch", "Reroute.007", "Output"), ("True", "Mesh Line.001", "Mesh"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (2026.49, 285.12), None, (("Transform", "Reroute.003", "Output"), ("Vector", "Group.002", "Vector"), )),
            "Transform Point.001": ("FunctionNodeTransformPoint", (317.31, -128.15), "Frame.003", (("Transform", "Reroute.002", "Output"), ("Vector", "Sample Index", "Value"), )),
            "Transform Point.002": ("FunctionNodeTransformPoint", (317.31, -214.43), "Frame.003", (("Transform", "Reroute.002", "Output"), ("Vector", "Sample Index.001", "Value"), )),
            "Transform Point.003": ("FunctionNodeTransformPoint", (317.31, -300.71), "Frame.003", (("Transform", "Reroute.002", "Output"), ("Vector", "Sample Index.002", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (216.07, -476.3), "Frame.002", (("Vector", "Mix.001", "Result#1"), ("Vector#1", "Sample Index.002", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (638.48, -623.05), "Frame.002", (("Vector", "Vector Math.006", "Vector"), ("Vector#1", "Vector Math.007", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (521.89, -264.67), "Frame.002", (("Vector", "Group.003", "Projected Position"), ("Vector#1", "Reroute.006", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1146.76, -93.14), "Frame.003", (("Vector", "Switch.003", "Output"), ("Vector#1", "Switch.001", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (127.64, -35.84), "Frame.004", (("Vector", "Reroute.004", "Output"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (521.04, -306.0), "Frame.002", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (215.72, -520.48), "Frame.002", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (119.1, -199.39), "Frame.004", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Reroute.001", "Output"), )),
        }