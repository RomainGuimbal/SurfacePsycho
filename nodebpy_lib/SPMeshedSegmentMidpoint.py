from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMeshedSegmentMidpoint(CustomGeometryGroup):
    _name = "SP - Meshed Segment Midpoint"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed = tree.inputs.geometry("Meshed", description="Geometry to split into two parts")
        segment = tree.inputs.integer("Segment", 0)
        midpoint = tree.outputs.vector("Midpoint")
        surface_normal = tree.outputs.vector("Surface Normal")
        edge_normal = tree.outputs.vector("Edge Normal")
        edge_tangent = tree.outputs.vector("Edge Tangent")

        _index = g.Index()
        boolean_math = g.Compare.integer.equal(g.NamedAttribute.integer("segment_id").o.attribute, segment).o.result & g.Compare.integer.equal(g.EdgeNeighbors(), 1)
        capture = g.CaptureAttribute.point(geometry=meshed, selection=boolean_math)
        normal = capture.items.vector(g.Normal().o.normal, "Normal")
        position = g.Position()
        capture_1 = g.CaptureAttribute.point(geometry=(capture.o.geometry >> g.SeparateGeometry.edge(selection=boolean_math)).o.selection)
        normal_1 = capture_1.items.vector(normal.output, "Normal")
        domain_size = g.DomainSize(capture_1.o.geometry).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = domain_size.o.point_count - 1
        integer_math_1 = integer_math // 2
        integer_math_2 = integer_math.divide_ceiling(2)
        capture_2 = g.CaptureAttribute.point(geometry=g.MeshToCurve(capture_1.o.geometry))
        capture_2.items.vector(normal_1.output, "Normal")
        reroute = g.Reroute(input=capture_2.o.geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=normal_1.output).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute, position, integer_math_1)
        sample_index_1 = g.SampleIndex.point.vector(reroute, position, integer_math_2)
        mix = g.Mix.vector(0.5, sample_index, sample_index_1)
        mix_1 = g.Mix.vector(0.5, g.SampleIndex.point.vector(reroute, reroute_1, integer_math_1), g.SampleIndex.point.vector(reroute, reroute_1, integer_math_2))
        switch = g.Compare.integer.equal(integer_math_1, integer_math_2).o.result.switch.vector(sample_index_1.o.value - sample_index, g.SampleIndex.point.vector(reroute, g.CurveTangent(), integer_math_1))
        vector_math = ((0.0, 0.0, 0.0) - switch).props(hide=True).normalize().props(hide=True)
        mix_1.o.result_vector.cross(vector_math) >> edge_normal
        viewer = g.Viewer()
        viewer.items.geometry(g.ExtrudeMesh.vertices(capture_1.o.geometry, offset=mix_1.o.result_vector).o.mesh, "Mesh")

        mix.o.result_vector >> midpoint
        mix_1.o.result_vector >> surface_normal
        vector_math >> edge_tangent

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-454.67, 89.54), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (145.78, 293.67), None, (("Geometry", "Separate Geometry", "Selection"), ("Normal", "Capture Attribute.003", "Normal"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (500.65, 506.19), None, (("Geometry", "Mesh to Curve", "Curve"), ("Normal", "Capture Attribute.001", "Normal"), )),
            "Capture Attribute.003": ("GeometryNodeCaptureAttribute", (-271.35, 365.11), None, (("Geometry", "Group Input", "Meshed"), ("Normal", "Normal", "Normal"), ("Selection", "Boolean Math", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (-654.95, 166.67), None, (("A", "Named Attribute", "Attribute"), ("B", "Group Input", "Segment"), )),
            "Compare.001": ("FunctionNodeCompare", (-655.19, 6.87), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.002": ("FunctionNodeCompare", (1094.38, 272.48), None, (("A", "Integer Math.001", "Value"), ("B", "Integer Math.006", "Value"), )),
            "Curve Tangent": ("GeometryNodeInputTangent", (863.34, -472.09), None, ()),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (376.96, 71.41), None, (("Geometry", "Capture Attribute.001", "Geometry"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (-840.74, -66.36), None, ()),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (2313.39, 570.02), None, (("Mesh", "Capture Attribute.001", "Geometry"), ("Offset", "Mix.002", "Result#1"), )),
            "Group Input": ("NodeGroupInput", (-999.78, 317.02), None, ()),
            "Group Output": ("NodeGroupOutput", (2408.61, 251.02), None, (("Edge Normal", "Vector Math", "Vector"), ("Edge Tangent", "Vector Math.002", "Vector"), ("Midpoint", "Mix.001", "Result#1"), ("Surface Normal", "Mix.002", "Result#1"), )),
            "Index": ("GeometryNodeInputIndex", (1155.52, 389.03), None, ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (754.0, 139.93), None, (("Value", "Integer Math.008", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (754.0, 4.67), None, (("Value", "Integer Math.008", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (569.08, 58.39), None, (("Value", "Domain Size", "Point Count"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (346.35, 495.76), None, (("Mesh", "Capture Attribute.001", "Geometry"), )),
            "Mix.001": ("ShaderNodeMix", (1304.82, 62.24), None, (("A#1", "Sample Index.003", "Value"), ("B#1", "Sample Index.004", "Value"), )),
            "Mix.002": ("ShaderNodeMix", (1291.31, 713.52), None, (("A#1", "Sample Index.005", "Value"), ("B#1", "Sample Index.006", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-837.47, 132.44), None, ()),
            "Normal": ("GeometryNodeInputNormal", (-493.81, 275.56), None, ()),
            "Position": ("GeometryNodeInputPosition", (811.45, -273.86), None, ()),
            "Reroute.001": ("NodeReroute", (838.7, 465.96), None, (("Input", "Capture Attribute.002", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (713.67, 346.56), None, (("Input", "Capture Attribute.001", "Normal"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (1086.9, 102.2), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1087.66, -108.09), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1105.4, 826.11), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1105.4, 628.44), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (1082.81, -350.24), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Curve Tangent", "Tangent"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-40.47, 419.4), None, (("Geometry", "Capture Attribute.003", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (1538.1, -153.46), None, (("False", "Vector Math.001", "Vector"), ("Switch", "Compare.002", "Result"), ("True", "Sample Index.007", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1976.03, 629.28), None, (("Vector", "Mix.002", "Result#1"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1302.57, -161.65), None, (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1888.11, -51.45), None, (("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1743.15, -149.11), None, (("Vector#1", "Switch", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (2474.71, 675.47), None, (("Mesh", "Extrude Mesh.001", "Mesh"), )),
        }