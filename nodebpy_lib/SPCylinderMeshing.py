import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPLocalToGlobal import SPLocalToGlobal
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine


class SPCylinderMeshing(CustomGeometryGroup):
    _name = "SP - Cylinder Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_cylinder_meshing", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        uv_space_geom = tree.inputs.geometry("UV Space Geom")
        flip_normal = tree.inputs.boolean("Flip Normal", False)
        geometry = tree.outputs.geometry("Geometry")
        radius_length = tree.outputs.float("radius_length")
        axis3 = tree.outputs.vector("axis3")

        with g.Frame():
            position = g.Position()
            reroute = g.Reroute(input=control_geom).props(width=19.0)
            reroute_1 = g.Reroute(input=g.SampleIndex.point.vector(reroute, position).o.value).props(label="Origin vert", width=19.0)
            reroute_2 = g.Reroute(input=g.SampleIndex.point.vector(reroute, position, 2).o.value).props(label="Radius Vert", width=19.0)
            reroute_3 = g.Reroute(input=g.SampleIndex.point.vector(reroute, position, 1).o.value).props(label="Length vert", width=19.0)
        reroute_4 = g.Reroute(input=reroute_1.o.output.distance(reroute_3).props(hide=True)).props(label="Length", width=19.0)
        vector_math = (reroute_3.o.output - reroute_1).props(label="Main Axis", hide=True)
        with g.Frame():
            sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": reroute_2}, Point=reroute_1, Direction=vector_math).props(width=231.92)
            reroute_5 = g.Reroute(input=sp_nearest_point_on_line.o.distance).props(label="Radius", width=19.0)
        with g.Frame():
            position_1 = g.Position().o.position
            math_1 = position_1.x + math.pi / 2
            with g.Frame("Circle"):
                combine_xyz = g.CombineXYZ(z=math_1)
                rotate_vector = g.CombineXYZ(reroute_5).o.vector.rotate(combine_xyz)
            math_2 = position_1.y * reroute_4
            with g.Frame("extrude"):
                vector_math_1 = g.VectorMath.scale((0.0, 0.0, 1.0), math_2)
            vector_math_2 = (rotate_vector + vector_math_1.o.vector).props(hide=True)
        with g.Frame("Transform"):
            vector_math_3 = (sp_nearest_point_on_line.o.projected_position - reroute_2).normalize()
            vector_math_4 = vector_math.normalize()
            vector = vector_math_3.cross(vector_math_4)
            combine_matrix = g.CombineMatrix(column_1_row_1=vector.x, column_1_row_2=vector.y, column_1_row_3=vector.z, column_2_row_1=vector_math_3.x, column_2_row_2=vector_math_3.y, column_2_row_3=vector_math_3.z, column_3_row_1=vector_math_4.x, column_3_row_2=vector_math_4.y, column_3_row_3=vector_math_4.z, column_4_row_1=reroute_1.o.output.x, column_4_row_2=reroute_1.o.output.y, column_4_row_3=reroute_1.o.output.z)
        with g.Frame("Attrs"):
            reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame():
                sp_local_to_global = SPLocalToGlobal(Vector=reroute_6)
                sp_local_to_global_1 = SPLocalToGlobal(Vector=reroute_3)
                reroute_7 = g.Reroute(input=sp_local_to_global.o.vector.distance(sp_local_to_global_1).props(hide=True)).props(label="Length", width=19.0)
                sp_nearest_point_on_line_1 = SPNearestPointOnLine(**{"Position to Project": SPLocalToGlobal(Vector=reroute_2)}, Point=sp_local_to_global, Direction=(sp_local_to_global_1.o.vector - sp_local_to_global).props(label="Main Axis", hide=True)).props(width=231.92)
                (
                    g.IndexSwitch.float(g.Index(), (g.Reroute(input=sp_nearest_point_on_line_1.o.distance).props(label="Radius", width=19.0), reroute_7))
                    >> radius_length
                )
            with g.Frame():
                object_info = g.ObjectInfo(g.SelfObject())
                (
                    g.IndexSwitch.vector(g.Index(), (SPLocalToGlobal(Vector=reroute_6), vector_math_4.rotate(object_info.o.rotation), vector_math_3.rotate(object_info.o.rotation)))
                    >> axis3
                )
        with g.Frame("Normals"):
            reroute_8 = g.Reroute(input=flip_normal).props(width=19.0)
            rotate_vector_1 = g.RotateVector(rotation=g.RotateRotation(rotation=combine_xyz, rotate_by=combine_matrix.o.matrix.rotation), vector=(1.0, 0.0, 0.0))
            switch = reroute_8.o.output.switch.vector(rotate_vector_1, ((0.0, 0.0, 0.0) - rotate_vector_1).props(hide=True))
            flip_faces = (
                uv_space_geom
                >> g.SetMeshNormal.free(custom_normal=switch)
                >> g.FlipFaces(selection=reroute_8)
            )
        (
            flip_faces
            >> g.SetPosition(position=vector_math_2.transform(combine_matrix))
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (927.73, -35.9), "Frame.005", (("Column 1 Row 1", "Separate XYZ.003", "X"), ("Column 1 Row 2", "Separate XYZ.003", "Y"), ("Column 1 Row 3", "Separate XYZ.003", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.001", "X"), ("Column 3 Row 2", "Separate XYZ.001", "Y"), ("Column 3 Row 3", "Separate XYZ.001", "Z"), ("Column 4 Row 1", "Separate XYZ.004", "X"), ("Column 4 Row 2", "Separate XYZ.004", "Y"), ("Column 4 Row 3", "Separate XYZ.004", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (30.06, -164.32), "Frame.003", (("Z", "Math.002", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (30.97, -35.91), "Frame.003", (("X", "Reroute.007", "Output"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (884.41, -305.71), "Frame.006", (("Mesh", "Set Mesh Normal", "Mesh"), ("Selection", "Reroute.004", "Output"), )),
            "Frame": ("NodeFrame", (-2001.18, -102.71), None, ()),
            "Frame.001": ("NodeFrame", (-411.35, 406.09), None, ()),
            "Frame.002": ("NodeFrame", (-921.18, -321.88), None, ()),
            "Frame.003": ("NodeFrame", (988.94, -30.18), "Frame.001", ()),
            "Frame.004": ("NodeFrame", (1146.71, -389.65), "Frame.001", ()),
            "Frame.005": ("NodeFrame", (86.82, -410.79), None, ()),
            "Frame.006": ("NodeFrame", (1289.77, 804.21), None, ()),
            "Frame.007": ("NodeFrame", (188.94, -1120.73), None, ()),
            "Frame.008": ("NodeFrame", (59.36, -36.04), "Frame.007", ()),
            "Frame.009": ("NodeFrame", (508.3, -433.62), "Frame.007", ()),
            "Group": ("GeometryNodeGroup", (30.01, -30.15), "Frame.002", (("Direction", "Vector Math.001", "Vector"), ("Point", "Reroute.003", "Output"), ("Position to Project", "Reroute", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2396.9, 460.16), None, ()),
            "Group Output": ("NodeGroupOutput", (2748.18, 321.22), None, (("Geometry", "Set Position.001", "Geometry"), ("axis3", "Index Switch", "Output"), ("radius_length", "Index Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (647.28, -109.29), "Frame.008", (("Direction", "Vector Math.011", "Vector"), ("Point", "Group.005", "Vector"), ("Position to Project", "Group.007", "Vector"), )),
            "Group.003": ("GeometryNodeGroup", (445.68, -112.03), "Frame.009", (("Vector", "Reroute.005", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (29.98, -30.38), "Frame.008", (("Vector", "Reroute.005", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (29.98, -141.66), "Frame.008", (("Vector", "Reroute.002", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (29.98, -252.94), "Frame.008", (("Vector", "Reroute", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (645.63, -88.17), "Frame.009", (("0", "Group.003", "Vector"), ("1", "Rotate Vector.002", "Vector"), ("2", "Rotate Vector.001", "Vector"), ("Index", "Index.005", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1093.09, -33.68), "Frame.008", (("0", "Reroute.013", "Output"), ("1", "Reroute.012", "Output"), ("Index", "Index.004", "Index"), )),
            "Index.004": ("GeometryNodeInputIndex", (866.73, -50.32), "Frame.008", ()),
            "Index.005": ("GeometryNodeInputIndex", (430.76, -30.17), "Frame.009", ()),
            "Math.002": ("ShaderNodeMath", (507.31, -161.9), "Frame.001", (("Value", "Separate XYZ", "X"), )),
            "Math.008": ("ShaderNodeMath", (544.04, -494.28), "Frame.001", (("Value", "Separate XYZ", "Y"), ("Value#1", "Reroute.006", "Output"), )),
            "Object Info": ("GeometryNodeObjectInfo", (187.75, -212.71), "Frame.009", (("Object", "Self Object", "Self Object"), )),
            "Position": ("GeometryNodeInputPosition", (30.27, -338.86), "Frame", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.41, -264.49), "Frame.001", ()),
            "Reroute": ("NodeReroute", (622.06, -366.74), "Frame", (("Input", "Sample Index.002", "Value"), )),
            "Reroute.001": ("NodeReroute", (171.51, -170.57), "Frame", (("Input", "Group Input", "Control Geom"), )),
            "Reroute.002": ("NodeReroute", (616.98, -298.13), "Frame", (("Input", "Sample Index.003", "Value"), )),
            "Reroute.003": ("NodeReroute", (627.39, -218.57), "Frame", (("Input", "Sample Index", "Value"), )),
            "Reroute.004": ("NodeReroute", (35.21, -104.82), "Frame.006", (("Input", "Group Input", "Flip Normal"), )),
            "Reroute.005": ("NodeReroute", (35.21, -68.33), "Frame.007", (("Input", "Reroute.003", "Output"), )),
            "Reroute.006": ("NodeReroute", (44.82, -301.97), None, (("Input", "Vector Math", "Value"), )),
            "Reroute.007": ("NodeReroute", (351.17, -88.7), "Frame.002", (("Input", "Group", "Distance"), )),
            "Reroute.012": ("NodeReroute", (991.96, -225.98), "Frame.008", (("Input", "Vector Math.004", "Value"), )),
            "Reroute.013": ("NodeReroute", (985.89, -156.0), "Frame.008", (("Input", "Group.001", "Distance"), )),
            "Rotate Rotation": ("FunctionNodeRotateRotation", (181.37, -167.37), "Frame.006", (("Rotate By", "Separate Transform", "Rotation"), ("Rotation", "Combine XYZ", "Vector"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (229.44, -58.52), "Frame.003", (("Rotation", "Combine XYZ", "Vector"), ("Vector", "Combine XYZ.002", "Vector"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (442.73, -309.18), "Frame.009", (("Rotation", "Object Info", "Rotation"), ("Vector", "Vector Math.009", "Vector"), )),
            "Rotate Vector.002": ("FunctionNodeRotateVector", (445.77, -227.33), "Frame.009", (("Rotation", "Object Info", "Rotation"), ("Vector", "Vector Math.010", "Vector"), )),
            "Rotate Vector.003": ("FunctionNodeRotateVector", (361.67, -159.52), "Frame.006", (("Rotation", "Rotate Rotation", "Rotation"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (358.7, -30.32), "Frame", (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (356.3, -432.0), "Frame", (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (358.7, -230.36), "Frame", (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Self Object": ("GeometryNodeSelfObject", (29.93, -331.49), "Frame.009", ()),
            "Separate Transform": ("FunctionNodeSeparateTransform", (174.75, -301.11), "Frame.006", (("Transform", "Combine Matrix", "Matrix"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (196.52, -214.73), "Frame.001", (("Vector", "Position.001", "Position"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (637.58, -326.73), "Frame.005", (("Vector", "Vector Math.010", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (636.5, -194.87), "Frame.005", (("Vector", "Vector Math.009", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (640.68, -69.62), "Frame.005", (("Vector", "Vector Math.008", "Vector"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (639.92, -464.56), "Frame.005", (("Vector", "Reroute.003", "Output"), )),
            "Set Mesh Normal": ("GeometryNodeSetMeshNormal", (717.36, -187.39), "Frame.006", (("Custom Normal", "Switch", "Output"), ("Mesh", "Group Input", "UV Space Geom"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (2395.43, 413.95), None, (("Geometry", "Flip Faces", "Mesh"), ("Position", "Transform Point", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (553.39, -35.84), "Frame.006", (("False", "Rotate Vector.003", "Vector"), ("Switch", "Reroute.004", "Output"), ("True", "Vector Math.003", "Vector"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (1467.67, 248.59), None, (("Transform", "Combine Matrix", "Matrix"), ("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-1173.59, -281.23), None, (("Vector", "Reroute.003", "Output"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-1166.39, -219.22), None, (("Vector", "Reroute.002", "Output"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (544.96, -197.21), "Frame.006", (("Vector#1", "Rotate Vector.003", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (320.87, -187.8), "Frame.008", (("Vector", "Group.005", "Vector"), ("Vector#1", "Group.006", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1475.1, -280.75), "Frame.001", (("Vector", "Rotate Vector", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (30.16, -36.27), "Frame.004", (("Scale", "Math.008", "Value"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (30.33, -311.34), "Frame.005", (("Vector", "Group", "Projected Position"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (456.56, -87.59), "Frame.005", (("Vector", "Vector Math.009", "Vector"), ("Vector#1", "Vector Math.010", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (201.74, -306.15), "Frame.005", (("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (204.62, -167.14), "Frame.005", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (324.81, -134.49), "Frame.008", (("Vector", "Group.006", "Vector"), ("Vector#1", "Group.005", "Vector"), )),
        }