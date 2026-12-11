from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine


class SPSphereInfo(CustomGeometryGroup):
    _name = "SP - Sphere Info"
    _color_tag = "INPUT"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        center = tree.outputs.vector("Center")
        radius = tree.outputs.float("Radius")
        basis = tree.outputs.matrix("Basis")
        polar_axis = tree.outputs.vector("Polar Axis")
        second_axis = tree.outputs.vector("Second Axis")

        with g.Frame("Single point index"):
            sample_index = g.SampleIndex.point.boolean(cp, g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 0), g.Index())
            sample_index_1 = g.SampleIndex.point.integer(cp, g.IntegerMath.multiply(sample_index, g.Index()).o.value.point.total())
        position = g.Position()
        reroute = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        sample_index_2 = g.SampleIndex.point.vector(cp, position, reroute)
        sample_index_3 = g.SampleIndex.point.vector(cp, position, (reroute.o.output + 1) % 3)
        sample_index_4 = g.SampleIndex.point.vector(cp, position, (reroute.o.output + 2) % 3)
        mix = g.Mix.vector(0.5, sample_index_3, sample_index_4).props(label="Center", hide=True)
        vector_math = (sample_index_3.o.value - sample_index_4).props(label="Polar axis")
        with g.Frame():
            reroute_1 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
            sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": reroute_1}, Point=sample_index_4, Direction=vector_math).props(width=231.92)
            vector_math_1 = (reroute_1.o.output - sp_nearest_point_on_line.o.projected_position).normalize().props(hide=True)
        (vector_math.length().props(label="Diameter") / 2.0).props(label="Radius") >> radius
        vector_math_2 = vector_math.normalize().props(hide=True)
        vector = vector_math_2.cross(vector_math_1).props(hide=True)
        combine_matrix = g.CombineMatrix(column_1_row_1=vector_math_1.x, column_1_row_2=vector_math_1.y, column_1_row_3=vector_math_1.z, column_2_row_1=vector.x, column_2_row_2=vector.y, column_2_row_3=vector.z, column_3_row_1=vector_math_2.x, column_3_row_2=vector_math_2.y, column_3_row_3=vector_math_2.z, column_4_row_1=mix.o.result_vector.x, column_4_row_2=mix.o.result_vector.y, column_4_row_3=mix.o.result_vector.z)

        mix.o.result_vector >> center
        combine_matrix >> basis
        vector_math_2 >> polar_axis
        vector_math_1 >> second_axis

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (803.32, -196.13), "Frame", (("Value", "Integer Math.004", "Value"), )),
            "Combine Matrix": ("FunctionNodeCombineMatrix", (2647.19, 320.18), None, (("Column 1 Row 1", "Separate XYZ.003", "X"), ("Column 1 Row 2", "Separate XYZ.003", "Y"), ("Column 1 Row 3", "Separate XYZ.003", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.001", "X"), ("Column 3 Row 2", "Separate XYZ.001", "Y"), ("Column 3 Row 3", "Separate XYZ.001", "Z"), ("Column 4 Row 1", "Separate XYZ.004", "X"), ("Column 4 Row 2", "Separate XYZ.004", "Y"), ("Column 4 Row 3", "Separate XYZ.004", "Z"), )),
            "Compare": ("FunctionNodeCompare", (207.96, -185.52), "Frame", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Frame": ("NodeFrame", (-960.35, 734.74), None, ()),
            "Frame.003": ("NodeFrame", (1392.76, -131.58), None, ()),
            "Group": ("GeometryNodeGroup", (87.94, -85.96), "Frame.003", (("Direction", "Vector Math.001", "Vector"), ("Point", "Sample Index.004", "Value"), ("Position to Project", "Reroute.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1117.01, 44.1), None, ()),
            "Group Output": ("NodeGroupOutput", (2994.76, 458.84), None, (("Basis", "Combine Matrix", "Matrix"), ("Center", "Mix", "Result#1"), ("Polar Axis", "Vector Math.010", "Vector"), ("Radius", "Math.005", "Value"), ("Second Axis", "Vector Math.009", "Vector"), )),
            "Index": ("GeometryNodeInputIndex", (212.8, -348.65), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (433.23, -332.11), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (639.12, 297.62), None, (("Value", "Reroute", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (632.69, 440.3), None, (("Value", "Reroute", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (800.29, 294.0), None, (("Value", "Integer Math", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (799.05, 444.48), None, (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (619.6, -217.08), "Frame", (("Value", "Sample Index.003", "Value"), ("Value#1", "Index.001", "Index"), )),
            "Math.005": ("ShaderNodeMath", (2056.08, 270.01), None, (("Value", "Vector Math.002", "Value"), )),
            "Mix": ("ShaderNodeMix", (1381.23, 652.4), None, (("A#1", "Sample Index.002", "Value"), ("B#1", "Sample Index.004", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (827.57, 536.85), None, ()),
            "Reroute": ("NodeReroute", (557.85, 361.13), None, (("Input", "Sample Index.005", "Value"), )),
            "Reroute.003": ("NodeReroute", (35.21, -35.21), "Frame.003", (("Input", "Sample Index.001", "Value"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1043.33, 880.78), None, (("Geometry", "Group Input", "CP"), ("Index", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1054.44, 666.68), None, (("Geometry", "Group Input", "CP"), ("Index", "Integer Math.003", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (429.67, -120.18), "Frame", (("Geometry", "Group Input", "CP"), ("Index", "Index", "Index"), ("Value", "Compare", "Result"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1057.22, 453.28), None, (("Geometry", "Group Input", "CP"), ("Index", "Integer Math.002", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1027.93, -56.17), "Frame", (("Geometry", "Group Input", "CP"), ("Value", "Accumulate Field", "Total"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (2393.17, 37.48), None, (("Vector", "Vector Math.010", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (2392.1, 169.33), None, (("Vector", "Vector Math.008", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (2396.27, 294.59), None, (("Vector", "Vector Math.009", "Vector"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (2395.51, -100.35), None, (("Vector", "Mix", "Result#1"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1351.27, 394.41), None, (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.004", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1864.71, 244.34), None, (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (388.97, -33.88), "Frame.003", (("Vector", "Reroute.003", "Output"), ("Vector#1", "Group", "Projected Position"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (2198.43, 60.85), None, (("Vector", "Vector Math.010", "Vector"), ("Vector#1", "Vector Math.009", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (547.79, -76.0), "Frame.003", (("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (1616.77, 432.9), None, (("Vector", "Vector Math.001", "Vector"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.38, -237.0), "Frame", ()),
        }