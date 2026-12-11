import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPEllipseParameterOfPoint import SPEllipseParameterOfPoint
from nodebpy_lib.utils.math_utils.SPAngleBetween2DVectors import SPAngleBetween2DVectors


class SPArcInfo(CustomGeometryGroup):
    _name = "SP - Arc Info"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_arc_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        center = tree.outputs.vector("Center")
        normal = tree.outputs.vector("Normal")
        radius = tree.outputs.float("Radius")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        start_angle = tree.outputs.float("Start Angle")
        end_angle = tree.outputs.float("End Angle")
        angle_range = tree.outputs.float("Angle Range")
        arc_info = tree.outputs.bundle("Arc Info")

        position = g.Position()
        sample_index = g.SampleIndex.point.vector(geometry, position)
        sample_index_1 = g.SampleIndex.point.vector(geometry, position, 1)
        sample_index_2 = g.SampleIndex.point.vector(geometry, position, 2)
        arc = g.Arc.points(3, sample_index, sample_index_1, sample_index_2)
        _align_rotation_to_vector = g.AlignRotationToVector(vector=arc.o.normal)
        reroute = g.Reroute(input=arc.o.radius).props(width=19.0)
        reroute_1 = g.Reroute(input=arc.o.normal).props(width=19.0)
        reroute_2 = g.Reroute(input=arc.o.center).props(width=19.0)
        vector_math = (sample_index.o.value - arc.o.center).props(hide=True).normalize().props(hide=True)
        vector = arc.o.normal.cross(vector_math).props(hide=True)
        combine_matrix = g.CombineMatrix(column_1_row_1=vector_math.x, column_1_row_2=vector_math.y, column_1_row_3=vector_math.z, column_2_row_1=vector.x, column_2_row_2=vector.y, column_2_row_3=vector.z, column_3_row_1=arc.o.normal.x, column_3_row_2=arc.o.normal.y, column_3_row_3=arc.o.normal.z)
        combine_transform = g.CombineTransform(translation=arc.o.center, rotation=combine_matrix.o.matrix.rotation, scale=arc.o.radius)
        with g.Frame():
            sp_ellipse_parameter_of_point = SPEllipseParameterOfPoint(Vector=g.Position(), **{"Scaled Basis": combine_transform}).props(width=271.13)
            sample_index_3 = g.SampleIndex.point.float(geometry, sp_ellipse_parameter_of_point).props(hide=True)
        with g.Frame("Range"):
            combine_transform_1 = g.CombineTransform(translation=arc.o.center, rotation=combine_matrix.o.matrix.rotation).props(hide_inputs=["Scale"])
            invert_matrix = combine_transform_1.o.transform.invert()
            with g.Frame("Central angle theorem"):
                project_point = sample_index_1.o.value.project_point(invert_matrix)
                sp_angle_between_2d_vectors = SPAngleBetween2DVectors(_named_links=[("Vector", sample_index.o.value.project_point(invert_matrix) - project_point), ("Vector", sample_index_2.o.value.project_point(invert_matrix) - project_point)]).props(width=213.48)
                math_1 = sp_angle_between_2d_vectors.o.angle + sp_angle_between_2d_vectors
            reroute_3 = g.Reroute(input=(math.tau + math_1).props(width=128.02)).props(label="Range", width=19.0)
        reroute_4 = g.Reroute(input=combine_transform.o.transform).props(width=19.0)
        reroute_5 = g.Reroute(input=sample_index_3.o.value).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        math_2 = reroute_3.o.output.wrap(math.tau, -math.tau)
        reroute_7 = g.Reroute(input=(reroute_5.o.output + math_2).props(width=100.0, hide=True)).props(width=19.0)
        reroute_8 = g.Reroute(input=math_2).props(width=19.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.vector(reroute_2, "Center")
        combine_bundle.items.vector(reroute_1, "Normal")
        combine_bundle.items.float(reroute, "Radius")
        combine_bundle.items.matrix(reroute_4, "Scaled Basis")
        combine_bundle.items.float(reroute_6, "Start Angle")
        combine_bundle.items.float(reroute_7, "End Angle")
        combine_bundle.items.float(reroute_8, "Angle Range")

        reroute_2 >> center
        reroute_1 >> normal
        reroute >> radius
        reroute_4 >> scaled_basis
        reroute_6 >> start_angle
        reroute_7 >> end_angle
        reroute_8 >> angle_range
        combine_bundle.o.bundle >> arc_info