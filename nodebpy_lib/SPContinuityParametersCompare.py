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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (847.04, -915.33), "Frame.006", (("Vector", "Sample Index.010", "Value"), )),
            "Compare": ("FunctionNodeCompare", (30.28, -30.12), "Frame.009", (("A", "Group.004", "Angle"), )),
            "Compare.001": ("FunctionNodeCompare", (51.5, -470.52), "Frame.009", (("A", "Group.005", "Angle"), )),
            "Compare.002": ("FunctionNodeCompare", (29.97, -39.86), "Frame.007", (("A", "Vector Math.009", "Value"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (507.19, -30.15), "Frame.006", (("Mesh", "Reroute", "Output"), ("Offset", "Vector Math.004", "Vector"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (494.27, -261.1), "Frame.006", (("Mesh", "Reroute", "Output"), ("Offset", "Vector Math.005", "Vector"), )),
            "Extrude Mesh.002": ("GeometryNodeExtrudeMesh", (484.25, -487.31), "Frame.006", (("Mesh", "Reroute", "Output"), ("Offset", "Vector Math.006", "Vector"), )),
            "Extrude Mesh.003": ("GeometryNodeExtrudeMesh", (493.45, -714.4), "Frame.006", (("Mesh", "Reroute", "Output"), ("Offset", "Vector Math.007", "Vector"), )),
            "Frame": ("NodeFrame", (1121.82, 139.8), None, ()),
            "Frame.001": ("NodeFrame", (32.29, 573.74), None, ()),
            "Frame.002": ("NodeFrame", (-543.71, 630.53), None, ()),
            "Frame.003": ("NodeFrame", (1417.24, -659.61), None, ()),
            "Frame.004": ("NodeFrame", (1448.47, -908.96), None, ()),
            "Frame.005": ("NodeFrame", (1143.53, -266.79), None, ()),
            "Frame.006": ("NodeFrame", (3459.71, 1594.59), None, ()),
            "Frame.007": ("NodeFrame", (411.88, -214.98), "Frame.001", ()),
            "Frame.008": ("NodeFrame", (1122.35, 336.26), None, ()),
            "Frame.009": ("NodeFrame", (1891.59, 142.94), None, ()),
            "Group Input": ("NodeGroupInput", (-929.33, 131.88), None, ()),
            "Group Output": ("NodeGroupOutput", (3591.07, -370.72), None, (("Curature Difference a", "Mix", "Result#1"), ("Curature Difference b", "Mix.001", "Result#1"), ("Max Curvature Deviation", "Math", "Value"), ("Mean normal", "Reroute.018", "Output"), ("Min Curvature Deviation", "Math.001", "Value"), ("Normal", "Group.006", "Normal"), ("Normal 1 on 2 ?", "Reroute.009", "Output"), ("Normal 2 on 1 ?", "Reroute.010", "Output"), ("Normal Deviation Angle", "Reroute.023", "Output"), ("Normal#1", "Group.007", "Normal"), ("Principal Direction Deviation Angle", "Math.004", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (240.58, -36.03), "Frame", (("Normal", "Reroute.011", "Output"), ("Vector", "Sample Index.002", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (887.39, -91.02), "Frame.001", (("Vector", "Reroute.013", "Output"), ("Vector#1", "Switch.004", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (519.42, -93.51), "Frame", (("Vector", "Group.002", "Normalized Vector"), ("Vector#1", "Group.008", "Normalized Vector"), )),
            "Group.005": ("GeometryNodeGroup", (500.58, -70.65), "Frame.005", (("Vector", "Group.009", "Normalized Vector"), ("Vector#1", "Group.010", "Normalized Vector"), )),
            "Group.006": ("GeometryNodeGroup", (-607.18, 25.26), None, (("Fundamental Forms", "Group Input", "Fundamental Forms"), )),
            "Group.007": ("GeometryNodeGroup", (-605.33, -292.79), None, (("Fundamental Forms", "Group Input", "Fundamental Forms#1"), )),
            "Group.008": ("GeometryNodeGroup", (238.45, -187.97), "Frame", (("Normal", "Reroute.011", "Output"), ("Vector", "Sample Index.003", "Value"), )),
            "Group.009": ("GeometryNodeGroup", (211.46, -35.88), "Frame.005", (("Normal", "Reroute.011", "Output"), ("Vector", "Sample Index.008", "Value"), )),
            "Group.010": ("GeometryNodeGroup", (209.33, -187.82), "Frame.005", (("Normal", "Reroute.011", "Output"), ("Vector", "Sample Index.009", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (3922.01, 228.23), None, ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (1019.64, -784.95), "Frame.006", (("Instance", "Mesh Line", "Mesh"), ("Points", "Set Position.001", "Geometry"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Sample Index.011", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1494.06, -395.01), "Frame.006", (("Geometry", "Extrude Mesh", "Mesh"), ("Geometry", "Extrude Mesh.001", "Mesh"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1492.36, -489.5), "Frame.006", (("Geometry", "Extrude Mesh.002", "Mesh"), ("Geometry", "Extrude Mesh.003", "Mesh"), ("Geometry", "Instance on Points", "Instances"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (1689.75, -433.75), "Frame.006", (("Geometry", "Join Geometry", "Geometry"), ("Geometry", "Join Geometry.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (217.38, -36.01), "Frame.003", (("Value", "Sample Index.004", "Value"), ("Value#1", "Sample Index.005", "Value"), )),
            "Math.001": ("ShaderNodeMath", (194.06, -35.92), "Frame.004", (("Value", "Sample Index.006", "Value"), ("Value#1", "Sample Index.007", "Value"), )),
            "Math.002": ("ShaderNodeMath", (31.07, -199.4), "Frame.009", (("Value#1", "Group.004", "Angle"), )),
            "Math.003": ("ShaderNodeMath", (51.52, -671.87), "Frame.009", (("Value#1", "Group.005", "Angle"), )),
            "Math.004": ("ShaderNodeMath", (719.16, -326.59), "Frame.009", (("Value", "Switch", "Output"), ("Value#1", "Switch.001", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (852.76, -880.17), "Frame.006", ()),
            "Mix": ("ShaderNodeMix", (516.94, -225.86), "Frame", (("A#1", "Group.002", "Normalized Vector"), ("B#1", "Group.008", "Normalized Vector"), )),
            "Mix.001": ("ShaderNodeMix", (501.58, -205.56), "Frame.005", (("A#1", "Group.009", "Normalized Vector"), ("B#1", "Group.010", "Normalized Vector"), )),
            "Mix.002": ("ShaderNodeMix", (30.29, -45.15), "Frame.008", (("A#1", "Reroute.028", "Output"), ("B#1", "Switch.004", "Output"), )),
            "Reroute": ("NodeReroute", (334.79, -696.88), "Frame.006", (("Input", "Reroute.014", "Output"), )),
            "Reroute.001": ("NodeReroute", (248.51, 719.2), None, (("Input", "Group Input", "Edge 1"), )),
            "Reroute.002": ("NodeReroute", (4057.57, 318.17), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.003": ("NodeReroute", (581.41, -294.36), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.004": ("NodeReroute", (561.21, -321.38), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.005": ("NodeReroute", (580.15, -314.55), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.006": ("NodeReroute", (565.65, -351.21), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.007": ("NodeReroute", (910.29, -594.47), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.008": ("NodeReroute", (881.45, -620.75), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.009": ("NodeReroute", (1283.76, 483.55), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.010": ("NodeReroute", (1283.76, 472.7), None, (("Input", "Switch.004", "Output"), )),
            "Reroute.011": ("NodeReroute", (209.76, -98.75), "Frame.008", (("Input", "Vector Math.008", "Vector"), )),
            "Reroute.012": ("NodeReroute", (-374.28, 110.43), None, (("Input", "Group Input", "Edge 1"), )),
            "Reroute.013": ("NodeReroute", (851.81, -35.21), "Frame.001", (("Input", "Reroute.028", "Output"), )),
            "Reroute.014": ("NodeReroute", (3266.88, 709.15), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.015": ("NodeReroute", (-377.44, 86.7), None, (("Input", "Group Input", "Edge 2"), )),
            "Reroute.016": ("NodeReroute", (1247.83, -950.31), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.017": ("NodeReroute", (1223.92, -975.1), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.018": ("NodeReroute", (1844.87, 329.36), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.019": ("NodeReroute", (317.71, -8.36), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.020": ("NodeReroute", (1271.89, -931.15), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.021": ("NodeReroute", (1236.5, -959.75), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.022": ("NodeReroute", (280.5, -44.0), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.023": ("NodeReroute", (1849.42, 390.68), None, (("Input", "Group.003", "Angle"), )),
            "Reroute.024": ("NodeReroute", (275.14, -62.18), None, (("Input", "Sample Nearest", "Index"), )),
            "Reroute.025": ("NodeReroute", (294.66, -32.35), None, (("Input", "Sample Nearest.001", "Index"), )),
            "Reroute.028": ("NodeReroute", (234.63, -163.93), "Frame.001", (("Input", "Sample Index.001", "Value"), )),
            "Reroute.029": ("NodeReroute", (236.75, -310.14), "Frame.001", (("Input", "Sample Index", "Value"), )),
            "Reroute.030": ("NodeReroute", (899.15, -612.82), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.031": ("NodeReroute", (872.44, -640.81), None, (("Input", "Reroute.006", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (30.42, -230.19), "Frame.001", (("Geometry", "Reroute.015", "Output"), ("Index", "Sample Nearest", "Index"), ("Value", "Group.007", "Normal"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (38.17, -171.96), "Frame.001", (("Geometry", "Reroute.012", "Output"), ("Index", "Sample Nearest.001", "Index"), ("Value", "Group.006", "Normal"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (31.58, -173.27), "Frame", (("Geometry", "Reroute.019", "Output"), ("Index", "Reroute.025", "Output"), ("Value", "Group.006", "Max Principal Direction"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (30.38, -218.34), "Frame", (("Geometry", "Reroute.022", "Output"), ("Index", "Reroute.024", "Output"), ("Value", "Group.007", "Max Principal Direction"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (30.1, -107.95), "Frame.003", (("Geometry", "Reroute.007", "Output"), ("Index", "Reroute.030", "Output"), ("Value", "Group.006", "Max Curvature"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (32.91, -151.23), "Frame.003", (("Geometry", "Reroute.008", "Output"), ("Index", "Reroute.031", "Output"), ("Value", "Group.007", "Max Curvature"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (31.17, -109.37), "Frame.004", (("Geometry", "Reroute.020", "Output"), ("Index", "Reroute.016", "Output"), ("Value", "Group.006", "Min Curvature"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (29.96, -151.28), "Frame.004", (("Geometry", "Reroute.021", "Output"), ("Index", "Reroute.017", "Output"), ("Value", "Group.007", "Min Curvature"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (33.77, -149.04), "Frame.005", (("Geometry", "Reroute.003", "Output"), ("Index", "Reroute.005", "Output"), ("Value", "Group.006", "Min Principal Direction"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (29.95, -192.1), "Frame.005", (("Geometry", "Reroute.004", "Output"), ("Index", "Reroute.006", "Output"), ("Value", "Group.007", "Min Principal Direction"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (4145.78, 525.4), None, (("Geometry", "Reroute.002", "Output"), ("Index", "Index.001", "Index"), ("Value", "Vector Math", "Vector"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (4149.86, 321.46), None, (("Geometry", "Reroute.002", "Output"), ("Index", "Index.001", "Index"), ("Value", "Vector Math.001", "Value"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (30.39, -162.0), "Frame.002", (("Geometry", "Group Input", "Edge 2"), )),
            "Sample Nearest.001": ("GeometryNodeSampleNearest", (33.05, -30.17), "Frame.002", (("Geometry", "Group Input", "Edge 1"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1019.1, -737.59), "Frame.006", (("Geometry", "Reroute", "Output"), ("Offset", "Vector Math.006", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (241.12, -104.2), "Frame.009", (("False", "Group.004", "Angle"), ("Switch", "Compare", "Result"), ("True", "Math.002", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (252.58, -583.52), "Frame.009", (("False", "Group.005", "Angle"), ("Switch", "Compare.001", "Result"), ("True", "Math.003", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (2626.65, 406.67), None, (("Switch", "Compare", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (2698.13, 137.12), None, (("Switch", "Compare.001", "Result"), )),
            "Switch.004": ("GeometryNodeSwitch", (234.19, -65.75), "Frame.007", (("False", "Reroute.029", "Output"), ("Switch", "Compare.002", "Result"), ("True", "Vector Math.010", "Vector"), )),
            "Value": ("ShaderNodeValue", (30.26, -294.85), "Frame.006", ()),
            "Value.001": ("ShaderNodeValue", (36.74, -901.55), "Frame.006", ()),
            "Vector Math": ("ShaderNodeVectorMath", (494.19, -952.23), "Frame.006", (("Vector", "Vector Math.007", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (493.7, -990.04), "Frame.006", (("Vector", "Vector Math.006", "Vector"), ("Vector#1", "Vector Math.007", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (3065.06, 904.16), None, (("Scale", "Switch.002", "Output"), ("Vector", "Group.008", "Normalized Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (2904.48, 290.85), None, (("Scale", "Switch.003", "Output"), ("Vector", "Group.010", "Normalized Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (285.18, -196.02), "Frame.006", (("Scale", "Value", "Value"), ("Vector", "Group.002", "Normalized Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (272.09, -350.81), "Frame.006", (("Scale", "Value", "Value"), ("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (234.05, -736.77), "Frame.006", (("Scale", "Value.001", "Value"), ("Vector", "Group.009", "Normalized Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (236.81, -898.59), "Frame.006", (("Scale", "Value.001", "Value"), ("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (34.13, -84.09), "Frame.008", (("Vector", "Mix.002", "Result#1"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (256.08, -204.75), "Frame.001", (("Vector", "Reroute.028", "Output"), ("Vector#1", "Reroute.029", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (74.19, -104.32), "Frame.007", (("Vector#1", "Reroute.029", "Output"), )),
        }