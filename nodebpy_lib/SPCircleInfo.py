from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPAreColinear import SPAreColinear
from nodebpy_lib.utils.math_utils.SPProjectPointOnPlane import SPProjectPointOnPlane


class SPCircleInfo(CustomGeometryGroup):
    _name = "SP - Circle Info"
    _color_tag = "INPUT"
    _tree_properties = {"node_tool_idname": "geometry.sp_circle_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        center = tree.outputs.vector("Center")
        raduis = tree.outputs.float("Raduis")
        are_cp_collinear = tree.outputs.boolean("Are CP Collinear")

        position = g.Position()
        sample_index = g.SampleIndex.point.vector(input, position, 1)
        reroute = g.Reroute(input=sample_index.o.value).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.vector(input, position, 2)
        vector_math = (g.SampleIndex.point.vector(input, position).o.value - sample_index).props(width=100.0, hide=True)
        reroute_1 = g.Reroute(input=vector_math).props(width=19.0)
        with g.Frame("Make perpendicular"):
            sp_project_point_on_plane = SPProjectPointOnPlane(**{"Point postion": sample_index_1}, Normal=vector_math.normalize().props(hide=True), Origin=sample_index).props(width=180.0)
        vector_math_1 = (sp_project_point_on_plane.o.projected_position - sample_index).props(hide=True)
        with g.Frame():
            sp_are_colinear = SPAreColinear(_named_links=[("Vector", vector_math), ("Vector", vector_math_1)]).props(width=196.18)
            warning = g.Warning(show=sp_are_colinear, message="Circle control edges cannot be collinear").props(width=231.27)
        vector = reroute_1.o.output.cross(vector_math_1).props(hide=True)
        combine_matrix = g.CombineMatrix(column_1_row_1=reroute_1.o.output.x, column_1_row_2=reroute_1.o.output.y, column_1_row_3=reroute_1.o.output.z, column_2_row_1=vector_math_1.x, column_2_row_2=vector_math_1.y, column_2_row_3=vector_math_1.z, column_3_row_1=vector.x, column_3_row_2=vector.y, column_3_row_3=vector.z, column_4_row_1=reroute.o.output.x, column_4_row_2=reroute.o.output.y, column_4_row_3=reroute.o.output.z)
        combine_transform = g.CombineTransform(translation=combine_matrix.o.matrix.translation, rotation=combine_matrix.o.matrix.rotation, scale=combine_matrix.o.matrix.scale.x)

        combine_transform >> scaled_basis
        reroute >> center
        combine_matrix.o.matrix.scale.x >> raduis
        warning >> are_cp_collinear

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (815.86, -27.17), None, (("Column 1 Row 1", "Separate XYZ", "X"), ("Column 1 Row 2", "Separate XYZ", "Y"), ("Column 1 Row 3", "Separate XYZ", "Z"), ("Column 2 Row 1", "Separate XYZ.001", "X"), ("Column 2 Row 2", "Separate XYZ.001", "Y"), ("Column 2 Row 3", "Separate XYZ.001", "Z"), ("Column 3 Row 1", "Separate XYZ.002", "X"), ("Column 3 Row 2", "Separate XYZ.002", "Y"), ("Column 3 Row 3", "Separate XYZ.002", "Z"), ("Column 4 Row 1", "Separate XYZ.003", "X"), ("Column 4 Row 2", "Separate XYZ.003", "Y"), ("Column 4 Row 3", "Separate XYZ.003", "Z"), )),
            "Combine Transform.002": ("FunctionNodeCombineTransform", (1327.22, -10.87), None, (("Rotation", "Separate Transform", "Rotation"), ("Scale", "Separate XYZ.004", "X"), ("Translation", "Separate Transform", "Translation"), )),
            "Frame": ("NodeFrame", (689.29, -268.41), None, ()),
            "Frame.001": ("NodeFrame", (-358.94, -365.79), None, ()),
            "Group Input": ("NodeGroupInput", (-986.77, -35.13), None, ()),
            "Group Output": ("NodeGroupOutput", (1806.89, -156.39), None, (("Are CP Collinear", "Warning", "Show"), ("Center", "Reroute.001", "Output"), ("Raduis", "Separate XYZ.004", "X"), ("Scaled Basis", "Combine Transform.002", "Transform"), )),
            "Group.001": ("GeometryNodeGroup", (30.11, -39.62), "Frame", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Position.001": ("GeometryNodeInputPosition", (-1000.62, -204.9), None, ()),
            "Reroute": ("NodeReroute", (319.9, -37.27), None, (("Input", "Vector Math", "Vector"), )),
            "Reroute.001": ("NodeReroute", (468.78, -221.97), None, (("Input", "Sample Index.003", "Value"), )),
            "SP - Project Point on Plane": ("GeometryNodeGroup", (203.88, -36.27), "Frame.001", (("Normal", "Vector Math.008", "Vector"), ("Origin", "Sample Index.003", "Value"), ("Point postion", "Sample Index.004", "Value"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-704.12, 1.59), None, (("Geometry", "Group Input", "Input"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-704.12, -198.64), None, (("Geometry", "Group Input", "Input"), ("Value", "Position.001", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-704.12, -398.88), None, (("Geometry", "Group Input", "Input"), ("Value", "Position.001", "Position"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (978.69, -28.92), None, (("Transform", "Combine Matrix", "Matrix"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (575.81, -27.47), None, (("Vector", "Reroute", "Output"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (575.81, -73.14), None, (("Vector", "Vector Math.003", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (575.81, -118.81), None, (("Vector", "Vector Math.004", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (575.81, -164.48), None, (("Vector", "Reroute.001", "Output"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (1150.55, -112.09), None, (("Vector", "Separate Transform", "Scale"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-498.0, -46.72), None, (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (54.3, -315.43), None, (("Vector", "SP - Project Point on Plane", "Projected Position"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (373.6, -118.9), None, (("Vector", "Reroute", "Output"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (30.43, -138.19), "Frame.001", (("Vector", "Vector Math", "Vector"), )),
            "Warning": ("GeometryNodeWarning", (243.45, -30.27), "Frame", (("Show", "Group.001", "Result"), )),
        }