import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class CornerAngle(CustomGeometryGroup):
    _name = "Corner Angle"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 120, "node_tool_idname": "geometry.corner_angle", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        corner_index = tree.inputs.integer("Corner index", 0, default_attribute="Index")
        clamped_angle = tree.outputs.float("Clamped Angle", description="Warning Corner Domain", attribute_domain="CORNER")
        unclamped_angle = tree.outputs.float("Unclamped Angle", description="Warning Corner Domain", attribute_domain="CORNER")

        edges_of_corner = g.EdgesOfCorner(corner_index)
        position = g.Position()
        reroute = g.Reroute(input=position.o.position.point.at(g.VertexOfCorner(corner_index))).props(width=19.0)
        vector_math = (reroute.o.output - position.o.position.edge.at(edges_of_corner.o.next_edge_index)).normalize()
        vector_math_1 = (reroute.o.output - position.o.position.edge.at(edges_of_corner.o.previous_edge_index)).normalize()
        compare = g.Compare(a=vector_math.cross(vector_math_1), b=g.Normal(True).o.normal.face.at(g.FaceOfCorner(corner_index).o.face_index), operation="LESS_THAN", data_type="VECTOR", mode="DOT_PRODUCT")
        reroute_1 = g.Reroute(input=vector_math.dot(vector_math_1).acos().props(width=130.44)).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        compare.o.result.switch.float(reroute_2, math.tau - reroute_1) >> unclamped_angle

        reroute_2 >> clamped_angle

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (732.82, -13.24), None, (("A", "Vector Math", "Vector"), ("B", "Evaluate at Index.002", "Value"), )),
            "Edges of Corner": ("GeometryNodeEdgesOfCorner", (-502.58, 53.12), None, (("Corner Index", "Group Input", "Corner index"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-224.7, 176.61), None, (("Index", "Edges of Corner", "Next Edge Index"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (-222.91, 12.06), None, (("Index", "Edges of Corner", "Previous Edge Index"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (262.37, -159.25), None, (("Index", "Face of Corner", "Face Index"), ("Value", "Normal", "Normal"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (-219.62, -163.87), None, (("Index", "Vertex of Corner", "Vertex Index"), ("Value", "Position", "Position"), )),
            "Face of Corner": ("GeometryNodeFaceOfCorner", (65.97, -158.87), None, (("Corner Index", "Group Input", "Corner index"), )),
            "Group Input": ("NodeGroupInput", (-779.83, -93.53), None, ()),
            "Group Output": ("NodeGroupOutput", (1488.61, 157.01), None, (("Clamped Angle", "Reroute.003", "Output"), ("Unclamped Angle", "Switch", "Output"), )),
            "Math": ("ShaderNodeMath", (1101.95, -45.62), None, (("Value#1", "Reroute.002", "Output"), )),
            "Math.002": ("ShaderNodeMath", (714.97, 172.19), None, (("Value", "Vector Math.006", "Value"), )),
            "Normal": ("GeometryNodeInputNormal", (64.86, -269.2), None, ()),
            "Position": ("GeometryNodeInputPosition", (-495.68, -100.8), None, ()),
            "Reroute.001": ("NodeReroute", (10.11, -20.75), None, (("Input", "Evaluate at Index.004", "Value"), )),
            "Reroute.002": ("NodeReroute", (1047.7, 123.22), None, (("Input", "Math.002", "Value"), )),
            "Reroute.003": ("NodeReroute", (1221.28, 122.54), None, (("Input", "Reroute.002", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1300.46, 61.39), None, (("False", "Reroute.003", "Output"), ("Switch", "Compare", "Result"), ("True", "Math", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (515.49, 6.25), None, (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (81.54, 182.53), None, (("Vector", "Reroute.001", "Output"), ("Vector#1", "Evaluate at Index", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (76.74, 41.29), None, (("Vector", "Reroute.001", "Output"), ("Vector#1", "Evaluate at Index.001", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (285.56, 188.44), None, (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (283.78, 29.36), None, (("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (524.63, 172.5), None, (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vertex of Corner": ("GeometryNodeVertexOfCorner", (-507.93, -195.17), None, (("Corner Index", "Group Input", "Corner index"), )),
        }