from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PrincipalComponents import PrincipalComponents
from nodebpy_lib.SPTransformMatrixViewer import SPTransformMatrixViewer


class SPEllipseInfo(CustomGeometryGroup):
    _name = "SP - Ellipse Info"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_ellipse_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        passing_point_1 = tree.inputs.integer("Passing point 1", 0, structure_type="SINGLE", force_non_field=True)
        center = tree.inputs.integer("Center", 1, structure_type="SINGLE", force_non_field=True)
        passing_point_2 = tree.inputs.integer("Passing point 2", 2, structure_type="SINGLE", force_non_field=True)
        perspective_like_deformation = tree.outputs.matrix("Perspective Like Deformation")
        basis = tree.outputs.matrix("Basis")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        a_radius = tree.outputs.float("a radius")
        b_radius = tree.outputs.float("b radius")

        _sp_transform_matrix_viewer = SPTransformMatrixViewer().props(width=200.0)
        position = g.Position()
        _principal_components = PrincipalComponents().props(width=200.0)
        reroute = g.Reroute(input=input).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute, position, passing_point_1).props(hide=True)
        sample_index_1 = g.SampleIndex.point.vector(reroute, position, center).props(hide=True)
        sample_index_2 = g.SampleIndex.point.vector(reroute, position, passing_point_2).props(hide=True)
        with g.Frame("Perspective like matrix"):
            reroute_1 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            output = g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output
            vector_math = (sample_index.o.value - reroute_1).props(hide=True)
            vector_math_1 = (sample_index_2.o.value - reroute_1).props(hide=True)
            vector = vector_math.cross(vector_math_1).props(hide=True)
            combine_matrix = g.CombineMatrix(column_1_row_1=vector_math.x, column_1_row_2=vector_math.y, column_1_row_3=vector_math.z, column_2_row_1=vector_math_1.x, column_2_row_2=vector_math_1.y, column_2_row_3=vector_math_1.z, column_3_row_1=vector.x, column_3_row_2=vector.y, column_3_row_3=vector.z, column_4_row_1=output.x, column_4_row_2=output.y, column_4_row_3=output.z)
        compare = (vector_math.length().props(hide=True) > vector_math_1.length().props(hide=True)).props(hide=True)
        reroute_2 = g.Reroute(input=compare).props(width=19.0)
        reroute_3 = g.Reroute(input=combine_matrix.o.matrix).props(width=19.0)
        with g.Frame():
            reroute_4 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            matrix_svd = reroute_3.o.output.svd()
            _compare_1 = (matrix_svd.u.determinant().props(hide=True) < 0.0).props(hide=True)
            reroute_7 = g.Reroute(input=matrix_svd.s).props(width=19.0)
            separate_transform = g.SeparateTransform(matrix_svd.u).props(hide_outputs=["Translation"])
            switch = reroute_5.o.output.switch.vector(separate_transform.o.scale, (separate_transform.o.scale * (-1.0, -1.0, 1.0)).props(hide=True)).props(hide=True, mute=True)
            combine_transform = g.CombineTransform(translation=reroute_4, rotation=separate_transform.o.rotation, scale=switch)
            switch_1 = reroute_6.o.output.switch.vector(reroute_7, (reroute_7.o.output * (-1.0, -1.0, 1.0)).props(hide=True)).props(hide=True, mute=True)
            combine_transform_1 = g.CombineTransform(translation=reroute_4, rotation=g.SeparateTransform(matrix_svd.u).props(hide_outputs=["Translation", "Scale"]).o.rotation, scale=switch_1)
        reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        (
            g.Reroute(input=reroute_3.o.output).props(width=19.0)
            >> perspective_like_deformation
        )
        (
            reroute_8.o.output.switch.float(matrix_svd.s.x, matrix_svd.s.y).props(hide=True, mute=True)
            >> a_radius
        )
        (
            reroute_8.o.output.switch.float(matrix_svd.s.y, matrix_svd.s.x).props(hide=True, mute=True)
            >> b_radius
        )
        viewer = g.Viewer()
        viewer.items.geometry(g.Grid(size_x=0.5, size_y=0.5, vertices_x=64, vertices_y=64).o.mesh, "Mesh")
        viewer.items.boolean(reroute_2, "Result")

        combine_transform >> basis
        combine_transform_1 >> scaled_basis