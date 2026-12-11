import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPWireOrientation import SPWireOrientation


class SPDisplayWireInwardOrientation(CustomGeometryGroup):
    _name = "SP - Display Wire Inward Orientation"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 240, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire_cp = tree.inputs.geometry("Wire CP")
        viewer = tree.outputs.geometry("Viewer")
        isreversed = tree.outputs.boolean("IsReversed")

        reroute = g.Reroute(input=wire_cp).props(width=19.0)
        with g.Frame():
            domain_size = g.DomainSize(wire_cp).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            edge_vertices = g.EdgeVertices()
            evaluate_at_index = (edge_vertices.o.position_1 - edge_vertices.o.position_2).edge.at((g.Index().props(width=100.0).o.index - 1).props(width=100.0) % domain_size.o.edge_count)
            vector_math = (edge_vertices.o.position_1 - edge_vertices.o.position_2).normalize() + evaluate_at_index.normalize()
            sample_index = g.SampleIndex.edge.vector(reroute, vector_math.normalize(), g.Index())
        reroute_1 = g.Reroute(input=SPWireOrientation(**{"Wire CP": reroute}).props(width=309.9).o.isreversed).props(width=19.0)
        _switch = reroute_1.o.output.switch.float(math.pi / 2, -1.5708).props(mute=True)
        extrude_mesh = g.ExtrudeMesh.vertices(reroute, offset=g.VectorRotate(vector=sample_index, angle=math.pi / 2), offset_scale=0.020000033)
        (
            g.GeometryToInstance((extrude_mesh >> g.SeparateGeometry.edge(selection=extrude_mesh.o.side)).o.selection)
            >> viewer
        )

        reroute_1 >> isreversed

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (63.68, -436.33), "Frame.001", (("Geometry", "Group Input", "Wire CP"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (91.44, -30.38), "Frame.001", ()),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (445.25, -197.27), "Frame.001", (("Index", "Integer Math.001", "Value"), ("Value", "Vector Math.005", "Vector"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (979.78, 171.49), None, (("Mesh", "Reroute", "Output"), ("Offset", "Vector Rotate", "Vector"), )),
            "Frame.001": ("NodeFrame", (-901.06, 59.82), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1340.63, 75.85), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Group Input": ("NodeGroupInput", (-1207.67, 127.04), None, ()),
            "Group Output": ("NodeGroupOutput", (1687.87, 64.9), None, (("IsReversed", "Reroute.001", "Output"), ("Viewer", "Geometry to Instance", "Instances"), )),
            "Group.001": ("GeometryNodeGroup", (242.22, 282.52), None, (("Wire CP", "Reroute", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (29.94, -301.02), "Frame.001", ()),
            "Index.001": ("GeometryNodeInputIndex", (973.25, -210.58), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (144.58, -278.35), "Frame.001", (("Value", "Index", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (267.7, -331.6), "Frame.001", (("Value", "Integer Math", "Value"), ("Value#1", "Domain Size", "Edge Count"), )),
            "Reroute": ("NodeReroute", (167.83, 92.83), None, (("Input", "Group Input", "Wire CP"), )),
            "Reroute.001": ("NodeReroute", (622.36, 159.77), None, (("Input", "Group.001", "IsReversed"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1169.71, -76.74), "Frame.001", (("Geometry", "Reroute", "Output"), ("Index", "Index.001", "Index"), ("Value", "Vector Math.004", "Vector"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1169.32, 99.86), None, (("Geometry", "Extrude Mesh", "Mesh"), ("Selection", "Extrude Mesh", "Side"), )),
            "Switch": ("GeometryNodeSwitch", (621.42, -134.71), None, (("Switch", "Reroute.001", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (286.48, -30.42), "Frame.001", (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (798.89, -80.95), "Frame.001", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (627.2, -73.63), "Frame.001", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (625.83, -185.33), "Frame.001", (("Vector", "Evaluate at Index", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (964.3, -83.34), "Frame.001", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (281.24, -171.08), "Frame.001", (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (808.92, 24.59), None, (("Vector", "Sample Index", "Value"), )),
        }