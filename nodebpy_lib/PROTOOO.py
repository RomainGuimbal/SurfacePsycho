from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve


class PROTOOO(CustomGeometryGroup):
    _name = "PROTOOO"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.nodegroup_050", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")
        mesh = tree.outputs.geometry("Mesh")
        done = tree.outputs.boolean("Done")

        edge_vertices = g.EdgeVertices()
        with g.Frame("criteria"):
            index = g.Index()
            position = g.Position()
            evaluate_at_index = position.o.position.point.at(g.VertexOfCorner(g.CornersOfFace(index).o.corner_index))
            evaluate_at_index_1 = position.o.position.point.at(g.VertexOfCorner(g.CornersOfFace(face_index=index, sort_index=1).o.corner_index))
            vector_math = evaluate_at_index.distance(evaluate_at_index_1)
            evaluate_at_index_2 = position.o.position.point.at(g.VertexOfCorner(g.CornersOfFace(face_index=index, sort_index=2).o.corner_index))
            vector_math_1 = evaluate_at_index_1.distance(evaluate_at_index_2)
            vector_math_2 = evaluate_at_index.distance(evaluate_at_index_2)
            math_1 = vector_math.max(vector_math_2).max(vector_math_2.max(vector_math_1)) - vector_math.min(vector_math_2).min(vector_math_2.min(vector_math_1))
            compare = math_1 > 0.1800003
        separate_geometry = g.SeparateGeometry.face(geometry, compare & ~g.NamedAttribute.boolean("Generated triangles").o.attribute)
        (
            g.Compare.integer.equal(g.DomainSize(separate_geometry.o.selection).o.face_count, 0)
            >> done
        )
        separate_geometry_1 = g.SeparateGeometry.edge(separate_geometry.o.selection, g.Compare.integer.equal(g.EdgeNeighbors(), 1))
        with g.Frame("New triangles"):
            index_1 = g.Index()
            capture = g.CaptureAttribute.point(geometry=g.MeshCircle.n_gon(3))
            index_2 = capture.items.integer(index_1, "Index")
            capture_1 = g.CaptureAttribute.edge(geometry=capture.o.geometry)
            index_3 = capture_1.items.integer(index_1, "Index")
            domain_size = g.DomainSize(separate_geometry_1.o.selection).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            instance_on_points = g.InstanceOnPoints(points=g.Points(domain_size.o.edge_count), instance=g.Reroute(input=capture_1.o.geometry).props(width=19.0))
            capture_2 = g.CaptureAttribute.instance(geometry=instance_on_points)
            index_4 = capture_2.items.integer(g.Index(), "Index")
            realize_instances = (
                capture_2.o.geometry
                >> g.RealizeInstances(realize_to_point_domain=True)
            )
        mesh_to_curve = g.MeshToCurve(separate_geometry_1.o.selection)
        curve_to_mesh = g.CurveToMesh(mesh_to_curve)
        reroute = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        reroute_1 = g.Reroute(input=index_4.output).props(width=19.0)
        sample_index = g.SampleIndex.edge.vector(reroute, edge_vertices.o.position_1, reroute_1)
        sample_index_1 = g.SampleIndex.edge.vector(reroute, edge_vertices.o.position_2, reroute_1)
        store_named_attribute = g.StoreNamedAttribute.face.boolean(separate_geometry.o.inverted, name="Generated triangles", value=True).props(width=140.0)
        vector_math_3 = (sample_index.o.value - sample_index_1).normalize().cross(SPMeanPlaneOfCurve(Geometry=mesh_to_curve).o.normal)
        vector_math_4 = g.Mix.vector(0.5, sample_index, sample_index_1).props(hide=True).o.result_vector + vector_math_3.normalize() * 0.14000005
        set_position = (
            realize_instances
            >> g.SetPosition(position=g.IndexSwitch.vector(index_2.output, (sample_index, sample_index_1, vector_math_4)))
        )
        fill_curve = (
            g.SeparateGeometry.edge(set_position, g.Compare.integer.not_equal(index_3.output, 0))
            >> g.MergeByDistance()
            >> g.MeshToCurve()
            >> g.FillCurve()
        )
        store_named_attribute_1 = g.StoreNamedAttribute.face.boolean(set_position, name="Generated triangles", value=True).props(width=140.0)
        (
            g.JoinGeometry((store_named_attribute_1, fill_curve, store_named_attribute))
            >> g.MergeByDistance(selection=~g.NamedAttribute.boolean("boundary points").o.attribute, distance=0.161)
            >> geometry_1
        )

        curve_to_mesh >> mesh

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-1370.84, -32.08), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-1613.48, 45.95), None, (("Boolean", "Named Attribute", "Attribute"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (3985.9, 174.75), None, (("Boolean", "Named Attribute.001", "Attribute"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (475.55, -292.71), "Frame.001", (("Geometry", "Mesh Circle", "Mesh"), ("Index", "Index.005", "Index"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (1335.35, -317.25), "Frame.001", (("Geometry", "Instance on Points", "Instances"), ("Index", "Index.004", "Index"), )),
            "Capture Attribute.003": ("GeometryNodeCaptureAttribute", (655.28, -311.49), "Frame.001", (("Geometry", "Capture Attribute.001", "Geometry"), ("Index", "Index.005", "Index"), )),
            "Compare": ("FunctionNodeCompare", (1929.7, -262.07), "Frame", (("A", "Math.006", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (-1056.71, -108.38), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.002": ("FunctionNodeCompare", (2414.78, -74.77), None, (("A", "Capture Attribute.003", "Index"), )),
            "Compare.003": ("FunctionNodeCompare", (-658.21, 398.35), None, (("A", "Domain Size.001", "Face Count"), )),
            "Corners of Face": ("GeometryNodeCornersOfFace", (292.35, -248.22), "Frame", (("Face Index", "Index.001", "Index"), )),
            "Corners of Face.001": ("GeometryNodeCornersOfFace", (293.77, -396.59), "Frame", (("Face Index", "Index.001", "Index"), )),
            "Corners of Face.002": ("GeometryNodeCornersOfFace", (295.43, -544.28), "Frame", (("Face Index", "Index.001", "Index"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (150.45, 56.93), None, (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (29.95, -369.68), "Frame.001", (("Geometry", "Separate Geometry.002", "Selection"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (-876.68, 377.68), None, (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (-1245.91, -196.2), None, ()),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (362.58, -187.61), None, ()),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (859.62, -191.85), "Frame", (("Index", "Vertex of Corner", "Vertex Index"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (851.1, -361.52), "Frame", (("Index", "Vertex of Corner.001", "Vertex Index"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (856.76, -539.43), "Frame", (("Index", "Vertex of Corner.002", "Vertex Index"), ("Value", "Position", "Position"), )),
            "Fill Curve.001": ("GeometryNodeFillCurve", (3257.53, -21.95), None, (("Curve", "Mesh to Curve.002", "Curve"), )),
            "Frame": ("NodeFrame", (-3659.82, -109.55), None, ()),
            "Frame.001": ("NodeFrame", (-141.35, 867.21), None, ()),
            "Group Input": ("NodeGroupInput", (-1825.32, 410.61), None, ()),
            "Group Output": ("NodeGroupOutput", (4505.99, 143.9), None, (("Done", "Compare.003", "Result"), ("Geometry", "Merge by Distance.001", "Geometry"), ("Mesh", "Curve to Mesh", "Mesh"), )),
            "Group.002": ("GeometryNodeGroup", (922.02, -553.22), None, (("Geometry", "Mesh to Curve.001", "Curve"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1910.89, 28.38), None, (("0", "Sample Index", "Value"), ("1", "Sample Index.001", "Value"), ("2", "Vector Math.007", "Vector"), ("Index", "Capture Attribute.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (30.12, -481.51), "Frame", ()),
            "Index.004": ("GeometryNodeInputIndex", (1139.18, -463.72), "Frame.001", ()),
            "Index.005": ("GeometryNodeInputIndex", (262.45, -465.4), "Frame.001", ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (1118.26, -99.28), "Frame.001", (("Instance", "Reroute.006", "Output"), ("Points", "Points", "Points"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (4011.27, 304.29), None, (("Geometry", "Fill Curve.001", "Mesh"), ("Geometry", "Store Named Attribute", "Geometry"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (1298.08, -36.15), "Frame", (("Value", "Vector Math", "Value"), ("Value#1", "Vector Math.002", "Value"), )),
            "Math.001": ("ShaderNodeMath", (1301.33, -241.47), "Frame", (("Value", "Vector Math.002", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.002": ("ShaderNodeMath", (1512.16, -116.81), "Frame", (("Value", "Math", "Value"), ("Value#1", "Math.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1289.94, -416.65), "Frame", (("Value", "Vector Math", "Value"), ("Value#1", "Vector Math.002", "Value"), )),
            "Math.004": ("ShaderNodeMath", (1293.2, -621.98), "Frame", (("Value", "Vector Math.002", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.005": ("ShaderNodeMath", (1504.02, -497.31), "Frame", (("Value", "Math.003", "Value"), ("Value#1", "Math.004", "Value"), )),
            "Math.006": ("ShaderNodeMath", (1746.14, -287.4), "Frame", (("Value", "Math.002", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2836.97, 59.4), None, (("Geometry", "Separate Geometry.003", "Selection"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (4325.94, 283.76), None, (("Geometry", "Join Geometry", "Geometry"), ("Selection", "Boolean Math.002", "Boolean"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (229.35, -316.26), "Frame.001", ()),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (-553.19, -73.09), None, (("Mesh", "Separate Geometry.002", "Selection"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (3081.12, -33.56), None, (("Mesh", "Merge by Distance", "Geometry"), )),
            "Mix": ("ShaderNodeMix", (1355.63, -221.12), None, (("A#1", "Sample Index", "Value"), ("B#1", "Sample Index.001", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1785.44, 62.51), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (3734.1, 182.22), None, ()),
            "Points": ("GeometryNodePoints", (600.23, -36.13), "Frame.001", (("Count", "Domain Size", "Edge Count"), )),
            "Position": ("GeometryNodeInputPosition", (669.2, -353.03), "Frame", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (1578.42, -339.73), "Frame.001", (("Geometry", "Capture Attribute.002", "Geometry"), )),
            "Reroute": ("NodeReroute", (504.73, -135.63), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.001": ("NodeReroute", (574.23, -265.27), None, (("Input", "Capture Attribute.002", "Index"), )),
            "Reroute.006": ("NodeReroute", (839.74, -340.51), "Frame.001", (("Input", "Capture Attribute.003", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (657.18, -5.82), None, (("Geometry", "Reroute", "Output"), ("Index", "Reroute.001", "Output"), ("Value", "Edge Vertices", "Position 1"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (665.06, -216.11), None, (("Geometry", "Reroute", "Output"), ("Index", "Reroute.001", "Output"), ("Value", "Edge Vertices", "Position 2"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-1268.47, 222.63), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (-866.62, 37.85), None, (("Geometry", "Separate Geometry.001", "Selection"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (2643.98, -8.97), None, (("Geometry", "Set Position", "Geometry"), ("Selection", "Compare.002", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (2260.78, 185.7), None, (("Geometry", "Realize Instances", "Geometry"), ("Position", "Index Switch", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3025.64, 508.45), None, (("Geometry", "Set Position", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (3194.88, 340.2), None, (("Geometry", "Separate Geometry.001", "Inverted"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1043.97, -252.19), "Frame", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Evaluate at Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1040.41, -549.64), "Frame", (("Vector", "Evaluate at Index.001", "Value"), ("Vector#1", "Evaluate at Index.002", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1037.41, -397.67), "Frame", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Evaluate at Index.002", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1368.27, -374.94), None, (("Vector", "Vector Math.008", "Vector"), ("Vector#1", "Group.002", "Normal"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (909.35, -325.39), None, (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1541.59, -372.08), None, (("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (1783.04, -340.6), None, (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1690.71, -169.65), None, (("Vector", "Mix", "Result#1"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (1092.69, -344.95), None, (("Vector", "Vector Math.004", "Vector"), )),
            "Vertex of Corner": ("GeometryNodeVertexOfCorner", (507.4, -264.8), "Frame", (("Corner Index", "Corners of Face", "Corner Index"), )),
            "Vertex of Corner.001": ("GeometryNodeVertexOfCorner", (508.82, -413.17), "Frame", (("Corner Index", "Corners of Face.001", "Corner Index"), )),
            "Vertex of Corner.002": ("GeometryNodeVertexOfCorner", (510.48, -560.86), "Frame", (("Corner Index", "Corners of Face.002", "Corner Index"), )),
        }