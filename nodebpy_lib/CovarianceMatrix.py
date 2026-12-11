from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class CovarianceMatrix(CustomGeometryGroup):
    _name = "Covariance Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 150}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), default_input="POSITION")
        matrix = tree.outputs.matrix("Matrix")

        combine_xyz = g.CombineXYZ(x=position.x * position.x, y=position.x * position.y, z=position.x * position.z)
        combine_xyz_1 = g.CombineXYZ(x=position.y * position.x, y=position.y * position.y, z=position.y * position.z)
        combine_xyz_2 = g.CombineXYZ(x=position.z * position.x, y=position.z * position.y, z=position.z * position.z)
        mean = combine_xyz.o.vector.point.mean()
        mean_1 = combine_xyz_1.o.vector.point.mean()
        mean_2 = combine_xyz_2.o.vector.point.mean()
        combine_matrix = g.CombineMatrix(column_1_row_1=mean.x, column_1_row_2=mean.y, column_1_row_3=mean.z, column_2_row_1=mean_1.x, column_2_row_2=mean_1.y, column_2_row_3=mean_1.z, column_3_row_1=mean_2.x, column_3_row_2=mean_2.y, column_3_row_3=mean_2.z)

        combine_matrix >> matrix

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (666.2, -247.04), None, (("Column 1 Row 1", "Separate XYZ", "X"), ("Column 1 Row 2", "Separate XYZ", "Y"), ("Column 1 Row 3", "Separate XYZ", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.003", "X"), ("Column 3 Row 2", "Separate XYZ.003", "Y"), ("Column 3 Row 3", "Separate XYZ.003", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-34.16, -1.61), None, (("X", "Math", "Value"), ("Y", "Math.003", "Value"), ("Z", "Math.004", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (-25.66, -466.13), None, (("X", "Math.005", "Value"), ("Y", "Math.001", "Value"), ("Z", "Math.006", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (-22.86, -937.38), None, (("X", "Math.008", "Value"), ("Y", "Math.007", "Value"), ("Z", "Math.002", "Value"), )),
            "Field Average": ("GeometryNodeFieldAverage", (134.55, 36.56), None, (("Value", "Combine XYZ", "Vector"), )),
            "Field Average.001": ("GeometryNodeFieldAverage", (143.05, -427.96), None, (("Value", "Combine XYZ.001", "Vector"), )),
            "Field Average.002": ("GeometryNodeFieldAverage", (145.85, -899.22), None, (("Value", "Combine XYZ.002", "Vector"), )),
            "Group Input": ("NodeGroupInput", (-895.17, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (893.99, -235.11), None, (("Matrix", "Combine Matrix", "Matrix"), )),
            "Math": ("ShaderNodeMath", (-218.52, 141.62), None, (("Value", "Separate XYZ.001", "X"), ("Value#1", "Separate XYZ.001", "X"), )),
            "Math.001": ("ShaderNodeMath", (-222.39, -502.72), None, (("Value", "Separate XYZ.001", "Y"), ("Value#1", "Separate XYZ.001", "Y"), )),
            "Math.002": ("ShaderNodeMath", (-233.21, -1163.9), None, (("Value", "Separate XYZ.001", "Z"), ("Value#1", "Separate XYZ.001", "Z"), )),
            "Math.003": ("ShaderNodeMath", (-219.13, -14.25), None, (("Value", "Separate XYZ.001", "X"), ("Value#1", "Separate XYZ.001", "Y"), )),
            "Math.004": ("ShaderNodeMath", (-219.75, -166.46), None, (("Value", "Separate XYZ.001", "X"), ("Value#1", "Separate XYZ.001", "Z"), )),
            "Math.005": ("ShaderNodeMath", (-221.79, -347.62), None, (("Value", "Separate XYZ.001", "Y"), ("Value#1", "Separate XYZ.001", "X"), )),
            "Math.006": ("ShaderNodeMath", (-228.09, -657.85), None, (("Value", "Separate XYZ.001", "Y"), ("Value#1", "Separate XYZ.001", "Z"), )),
            "Math.007": ("ShaderNodeMath", (-236.37, -1005.61), None, (("Value", "Separate XYZ.001", "Z"), ("Value#1", "Separate XYZ.001", "Y"), )),
            "Math.008": ("ShaderNodeMath", (-231.45, -846.69), None, (("Value", "Separate XYZ.001", "Z"), ("Value#1", "Separate XYZ.001", "X"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (291.1, -13.64), None, (("Vector", "Field Average", "Mean"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (-515.74, 46.1), None, (("Vector", "Group Input", "Position"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (299.6, -478.16), None, (("Vector", "Field Average.001", "Mean"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (302.4, -949.41), None, (("Vector", "Field Average.002", "Mean"), )),
        }