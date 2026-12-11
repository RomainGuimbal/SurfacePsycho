from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PrincipalComponents(CustomGeometryGroup):
    _name = "Principal Components"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Principal Component Analysis (PCA) of a vector field", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), subtype="TRANSLATION", default_input="POSITION")
        group_id = tree.inputs.integer("Group ID", 0, description="An index used to group values together for multiple separate operations", hide_value=True)
        group_center = tree.outputs.vector("Group Center")
        rotation = tree.outputs.rotation("Rotation", description="Rotation that defines the principal component basis")
        principal_components = tree.outputs.vector("Principal Components", description="Variance of the data along each principal axis")
        with tree.outputs.panel("Principal Axes"):
            longest_axis = tree.outputs.vector("Longest Axis", description="Axis along the most variance")
            intermediate_axis = tree.outputs.vector("Intermediate Axis", description="Axis completing a right-handed orthogonal basis with the longest and shortest axis")
            shortest_axis = tree.outputs.vector("Shortest Axis", description="Axis along the least variance")

        with g.Frame("Centroid"):
            reroute = g.Reroute(input=position.point.mean(group_id).props(hide_outputs=["Median"])).props(label="Centroid", width=16.0)
        with g.Frame("Covariance matrix"):
            vector_math = (position - reroute).props(hide=True)
            field_average = (vector_math * vector_math.x).props(hide=True).point.mean(group_id).props(hide=True, hide_outputs=["Median"])
            field_average_1 = (vector_math * vector_math.y).props(hide=True).point.mean(group_id).props(hide=True, hide_outputs=["Median"])
            field_average_2 = (vector_math * vector_math.z).props(hide=True).point.mean(group_id).props(hide=True, hide_outputs=["Median"])
            combine_matrix = g.CombineMatrix(column_1_row_1=field_average.x, column_1_row_2=field_average.y, column_1_row_3=field_average.z, column_2_row_1=field_average_1.x, column_2_row_2=field_average_1.y, column_2_row_3=field_average_1.z, column_3_row_1=field_average_2.x, column_3_row_2=field_average_2.y, column_3_row_3=field_average_2.z)
        with g.Frame("SVD of Covariance to find principal components"):
            matrix_svd = combine_matrix.o.matrix.svd()
            matrix_determinant = matrix_svd.u.determinant()
        separate_matrix = g.SeparateMatrix(matrix_svd.u)
        combine_xyz = g.CombineXYZ(x=separate_matrix.o.column_1_row_1, y=separate_matrix.o.column_1_row_2, z=separate_matrix.o.column_1_row_3).props(hide=True)
        combine_xyz_1 = g.CombineXYZ(x=separate_matrix.o.column_2_row_1, y=separate_matrix.o.column_2_row_2, z=separate_matrix.o.column_2_row_3).props(hide=True)
        combine_xyz_2 = g.CombineXYZ(x=separate_matrix.o.column_3_row_1, y=separate_matrix.o.column_3_row_2, z=separate_matrix.o.column_3_row_3).props(hide=True)
        reroute_1 = g.Reroute(input=combine_xyz_2.o.vector).props(width=16.0)
        reroute_2 = g.Reroute(input=combine_xyz.o.vector).props(width=16.0)
        axes_to_rotation = g.AxesToRotation(primary_axis=reroute_2, secondary_axis=reroute_1, primary="X", secondary="Z")
        (
            (combine_xyz_1.o.vector * matrix_determinant.sign().props(show_options=False)).props(show_options=False)
            >> intermediate_axis
        )

        reroute >> group_center
        axes_to_rotation >> rotation
        matrix_svd.s >> principal_components
        reroute_2 >> longest_axis
        reroute_1 >> shortest_axis

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Axes to Rotation": ("FunctionNodeAxesToRotation", (1360.0, -300.0), None, (("Primary Axis", "Reroute.002", "Output"), ("Secondary Axis", "Reroute.001", "Output"), )),
            "Combine Matrix": ("FunctionNodeCombineMatrix", (1309.49, -95.99), "Frame.001", (("Column 1 Row 1", "Separate XYZ.001", "X"), ("Column 1 Row 2", "Separate XYZ.001", "Y"), ("Column 1 Row 3", "Separate XYZ.001", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.003", "X"), ("Column 3 Row 2", "Separate XYZ.003", "Y"), ("Column 3 Row 3", "Separate XYZ.003", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (640.0, -320.0), None, (("X", "Separate Matrix", "Column 1 Row 1"), ("Y", "Separate Matrix", "Column 1 Row 2"), ("Z", "Separate Matrix", "Column 1 Row 3"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (640.0, -440.0), None, (("X", "Separate Matrix", "Column 2 Row 1"), ("Y", "Separate Matrix", "Column 2 Row 2"), ("Z", "Separate Matrix", "Column 2 Row 3"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (640.0, -540.0), None, (("X", "Separate Matrix", "Column 3 Row 1"), ("Y", "Separate Matrix", "Column 3 Row 2"), ("Z", "Separate Matrix", "Column 3 Row 3"), )),
            "Field Average": ("GeometryNodeFieldAverage", (229.29, -36.13), "Frame", (("Group ID", "Group Input.002", "Group ID"), ("Value", "Group Input", "Position"), )),
            "Field Average.001": ("GeometryNodeFieldAverage", (889.49, -95.99), "Frame.001", (("Group ID", "Group Input.001", "Group ID"), ("Value", "Vector Math.001", "Vector"), )),
            "Field Average.002": ("GeometryNodeFieldAverage", (889.49, -135.99), "Frame.001", (("Group ID", "Group Input.001", "Group ID"), ("Value", "Vector Math.002", "Vector"), )),
            "Field Average.003": ("GeometryNodeFieldAverage", (889.49, -175.99), "Frame.001", (("Group ID", "Group Input.001", "Group ID"), ("Value", "Vector Math.003", "Vector"), )),
            "Frame": ("NodeFrame", (-2009.29, 76.13), None, ()),
            "Frame.001": ("NodeFrame", (-1409.49, 55.99), None, ()),
            "Frame.003": ("NodeFrame", (210.51, -4.41), None, ()),
            "Group Input": ("NodeGroupInput", (29.29, -116.13), "Frame", ()),
            "Group Output": ("NodeGroupOutput", (1660.0, 40.0), None, (("Group Center", "Reroute", "Output"), ("Intermediate Axis", "Vector Math.004", "Vector"), ("Longest Axis", "Reroute.002", "Output"), ("Principal Components", "Matrix SVD.001", "S"), ("Rotation", "Axes to Rotation", "Rotation"), ("Shortest Axis", "Reroute.001", "Output"), )),
            "Math": ("ShaderNodeMath", (940.0, -320.0), None, (("Value", "Matrix Determinant", "Determinant"), )),
            "Matrix Determinant": ("FunctionNodeMatrixDeterminant", (349.49, -95.59), "Frame.003", (("Matrix", "Matrix SVD.001", "U"), )),
            "Matrix SVD.001": ("FunctionNodeMatrixSVD", (29.49, -35.59), "Frame.003", (("Matrix", "Combine Matrix", "Matrix"), )),
            "Reroute": ("NodeReroute", (449.29, -76.13), "Frame", (("Input", "Field Average", "Mean"), )),
            "Reroute.001": ("NodeReroute", (1200.0, -560.0), None, (("Input", "Combine XYZ.002", "Vector"), )),
            "Reroute.002": ("NodeReroute", (1220.0, -220.0), None, (("Input", "Combine XYZ", "Vector"), )),
            "Separate Matrix": ("FunctionNodeSeparateMatrix", (460.0, -260.0), None, (("Matrix", "Matrix SVD.001", "U"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (409.49, -155.99), "Frame.001", (("Vector", "Vector Math", "Vector"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (1089.49, -95.99), "Frame.001", (("Vector", "Field Average.001", "Mean"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (1089.49, -155.99), "Frame.001", (("Vector", "Field Average.002", "Mean"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (1089.49, -215.99), "Frame.001", (("Vector", "Field Average.003", "Mean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (229.49, -95.99), "Frame.001", (("Vector", "Group Input.003", "Position"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (649.49, -95.99), "Frame.001", (("Scale", "Separate XYZ", "X"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (649.49, -135.99), "Frame.001", (("Scale", "Separate XYZ", "Y"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (649.49, -175.99), "Frame.001", (("Scale", "Separate XYZ", "Z"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1120.0, -260.0), None, (("Scale", "Math", "Value"), ("Vector", "Combine XYZ.001", "Vector"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (649.49, -215.99),
                "parent": "Frame.001",
                "links": [
                    ("Group ID", "Field Average.001", "Group ID"),
                    ("Group ID", "Field Average.002", "Group ID"),
                    ("Group ID", "Field Average.003", "Group ID"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (29.29, -176.13),
                "parent": "Frame",
                "links": [
                    ("Group ID", "Field Average", "Group ID"),
                ],
            },
            {
                "name": "Group Input.003",
                "location": (29.49, -35.99),
                "parent": "Frame.001",
                "links": [
                    ("Position", "Vector Math", "Vector"),
                ],
            },
        ]