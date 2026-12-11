from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Max_int import Max_int
from nodebpy_lib.Walk_edge_loop import Walk_edge_loop


class CutEdgeLoopsWithExtraordinaryVertices(CustomGeometryGroup):
    _name = "Cut Edge Loops with Extraordinary Vertices"
    _tree_properties = {"default_group_node_width": 270}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")
        output = tree.outputs.boolean("Output")

        with g.Frame("Init"):
            edge_vertices = g.EdgeVertices()
            reroute = g.Reroute(input=geometry).props(width=19.0)
            with g.Frame("Extraordinary verts"):
                with g.Frame("Ordinary vert"):
                    vertex_neighbors = g.VertexNeighbors()
                    boolean_math = (g.Compare.integer.equal(vertex_neighbors.o.vertex_count, 4).o.result & g.Compare.integer.equal(vertex_neighbors.o.face_count, 4)).props(hide=True)
                    boolean_math_1 = (g.Compare.integer.equal(vertex_neighbors.o.vertex_count, 3).o.result & g.Compare.integer.equal(vertex_neighbors.o.face_count, 2)).props(hide=True)
                    boolean_math_2 = (g.Compare.integer.equal(vertex_neighbors.o.vertex_count, 2).o.result & g.Compare.integer.equal(vertex_neighbors.o.face_count, 1)).props(hide=True)
                    boolean_math_3 = boolean_math | boolean_math_1 | boolean_math_2
                boolean_math_4 = ~boolean_math_3
            sample_index = g.SampleIndex.point.boolean(reroute, boolean_math_4, edge_vertices.o.vertex_index_1).props(hide=True)
            sample_index_1 = g.SampleIndex.point.boolean(reroute, boolean_math_4, edge_vertices.o.vertex_index_2).props(hide=True)
            boolean_math_5 = g.BooleanMath.subtract((sample_index.o.value | sample_index_1).props(hide=True), g.EdgeNeighbors() < 2)
        walk_edge_loop = Walk_edge_loop(Geometry=geometry)
        _capture = g.CaptureAttribute.point(geometry=walk_edge_loop)
        max_int = Max_int()
        with g.Frame("iteration count = ceil(log2(max island size))"):
            field_min_max = g.AccumulateField.face.integer(group_id=g.MeshIsland().o.island_index).o.total.face.max().props(hide_inputs=["Group ID"], hide_outputs=["Min"])
            math_1 = g.Math.logarithm(g.SampleIndex.point.integer(geometry, field_min_max), 2.0).o.value.ceil().props(hide=True)
        repeat_zone = g.RepeatZone(math_1)
        geometry_2 = repeat_zone.items.geometry(walk_edge_loop.o.geometry, "Geometry")
        output_1 = repeat_zone.items.boolean(boolean_math_5, "Output")
        next_edge = repeat_zone.items.integer(walk_edge_loop.o.next_edge, "Next Edge")
        previous_edge = repeat_zone.items.integer(walk_edge_loop.o.previous_edge, "Previous Edge")
        reroute_1 = g.Reroute(input=geometry_2.current).props(width=19.0)
        reroute_2 = g.Reroute(input=output_1.current).props(width=19.0)
        switch = output_1.current.switch.integer(walk_edge_loop.o.next_edge, max_int)
        switch_1 = output_1.current.switch.integer(walk_edge_loop.o.previous_edge, max_int)
        boolean_math_6 = g.SampleIndex.edge.boolean(reroute_1, reroute_2, switch).o.value | g.SampleIndex.edge.boolean(reroute_1, reroute_2, switch_1)
        capture_1 = g.CaptureAttribute.edge(geometry=reroute_1, selection=reroute_2.o.output | boolean_math_6)
        output_2 = capture_1.items.integer(switch, "Output")
        output_001 = capture_1.items.integer(switch_1, "Output.001")
        capture_1.o.geometry >> geometry_2.next
        capture_1.o.selection >> output_1.next
        output_2.output >> next_edge.next
        output_001.output >> previous_edge.next

        geometry_2.result >> geometry_1
        output_1.result >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (210.4, -35.97), "Frame.017", (("Group ID", "Mesh Island.001", "Island Index"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (1827.65, -195.92), "Frame.001", (("Boolean", "Sample Index", "Value"), ("Boolean#1", "Sample Index.001", "Value"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (406.7, -145.07), "Frame.006", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (591.37, -119.35), "Frame.006", (("Boolean", "Boolean Math.006", "Boolean"), ("Boolean#1", "Boolean Math.010", "Boolean"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (793.97, -114.4), "Frame.006", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Boolean Math.011", "Boolean"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (1171.69, -133.4), "Frame.002", (("Boolean", "Boolean Math.008", "Boolean"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (404.23, -466.2), "Frame.006", (("Boolean", "Compare.009", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (405.94, -782.77), "Frame.006", (("Boolean", "Compare.011", "Result"), ("Boolean#1", "Compare.010", "Result"), )),
            "Boolean Math.013": ("FunctionNodeBooleanMath", (2060.73, -178.03), None, (("Boolean", "Reroute.014", "Output"), ("Boolean#1", "Boolean Math.015", "Boolean"), )),
            "Boolean Math.014": ("FunctionNodeBooleanMath", (2045.71, -189.74), "Frame.001", (("Boolean", "Boolean Math.004", "Boolean"), ("Boolean#1", "Compare.017", "Result"), )),
            "Boolean Math.015": ("FunctionNodeBooleanMath", (1894.56, -302.47), None, (("Boolean", "Sample Index.006", "Value"), ("Boolean#1", "Sample Index.007", "Value"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (2260.54, -132.32), None, (("Geometry", "Reroute", "Output"), ("Output", "Switch.005", "Output"), ("Output.001", "Switch.006", "Output"), ("Selection", "Boolean Math.013", "Boolean"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (888.55, -486.52), None, (("Geometry", "Group.008", "Geometry"), )),
            "Compare.006": ("FunctionNodeCompare", (237.9, -36.06), "Frame.006", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.007": ("FunctionNodeCompare", (236.44, -190.49), "Frame.006", (("A", "Vertex Neighbors", "Face Count"), )),
            "Compare.008": ("FunctionNodeCompare", (236.01, -505.47), "Frame.006", (("A", "Vertex Neighbors", "Face Count"), )),
            "Compare.009": ("FunctionNodeCompare", (236.87, -347.18), "Frame.006", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.010": ("FunctionNodeCompare", (237.72, -822.04), "Frame.006", (("A", "Vertex Neighbors", "Face Count"), )),
            "Compare.011": ("FunctionNodeCompare", (238.58, -663.75), "Frame.006", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.017": ("FunctionNodeCompare", (1798.35, -356.96), "Frame.001", (("A", "Edge Neighbors", "Face Count"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (1622.75, -410.81), "Frame.001", ()),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (1418.67, -240.73), "Frame.001", ()),
            "Field Min & Max.003": ("GeometryNodeFieldMinAndMax", (376.9, -44.33), "Frame.017", (("Value", "Accumulate Field.001", "Total"), )),
            "Frame.001": ("NodeFrame", (-2075.29, -39.6), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -36.04), "Frame.001", ()),
            "Frame.006": ("NodeFrame", (30.18, -36.04), "Frame.002", ()),
            "Frame.017": ("NodeFrame", (454.76, 294.39), None, ()),
            "Group Input": ("NodeGroupInput", (-1262.47, 819.02), None, ()),
            "Group Output": ("NodeGroupOutput", (2654.05, -120.27), None, (("Geometry", "Repeat Output", "Geometry"), ("Output", "Repeat Output", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (699.71, -245.41), None, (("Geometry", "Group Input", "Geometry"), )),
            "Integer.003": ("GeometryNodeGroup", (1115.94, -661.84), None, ()),
            "Math.002": ("ShaderNodeMath", (736.9, -44.33), "Frame.017", (("Value", "Sample Index.012", "Value"), )),
            "Math.003": ("ShaderNodeMath", (736.9, -204.33), "Frame.017", (("Value", "Math.002", "Value"), )),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (30.4, -135.97), "Frame.017", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (1199.25, -76.1), None, (("Geometry", "Group.008", "Geometry"), ("Iterations", "Math.003", "Value"), ("Next Edge", "Group.008", "Next Edge"), ("Output", "Boolean Math.014", "Boolean"), ("Previous Edge", "Group.008", "Previous Edge"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (2444.7, -121.69), None, (("Geometry", "Capture Attribute", "Geometry"), ("Next Edge", "Capture Attribute", "Output"), ("Output", "Capture Attribute", "Selection"), ("Previous Edge", "Capture Attribute", "Output.001"), )),
            "Reroute": ("NodeReroute", (1604.48, -156.36), None, (("Input", "Repeat Input", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (1606.19, -141.51), "Frame.001", (("Input", "Group Input", "Geometry"), )),
            "Reroute.014": ("NodeReroute", (1596.3, -176.79), None, (("Input", "Repeat Input", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1649.04, -164.96), "Frame.001", (("Geometry", "Reroute.005", "Output"), ("Index", "Edge Vertices", "Vertex Index 1"), ("Value", "Boolean Math.009", "Boolean"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1648.64, -215.36), "Frame.001", (("Geometry", "Reroute.005", "Output"), ("Index", "Edge Vertices", "Vertex Index 2"), ("Value", "Boolean Math.009", "Boolean"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1689.1, -217.13), None, (("Geometry", "Reroute", "Output"), ("Index", "Switch.005", "Output"), ("Value", "Reroute.014", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (1680.76, -433.25), None, (("Geometry", "Reroute", "Output"), ("Index", "Switch.006", "Output"), ("Value", "Reroute.014", "Output"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (556.9, -44.33), "Frame.017", (("Geometry", "Group Input", "Geometry"), ("Value", "Field Min & Max.003", "Max"), )),
            "Switch.005": ("GeometryNodeSwitch", (1445.58, -356.45), None, (("False", "Group.008", "Next Edge"), ("Switch", "Repeat Input", "Output"), ("True", "Integer.003", "Maximum"), )),
            "Switch.006": ("GeometryNodeSwitch", (1449.05, -508.63), None, (("False", "Group.008", "Previous Edge"), ("Switch", "Repeat Input", "Output"), ("True", "Integer.003", "Maximum"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.33, -175.77), "Frame.006", ()),
        }