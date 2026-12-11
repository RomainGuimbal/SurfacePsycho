import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrincipalCurvaturesFromFundamentalForms import SPPrincipalCurvaturesFromFundamentalForms
from nodebpy_lib.SPProjectOnNormalPlane import SPProjectOnNormalPlane
from nodebpy_lib.utils.math_utils.SPAngleBetweenVectors import SPAngleBetweenVectors


class SPContinuityParametersCompare(CustomGeometryGroup):
    _name = "SP - Continuity Parameters Compare"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_continuity_parameters_compare", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        edge_1 = tree.inputs.geometry("Edge 1")
        edge_2 = tree.inputs.geometry("Edge 2")
        fundamental_forms = tree.inputs.bundle("Fundamental Forms")
        fundamental_forms_1 = tree.inputs.bundle("Fundamental Forms")
        _target_resolution_factor = tree.inputs.integer("Target Resolution Factor", 0, description="Which element to retrieve a value from on the geometry")
        normal_deviation_angle = tree.outputs.float("Normal Deviation Angle")
        mean_normal = tree.outputs.vector("Mean normal")
        normal_1_on_2 = tree.outputs.vector("Normal 1 on 2 ?")
        normal_2_on_1 = tree.outputs.vector("Normal 2 on 1 ?")
        principal_direction_deviation_angle = tree.outputs.float("Principal Direction Deviation Angle")
        curature_difference_a = tree.outputs.vector("Curature Difference a")
        curature_difference_b = tree.outputs.vector("Curature Difference b")
        max_curvature_deviation = tree.outputs.float("Max Curvature Deviation")
        min_curvature_deviation = tree.outputs.float("Min Curvature Deviation")
        normal = tree.outputs.vector("Normal")
        normal_1 = tree.outputs.vector("Normal")

        sp_principal_curvatures_from_fundamental_forms = SPPrincipalCurvaturesFromFundamentalForms(**{"Fundamental Forms": fundamental_forms}).props(width=340.72)
        sp_principal_curvatures_from_fundamental_forms_1 = SPPrincipalCurvaturesFromFundamentalForms(**{"Fundamental Forms": fundamental_forms_1}).props(width=340.72)
        index = g.Index()
        reroute = g.Reroute(input=edge_1).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=edge_1).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=edge_2).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        with g.Frame():
            sample_nearest = g.SampleNearest.point(edge_2)
            sample_nearest_1 = g.SampleNearest.point(edge_1)
        reroute_13 = g.Reroute(input=sample_nearest.o.index).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        with g.Frame():
            sample_index = g.SampleIndex.point.vector(reroute_4, sp_principal_curvatures_from_fundamental_forms_1.o.normal, sample_nearest).props(hide=True)
            reroute_17 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.vector(reroute, sp_principal_curvatures_from_fundamental_forms.o.normal, sample_nearest_1).props(hide=True)
            reroute_18 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
            vector_math = reroute_18.o.output.dot(reroute_17).props(width=113.07, hide=True)
            with g.Frame("Auto flip"):
                switch = (vector_math < 0.0).props(hide=True).switch.vector(reroute_17, ((0.0, 0.0, 0.0) - reroute_17).props(hide=True)).props(hide=True, mute=True)
            sp_angle_between_vectors = SPAngleBetweenVectors(_named_links=[("Vector", reroute_19), ("Vector", switch)])
        reroute_20 = g.Reroute(input=sample_nearest_1.o.index).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
        with g.Frame("Min curvature amplitude difference"):
            sample_index_2 = g.SampleIndex.point.float(reroute_11, sp_principal_curvatures_from_fundamental_forms_1.o.max_curvature, reroute_15).props(hide=True)
            sample_index_3 = g.SampleIndex.point.float(reroute_7, sp_principal_curvatures_from_fundamental_forms.o.max_curvature, reroute_22).props(hide=True)
            sample_index_3.o.value - sample_index_2 >> max_curvature_deviation
        reroute_23 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        with g.Frame("Max curvature amplitude difference"):
            sample_index_4 = (reroute_12 >> g.SampleIndex.point.float(value=sp_principal_curvatures_from_fundamental_forms_1.o.min_curvature, index=reroute_16)).props(hide=True)
            sample_index_5 = (reroute_8 >> g.SampleIndex.point.float(value=sp_principal_curvatures_from_fundamental_forms.o.min_curvature, index=reroute_23)).props(hide=True)
            sample_index_5.o.value - sample_index_4 >> min_curvature_deviation
        g.Reroute(input=reroute_19.o.output).props(width=19.0) >> normal_1_on_2
        value = g.Value(0.05000001)
        value_1 = g.Value(0.16)
        with g.Frame("Mean Normal"):
            vector_math_1 = g.Mix.vector(0.5, reroute_18, switch).props(hide=True).o.result_vector.normalize().props(hide=True)
            reroute_24 = g.Reroute(input=vector_math_1).props(label="Mean normal", width=19.0)
        with g.Frame("Angle between curvature a"):
            sample_index_6 = g.SampleIndex.point.vector(reroute_9, sp_principal_curvatures_from_fundamental_forms_1.o.max_principal_direction, reroute_13).props(hide=True)
            sample_index_7 = g.SampleIndex.point.vector(reroute_5, sp_principal_curvatures_from_fundamental_forms.o.max_principal_direction, reroute_20).props(hide=True)
            sp_project_on_normal_plane = SPProjectOnNormalPlane(Normal=reroute_24, Vector=sample_index_7).props(width=233.65)
            sp_project_on_normal_plane_1 = SPProjectOnNormalPlane(Normal=reroute_24, Vector=sample_index_6).props(width=233.65)
            sp_angle_between_vectors_1 = SPAngleBetweenVectors(_named_links=[("Vector", sp_project_on_normal_plane.o.normalized_vector), ("Vector", sp_project_on_normal_plane_1.o.normalized_vector)])
            mix = g.Mix.vector(0.5, sp_project_on_normal_plane.o.normalized_vector, sp_project_on_normal_plane_1.o.normalized_vector).props(hide=True)
        with g.Frame("Angle between curvature b"):
            sample_index_8 = g.SampleIndex.point.vector(reroute_10, sp_principal_curvatures_from_fundamental_forms_1.o.min_principal_direction, reroute_14).props(hide=True)
            sample_index_9 = g.SampleIndex.point.vector(reroute_6, sp_principal_curvatures_from_fundamental_forms.o.min_principal_direction, reroute_21).props(hide=True)
            sp_project_on_normal_plane_2 = SPProjectOnNormalPlane(Normal=reroute_24, Vector=sample_index_9).props(width=233.65)
            sp_project_on_normal_plane_3 = SPProjectOnNormalPlane(Normal=reroute_24, Vector=sample_index_8).props(width=233.65)
            sp_angle_between_vectors_2 = SPAngleBetweenVectors(_named_links=[("Vector", sp_project_on_normal_plane_2.o.normalized_vector), ("Vector", sp_project_on_normal_plane_3.o.normalized_vector)])
            mix_1 = g.Mix.vector(0.5, sp_project_on_normal_plane_2.o.normalized_vector, sp_project_on_normal_plane_3.o.normalized_vector).props(hide=True)
        g.Reroute(input=switch).props(width=19.0) >> normal_2_on_1
        (
            g.Reroute(input=sp_angle_between_vectors.o.angle).props(width=19.0)
            >> normal_deviation_angle
        )
        with g.Frame():
            compare = sp_angle_between_vectors_1 > math.pi / 2
            compare_1 = sp_angle_between_vectors_2 > math.pi / 2
            (
                compare.switch.float(sp_angle_between_vectors_1, math.pi - sp_angle_between_vectors_1).max(compare_1.switch.float(sp_angle_between_vectors_2, math.pi - sp_angle_between_vectors_2))
                >> principal_direction_deviation_angle
            )
        g.Reroute(input=reroute_24.o.output).props(width=19.0) >> mean_normal
        extrude_mesh = g.ExtrudeMesh.vertices(reroute_2, offset=sp_project_on_normal_plane.o.normalized_vector * value)
        vector_math_2 = sp_project_on_normal_plane_1.o.normalized_vector * compare.switch.float(1.0, -1.0) * value
        join_geometry = g.JoinGeometry((extrude_mesh, g.ExtrudeMesh.vertices(reroute_2, offset=vector_math_2))).props(hide=True)
        vector_math_3 = sp_project_on_normal_plane_2.o.normalized_vector * value_1
        vector_math_4 = sp_project_on_normal_plane_3.o.normalized_vector * compare_1.switch.float(1.0, -1.0) * value_1
        sample_index_10 = g.SampleIndex.point.vector(reroute_3, (vector_math_4 - vector_math_3).props(hide=True), index)
        sample_index_11 = g.SampleIndex.point.float(reroute_3, vector_math_3.distance(vector_math_4).props(hide=True), index)
        instance_on_points = g.InstanceOnPoints(points=g.SetPosition(geometry=reroute_2, offset=vector_math_3).props(hide=True), instance=g.MeshLine(2).props(hide=True), rotation=g.AlignRotationToVector(vector=sample_index_10).props(hide=True), scale=sample_index_11)
        join_geometry_1 = g.JoinGeometry((g.ExtrudeMesh.vertices(reroute_2, offset=vector_math_4), g.ExtrudeMesh.vertices(reroute_2, offset=vector_math_3), instance_on_points)).props(hide=True)
        _join_geometry_2 = g.JoinGeometry((join_geometry, join_geometry_1)).props(hide=True)

        mix.o.result_vector >> curature_difference_a
        mix_1.o.result_vector >> curature_difference_b
        sp_principal_curvatures_from_fundamental_forms >> normal
        sp_principal_curvatures_from_fundamental_forms_1 >> normal_1