from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPLocalToGlobal import SPLocalToGlobal


class SPEvaluateTorus(CustomGeometryGroup):
    _name = "SP - Evaluate Torus"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_evaluate_torus", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        uv_space_geom = tree.inputs.geometry("UV Space Geom")
        flip_normals = tree.inputs.boolean("Flip Normals", False)
        geometry = tree.outputs.geometry("Geometry")
        output = tree.outputs.vector("Output")
        output_1 = tree.outputs.float("Output")

        position = g.Position()
        reroute = g.Reroute(input=control_geom).props(width=19.0)
        reroute_1 = g.Reroute(input=g.SampleIndex.point.vector(reroute, position).o.value).props(label="Origin", width=19.0)
        reroute_2 = g.Reroute(input=g.SampleIndex.point.vector(reroute, position, 1).o.value).props(label="Major Radius Vert", width=19.0)
        reroute_3 = g.Reroute(input=g.SampleIndex.point.vector(reroute, position, 2).o.value).props(label="Minor Radius Vert", width=19.0)
        with g.Frame("Basis"):
            reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            vector_math = (reroute_4.o.output - reroute_6).normalize()
            vector_math_1 = vector_math.cross((reroute_6.o.output - g.Reroute(input=reroute_3.o.output).props(width=19.0)).normalize())
            vector_math_2 = vector_math_1.normalize().props(hide=True)
            vector_math_3 = vector_math.cross(vector_math_2)
            combine_matrix = g.CombineMatrix(column_1_row_1=vector_math.x, column_1_row_2=vector_math.y, column_1_row_3=vector_math.z, column_2_row_1=vector_math_2.x, column_2_row_2=vector_math_2.y, column_2_row_3=vector_math_2.z, column_3_row_1=vector_math_3.x, column_3_row_2=vector_math_3.y, column_3_row_3=vector_math_3.z, column_4_row_1=reroute_5.o.output.x, column_4_row_2=reroute_5.o.output.y, column_4_row_3=reroute_5.o.output.z)
        position_1 = g.Position().o.position
        math_1 = (0.0 - position_1.x).props(hide=True)
        with g.Frame():
            vector_math_4 = reroute_1.o.output.distance(reroute_2)
            combine_xyz = g.CombineXYZ(vector_math_4)
            vector_math_5 = reroute_2.o.output.distance(reroute_3)
            combine_xyz_1 = g.CombineXYZ(vector_math_5)
        with g.Frame():
            index = g.Index()
            object_info = g.ObjectInfo(g.SelfObject())
            g.IndexSwitch.float(index, (vector_math_4, vector_math_5)) >> output_1
            (
                g.IndexSwitch.vector(index, (SPLocalToGlobal(Vector=reroute_5), (vector_math_3 * -1.0).rotate(object_info.o.rotation), vector_math.rotate(object_info.o.rotation)))
                >> output
            )
        with g.Frame("Rotation 1"):
            combine_xyz_2 = g.CombineXYZ(y=position_1.y)
            rotate_vector = combine_xyz_1.o.vector.rotate(combine_xyz_2)
        vector_math_6 = (combine_xyz.o.vector + rotate_vector).props(hide=True)
        with g.Frame("Rotation 2"):
            combine_xyz_3 = g.CombineXYZ(z=math_1)
            rotate_vector_1 = vector_math_6.rotate(combine_xyz_3)
        with g.Frame():
            reroute_7 = g.Reroute(input=flip_normals).props(width=19.0)
            with g.Frame("Normals"):
                rotate_rotation = g.RotateRotation(rotation=combine_xyz_2, rotate_by=combine_xyz_3).o.rotation.rotate(combine_matrix.o.matrix.rotation)
                rotate_vector_2 = g.RotateVector(rotation=rotate_rotation, vector=(1.0, 0.0, 0.0))
            reroute_8 = g.Reroute(input=rotate_vector_2.o.vector).props(width=19.0)
            switch = reroute_7.o.output.switch.vector(reroute_8, ((0.0, 0.0, 0.0) - reroute_8).props(hide=True)).props(hide=True)
            flip_faces = (
                uv_space_geom
                >> g.SetMeshNormal.free(custom_normal=switch)
                >> g.FlipFaces(selection=reroute_7)
            )
        (
            flip_faces
            >> g.SetPosition(position=rotate_vector_1.transform(combine_matrix))
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (1264.47, -35.9), "Frame.004", (("Column 1 Row 1", "Separate XYZ.003", "X"), ("Column 1 Row 2", "Separate XYZ.003", "Y"), ("Column 1 Row 3", "Separate XYZ.003", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.001", "X"), ("Column 3 Row 2", "Separate XYZ.001", "Y"), ("Column 3 Row 3", "Separate XYZ.001", "Z"), ("Column 4 Row 1", "Separate XYZ.004", "X"), ("Column 4 Row 2", "Separate XYZ.004", "Y"), ("Column 4 Row 3", "Separate XYZ.004", "Z"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (30.43, -113.28), "Frame", (("Z", "Math", "Value"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (194.51, -31.82), "Frame.002", (("X", "Vector Math.004", "Value"), )),
            "Combine XYZ.006": ("ShaderNodeCombineXYZ", (29.95, -127.52), "Frame.001", (("Y", "Separate XYZ.005", "Y"), )),
            "Combine XYZ.007": ("ShaderNodeCombineXYZ", (193.93, -166.72), "Frame.002", (("X", "Vector Math.005", "Value"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (928.17, -149.1), "Frame.003", (("Mesh", "Set Mesh Normal", "Mesh"), ("Selection", "Reroute.007", "Output"), )),
            "Frame": ("NodeFrame", (179.47, -51.85), None, ()),
            "Frame.001": ("NodeFrame", (-230.82, 32.33), None, ()),
            "Frame.002": ("NodeFrame", (-641.65, 131.29), None, ()),
            "Frame.003": ("NodeFrame", (587.65, 422.35), None, ()),
            "Frame.004": ("NodeFrame", (-910.35, -383.79), None, ()),
            "Frame.005": ("NodeFrame", (30.18, -211.08), "Frame.003", ()),
            "Frame.006": ("NodeFrame", (788.29, -329.82), None, ()),
            "Group Input": ("NodeGroupInput", (-2162.27, 460.16), None, ()),
            "Group Output": ("NodeGroupOutput", (2534.79, -73.44), None, (("Geometry", "Set Position.001", "Geometry"), ("Output", "Index Switch", "Output"), ("Output#1", "Index Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (204.07, -240.31), "Frame.006", (("Vector", "Reroute.010", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (631.87, -217.78), "Frame.006", (("0", "Group.002", "Vector"), ("1", "Rotate Vector.004", "Vector"), ("2", "Rotate Vector.001", "Vector"), ("Index", "Index.002", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (630.66, -29.95), "Frame.006", (("0", "Vector Math.004", "Value"), ("1", "Vector Math.005", "Value"), ("Index", "Index.002", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (450.81, -186.21), "Frame.006", ()),
            "Math": ("ShaderNodeMath", (-214.39, -267.98), None, (("Value#1", "Separate XYZ.005", "X"), )),
            "Object Info": ("GeometryNodeObjectInfo", (187.96, -574.83), "Frame.006", (("Object", "Self Object", "Self Object"), )),
            "Position": ("GeometryNodeInputPosition", (-1950.33, 3.19), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (-675.88, -258.69), None, ()),
            "Reroute": ("NodeReroute", (-1325.23, 79.91), None, (("Input", "Sample Index.002", "Value"), )),
            "Reroute.001": ("NodeReroute", (-1321.78, -25.93), None, (("Input", "Sample Index.004", "Value"), )),
            "Reroute.002": ("NodeReroute", (525.31, -170.6), "Frame.003", (("Input", "Rotate Vector.005", "Vector"), )),
            "Reroute.003": ("NodeReroute", (-1327.07, 183.52), None, (("Input", "Sample Index.001", "Value"), )),
            "Reroute.004": ("NodeReroute", (-1810.77, 104.02), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.005": ("NodeReroute", (35.21, -330.36), "Frame.004", (("Input", "Reroute.001", "Output"), )),
            "Reroute.006": ("NodeReroute", (37.8, -255.41), "Frame.004", (("Input", "Reroute", "Output"), )),
            "Reroute.007": ("NodeReroute", (469.71, -110.46), "Frame.003", (("Input", "Group Input", "Flip Normals"), )),
            "Reroute.008": ("NodeReroute", (40.17, -199.87), "Frame.004", (("Input", "Reroute.003", "Output"), )),
            "Reroute.010": ("NodeReroute", (928.87, -517.57), "Frame.004", (("Input", "Reroute.008", "Output"), )),
            "Rotate Rotation": ("FunctionNodeRotateRotation", (209.21, -37.85), "Frame.005", (("Rotate By", "Separate Transform", "Rotation"), ("Rotation", "Rotate Rotation.002", "Rotation"), )),
            "Rotate Rotation.002": ("FunctionNodeRotateRotation", (29.96, -37.31), "Frame.005", (("Rotate By", "Combine XYZ.004", "Vector"), ("Rotation", "Combine XYZ.006", "Vector"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (406.25, -517.32), "Frame.006", (("Rotation", "Object Info", "Rotation"), ("Vector", "Vector Math.014", "Vector"), )),
            "Rotate Vector.002": ("FunctionNodeRotateVector", (197.52, -35.93), "Frame", (("Rotation", "Combine XYZ.004", "Vector"), ("Vector", "Vector Math.006", "Vector"), )),
            "Rotate Vector.003": ("FunctionNodeRotateVector", (190.97, -36.04), "Frame.001", (("Rotation", "Combine XYZ.006", "Vector"), ("Vector", "Combine XYZ.007", "Vector"), )),
            "Rotate Vector.004": ("FunctionNodeRotateVector", (408.35, -397.3), "Frame.006", (("Rotation", "Object Info", "Rotation"), ("Vector", "Vector Math.001", "Vector"), )),
            "Rotate Vector.005": ("FunctionNodeRotateVector", (377.63, -36.3), "Frame.005", (("Rotation", "Rotate Rotation", "Rotation"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-1607.07, 314.16), None, (("Geometry", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-1614.44, 98.11), None, (("Geometry", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-1616.45, -110.38), None, (("Geometry", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Self Object": ("GeometryNodeSelfObject", (30.13, -693.61), "Frame.006", ()),
            "Separate Transform": ("FunctionNodeSeparateTransform", (44.23, -164.63), "Frame.005", (("Transform", "Combine Matrix", "Matrix"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (1076.37, -323.27), "Frame.004", (("Vector", "Vector Math.012", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (1075.29, -191.42), "Frame.004", (("Vector", "Vector Math.015", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (1079.47, -66.16), "Frame.004", (("Vector", "Vector Math.014", "Vector"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (1075.11, -451.36), "Frame.004", (("Vector", "Reroute.010", "Output"), )),
            "Separate XYZ.005": ("ShaderNodeSeparateXYZ", (-509.76, -208.94), None, (("Vector", "Position.002", "Position"), )),
            "Set Mesh Normal": ("GeometryNodeSetMeshNormal", (744.8, -50.02), "Frame.003", (("Custom Normal", "Switch", "Output"), ("Mesh", "Group Input", "UV Space Geom"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1771.59, -55.38), None, (("Geometry", "Flip Faces", "Mesh"), ("Position", "Transform Point", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (548.84, -80.51), "Frame.003", (("False", "Reroute.002", "Output"), ("Switch", "Reroute.007", "Output"), ("True", "Vector Math.003", "Vector"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (875.97, -91.12), None, (("Transform", "Combine Matrix", "Matrix"), ("Vector", "Rotate Vector.002", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (110.66, -263.09), "Frame.004", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (213.58, -369.24), "Frame.006", (("Vector", "Vector Math.012", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (504.76, -216.69), "Frame.004", (("Vector", "Vector Math.014", "Vector"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (553.33, -131.98), "Frame.003", (("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (31.54, -30.07), "Frame.002", (("Vector", "Reroute.003", "Output"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (30.32, -162.7), "Frame.002", (("Vector", "Reroute", "Output"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (177.61, 74.86), None, (("Vector", "Combine XYZ.005", "Vector"), ("Vector#1", "Rotate Vector.003", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (110.28, -123.63), "Frame.004", (("Vector", "Reroute.008", "Output"), ("Vector#1", "Reroute.006", "Output"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (847.61, -307.37), "Frame.004", (("Vector", "Vector Math.014", "Vector"), ("Vector#1", "Vector Math.015", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (305.51, -269.66), "Frame.004", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (305.37, -152.9), "Frame.004", (("Vector", "Vector Math.011", "Vector"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (672.62, -271.59), "Frame.004", (("Vector", "Vector Math.002", "Vector"), )),
        }