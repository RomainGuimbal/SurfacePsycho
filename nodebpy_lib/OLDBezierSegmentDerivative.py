from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class OLDBezierSegmentDerivative(CustomGeometryGroup):
    _name = "OLD Bezier Segment Derivative "
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_bezier_segment_derivative_002", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.vector("Input", (0.0, 0.0, 0.0))
        cp_count = tree.inputs.integer("CP count", 0)
        vector = tree.outputs.vector("Vector")
        cp_count_1 = tree.outputs.integer("CP count -1")

        reroute = g.Reroute(input=cp_count - 1).props(width=16.0)
        vector_math = ((input.point.at(g.Index().o.index + 1) - input).props(label="P_i+1 - P_i") * reroute).props(label="*n")
        vector_math_1 = g.VectorMath.scale(vector_math, g.Index() < reroute)

        vector_math_1 >> vector
        reroute >> cp_count_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (396.82, -159.45), None, (("A", "Index.001", "Index"), ("B", "Reroute", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (31.84, 7.31), None, (("Index", "Integer Math", "Value"), ("Value", "Group Input", "Input"), )),
            "Group Input": ("NodeGroupInput", (-291.67, 18.08), None, ()),
            "Group Output": ("NodeGroupOutput", (729.06, -13.97), None, (("CP count -1", "Reroute", "Output"), ("Vector", "Vector Math.002", "Vector"), )),
            "Index": ("GeometryNodeInputIndex", (-300.27, -160.02), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (197.99, -274.3), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-133.93, -135.95), None, (("Value", "Index", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (193.43, -133.45), None, (("Value", "Group Input", "CP count"), )),
            "Reroute": ("NodeReroute", (349.68, -158.74), None, (("Input", "Integer Math.001", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (197.79, 6.42), None, (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Group Input", "Input"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (359.21, 2.75), None, (("Scale", "Reroute", "Output"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (549.76, -13.47), None, (("Scale", "Compare", "Result"), ("Vector", "Vector Math.001", "Vector"), )),
        }