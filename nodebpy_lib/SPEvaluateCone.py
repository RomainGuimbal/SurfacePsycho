from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPLocalToGlobal import SPLocalToGlobal
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine


class SPEvaluateCone(CustomGeometryGroup):
    _name = "SP - Evaluate Cone"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_evaluate_cone", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        uv_space_geom = tree.inputs.geometry("UV Space Geom")
        flip_normals = tree.inputs.boolean("Flip Normals", True, hide_value=True, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")
        axis3 = tree.outputs.vector("Axis3")
        angle_radius = tree.outputs.float("Angle & Radius")

        index = g.Index()
        with g.Frame():
            curve_to_mesh = ((control_geom >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
            position = g.Position()
            reroute = g.Reroute(input=g.SampleIndex.point.vector(curve_to_mesh, position).o.value).props(label="Center 1", width=19.0)
            reroute_1 = g.Reroute(input=g.SampleIndex.point.vector(curve_to_mesh, position, 3).o.value).props(label="Center 2", width=19.0)
            reroute_2 = g.Reroute(input=g.SampleIndex.point.vector(curve_to_mesh, position, 1).o.value).props(label="Radius Vert 1", width=19.0)
            reroute_3 = g.Reroute(input=g.SampleIndex.point.vector(curve_to_mesh, position, 2).o.value).props(label="Radius Vert 2", width=19.0)
        reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        object_info = g.ObjectInfo(g.SelfObject()).props(hide=True)
        reroute_5 = g.Reroute(input=reroute.o.output.distance(reroute_1).props(hide=True)).props(label="Height", width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=(reroute_1.o.output - reroute).props(hide=True)).props(label="Main Axis", width=19.0, hide=True)
        sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": reroute_2}, Point=reroute_1, Direction=reroute_7).props(width=231.92)
        sp_nearest_point_on_line_1 = SPNearestPointOnLine(**{"Position to Project": reroute_3}, Point=reroute_1, Direction=reroute_7).props(width=231.92)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        with g.Frame("Basis"):
            reroute_9 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            vector_math = g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output.normalize().props(hide=True)
            reroute_10 = g.Reroute(input=vector_math).props(width=19.0)
            vector_math_1 = (reroute_9.o.output - g.Reroute(input=reroute_3.o.output).props(width=19.0)).props(hide=True)
            vector_math_2 = vector_math.cross(vector_math_1).props(hide=True).normalize().props(hide=True)
            vector_math_3 = vector_math.cross(vector_math_2).props(hide=True).normalize().props(hide=True)
            combine_matrix = g.CombineMatrix(column_1_row_1=vector_math_2.x, column_1_row_2=vector_math_2.y, column_1_row_3=vector_math_2.z, column_2_row_1=vector_math_3.x, column_2_row_2=vector_math_3.y, column_2_row_3=vector_math_3.z, column_3_row_1=reroute_10.o.output.x, column_3_row_2=reroute_10.o.output.y, column_3_row_3=reroute_10.o.output.z, column_4_row_1=reroute_9.o.output.x, column_4_row_2=reroute_9.o.output.y, column_4_row_3=reroute_9.o.output.z)
        reroute_11 = g.Reroute(input=sp_nearest_point_on_line.o.distance).props(label="End 1 Radius", width=19.0)
        reroute_12 = g.Reroute(input=sp_nearest_point_on_line_1.o.distance).props(label="End 2 Radius", width=19.0)
        with g.Frame():
            position_1 = g.Position().o.position
            reroute_13 = g.Reroute(input=position_1.y).props(label="V", width=19.0)
            reroute_14 = g.Reroute(input=position_1.x).props(label="U", width=19.0)
            combine_xyz = g.CombineXYZ(z=reroute_14)
            _math_1 = (0.0 - reroute_14).props(width=147.47, hide=True)
            math_2 = (reroute_5.o.output * (reroute_13.o.output - 1.0).props(width=147.47, hide=True)).props(hide=True)
            reroute_15 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            combine_xyz_1 = g.CombineXYZ(y=g.Mix.float(reroute_13, reroute_16, reroute_15, clamp_factor=False).o.result_float)
            vector_math_4 = (combine_xyz_1.o.vector.rotate(combine_xyz) + g.VectorMath.scale((0.0, 0.0, 1.0), math_2).o.vector).props(hide=True)
        with g.Frame():
            reroute_17 = g.Reroute(input=flip_normals).props(width=19.0)
            vector_math_5 = g.CombineXYZ(y=reroute_5, z=(reroute_16.o.output - reroute_15).props(hide=True)).o.vector.normalize().props(hide=True)
            rotate_vector = vector_math_5.rotate(combine_xyz).rotate(combine_matrix.o.matrix.rotation)
            switch = reroute_17.o.output.switch.vector(rotate_vector, ((0.0, 0.0, 0.0) - rotate_vector).props(hide=True)).props(hide=True)
            set_mesh_normal = (
                uv_space_geom
                >> g.FlipFaces(selection=reroute_17)
                >> g.SetMeshNormal.free(custom_normal=switch)
            )
        reroute_18 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        with g.Frame("Tip point"):
            reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
            math_3 = (reroute_21.o.output / (reroute_21.o.output - reroute_18).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            _vector_math_6 = ((reroute_7.o.output * math_3).props(width=100.0, hide=True) + reroute_1).props(width=100.0, hide=True)
        math_4 = (g.Reroute(input=reroute_20.o.output).props(width=19.0).o.output - reroute_19).props(hide=True)
        (
            g.IndexSwitch.float(index, (abs(math_4.atan2(reroute_6).props(hide=True)).props(hide=True), g.Reroute(input=reroute_19.o.output).props(width=19.0), (math_4 * math_4 + reroute_6.o.output * reroute_6).sqrt()))
            >> angle_radius
        )
        rotate_vector_1 = g.Reroute(input=reroute_10.o.output).props(width=19.0, hide=True).o.output.rotate(object_info.o.rotation)
        _reroute_22 = g.Reroute(input=vector_math_2).props(width=19.0)
        rotate_vector_2 = g.Reroute(input=vector_math_3).props(width=19.0, hide=True).o.output.rotate(object_info.o.rotation)
        (
            g.IndexSwitch.vector(index, (SPLocalToGlobal(Vector=reroute).props(width=160.81, hide=True), rotate_vector_1, rotate_vector_2))
            >> axis3
        )
        _transform_geometry = (g.Cube((0.1, 0.2, 0.3)) >> g.DeleteGeometry.only_faces() >> g.TransformGeometry(transform=combine_matrix, mode="Matrix")).props(width=140.0)
        (
            set_mesh_normal
            >> g.SetPosition(position=vector_math_4.transform(combine_matrix))
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (836.64, -36.23), "Frame.002", (("Column 1 Row 1", "Separate XYZ.003", "X"), ("Column 1 Row 2", "Separate XYZ.003", "Y"), ("Column 1 Row 3", "Separate XYZ.003", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.001", "X"), ("Column 3 Row 2", "Separate XYZ.001", "Y"), ("Column 3 Row 3", "Separate XYZ.001", "Z"), ("Column 4 Row 1", "Separate XYZ.004", "X"), ("Column 4 Row 2", "Separate XYZ.004", "Y"), ("Column 4 Row 3", "Separate XYZ.004", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1040.17, -158.36), "Frame.001", (("Z", "Reroute.032", "Output"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (1041.08, -29.96), "Frame.001", (("Y", "Mix", "Result"), )),
            "Combine XYZ.008": ("ShaderNodeCombineXYZ", (176.4, -170.0), "Frame.005", (("Y", "Reroute.014", "Output"), ("Z", "Math.016", "Value"), )),
            "Cube": ("GeometryNodeMeshCube", (2170.25, -561.68), None, ()),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (189.44, -566.9), "Frame", (("Curve", "Mesh to Curve", "Curve"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (2352.18, -571.75), None, (("Geometry", "Cube", "Mesh"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (594.56, -50.0), "Frame.005", (("Mesh", "Group Input", "UV Space Geom"), ("Selection", "Reroute.011", "Output"), )),
            "Frame": ("NodeFrame", (-2125.06, 107.88), None, ()),
            "Frame.001": ("NodeFrame", (91.59, 246.71), None, ()),
            "Frame.002": ("NodeFrame", (709.81, -201.14), None, ()),
            "Frame.003": ("NodeFrame", (772.35, -842.29), None, ()),
            "Frame.004": ("NodeFrame", (281.06, -328.41), "Frame.003", ()),
            "Frame.005": ("NodeFrame", (1480.76, 726.24), None, ()),
            "Group": ("GeometryNodeGroup", (-494.37, -293.43), None, (("Direction", "Reroute.012", "Output"), ("Point", "Reroute.003", "Output"), ("Position to Project", "Reroute", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2255.25, 371.67), None, ()),
            "Group Output": ("NodeGroupOutput", (3593.69, 54.93), None, (("Angle & Radius", "Index Switch.001", "Output"), ("Axis3", "Index Switch", "Output"), ("Geometry", "Set Position.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-496.78, -496.72), None, (("Direction", "Reroute.012", "Output"), ("Point", "Reroute.003", "Output"), ("Position to Project", "Reroute.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1079.75, -128.75), "Frame.003", (("Vector", "Reroute.002", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1310.28, -29.94), "Frame.003", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1577.89, -62.14), "Frame.003", (("0", "Group.002", "Vector"), ("1", "Rotate Vector.002", "Vector"), ("2", "Rotate Vector.001", "Vector"), ("Index", "Index", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1592.53, -348.44), "Frame.003", (("0", "Math.002", "Value"), ("1", "Reroute.019", "Output"), ("2", "Math.011", "Value"), ("Index", "Index", "Index"), )),
            "Math": ("ShaderNodeMath", (930.5, -564.11), "Frame.003", (("Value", "Reroute.022", "Output"), ("Value#1", "Reroute.021", "Output"), )),
            "Math.002": ("ShaderNodeMath", (1262.37, -556.21), "Frame.003", (("Value", "Math.004", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1868.57, -1495.04), None, (("Value", "Math", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (1096.32, -559.29), "Frame.003", (("Value", "Math", "Value"), ("Value#1", "Reroute.020", "Output"), )),
            "Math.005": ("ShaderNodeMath", (180.57, -40.31), "Frame.004", (("Value", "Reroute.004", "Output"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (68.29, -40.31), "Frame.004", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.023", "Output"), )),
            "Math.007": ("ShaderNodeMath", (1861.59, -1659.75), None, (("Value", "Reroute.020", "Output"), ("Value#1", "Reroute.020", "Output"), )),
            "Math.008": ("ShaderNodeMath", (1024.7, -315.2), "Frame.001", (("Value", "Reroute.014", "Output"), ("Value#1", "Math.009", "Value"), )),
            "Math.009": ("ShaderNodeMath", (847.69, -341.59), "Frame.001", (("Value", "Reroute.017", "Output"), )),
            "Math.010": ("ShaderNodeMath", (2048.02, -1538.83), None, (("Value", "Math.003", "Value"), ("Value#1", "Math.007", "Value"), )),
            "Math.011": ("ShaderNodeMath", (2224.06, -1568.9), None, (("Value", "Math.010", "Value"), )),
            "Math.014": ("ShaderNodeMath", (458.91, -79.55), "Frame.001", (("Value#1", "Reroute.032", "Output"), )),
            "Math.016": ("ShaderNodeMath", (30.35, -318.03), "Frame.005", (("Value", "Reroute.035", "Output"), ("Value#1", "Reroute.034", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (30.01, -571.81), "Frame", (("Mesh", "Group Input", "Control Geom"), )),
            "Mix": ("ShaderNodeMix", (642.33, -42.82), "Frame.001", (("A", "Reroute.035", "Output"), ("B", "Reroute.034", "Output"), ("Factor", "Reroute.017", "Output"), )),
            "Object Info": ("GeometryNodeObjectInfo", (890.72, -148.35), "Frame.003", (("Object", "Self Object", "Self Object"), )),
            "Position.001": ("GeometryNodeInputPosition", (30.26, -108.13), "Frame.001", ()),
            "Position.002": ("GeometryNodeInputPosition", (151.73, -259.76), "Frame", ()),
            "Reroute": ("NodeReroute", (949.07, -403.87), "Frame", (("Input", "Sample Index.007", "Value"), )),
            "Reroute.001": ("NodeReroute", (950.5, -559.84), "Frame", (("Input", "Sample Index.008", "Value"), )),
            "Reroute.002": ("NodeReroute", (948.11, -87.03), "Frame", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.003": ("NodeReroute", (948.11, -244.9), "Frame", (("Input", "Sample Index.006", "Value"), )),
            "Reroute.004": ("NodeReroute", (35.21, -81.83), "Frame.004", (("Input", "Reroute.025", "Output"), )),
            "Reroute.005": ("NodeReroute", (-153.63, -44.91), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.008": ("NodeReroute", (36.17, -263.15), "Frame.002", (("Input", "Reroute.005", "Output"), )),
            "Reroute.009": ("NodeReroute", (37.8, -329.09), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.010": ("NodeReroute", (35.21, -294.21), "Frame.002", (("Input", "Reroute.013", "Output"), )),
            "Reroute.011": ("NodeReroute", (545.83, -109.92), "Frame.005", (("Input", "Group Input", "Flip Normals"), )),
            "Reroute.012": ("NodeReroute", (-840.53, -51.28), None, (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.013": ("NodeReroute", (-166.34, -97.45), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.014": ("NodeReroute", (-347.52, 8.65), None, (("Input", "Vector Math", "Value"), )),
            "Reroute.015": ("NodeReroute", (-3.42, -425.33), None, (("Input", "Group", "Distance"), )),
            "Reroute.016": ("NodeReroute", (-0.73, -453.45), None, (("Input", "Group.001", "Distance"), )),
            "Reroute.017": ("NodeReroute", (363.32, -141.62), "Frame.001", (("Input", "Separate XYZ", "Y"), )),
            "Reroute.019": ("NodeReroute", (1001.99, -484.15), "Frame.003", (("Input", "Reroute.021", "Output"), )),
            "Reroute.020": ("NodeReroute", (1001.99, -505.38), "Frame.003", (("Input", "Reroute.024", "Output"), )),
            "Reroute.021": ("NodeReroute", (862.86, -538.52), "Frame.003", (("Input", "Reroute.023", "Output"), )),
            "Reroute.022": ("NodeReroute", (845.89, -567.56), "Frame.003", (("Input", "Reroute.025", "Output"), )),
            "Reroute.023": ("NodeReroute", (46.57, -531.17), "Frame.003", (("Input", "Reroute.015", "Output"), )),
            "Reroute.024": ("NodeReroute", (57.93, -509.46), "Frame.003", (("Input", "Reroute.014", "Output"), )),
            "Reroute.025": ("NodeReroute", (35.21, -552.88), "Frame.003", (("Input", "Reroute.016", "Output"), )),
            "Reroute.027": ("NodeReroute", (552.93, -411.26), "Frame.002", (("Input", "Vector Math.010", "Vector"), )),
            "Reroute.032": ("NodeReroute", (367.17, -117.54), "Frame.001", (("Input", "Separate XYZ", "X"), )),
            "Reroute.034": ("NodeReroute", (568.46, -252.19), "Frame.001", (("Input", "Reroute.016", "Output"), )),
            "Reroute.035": ("NodeReroute", (555.66, -230.28), "Frame.001", (("Input", "Reroute.015", "Output"), )),
            "Reroute.037": ("NodeReroute", (476.48, -167.28), "Frame.003", (("Input", "Vector Math.014", "Vector"), )),
            "Reroute.038": ("NodeReroute", (501.51, -151.7), "Frame.003", (("Input", "Reroute.027", "Output"), )),
            "Reroute.039": ("NodeReroute", (452.9, -181.47), "Frame.003", (("Input", "Vector Math.011", "Vector"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (1239.55, -52.57), "Frame.001", (("Rotation", "Combine XYZ", "Vector"), ("Vector", "Combine XYZ.002", "Vector"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (1085.55, -255.36), "Frame.003", (("Rotation", "Object Info", "Rotation"), ("Vector", "Reroute.037", "Output"), )),
            "Rotate Vector.002": ("FunctionNodeRotateVector", (1088.29, -178.84), "Frame.003", (("Rotation", "Object Info", "Rotation"), ("Vector", "Reroute.038", "Output"), )),
            "Rotate Vector.006": ("FunctionNodeRotateVector", (532.06, -186.48), "Frame.005", (("Rotation", "Combine XYZ", "Vector"), ("Vector", "Vector Math.021", "Vector"), )),
            "Rotate Vector.007": ("FunctionNodeRotateVector", (735.64, -176.56), "Frame.005", (("Rotation", "Separate Transform", "Rotation"), ("Vector", "Rotate Vector.006", "Vector"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (510.19, -50.06), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Position.002", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (510.19, -256.09), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Position.002", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (510.19, -463.22), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Position.002", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (510.19, -671.44), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Position.002", "Position"), )),
            "Self Object": ("GeometryNodeSelfObject", (731.3, -112.62), "Frame.003", ()),
            "Separate Transform": ("FunctionNodeSeparateTransform", (534.57, -279.55), "Frame.005", (("Transform", "Combine Matrix", "Matrix"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (186.47, -80.54), "Frame.001", (("Vector", "Position.001", "Position"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (651.73, -308.81), "Frame.002", (("Vector", "Reroute.027", "Output"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (650.66, -176.96), "Frame.002", (("Vector", "Vector Math.014", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (652.92, -51.7), "Frame.002", (("Vector", "Vector Math.011", "Vector"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (651.88, -437.88), "Frame.002", (("Vector", "Reroute.010", "Output"), )),
            "Set Mesh Normal": ("GeometryNodeSetMeshNormal", (1131.43, -57.92), "Frame.005", (("Custom Normal", "Switch", "Output"), ("Mesh", "Flip Faces", "Mesh"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (2864.37, 442.4), None, (("Geometry", "Set Mesh Normal", "Mesh"), ("Position", "Transform Point", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (972.07, -195.04), "Frame.005", (("False", "Rotate Vector.007", "Vector"), ("Switch", "Reroute.011", "Output"), ("True", "Vector Math.020", "Vector"), )),
            "Transform Geometry": ("GeometryNodeTransform", (2584.37, -454.53), None, (("Geometry", "Delete Geometry", "Geometry"), ("Transform", "Combine Matrix", "Matrix"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (2122.97, 184.06), None, (("Transform", "Combine Matrix", "Matrix"), ("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-1027.37, 21.72), None, (("Vector", "Reroute.002", "Output"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-1024.84, -36.18), None, (("Vector", "Reroute.003", "Output"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (292.85, -40.31), "Frame.004", (("Scale", "Math.005", "Value"), ("Vector", "Reroute.012", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (405.13, -40.31), "Frame.004", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1433.79, -137.28), "Frame.001", (("Vector", "Rotate Vector", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (1232.83, -173.09), "Frame.001", (("Scale", "Math.008", "Value"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (367.7, -101.63), "Frame.002", (("Vector", "Vector Math.010", "Vector"), ("Vector#1", "Vector Math.012", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (143.93, -242.27), "Frame.002", (("Vector", "Reroute.008", "Output"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (369.41, -143.24), "Frame.002", (("Vector", "Vector Math.008", "Vector"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (138.63, -282.8), "Frame.002", (("Vector", "Reroute.010", "Output"), ("Vector#1", "Reroute.009", "Output"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (387.95, -214.78), "Frame.002", (("Vector", "Vector Math.010", "Vector"), ("Vector#1", "Vector Math.011", "Vector"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (389.66, -256.39), "Frame.002", (("Vector", "Vector Math.013", "Vector"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (964.47, -247.39), "Frame.005", (("Vector#1", "Rotate Vector.007", "Vector"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (339.84, -191.02), "Frame.005", (("Vector", "Combine XYZ.008", "Vector"), )),
        }