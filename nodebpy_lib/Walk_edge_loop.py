from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Is_valid_corner import Is_valid_corner
from nodebpy_lib.Max_int import Max_int
from nodebpy_lib.Other_corner_of_edge import Other_corner_of_edge


class Walk_edge_loop(CustomGeometryGroup):
    _name = ".walk_edge_loop"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to evaluate the given fields and store the resulting attributes on. All geometry types except volumes are supported")
        geometry_1 = tree.outputs.geometry("Geometry")
        next_edge = tree.outputs.integer("Next Edge")
        previous_edge = tree.outputs.integer("Previous Edge")

        corners_of_edge = g.CornersOfEdge()
        edges_of_corner = g.EdgesOfCorner(corners_of_edge.o.corner_index)
        max_int = Max_int()
        max_int_1 = Max_int()
        offset_corner_in_face = g.OffsetCornerInFace(corner_index=corners_of_edge.o.corner_index, offset=1).props(width=140.0)
        edges_of_corner_1 = g.EdgesOfCorner(offset_corner_in_face)
        with g.Frame("capture for performance"):
            capture = g.CaptureAttribute.edge(geometry=geometry)
            corner_index = capture.items.integer(offset_corner_in_face, "Corner Index")
            next_edge_index = capture.items.integer(edges_of_corner_1.o.next_edge_index, "Next Edge Index")
            corner_index_001 = capture.items.integer(corners_of_edge.o.corner_index, "Corner Index.001")
            previous_edge_index = capture.items.integer(edges_of_corner.o.previous_edge_index, "Previous Edge Index")
        reroute = g.Reroute(input=previous_edge_index.output).props(width=19.0)
        reroute_1 = g.Reroute(input=next_edge_index.output).props(width=19.0)
        reroute_2 = g.Reroute(input=corner_index_001.output).props(width=19.0)
        reroute_3 = g.Reroute(input=corner_index.output).props(width=19.0)
        capture_1 = g.CaptureAttribute.edge(geometry=capture.o.geometry)
        other_corner_index = capture_1.items.integer(Other_corner_of_edge(**{"Corner Index": reroute_3, "Edge Index": reroute_1}), "Other Corner Index")
        other_corner_index_001 = capture_1.items.integer(Other_corner_of_edge(**{"Corner Index": reroute_2, "Edge Index": reroute}), "Other Corner Index.001")
        reroute_4 = g.Reroute(input=other_corner_index_001.output).props(width=19.0)
        boolean_math = ((reroute_4 < max_int).props(hide=True) & Is_valid_corner(**{"Corner Index": reroute_2})).props(hide=True)
        edges_of_corner_2 = g.EdgesOfCorner(reroute_4)
        compare = g.Compare.integer.equal(edges_of_corner_2.o.previous_edge_index, reroute).props(hide=True)
        reroute_5 = g.Reroute(input=other_corner_index.output).props(width=19.0)
        boolean_math_1 = ((reroute_5 < max_int_1).props(hide=True) & Is_valid_corner(**{"Corner Index": reroute_3})).props(hide=True)
        edges_of_corner_3 = g.EdgesOfCorner(reroute_5)
        compare_1 = g.Compare.integer.equal(edges_of_corner_3.o.previous_edge_index, reroute_1).props(hide=True)
        switch = compare.o.result.switch.integer(edges_of_corner_2.o.previous_edge_index, edges_of_corner_2.o.next_edge_index).props(hide=True)
        boolean_math.switch.integer(max_int, switch).props(hide=True) >> previous_edge
        switch_1 = compare_1.o.result.switch.integer(edges_of_corner_3.o.previous_edge_index, edges_of_corner_3.o.next_edge_index).props(hide=True)
        boolean_math_1.switch.integer(max_int_1, switch_1).props(hide=True) >> next_edge

        capture_1.o.geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.006": ("FunctionNodeBooleanMath", (640.0, 180.0), None, (("Boolean", "Compare.011", "Result"), ("Boolean#1", "Group.003", "Boolean"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (640.0, -160.0), None, (("Boolean", "Compare.009", "Result"), ("Boolean#1", "Group.004", "Boolean"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (30.12, -35.86), "Frame", (("Corner Index", "Offset Corner in Face.002", "Corner Index"), ("Corner Index.001", "Corners of Edge.006", "Corner Index"), ("Geometry", "Group Input", "Geometry"), ("Next Edge Index", "Edges of Corner.007", "Next Edge Index"), ("Previous Edge Index", "Edges of Corner.008", "Previous Edge Index"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (20.0, 420.0), None, (("Geometry", "Capture Attribute", "Geometry"), ("Other Corner Index", "Group.002", "Other Corner Index"), ("Other Corner Index.001", "Group.001", "Other Corner Index"), )),
            "Compare.007": ("FunctionNodeCompare", (460.0, -300.0), None, (("A", "Edges of Corner.004", "Previous Edge Index"), ("B", "Reroute.012", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (640.0, -120.0), None, (("A", "Reroute.013", "Output"), ("B", "Integer.002", "Maximum"), )),
            "Compare.010": ("FunctionNodeCompare", (460.0, 40.0), None, (("A", "Edges of Corner.006", "Previous Edge Index"), ("B", "Reroute.018", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (640.0, 220.0), None, (("A", "Reroute.017", "Output"), ("B", "Integer.003", "Maximum"), )),
            "Corners of Edge.006": ("GeometryNodeCornersOfEdge", (-1120.0, 120.0), None, ()),
            "Edges of Corner.004": ("GeometryNodeEdgesOfCorner", (280.0, -180.0), None, (("Corner Index", "Reroute.013", "Output"), )),
            "Edges of Corner.006": ("GeometryNodeEdgesOfCorner", (280.0, 160.0), None, (("Corner Index", "Reroute.017", "Output"), )),
            "Edges of Corner.007": ("GeometryNodeEdgesOfCorner", (-660.0, 200.0), None, (("Corner Index", "Offset Corner in Face.002", "Corner Index"), )),
            "Edges of Corner.008": ("GeometryNodeEdgesOfCorner", (-660.0, 40.0), None, (("Corner Index", "Corners of Edge.006", "Corner Index"), )),
            "Frame": ("NodeFrame", (-470.12, 455.86), None, ()),
            "Group Input": ("NodeGroupInput", (-760.0, 400.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1160.0, 380.0), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Next Edge", "Switch.008", "Output"), ("Previous Edge", "Switch.006", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-180.0, -160.0), None, (("Corner Index", "Reroute.019", "Output"), ("Edge Index", "Reroute.012", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-180.0, 180.0), None, (("Corner Index", "Reroute.020", "Output"), ("Edge Index", "Reroute.018", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-180.0, 300.0), None, (("Corner Index", "Reroute.020", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-180.0, -40.0), None, (("Corner Index", "Reroute.019", "Output"), )),
            "Integer.002": ("GeometryNodeGroup", (460.0, -20.0), None, ()),
            "Integer.003": ("GeometryNodeGroup", (460.0, 320.0), None, ()),
            "Offset Corner in Face.002": ("GeometryNodeOffsetCornerInFace", (-900.0, 240.0), None, (("Corner Index", "Corners of Edge.006", "Corner Index"), )),
            "Reroute.012": ("NodeReroute", (-240.0, -300.0), None, (("Input", "Capture Attribute", "Previous Edge Index"), )),
            "Reroute.013": ("NodeReroute", (260.0, -160.0), None, (("Input", "Capture Attribute.001", "Other Corner Index.001"), )),
            "Reroute.017": ("NodeReroute", (260.0, 180.0), None, (("Input", "Capture Attribute.001", "Other Corner Index"), )),
            "Reroute.018": ("NodeReroute", (-240.0, 40.0), None, (("Input", "Capture Attribute", "Next Edge Index"), )),
            "Reroute.019": ("NodeReroute", (-240.0, -120.0), None, (("Input", "Capture Attribute", "Corner Index.001"), )),
            "Reroute.020": ("NodeReroute", (-240.0, 220.0), None, (("Input", "Capture Attribute", "Corner Index"), )),
            "Switch.005": ("GeometryNodeSwitch", (640.0, -220.0), None, (("False", "Edges of Corner.004", "Previous Edge Index"), ("Switch", "Compare.007", "Result"), ("True", "Edges of Corner.004", "Next Edge Index"), )),
            "Switch.006": ("GeometryNodeSwitch", (880.0, -200.0), None, (("False", "Integer.002", "Maximum"), ("Switch", "Boolean Math.007", "Boolean"), ("True", "Switch.005", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (640.0, 120.0), None, (("False", "Edges of Corner.006", "Previous Edge Index"), ("Switch", "Compare.010", "Result"), ("True", "Edges of Corner.006", "Next Edge Index"), )),
            "Switch.008": ("GeometryNodeSwitch", (880.0, 140.0), None, (("False", "Integer.003", "Maximum"), ("Switch", "Boolean Math.006", "Boolean"), ("True", "Switch.007", "Output"), )),
        }