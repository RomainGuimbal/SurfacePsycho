from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPMengerCurvature import SPMengerCurvature


class SPProbeMeshCurvatures(CustomGeometryGroup):
    _name = "SP - Probe Mesh Curvatures"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_plot_surface_curvatures", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _target_surface = tree.inputs.geometry("Target Surface")
        target = tree.inputs.object("Target", optional_label=True)
        auxiliary_target = tree.inputs.object("Auxiliary Target", optional_label=True)
        auxiliary_target_1 = tree.inputs.collection("Auxiliary Target")
        sample_radius = tree.inputs.float("Sample radius", 0.10000002, min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        resolution = tree.inputs.integer("Resolution", 16, min_value=1, max_value=500, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.1, min_value=0.0, structure_type="SINGLE", force_non_field=True)
        contour = tree.inputs.boolean("Contour", True, structure_type="SINGLE", force_non_field=True)
        compress = tree.inputs.boolean("Compress", False, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame():
            realize_instances = g.RealizeInstances(geometry=g.CollectionInfo(collection=auxiliary_target_1, transform_space="RELATIVE"), realize_to_point_domain=True)
            join_geometry = g.JoinGeometry((g.ObjectInfo(object=target, transform_space="RELATIVE").o.geometry, g.ObjectInfo(object=auxiliary_target, transform_space="RELATIVE").o.geometry, realize_instances))
            reroute = g.Reroute(input=join_geometry.o.geometry).props(width=19.0)
            sample_nearest_surface = g.SampleNearestSurface.vector(join_geometry, g.Position()).props(width=150.0)
        reroute_1 = g.Reroute(input=resolution).props(width=19.0)
        reroute_2 = g.Reroute(input=sample_radius).props(width=19.0)
        with g.Frame():
            object_info = g.ObjectInfo(object=g.SelfObject(), transform_space="RELATIVE")
            points_to_vertices = g.PointsToVertices(g.Points(position=object_info.o.location))
            extrude_mesh = g.ExtrudeMesh.vertices(points_to_vertices, offset=sample_nearest_surface.o.value - object_info.o.location).props(hide=True)
        with g.Frame():
            integer_math = (reroute_1.o.output * 4).props(hide=True)
            reroute_3 = g.Reroute(input=points_to_vertices.o.mesh).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_3, g.SampleNearestSurface.vector(reroute, g.Normal(True).o.normal).props(width=150.0).o.value).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute_3, sample_nearest_surface.o.value).props(hide=True)
            reroute_4 = g.Reroute(input=sample_index_1.o.value).props(label="Center", width=19.0)
            transform_geometry = g.TransformGeometry(geometry=g.MeshCircle(vertices=integer_math, radius=reroute_2).props(hide=True), translation=reroute_4, rotation=g.AlignRotationToVector(vector=sample_index).props(hide=True)).props(width=140.0)
        with g.Frame():
            reroute_5 = g.Reroute(input=integer_math).props(width=19.0)
            integer_math_1 = (g.Index().o.index + reroute_5.o.output // 2).props(width=133.14, hide=True) % reroute_5
        with g.Frame():
            reroute_6 = g.Reroute(input=sample_radius).props(width=19.0)
            reroute_7 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            with g.Frame():
                reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
                _dial_gizmo = g.DialGizmo(value=(resolution / 10.0,), position=reroute_8, up=reroute_8, radius=reroute_6, screen_space=False)
            with g.Frame():
                reroute_9 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                vector_math = reroute_7.o.output.cross((1.0, 0.0, 0.0))
                vector_math_1 = (reroute_7.o.output + (vector_math.normalize().props(hide=True) * reroute_9).props(hide=True)).props(hide=True)
                _linear_gizmo = g.LinearGizmo(value=(reroute_9,), position=vector_math_1, direction=vector_math, draw_style="BOX")
        reroute_10 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=transform_geometry.o.geometry).props(width=19.0)
        with g.Frame():
            position = g.Position()
            reroute_12 = g.Reroute(input=integer_math_1).props(width=19.0)
            sample_nearest_surface_1 = g.SampleNearestSurface.vector(reroute, g.Position()).props(width=150.0)
            reroute_13 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_14 = g.Reroute(input=g.Reroute(input=reroute_13.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            sp_menger_curvature = SPMengerCurvature(P1=g.SampleIndex.point.vector(reroute_16, sample_nearest_surface_1.o.value, g.Index()), Center=reroute_10, P2=g.SampleIndex.point.vector(reroute_16, sample_nearest_surface_1.o.value, reroute_12)).props(width=209.29)
            sample_index_2 = g.SampleIndex.point.float(reroute_14, sp_menger_curvature, g.Index())
            with g.Frame():
                switch = compress.switch.float(sample_index_2, sample_index_2.o.value.atan().props(hide=True)).props(hide=True)
                math_1 = (switch * scale).props(hide=True)
            vector_math_2 = g.SampleIndex.point.vector(reroute_15, position, g.Index()).o.value - g.SampleIndex.point.vector(reroute_15, position, reroute_12).props(width=154.47)
            vector_math_3 = vector_math_2.normalize() * math_1
        with g.Frame():
            reroute_17 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_18 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            with g.Frame():
                points_to_vertices_1 = g.PointsToVertices(g.Points(count=reroute_17.o.output / 2.0, position=reroute_18))
            reroute_19 = g.Reroute(input=points_to_vertices_1.o.mesh).props(width=19.0)
            reroute_20 = g.Reroute(input=vector_math_3).props(width=19.0)
            switch_1 = contour.switch.geometry(true=g.SetPosition(geometry=g.MeshCircle(reroute_17), position=reroute_20, offset=reroute_18))
            join_geometry_1 = g.JoinGeometry((g.ExtrudeMesh.vertices(reroute_19, offset=reroute_20, offset_scale=-1.0), g.ExtrudeMesh.vertices(reroute_19, offset=reroute_20), switch_1)).props(hide=True)
            mesh_to_curve = g.MeshToCurve(join_geometry_1)
        join_geometry_2 = g.JoinGeometry((extrude_mesh, mesh_to_curve, reroute_11)).props(hide=True)

        join_geometry_2 >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (580.54, -187.22), "Frame.005", (("Vector", "Sample Index", "Value"), )),
            "Collection Info": ("GeometryNodeCollectionInfo", (33.09, -505.76), "Frame", (("Collection", "Group Input", "Auxiliary Target#1"), )),
            "Dial Gizmo": ("GeometryNodeGizmoDial", (238.33, -30.29), "Frame.003", (("Position", "Reroute.007", "Output"), ("Radius", "Reroute.002", "Output"), ("Up", "Reroute.007", "Output"), ("Value", "Math", "Value"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (849.7, -122.68), "Frame.001", (("Mesh", "Points to Vertices", "Mesh"), ("Offset", "Vector Math", "Vector"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (855.03, -30.43), "Frame.009", (("Mesh", "Reroute.011", "Output"), ("Offset", "Reroute.012", "Output"), )),
            "Extrude Mesh.002": ("GeometryNodeExtrudeMesh", (855.44, -266.1), "Frame.009", (("Mesh", "Reroute.011", "Output"), ("Offset", "Reroute.012", "Output"), )),
            "Frame": ("NodeFrame", (-86.29, -444.71), None, ()),
            "Frame.001": ("NodeFrame", (-145.59, 580.76), None, ()),
            "Frame.002": ("NodeFrame", (1768.96, 1207.59), None, ()),
            "Frame.003": ("NodeFrame", (164.98, -30.18), "Frame.002", ()),
            "Frame.004": ("NodeFrame", (168.16, -301.76), "Frame.002", ()),
            "Frame.005": ("NodeFrame", (744.88, 132.35), None, ()),
            "Frame.006": ("NodeFrame", (140.86, -289.59), "Frame.009", ()),
            "Frame.007": ("NodeFrame", (1604.96, -903.18), None, ()),
            "Frame.008": ("NodeFrame", (1382.82, -612.33), "Frame.010", ()),
            "Frame.009": ("NodeFrame", (4621.2, -900.0), None, ()),
            "Frame.010": ("NodeFrame", (2481.35, 6.2), None, ()),
            "Group": ("GeometryNodeGroup", (690.83, -352.01), "Frame.010", (("Center", "Reroute.014", "Output"), ("P1", "Sample Index.002", "Value"), ("P2", "Sample Index.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-386.33, -207.66), None, ()),
            "Group Output": ("NodeGroupOutput", (6252.88, -172.75), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (74.34, -30.41), "Frame.007", ()),
            "Index.001": ("GeometryNodeInputIndex", (1069.29, -333.69), "Frame.010", ()),
            "Index.002": ("GeometryNodeInputIndex", (1137.12, -883.27), "Frame.010", ()),
            "Index.003": ("GeometryNodeInputIndex", (212.73, -169.59), "Frame.010", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (410.75, -81.66), "Frame.005", (("Value", "Reroute", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (63.49, -92.62), "Frame.007", (("Value", "Reroute.018", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (257.11, -100.87), "Frame.007", (("Value", "Index", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (430.23, -58.27), "Frame.007", (("Value", "Integer Math.002", "Value"), ("Value#1", "Reroute.018", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5869.8, -47.76), None, (("Geometry", "Extrude Mesh", "Mesh"), ("Geometry", "Mesh to Curve", "Curve"), ("Geometry", "Reroute.021", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (257.87, -234.53), "Frame", (("Geometry", "Object Info", "Geometry"), ("Geometry", "Object Info.002", "Geometry"), ("Geometry", "Realize Instances", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (1033.33, -276.82), "Frame.009", (("Geometry", "Extrude Mesh.001", "Mesh"), ("Geometry", "Extrude Mesh.002", "Mesh"), ("Geometry", "Switch", "Output"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (593.18, -30.07), "Frame.004", (("Direction", "Vector Math.001", "Vector"), ("Position", "Vector Math.002", "Vector"), ("Value", "Reroute.008", "Output"), )),
            "Math": ("ShaderNodeMath", (30.15, -40.04), "Frame.003", (("Value", "Group Input", "Resolution"), )),
            "Math.003": ("ShaderNodeMath", (29.97, -30.14), "Frame.006", (("Value", "Reroute.016", "Output"), )),
            "Math.004": ("ShaderNodeMath", (344.17, -68.34), "Frame.008", (("Value", "Switch.001", "Output"), ("Value#1", "Group Input", "Scale"), )),
            "Math.005": ("ShaderNodeMath", (30.18, -92.27), "Frame.008", (("Value", "Sample Index.006", "Value"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (590.76, -84.8), "Frame.005", (("Radius", "Reroute.003", "Output"), ("Vertices", "Integer Math", "Value"), )),
            "Mesh Circle.001": ("GeometryNodeMeshCircle", (326.01, -591.97), "Frame.009", (("Vertices", "Reroute.016", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1211.04, -213.24), "Frame.009", (("Mesh", "Join Geometry.002", "Geometry"), )),
            "Normal": ("GeometryNodeInputNormal", (30.19, -290.69), "Frame.005", ()),
            "Object Info": ("GeometryNodeObjectInfo", (34.13, -74.11), "Frame", (("Object", "Group Input", "Target"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (208.79, -76.41), "Frame.001", (("Object", "Self Object", "Self Object"), )),
            "Object Info.002": ("GeometryNodeObjectInfo", (29.97, -289.94), "Frame", (("Object", "Group Input", "Auxiliary Target"), )),
            "Points": ("GeometryNodePoints", (411.08, -30.33), "Frame.001", (("Position", "Object Info.001", "Location"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (589.33, -33.37), "Frame.001", (("Points", "Points", "Points"), )),
            "Points to Vertices.001": ("GeometryNodePointsToVertices", (366.6, -54.88), "Frame.006", (("Points", "Points.001", "Points"), )),
            "Points.001": ("GeometryNodePoints", (198.29, -45.14), "Frame.006", (("Count", "Math.003", "Value"), ("Position", "Reroute.017", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (264.38, -51.22), "Frame", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.16, -382.87), "Frame.010", ()),
            "Position.002": ("GeometryNodeInputPosition", (1081.84, -452.08), "Frame.010", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (213.7, -495.08), "Frame", (("Geometry", "Collection Info", "Instances"), )),
            "Reroute": ("NodeReroute", (488.78, -324.62), None, (("Input", "Group Input", "Resolution"), )),
            "Reroute.001": ("NodeReroute", (779.34, -159.88), "Frame.005", (("Input", "Sample Index.001", "Value"), )),
            "Reroute.002": ("NodeReroute", (35.21, -252.13), "Frame.002", (("Input", "Group Input", "Sample radius"), )),
            "Reroute.003": ("NodeReroute", (483.86, -304.07), None, (("Input", "Group Input", "Sample radius"), )),
            "Reroute.004": ("NodeReroute", (614.32, -272.14), "Frame", (("Input", "Join Geometry.001", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (355.77, -145.85), "Frame.005", (("Input", "Points to Vertices", "Mesh"), )),
            "Reroute.006": ("NodeReroute", (123.22, -438.57), "Frame.002", (("Input", "Sample Index.001", "Value"), )),
            "Reroute.007": ("NodeReroute", (197.5, -188.43), "Frame.003", (("Input", "Reroute.006", "Output"), )),
            "Reroute.008": ("NodeReroute", (166.28, -78.6), "Frame.004", (("Input", "Reroute.002", "Output"), )),
            "Reroute.009": ("NodeReroute", (379.74, -35.21), "Frame.010", (("Input", "Reroute.021", "Output"), )),
            "Reroute.010": ("NodeReroute", (1223.61, -408.49), "Frame.010", (("Input", "Reroute.013", "Output"), )),
            "Reroute.011": ("NodeReroute", (785.72, -247.02), "Frame.009", (("Input", "Points to Vertices.001", "Mesh"), )),
            "Reroute.012": ("NodeReroute", (639.92, -59.18), "Frame.009", (("Input", "Vector Math.007", "Vector"), )),
            "Reroute.013": ("NodeReroute", (1075.25, -593.34), "Frame.010", (("Input", "Reroute.019", "Output"), )),
            "Reroute.014": ("NodeReroute", (2415.78, -1035.76), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.015": ("NodeReroute", (393.2, -558.06), "Frame.010", (("Input", "Integer Math.003", "Value"), )),
            "Reroute.016": ("NodeReroute", (35.21, -550.87), "Frame.009", (("Input", "Integer Math", "Value"), )),
            "Reroute.017": ("NodeReroute", (41.13, -476.23), "Frame.009", (("Input", "Reroute.014", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -160.82), "Frame.007", (("Input", "Integer Math", "Value"), )),
            "Reroute.019": ("NodeReroute", (803.57, -35.61), "Frame.010", (("Input", "Reroute.009", "Output"), )),
            "Reroute.020": ("NodeReroute", (382.44, -324.6), "Frame.010", (("Input", "Reroute.009", "Output"), )),
            "Reroute.021": ("NodeReroute", (2854.7, 46.39), None, (("Input", "Transform Geometry", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (409.99, -191.33), "Frame.005", (("Geometry", "Reroute.005", "Output"), ("Value", "Sample Nearest Surface.001", "Value"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (410.74, -138.32), "Frame.005", (("Geometry", "Reroute.005", "Output"), ("Value", "Sample Nearest Surface", "Value"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (420.81, -96.39), "Frame.010", (("Geometry", "Reroute.020", "Output"), ("Index", "Index.003", "Index"), ("Value", "Sample Nearest Surface.002", "Value"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (426.09, -335.8), "Frame.010", (("Geometry", "Reroute.020", "Output"), ("Index", "Reroute.015", "Output"), ("Value", "Sample Nearest Surface.002", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1313.68, -133.6), "Frame.010", (("Geometry", "Reroute.010", "Output"), ("Index", "Index.001", "Index"), ("Value", "Position.002", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1305.52, -378.65), "Frame.010", (("Geometry", "Reroute.010", "Output"), ("Index", "Reroute.015", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1140.76, -674.72), "Frame.010", (("Geometry", "Reroute.013", "Output"), ("Index", "Index.002", "Index"), ("Value", "Group", "Menger curvature"), )),
            "Sample Nearest Surface": ("GeometryNodeSampleNearestSurface", (456.17, -30.35), "Frame", (("Mesh", "Join Geometry.001", "Geometry"), ("Value", "Position", "Position"), )),
            "Sample Nearest Surface.001": ("GeometryNodeSampleNearestSurface", (220.49, -212.43), "Frame.005", (("Mesh", "Reroute.004", "Output"), ("Value", "Normal", "Normal"), )),
            "Sample Nearest Surface.002": ("GeometryNodeSampleNearestSurface", (195.59, -244.11), "Frame.010", (("Mesh", "Reroute.004", "Output"), ("Value", "Position.001", "Position"), )),
            "Self Object": ("GeometryNodeSelfObject", (30.42, -162.93), "Frame.001", ()),
            "Set Position": ("GeometryNodeSetPosition", (657.95, -616.51), "Frame.009", (("Geometry", "Mesh Circle.001", "Mesh"), ("Offset", "Reroute.017", "Output"), ("Position", "Reroute.012", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (866.79, -522.65), "Frame.009", (("Switch", "Group Input", "Contour"), ("True", "Set Position", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (184.06, -39.17), "Frame.008", (("False", "Sample Index.006", "Value"), ("Switch", "Group Input", "Compress"), ("True", "Math.005", "Value"), )),
            "Transform Geometry": ("GeometryNodeTransform", (892.94, -30.03), "Frame.005", (("Geometry", "Mesh Circle", "Mesh"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Translation", "Reroute.001", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (407.53, -153.5), "Frame.001", (("Vector", "Sample Nearest Surface", "Value"), ("Vector#1", "Object Info.001", "Location"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.22, -149.32), "Frame.004", (("Vector", "Reroute.006", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (390.99, -144.06), "Frame.004", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (219.67, -201.8), "Frame.004", (("Scale", "Reroute.008", "Output"), ("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (215.78, -239.32), "Frame.004", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1586.62, -352.32), "Frame.010", (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Sample Index.005", "Value"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (1741.1, -361.62), "Frame.010", (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1895.57, -353.43), "Frame.010", (("Scale", "Math.004", "Value"), ("Vector", "Vector Math.006", "Vector"), )),
        }