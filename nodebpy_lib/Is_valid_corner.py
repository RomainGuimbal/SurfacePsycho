from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Is_valid_corner(CustomGeometryGroup):
    _name = ".is_valid_corner"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        corner_index = tree.inputs.integer("Corner Index", 0, description="The corner to retrieve data from. Defaults to the corner from the context", hide_value=True, default_input="INDEX")
        boolean = tree.outputs.boolean("Boolean")

        corners_of_vertex = g.CornersOfVertex(g.VertexOfCorner(corner_index))
        (
            (g.Compare.integer.equal(corners_of_vertex.o.total, 2).o.result | g.Compare.integer.equal(corners_of_vertex.o.total, 4)).props(hide=True)
            >> boolean
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.006": ("FunctionNodeBooleanMath", (240.0, -20.0), None, (("Boolean", "Compare.012", "Result"), ("Boolean#1", "Compare.013", "Result"), )),
            "Compare.012": ("FunctionNodeCompare", (60.0, 120.0), None, (("A", "Corners of Vertex.001", "Total"), )),
            "Compare.013": ("FunctionNodeCompare", (60.0, -80.0), None, (("A", "Corners of Vertex.001", "Total"), )),
            "Corners of Vertex.001": ("GeometryNodeCornersOfVertex", (-140.0, -20.0), None, (("Vertex Index", "Vertex of Corner.003", "Vertex Index"), )),
            "Group Input": ("NodeGroupInput", (-520.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (420.0, 0.0), None, (("Boolean", "Boolean Math.006", "Boolean"), )),
            "Vertex of Corner.003": ("GeometryNodeVertexOfCorner", (-320.0, -20.0), None, (("Corner Index", "Group Input", "Corner Index"), )),
        }