from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPPointInfoForTubeCompound(CustomGeometryGroup):
    _name = "SP - Point Info for Tube Compound"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        component = tree.inputs.geometry("Component")
        sort_index = tree.inputs.integer("Sort Index", 0, description="Which of the sorted edges to output. Negative indexing is supported")
        vector = tree.outputs.vector("Vector")
        edge_index = tree.outputs.integer("Edge Index", description="An edge connected to the face, chosen by the sort index")
        result = tree.outputs.boolean("Result")

        edge_vertices = g.EdgeVertices()
        edges_of_vertex = g.EdgesOfVertex(sort_index=sort_index)
        position = g.Position().props(width=100.0, hide=True)
        reroute = g.Reroute(input=component).props(width=19.0)
        sample_index = g.SampleIndex.edge.integer(reroute, edge_vertices.o.vertex_index_1, edges_of_vertex.o.edge_index).props(hide=True)
        compare = g.Compare.integer.equal(g.Index(), sample_index).props(width=100.0, hide=True)
        sample_index_1 = g.SampleIndex.edge.integer(reroute, edge_vertices.o.vertex_index_2, edges_of_vertex.o.edge_index).props(hide=True)
        sample_index_2 = g.SampleIndex.point.vector(reroute, position, compare.o.result.switch.integer(sample_index, sample_index_1).props(hide=True)).props(hide=True)
        (sample_index_2.o.value - position).props(hide=True) >> vector

        edges_of_vertex >> edge_index
        compare >> result

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.013": ("FunctionNodeCompare", (-32.69, -37.89), None, (("A", "Index.007", "Index"), ("B", "Sample Index.004", "Value"), )),
            "Edge Vertices.002": ("GeometryNodeInputMeshEdgeVertices", (-554.99, -31.9), None, ()),
            "Edges of Vertex.001": ("GeometryNodeEdgesOfVertex", (-558.24, -167.7), None, (("Sort Index", "Group Input", "Sort Index"), )),
            "Group Input": ("NodeGroupInput", (-823.13, 67.52), None, ()),
            "Group Output": ("NodeGroupOutput", (690.7, -68.06), None, (("Edge Index", "Edges of Vertex.001", "Edge Index"), ("Result", "Compare.013", "Result"), ("Vector", "Vector Math.011", "Vector"), )),
            "Index.007": ("GeometryNodeInputIndex", (-255.87, 9.26), None, ()),
            "Position.004": ("GeometryNodeInputPosition", (123.21, 1.69), None, ()),
            "Reroute": ("NodeReroute", (-330.34, 35.03), None, (("Input", "Group Input", "Component"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (273.57, 31.81), None, (("Geometry", "Reroute", "Output"), ("Index", "Switch.020", "Output"), ("Value", "Position.004", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-254.9, -62.65), None, (("Geometry", "Reroute", "Output"), ("Index", "Edges of Vertex.001", "Edge Index"), ("Value", "Edge Vertices.002", "Vertex Index 1"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (-254.9, -110.43), None, (("Geometry", "Reroute", "Output"), ("Index", "Edges of Vertex.001", "Edge Index"), ("Value", "Edge Vertices.002", "Vertex Index 2"), )),
            "Switch.020": ("GeometryNodeSwitch", (-22.96, -89.63), None, (("False", "Sample Index.004", "Value"), ("Switch", "Compare.013", "Result"), ("True", "Sample Index.006", "Value"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (441.27, 5.81), None, (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Position.004", "Position"), )),
        }