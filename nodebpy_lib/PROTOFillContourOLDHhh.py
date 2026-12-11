from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDPROTOMeanLengthOfRowColumn import OLDPROTOMeanLengthOfRowColumn


class PROTOFillContourOLDHhh(CustomGeometryGroup):
    _name = "PROTO - Fill contour OLD hhh"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.proto_fill_contour_old_004", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_contour = tree.inputs.geometry("Meshed contour")
        vertices_x = tree.inputs.integer("Vertices X", 16, min_value=2, max_value=1000)
        vertices_y = tree.inputs.integer("Vertices Y", 16, min_value=2, max_value=1000)
        patch_cp = tree.inputs.geometry("Patch CP")
        filled_contour = tree.outputs.geometry("Filled Contour")

        with g.Frame("Grid"):
            grid = g.Grid(vertices_x=vertices_x, vertices_y=vertices_y)
            set_position = grid >> g.SetPosition(position=grid.o.uv_map)
        mesh_to_curve = (
            meshed_contour
            >> g.MergeByDistance(distance=0.00001)
            >> g.MeshToCurve()
        )
        with g.Frame("Cutout mask"):
            grid_1 = g.Grid(vertices_x=2, vertices_y=2)
            map_range = grid_1.o.uv_map.map_range(to_min=(-0.1, -0.1, -0.1), to_max=(1.1, 1.1, 1.1), clamp=False).props(hide=True)
            fill_curve = (
                g.JoinGeometry((mesh_to_curve, grid_1 >> g.SetPosition(position=map_range) >> g.MeshToCurve()))
                >> g.FillCurve(mode="N-gons")
            )
        with g.Frame("Ratio correction for proximity"):
            transform_geometry = g.TransformGeometry(geometry=patch_cp, scale=(1.0, 1.0, 1.0) / g.ObjectInfo(g.SelfObject()).o.scale).props(width=140.0)
            old_proto_mean_length_of_row_column = OLDPROTOMeanLengthOfRowColumn(Input=transform_geometry).props(width=308.73)
            math_1 = old_proto_mean_length_of_row_column.o.row_mean_length / old_proto_mean_length_of_row_column.o.column_mean_length
            combine_xyz = g.CombineXYZ(y=math_1, x=1.0, z=1.0)
            math_2 = old_proto_mean_length_of_row_column.o.column_mean_length / old_proto_mean_length_of_row_column.o.row_mean_length
            combine_xyz_1 = g.CombineXYZ(y=math_2, x=1.0, z=1.0)
        with g.Frame("Filter grid"):
            geometry_proximity = (
                (fill_curve >> g.TransformGeometry(scale=combine_xyz)).props(width=140.0, hide=True)
                >> g.GeometryProximity()
            )
            compare = geometry_proximity.o.distance < g.Math.minimum(vertices_x, vertices_y).o.value ** -0.8 / 1.7
            transform_geometry_1 = ((set_position >> g.TransformGeometry(scale=combine_xyz)).props(width=140.0, hide=True) >> g.DeleteGeometry.face(selection=compare) >> g.TransformGeometry(scale=combine_xyz_1)).props(width=140.0, hide=True)
        mesh_to_curve_1 = g.MeshToCurve(g.SeparateGeometry.edge(transform_geometry_1, g.EdgeNeighbors() < 2).o.selection)
        (
            g.JoinGeometry((g.FillCurve(g.JoinGeometry((mesh_to_curve, mesh_to_curve_1))), transform_geometry_1))
            >> g.MergeByDistance(distance=0.00001)
            >> filled_contour
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1438.49, -35.9), "Frame.003", (("Y", "Math.003", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (1437.55, -217.07), "Frame.003", (("Y", "Math.004", "Value"), )),
            "Compare": ("FunctionNodeCompare", (535.74, -81.44), "Frame", (("A", "Geometry Proximity", "Distance"), ("B", "Math.001", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (1126.56, 69.03), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (733.08, -80.17), "Frame", (("Geometry", "Transform Geometry", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (946.07, 27.05), None, ()),
            "Fill Curve": ("GeometryNodeFillCurve", (930.97, -56.23), "Frame.001", (("Curve", "Join Geometry.001", "Geometry"), )),
            "Fill Curve.004": ("GeometryNodeFillCurve", (1943.81, 167.37), None, (("Curve", "Join Geometry.005", "Geometry"), )),
            "Frame": ("NodeFrame", (94.76, -141.85), None, ()),
            "Frame.001": ("NodeFrame", (-1026.0, -220.32), None, ()),
            "Frame.002": ("NodeFrame", (-806.29, 70.45), None, ()),
            "Frame.003": ("NodeFrame", (-1221.88, -753.32), None, ()),
            "Geometry Proximity": ("GeometryNodeProximity", (347.87, -36.26), "Frame", (("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Grid": ("GeometryNodeMeshGrid", (30.44, -67.86), "Frame.002", (("Vertices X", "Group Input", "Vertices X"), ("Vertices Y", "Group Input", "Vertices Y"), )),
            "Grid.001": ("GeometryNodeMeshGrid", (29.95, -102.47), "Frame.001", ()),
            "Group Input": ("NodeGroupInput", (-1377.27, -127.82), None, ()),
            "Group Output": ("NodeGroupOutput", (2524.88, -32.49), None, (("Filled Contour", "Merge by Distance.001", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (798.19, -136.4), "Frame.003", (("Input", "Transform Geometry.003", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (774.25, -62.91), "Frame.001", (("Geometry", "Mesh to Curve", "Curve"), ("Geometry", "Mesh to Curve.001", "Curve"), )),
            "Join Geometry.005": ("GeometryNodeJoinGeometry", (1720.83, 141.07), None, (("Geometry", "Mesh to Curve.001", "Curve"), ("Geometry", "Mesh to Curve.004", "Curve"), )),
            "Join Geometry.006": ("GeometryNodeJoinGeometry", (2156.11, -22.26), None, (("Geometry", "Fill Curve.004", "Mesh"), ("Geometry", "Transform Geometry.002", "Geometry"), )),
            "Map Range": ("ShaderNodeMapRange", (210.88, -187.94), "Frame.001", (("Vector", "Grid.001", "UV Map"), )),
            "Math": ("ShaderNodeMath", (200.83, -268.7), "Frame", (("Value", "Math.002", "Value"), )),
            "Math.001": ("ShaderNodeMath", (368.03, -268.03), "Frame", (("Value", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (29.97, -266.01), "Frame", (("Value", "Group Input", "Vertices X"), ("Value#1", "Group Input", "Vertices Y"), )),
            "Math.003": ("ShaderNodeMath", (1246.53, -36.17), "Frame.003", (("Value", "Group.003", "Row mean length"), ("Value#1", "Group.003", "Column mean length"), )),
            "Math.004": ("ShaderNodeMath", (1248.72, -204.11), "Frame.003", (("Value", "Group.003", "Column mean length"), ("Value#1", "Group.003", "Row mean length"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (-695.89, 306.73), None, (("Geometry", "Group Input", "Meshed contour"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (2334.88, -19.85), None, (("Geometry", "Join Geometry.006", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (571.84, -100.68), "Frame.001", (("Mesh", "Set Position.001", "Geometry"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (-514.23, 289.4), None, (("Mesh", "Merge by Distance", "Geometry"), )),
            "Mesh to Curve.004": ("GeometryNodeMeshToCurve", (1507.08, 66.2), None, (("Mesh", "Separate Geometry", "Selection"), )),
            "Object Info": ("GeometryNodeObjectInfo", (214.63, -252.12), "Frame.003", (("Object", "Self Object", "Self Object"), )),
            "Self Object": ("GeometryNodeSelfObject", (30.44, -367.17), "Frame.003", ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1300.88, 24.57), None, (("Geometry", "Transform Geometry.002", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (219.29, -36.3), "Frame.002", (("Geometry", "Grid", "Mesh"), ("Position", "Grid", "UV Map"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (386.83, -85.37), "Frame.001", (("Geometry", "Grid.001", "Mesh"), ("Position", "Map Range", "Vector"), )),
            "Transform Geometry": ("GeometryNodeTransform", (373.0, -470.55), "Frame", (("Geometry", "Set Position", "Geometry"), ("Scale", "Combine XYZ", "Vector"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (183.32, -175.86), "Frame", (("Geometry", "Fill Curve", "Mesh"), ("Scale", "Combine XYZ", "Vector"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (949.61, -93.56), "Frame", (("Geometry", "Delete Geometry.001", "Geometry"), ("Scale", "Combine XYZ.001", "Vector"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (576.61, -153.33), "Frame.003", (("Geometry", "Group Input", "Patch CP"), ("Scale", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (396.51, -251.79), "Frame.003", (("Vector#1", "Object Info", "Scale"), )),
        }