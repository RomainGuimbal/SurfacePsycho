from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Filter_corner import Filter_corner


class Other_corner_of_edge(CustomGeometryGroup):
    _name = ".other_corner_of_edge"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        corner_index = tree.inputs.integer("Corner Index", 0)
        edge_index = tree.inputs.integer("Edge Index", 0, description="The edge to retrieve data from. Defaults to the edge from the context", hide_value=True, default_input="INDEX")
        other_corner_index = tree.outputs.integer("Other Corner Index")

        reroute = g.Reroute(input=corner_index).props(width=19.0)
        reroute_1 = g.Reroute(input=edge_index).props(width=19.0)
        corners_of_edge = g.CornersOfEdge(reroute_1)
        corners_of_edge_1 = g.CornersOfEdge(edge_index=reroute_1, sort_index=-1)
        filter_corner = Filter_corner(**{"Base Corner Index": reroute, "Candidate Corner Index": corners_of_edge.o.corner_index}).props(hide=True)
        filter_corner_1 = Filter_corner(**{"Base Corner Index": reroute, "Candidate Corner Index": corners_of_edge_1.o.corner_index}).props(hide=True)
        offset_corner_in_face = g.OffsetCornerInFace(corner_index=corners_of_edge.o.corner_index, offset=1).props(width=140.0)
        filter_corner_2 = Filter_corner(**{"Base Corner Index": reroute, "Candidate Corner Index": offset_corner_in_face})
        offset_corner_in_face_1 = g.OffsetCornerInFace(corner_index=corners_of_edge_1.o.corner_index, offset=1).props(width=140.0)
        filter_corner_3 = Filter_corner(**{"Base Corner Index": reroute, "Candidate Corner Index": offset_corner_in_face_1}).props(hide=True)
        (
            filter_corner.o.corner_index.min(filter_corner_1).props(hide=True).min(filter_corner_2.o.corner_index.min(filter_corner_3).props(hide=True)).props(hide=True)
            >> other_corner_index
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Corners of Edge.007": ("GeometryNodeCornersOfEdge", (-280.0, -140.0), None, (("Edge Index", "Reroute.013", "Output"), )),
            "Corners of Edge.008": ("GeometryNodeCornersOfEdge", (-280.0, -320.0), None, (("Edge Index", "Reroute.013", "Output"), )),
            "Group": ("GeometryNodeGroup", (200.0, -140.0), None, (("Base Corner Index", "Reroute", "Output"), ("Candidate Corner Index", "Corners of Edge.007", "Corner Index"), )),
            "Group Input": ("NodeGroupInput", (-960.0, -60.0), None, ()),
            "Group Output": ("NodeGroupOutput", (780.0, -220.0), None, (("Other Corner Index", "Integer Math.009", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (200.0, -200.0), None, (("Base Corner Index", "Reroute", "Output"), ("Candidate Corner Index", "Corners of Edge.008", "Corner Index"), )),
            "Group.002": ("GeometryNodeGroup", (200.0, -300.0), None, (("Base Corner Index", "Reroute", "Output"), ("Candidate Corner Index", "Offset Corner in Face.002", "Corner Index"), )),
            "Group.003": ("GeometryNodeGroup", (200.0, -380.0), None, (("Base Corner Index", "Reroute", "Output"), ("Candidate Corner Index", "Offset Corner in Face.003", "Corner Index"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (400.0, -180.0), None, (("Value", "Group", "Corner Index"), ("Value#1", "Group.001", "Corner Index"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (400.0, -340.0), None, (("Value", "Group.002", "Corner Index"), ("Value#1", "Group.003", "Corner Index"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (600.0, -260.0), None, (("Value", "Integer Math.007", "Value"), ("Value#1", "Integer Math.008", "Value"), )),
            "Offset Corner in Face.002": ("GeometryNodeOffsetCornerInFace", (-80.0, -300.0), None, (("Corner Index", "Corners of Edge.007", "Corner Index"), )),
            "Offset Corner in Face.003": ("GeometryNodeOffsetCornerInFace", (-80.0, -420.0), None, (("Corner Index", "Corners of Edge.008", "Corner Index"), )),
            "Reroute": ("NodeReroute", (120.0, -100.0), None, (("Input", "Group Input", "Corner Index"), )),
            "Reroute.013": ("NodeReroute", (-340.0, -200.0), None, (("Input", "Group Input", "Edge Index"), )),
        }