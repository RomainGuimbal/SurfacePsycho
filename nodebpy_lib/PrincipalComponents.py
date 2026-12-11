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