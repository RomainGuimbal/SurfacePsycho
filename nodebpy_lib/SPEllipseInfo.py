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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (435.44, -36.26), "Frame", (("Column 1 Row 1", "Separate XYZ", "X"), ("Column 1 Row 2", "Separate XYZ", "Y"), ("Column 1 Row 3", "Separate XYZ", "Z"), ("Column 2 Row 1", "Separate XYZ.001", "X"), ("Column 2 Row 2", "Separate XYZ.001", "Y"), ("Column 2 Row 3", "Separate XYZ.001", "Z"), ("Column 3 Row 1", "Separate XYZ.002", "X"), ("Column 3 Row 2", "Separate XYZ.002", "Y"), ("Column 3 Row 3", "Separate XYZ.002", "Z"), ("Column 4 Row 1", "Separate XYZ.003", "X"), ("Column 4 Row 2", "Separate XYZ.003", "Y"), ("Column 4 Row 3", "Separate XYZ.003", "Z"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (1219.28, -293.68), "Frame.008", (("Rotation", "Separate Transform", "Rotation"), ("Scale", "Switch.008", "Output"), ("Translation", "Reroute.009", "Output"), )),
            "Combine Transform.002": ("FunctionNodeCombineTransform", (1219.3, -168.51), "Frame.008", (("Rotation", "Separate Transform.001", "Rotation"), ("Scale", "Switch.007", "Output"), ("Translation", "Reroute.009", "Output"), )),
            "Compare": ("FunctionNodeCompare", (248.58, -65.55), "Frame.008", (("A", "Matrix Determinant", "Determinant"), )),
            "Compare.001": ("FunctionNodeCompare", (1400.17, -91.92), None, (("A", "Vector Math", "Value"), ("B", "Vector Math.001", "Value"), )),
            "Frame": ("NodeFrame", (958.31, -150.26), None, ()),
            "Frame.008": ("NodeFrame", (1678.24, -251.15), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (2171.87, 267.7), None, ()),
            "Group Input": ("NodeGroupInput", (344.0, -433.69), None, ()),
            "Group Output": ("NodeGroupOutput", (3550.25, -701.49), None, (("Basis", "Combine Transform.002", "Transform"), ("Perspective Like Deformation", "Reroute.003", "Output"), ("Scaled Basis", "Combine Transform", "Transform"), ("a radius", "Switch.004", "Output"), ("b radius", "Switch.005", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (2979.02, 43.03), None, ()),
            "Matrix Determinant": ("FunctionNodeMatrixDeterminant", (235.94, -34.31), "Frame.008", (("Matrix", "Matrix SVD.002", "U"), )),
            "Matrix SVD.002": ("FunctionNodeMatrixSVD", (30.01, -107.85), "Frame.008", (("Matrix", "Reroute.014", "Output"), )),
            "Position.001": ("GeometryNodeInputPosition", (457.57, -357.45), None, ()),
            "Principal Components.001": ("GeometryNodeGroup", (1772.27, 190.9), None, ()),
            "Reroute": ("NodeReroute", (62.26, -178.97), "Frame", (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (560.32, -466.64), None, (("Input", "Group Input", "Input"), )),
            "Reroute.002": ("NodeReroute", (35.21, -113.91), "Frame", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.003": ("NodeReroute", (3095.31, -220.62), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.004": ("NodeReroute", (2473.31, -769.8), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.005": ("NodeReroute", (884.29, -414.18), "Frame.008", (("Input", "Matrix SVD.002", "S"), )),
            "Reroute.006": ("NodeReroute", (789.15, -334.65), "Frame.008", (("Input", "Reroute.012", "Output"), )),
            "Reroute.007": ("NodeReroute", (2283.82, -102.91), None, (("Input", "Compare.001", "Result"), )),
            "Reroute.009": ("NodeReroute", (1180.25, -289.91), "Frame.008", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.012": ("NodeReroute", (781.36, -43.02), "Frame.008", (("Input", "Reroute.007", "Output"), )),
            "Reroute.014": ("NodeReroute", (1650.2, -224.6), None, (("Input", "Combine Matrix", "Matrix"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (643.06, -459.34), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Group Input", "Passing point 1"), ("Value", "Position.001", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (643.06, -503.31), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Group Input", "Center"), ("Value", "Position.001", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (643.06, -547.28), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Group Input", "Passing point 2"), ("Value", "Position.001", "Position"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (553.56, -171.92), "Frame.008", (("Transform", "Matrix SVD.002", "U"), )),
            "Separate Transform.001": ("FunctionNodeSeparateTransform", (555.69, -69.11), "Frame.008", (("Transform", "Matrix SVD.002", "U"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (234.13, -45.1), "Frame", (("Vector", "Vector Math.005", "Vector"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (234.13, -87.65), "Frame", (("Vector", "Vector Math.006", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (234.13, -130.2), "Frame", (("Vector", "Vector Math.032", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (234.13, -172.75), "Frame", (("Vector", "Reroute", "Output"), )),
            "Separate XYZ.016": ("ShaderNodeSeparateXYZ", (2081.24, -783.09), None, (("Vector", "Matrix SVD.002", "S"), )),
            "Switch.004": ("GeometryNodeSwitch", (2559.66, -806.43), None, (("False", "Separate XYZ.016", "X"), ("Switch", "Reroute.004", "Output"), ("True", "Separate XYZ.016", "Y"), )),
            "Switch.005": ("GeometryNodeSwitch", (2560.97, -853.11), None, (("False", "Separate XYZ.016", "Y"), ("Switch", "Reroute.004", "Output"), ("True", "Separate XYZ.016", "X"), )),
            "Switch.007": ("GeometryNodeSwitch", (952.22, -93.5), "Frame.008", (("False", "Separate Transform.001", "Scale"), ("Switch", "Reroute.012", "Output"), ("True", "Vector Math.002", "Vector"), )),
            "Switch.008": ("GeometryNodeSwitch", (960.34, -396.12), "Frame.008", (("False", "Reroute.005", "Output"), ("Switch", "Reroute.006", "Output"), ("True", "Vector Math.003", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1216.34, -72.64), None, (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1215.92, -107.94), None, (("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (949.36, -138.76), "Frame.008", (("Vector", "Separate Transform.001", "Scale"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (954.83, -439.54), "Frame.008", (("Vector", "Reroute.005", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (70.36, -53.47), "Frame", (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (66.02, -92.75), "Frame", (("Vector", "Sample Index.007", "Value"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.032": ("ShaderNodeVectorMath", (69.55, -127.5), "Frame", (("Vector", "Vector Math.005", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (2423.6, 163.39), None, (("Mesh", "Grid", "Mesh"), ("Result", "Reroute.007", "Output"), )),
        }