from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine


class PROTOCylindricalMeshing(CustomGeometryGroup):
    _name = "PROTO Cylindrical Meshing"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_cylindrical_meshing_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=2, max_value=1000)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000)
        switch = tree.inputs.boolean("Switch", False)
        merge = tree.inputs.boolean("Merge", True, hide_value=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        grid = g.Grid(vertices_x=resolution_u + 1.0, vertices_y=resolution_v + 1.0)
        mesh_circle = g.MeshCircle(vertices=256, radius=0.5)
        position = g.Position()
        set_shade_smooth = (
            grid
            >> g.SetPosition(position=grid.o.uv_map)
            >> g.SetShadeSmooth.face()
        )
        transform_geometry = g.TransformGeometry(geometry=mesh_circle, mode="Matrix", translation=(0.5, 0.5, 0.0)).props(width=140.0)
        _join_geometry = g.JoinGeometry((transform_geometry, set_shade_smooth))
        value = g.Value(-0.05)
        extrude_mesh = g.ExtrudeMesh.edges(mesh_circle, offset=position, offset_scale=value)
        extrude_mesh_1 = (
            extrude_mesh
            >> g.ExtrudeMesh.edges(selection=extrude_mesh.o.top, offset=position, offset_scale=value)
        )
        extrude_mesh_2 = (
            extrude_mesh_1
            >> g.ExtrudeMesh.edges(selection=extrude_mesh_1.o.top, offset=position, offset_scale=value)
        )
        flip_faces = (
            extrude_mesh_2
            >> g.ExtrudeMesh.edges(selection=extrude_mesh_2.o.top, offset=position, offset_scale=value)
            >> g.FlipFaces()
        )
        switch_1 = switch.switch.geometry(set_shade_smooth, flip_faces)
        with g.Frame("meshing old"):
            with g.Frame():
                index = g.Index()
                reroute = g.Reroute(input=geometry).props(width=19.0)
                sample_index = g.SampleIndex.point.vector(reroute, g.Position(), index)
                reroute_1 = g.Reroute(input=sample_index.o.value).props(width=19.0)
                sample_index_1 = g.SampleIndex.point.boolean(reroute, g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 0), index)
                attribute_statistic = g.AttributeStatistic.point.float(reroute, attribute=g.Math.multiply(sample_index_1, g.Index()))
                reroute_2 = g.Reroute(input=sample_index.o.value.point.at(attribute_statistic.o.sum)).props(label="Radius Vert", width=19.0)
                reroute_3 = g.Reroute(input=reroute_1.o.output.point.at((attribute_statistic.o.sum + 1.0) % 3.0)).props(width=19.0)
                reroute_4 = g.Reroute(input=reroute_1.o.output.point.at((attribute_statistic.o.sum + 2.0) % 3.0)).props(label="Origin", width=19.0)
            vector_math = reroute_3.o.output.distance(reroute_4)
            vector_math_1 = reroute_3.o.output - reroute_4
            sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": reroute_2}, Point=reroute_4, Direction=vector_math_1).props(width=231.92)
            with g.Frame():
                position_1 = g.Position().o.position
                rotate_vector = g.CombineXYZ(sp_nearest_point_on_line.o.distance).o.vector.rotate(g.CombineXYZ(z=position_1.x.mul_add(-6.28319, -1.5708)))
                vector_math_2 = (rotate_vector + g.VectorMath.scale((0.0, 0.0, 1.0), position_1.y * vector_math).o.vector).props(hide=True)
            vector_math_3 = (sp_nearest_point_on_line.o.projected_position - reroute_2).normalize()
            vector_math_4 = vector_math_1.normalize()
            vector = vector_math_4.cross(vector_math_3)
            combine_matrix = g.CombineMatrix(column_1_row_1=vector.x, column_1_row_2=vector.y, column_1_row_3=vector.z, column_2_row_1=vector_math_3.x, column_2_row_2=vector_math_3.y, column_2_row_3=vector_math_3.z, column_3_row_1=vector_math_4.x, column_3_row_2=vector_math_4.y, column_3_row_3=vector_math_4.z, column_4_row_1=reroute_4.o.output.x, column_4_row_2=reroute_4.o.output.y, column_4_row_3=reroute_4.o.output.z)
            merge_by_distance = (
                switch_1
                >> g.SetPosition(position=vector_math_2.transform(combine_matrix))
                >> g.MergeByDistance(selection=merge, distance=0.00001)
            )
        (
            MaterialPassThrough(**{"Geom To paint": merge_by_distance, "Painted Geom": geometry})
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (833.8, -202.14), "Frame", (("Attribute", "Math", "Value"), ("Geometry", "Reroute.004", "Output"), )),
            "Combine Matrix": ("FunctionNodeCombineMatrix", (3623.22, -735.69), "Frame.002", (("Column 1 Row 1", "Separate XYZ.003", "X"), ("Column 1 Row 2", "Separate XYZ.003", "Y"), ("Column 1 Row 3", "Separate XYZ.003", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.001", "X"), ("Column 3 Row 2", "Separate XYZ.001", "Y"), ("Column 3 Row 3", "Separate XYZ.001", "Z"), ("Column 4 Row 1", "Separate XYZ.004", "X"), ("Column 4 Row 2", "Separate XYZ.004", "Y"), ("Column 4 Row 3", "Separate XYZ.004", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (585.47, -158.59), "Frame.001", (("Z", "Math.007", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (586.37, -30.19), "Frame.001", (("X", "Group.002", "Distance"), )),
            "Compare": ("FunctionNodeCompare", (207.6, -437.79), "Frame", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1068.19, -435.68), "Frame", (("Index", "Attribute Statistic", "Sum"), ("Value", "Sample Index", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1474.9, -195.79), "Frame", (("Index", "Math.004", "Value"), ("Value", "Reroute.001", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (1477.16, -30.3), "Frame", (("Index", "Math.002", "Value"), ("Value", "Reroute.001", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (-499.0, 62.8), None, (("Mesh", "Mesh Circle", "Mesh"), ("Offset", "Position", "Position"), ("Offset Scale", "Value", "Value"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (-329.24, 60.73), None, (("Mesh", "Extrude Mesh", "Mesh"), ("Offset", "Position", "Position"), ("Offset Scale", "Value", "Value"), ("Selection", "Extrude Mesh", "Top"), )),
            "Extrude Mesh.002": ("GeometryNodeExtrudeMesh", (-152.58, 49.68), None, (("Mesh", "Extrude Mesh.001", "Mesh"), ("Offset", "Position", "Position"), ("Offset Scale", "Value", "Value"), ("Selection", "Extrude Mesh.001", "Top"), )),
            "Extrude Mesh.003": ("GeometryNodeExtrudeMesh", (59.3, 34.75), None, (("Mesh", "Extrude Mesh.002", "Mesh"), ("Offset", "Position", "Position"), ("Offset Scale", "Value", "Value"), ("Selection", "Extrude Mesh.002", "Top"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (295.36, 36.18), None, (("Mesh", "Extrude Mesh.003", "Mesh"), )),
            "Frame": ("NodeFrame", (30.18, -237.09), "Frame.002", ()),
            "Frame.001": ("NodeFrame", (2559.71, -203.21), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (405.53, 1664.39), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (-627.11, -598.73), None, (("Vertices X", "Math.008", "Value"), ("Vertices Y", "Math.009", "Value"), )),
            "Group": ("GeometryNodeGroup", (5466.77, 137.54), None, (("Geom To paint", "Merge by Distance", "Geometry"), ("Painted Geom", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1002.03, 241.25), None, ()),
            "Group Output": ("NodeGroupOutput", (5646.69, 144.27), None, (("Geometry", "Group", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (2337.74, -760.2), "Frame.002", (("Direction", "Vector Math.001", "Vector"), ("Point", "Reroute.003", "Output"), ("Position to Project", "Reroute", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (192.1, -321.44), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (432.5, -583.8), "Frame", ()),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (30.82, -305.41), None, (("Geometry", "Set Shade Smooth", "Mesh"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Math": ("ShaderNodeMath", (602.82, -423.57), "Frame", (("Value", "Sample Index.003", "Value"), ("Value#1", "Index.001", "Index"), )),
            "Math.001": ("ShaderNodeMath", (1075.87, -31.77), "Frame", (("Value", "Attribute Statistic", "Sum"), )),
            "Math.002": ("ShaderNodeMath", (1241.08, -34.55), "Frame", (("Value", "Math.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1070.84, -191.41), "Frame", (("Value", "Attribute Statistic", "Sum"), )),
            "Math.004": ("ShaderNodeMath", (1238.56, -211.0), "Frame", (("Value", "Math.003", "Value"), )),
            "Math.007": ("ShaderNodeMath", (396.32, -154.45), "Frame.001", (("Value", "Separate XYZ", "X"), )),
            "Math.008": ("ShaderNodeMath", (-834.44, -507.32), None, (("Value", "Group Input", "Resolution U"), )),
            "Math.009": ("ShaderNodeMath", (-834.44, -671.16), None, (("Value", "Group Input", "Resolution V"), )),
            "Math.010": ("ShaderNodeMath", (384.15, -326.11), "Frame.001", (("Value", "Separate XYZ", "Y"), ("Value#1", "Vector Math", "Value"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (4387.12, -68.48), "Frame.002", (("Geometry", "Set Position.001", "Geometry"), ("Selection", "Group Input", "Merge"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (-724.8, -41.02), None, ()),
            "Position": ("GeometryNodeInputPosition", (-754.53, -172.93), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (195.24, -251.43), "Frame", ()),
            "Position.002": ("GeometryNodeInputPosition", (30.07, -181.53), "Frame.001", ()),
            "Reroute": ("NodeReroute", (1698.97, -475.35), "Frame", (("Input", "Evaluate at Index", "Value"), )),
            "Reroute.001": ("NodeReroute", (1414.32, -199.04), "Frame", (("Input", "Sample Index", "Value"), )),
            "Reroute.002": ("NodeReroute", (1713.72, -81.57), "Frame", (("Input", "Evaluate at Index.002", "Value"), )),
            "Reroute.003": ("NodeReroute", (1692.3, -249.57), "Frame", (("Input", "Evaluate at Index.001", "Value"), )),
            "Reroute.004": ("NodeReroute", (335.58, -58.12), "Frame", (("Input", "Group Input", "Geometry"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (784.85, -52.8), "Frame.001", (("Rotation", "Combine XYZ", "Vector"), ("Vector", "Combine XYZ.002", "Vector"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (428.47, -164.54), "Frame", (("Geometry", "Reroute.004", "Output"), ("Index", "Index", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (428.94, -371.87), "Frame", (("Geometry", "Reroute.004", "Output"), ("Index", "Index", "Index"), ("Value", "Compare", "Result"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (196.19, -131.77), "Frame.001", (("Vector", "Position.002", "Position"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (3333.07, -1026.53), "Frame.002", (("Vector", "Vector Math.010", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (3331.99, -894.67), "Frame.002", (("Vector", "Vector Math.009", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (3336.17, -769.42), "Frame.002", (("Vector", "Vector Math.008", "Vector"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (3335.4, -1164.36), "Frame.002", (("Vector", "Reroute.003", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (-453.13, -558.76), None, (("Geometry", "Grid", "Mesh"), ("Position", "Grid", "UV Map"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (4203.83, -56.05), "Frame.002", (("Geometry", "Switch", "Output"), ("Position", "Transform Point", "Vector"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (-275.89, -594.75), None, (("Mesh", "Set Position", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (624.31, -91.01), None, (("False", "Set Shade Smooth", "Mesh"), ("Switch", "Group Input", "Switch"), ("True", "Flip Faces", "Mesh"), )),
            "Transform Geometry": ("GeometryNodeTransform", (-276.62, -225.24), None, (("Geometry", "Mesh Circle", "Mesh"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (3939.34, -424.23), "Frame.002", (("Transform", "Combine Matrix", "Matrix"), ("Vector", "Vector Math.005", "Vector"), )),
            "Value": ("ShaderNodeValue", (-708.82, -270.21), None, ()),
            "Vector Math": ("ShaderNodeVectorMath", (2103.12, -297.79), "Frame.002", (("Vector", "Reroute.002", "Output"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (2091.96, -446.92), "Frame.002", (("Vector", "Reroute.002", "Output"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (986.61, -137.51), "Frame.001", (("Vector", "Rotate Vector", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (778.13, -173.31), "Frame.001", (("Scale", "Math.010", "Value"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (2725.82, -1011.14), "Frame.002", (("Vector", "Group.002", "Projected Position"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (3152.05, -787.39), "Frame.002", (("Vector", "Vector Math.010", "Vector"), ("Vector#1", "Vector Math.009", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (2897.23, -1005.95), "Frame.002", (("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (2900.11, -866.94), "Frame.002", (("Vector", "Vector Math.001", "Vector"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.02, -489.27), "Frame", ()),
        }