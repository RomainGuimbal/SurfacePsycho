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