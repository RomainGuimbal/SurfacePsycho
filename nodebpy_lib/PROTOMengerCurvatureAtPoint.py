from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPMengerCurvature import SPMengerCurvature


class PROTOMengerCurvatureAtPoint(CustomGeometryGroup):
    _name = "PROTO Menger Curvature at point"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_menger_curvature_at_point", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target_surf = tree.inputs.geometry("Target surf")
        circle = tree.inputs.geometry("Circle")
        center = tree.inputs.vector("Center", (0.0, 0.0, 0.0))
        res = tree.inputs.integer("Res", 2, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        outer_curve = tree.inputs.boolean("Outer Curve", False, structure_type="SINGLE", force_non_field=True)
        compress = tree.inputs.boolean("Compress", False, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame():
            with g.Frame():
                math_1 = g.Math.truncated_modulo(g.Index().o.index + res / 2.0, res)
            position = g.Position()
            reroute = g.Reroute(input=circle).props(width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sample_nearest_surface = g.SampleNearestSurface.vector(target_surf, g.Position()).props(width=150.0)
            sp_menger_curvature = SPMengerCurvature(P1=g.SampleIndex.point.vector(reroute, sample_nearest_surface.o.value, g.Index()), Center=center, P2=g.SampleIndex.point.vector(reroute, sample_nearest_surface.o.value, math_1)).props(width=209.29)
            sample_index = g.SampleIndex.point.float(reroute_1, sp_menger_curvature, g.Index())
            with g.Frame():
                switch = compress.switch.float(sample_index, sample_index.o.value.atan().props(hide=True)).props(hide=True)
                math_2 = (switch * scale).props(hide=True)
            vector_math = g.SampleIndex.point.vector(reroute_2, position, g.Index()).o.value - g.SampleIndex.point.vector(reroute_2, position, math_1).props(width=154.47)
            vector_math_1 = vector_math.normalize() * math_2
            with g.Frame():
                with g.Frame():
                    points_to_vertices = g.PointsToVertices(g.Points(count=res / 2.0, position=center))
                reroute_3 = g.Reroute(input=points_to_vertices.o.mesh).props(width=19.0)
                reroute_4 = g.Reroute(input=vector_math_1).props(width=19.0)
                switch_1 = outer_curve.switch.geometry(true=g.SetPosition(geometry=g.MeshCircle(res), position=reroute_4, offset=center))
                join_geometry = g.JoinGeometry((g.ExtrudeMesh.vertices(reroute_3, offset=reroute_4, offset_scale=-1.0), g.ExtrudeMesh.vertices(reroute_3, offset=reroute_4), switch_1)).props(hide=True)

        join_geometry >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (913.38, -285.74), "Frame.003", (("Mesh", "Reroute.002", "Output"), ("Offset", "Reroute.003", "Output"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (912.98, -50.07), "Frame.003", (("Mesh", "Reroute.002", "Output"), ("Offset", "Reroute.003", "Output"), )),
            "Frame": ("NodeFrame", (30.18, -757.47), "Frame.004", ()),
            "Frame.001": ("NodeFrame", (30.18, -304.41), "Frame.003", ()),
            "Frame.002": ("NodeFrame", (1588.24, -565.77), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (1877.29, -788.29), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-641.65, 720.94), None, ()),
            "Group": ("GeometryNodeGroup", (896.5, -305.61), "Frame.004", (("Center", "Group Input", "Center"), ("P1", "Sample Index.002", "Value"), ("P2", "Sample Index.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-902.36, 254.42), None, ()),
            "Group Output": ("NodeGroupOutput", (2796.07, -128.14), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (33.71, -30.31), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (1292.05, -163.68), "Frame.004", ()),
            "Index.002": ("GeometryNodeInputIndex", (1342.79, -836.87), "Frame.004", ()),
            "Index.003": ("GeometryNodeInputIndex", (422.56, -201.25), "Frame.004", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1091.27, -296.46), "Frame.003", (("Geometry", "Extrude Mesh", "Mesh"), ("Geometry", "Extrude Mesh.001", "Mesh"), ("Geometry", "Switch", "Output"), )),
            "Math": ("ShaderNodeMath", (224.06, -96.61), "Frame", (("Value", "Index", "Index"), ("Value#1", "Math.002", "Value"), )),
            "Math.001": ("ShaderNodeMath", (417.68, -96.61), "Frame", (("Value", "Math", "Value"), ("Value#1", "Group Input", "Res"), )),
            "Math.002": ("ShaderNodeMath", (30.43, -96.61), "Frame", (("Value", "Group Input", "Res"), )),
            "Math.003": ("ShaderNodeMath", (198.6, -34.95), "Frame.001", (("Value", "Group Input.001", "Res"), )),
            "Math.004": ("ShaderNodeMath", (327.52, -112.13), "Frame.002", (("Value", "Switch.001", "Output"), ("Value#1", "Group Input", "Scale"), )),
            "Math.005": ("ShaderNodeMath", (30.43, -92.42), "Frame.002", (("Value", "Sample Index.006", "Value"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (383.95, -611.61), "Frame.003", (("Vertices", "Group Input.001", "Res"), )),
            "Points": ("GeometryNodePoints", (366.91, -49.96), "Frame.001", (("Count", "Math.003", "Value"), ("Position", "Group Input.001", "Center"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (535.22, -59.69), "Frame.001", (("Points", "Points", "Points"), )),
            "Position.001": ("GeometryNodeInputPosition", (148.42, -402.04), "Frame.004", ()),
            "Position.002": ("GeometryNodeInputPosition", (1198.11, -366.23), "Frame.004", ()),
            "Reroute": ("NodeReroute", (551.07, -556.03), "Frame.004", (("Input", "Group Input", "Circle"), )),
            "Reroute.001": ("NodeReroute", (1338.57, -356.83), "Frame.004", (("Input", "Reroute.004", "Output"), )),
            "Reroute.002": ("NodeReroute", (843.66, -266.66), "Frame.003", (("Input", "Points to Vertices", "Mesh"), )),
            "Reroute.003": ("NodeReroute", (741.25, -57.79), "Frame.003", (("Input", "Vector Math.002", "Vector"), )),
            "Reroute.004": ("NodeReroute", (1280.92, -496.97), "Frame.004", (("Input", "Reroute", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (626.48, -49.99), "Frame.004", (("Geometry", "Reroute", "Output"), ("Index", "Index.003", "Index"), ("Value", "Sample Nearest Surface.002", "Value"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (631.75, -289.4), "Frame.004", (("Geometry", "Reroute", "Output"), ("Index", "Math.001", "Value"), ("Value", "Sample Nearest Surface.002", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1519.34, -87.2), "Frame.004", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.001", "Index"), ("Value", "Position.002", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1511.18, -332.24), "Frame.004", (("Geometry", "Reroute.001", "Output"), ("Index", "Math.001", "Value"), ("Value", "Position.002", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1346.42, -628.32), "Frame.004", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.002", "Index"), ("Value", "Group", "Menger curvature"), )),
            "Sample Nearest Surface.002": ("GeometryNodeSampleNearestSurface", (326.34, -324.68), "Frame.004", (("Mesh", "Group Input", "Target surf"), ("Value", "Position.001", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (902.57, -607.22), "Frame.003", (("Geometry", "Mesh Circle", "Mesh"), ("Offset", "Group Input.001", "Center"), ("Position", "Reroute.003", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1111.41, -513.37), "Frame.003", (("Switch", "Group Input.001", "Outer Curve"), ("True", "Set Position", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (184.31, -39.32), "Frame.002", (("False", "Sample Index.006", "Value"), ("Switch", "Group Input", "Compress"), ("True", "Math.005", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1792.28, -305.92), "Frame.004", (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Sample Index.005", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1946.76, -315.22), "Frame.004", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (2101.24, -307.03), "Frame.004", (("Scale", "Math.004", "Value"), ("Vector", "Vector Math.001", "Vector"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (30.28, -31.71),
                "parent": "Frame.001",
                "links": [
                    ("Center", "Points", "Position"),
                    ("Center", "Set Position", "Offset"),
                    ("Outer Curve", "Switch", "Switch"),
                    ("Res", "Math.003", "Value"),
                    ("Res", "Mesh Circle", "Vertices"),
                ],
            },
        ]