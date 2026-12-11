from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class OLDNotPatchBezierDerivative(CustomGeometryGroup):
    _name = "OLD Not Patch Bezier Derivative"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_not_patch_bezier_derivative", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.vector("Input", (0.0, 0.0, 0.0), hide_value=True)
        u_count = tree.inputs.integer("U Count", 0, hide_in_modifier=True)
        _v_count = tree.inputs.integer("V Count", 0, hide_in_modifier=True)
        vector = tree.outputs.vector("Vector")
        cp_count_1 = tree.outputs.integer("CP count -1")

        integer_math = SPGridCoordinates(**{"U Count": u_count}, Index=g.Index()).o.index_u + 1
        math_1 = u_count - 1.0
        vector_math = ((input.point.at(integer_math).props(hide=True) - input).props(label="P_i+1 - P_i") * math_1).props(label="*n")
        vector_math_1 = g.VectorMath.scale(vector_math, g.Compare.integer.less_than(g.Index(), math_1))
        viewer = g.Viewer()
        viewer.items.geometry(name="Geometry")
        viewer.items.integer(integer_math, "Value")

        vector_math_1 >> vector
        math_1 >> cp_count_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (396.82, -159.45), None, (("A", "Index.001", "Index"), ("B", "Math", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (39.34, -54.79), None, (("Index", "Integer Math", "Value"), ("Value", "Group Input", "Input"), )),
            "Group": ("GeometryNodeGroup", (-312.22, -133.53), None, (("Index", "Index", "Index"), ("U Count", "Group Input", "U Count"), )),
            "Group Input": ("NodeGroupInput", (-760.7, -58.92), None, ()),
            "Group Output": ("NodeGroupOutput", (729.06, -13.97), None, (("CP count -1", "Math", "Value"), ("Vector", "Vector Math.002", "Vector"), )),
            "Index": ("GeometryNodeInputIndex", (-522.79, -300.54), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (197.99, -283.81), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-140.19, -125.47), None, (("Value", "Group", "Index U"), )),
            "Math": ("ShaderNodeMath", (198.12, -125.07), None, (("Value", "Group Input", "U Count"), )),
            "Vector Math": ("ShaderNodeVectorMath", (197.79, 6.42), None, (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Group Input", "Input"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (359.21, 2.75), None, (("Scale", "Math", "Value"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (549.76, -13.47), None, (("Scale", "Compare", "Result"), ("Vector", "Vector Math.001", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (22.23, -98.44), None, (("Value", "Integer Math", "Value"), )),
        }