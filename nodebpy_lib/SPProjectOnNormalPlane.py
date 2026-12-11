from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPProjectOnNormalPlane(CustomGeometryGroup):
    _name = "SP - Project on normal plane"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_project_on_normal_plane", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), hide_value=True)
        normalized_vector = tree.outputs.vector("Normalized Vector")
        projected_vector = tree.outputs.vector("Projected Vector")

        reroute = g.Reroute(input=normal).props(width=19.0)
        vector_math = reroute.o.output.cross(reroute.o.output.cross(vector).normalize())
        vector_math * vector_math.dot(vector) >> projected_vector

        vector_math >> normalized_vector

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-583.64, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (591.36, 52.38), None, (("Normalized Vector", "Vector Math.017", "Vector"), ("Projected Vector", "Vector Math.019", "Vector"), )),
            "Reroute.002": ("NodeReroute", (-346.42, 10.84), None, (("Input", "Group Input", "Normal"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (-293.52, -9.86), None, (("Vector", "Reroute.002", "Output"), ("Vector#1", "Group Input", "Vector"), )),
            "Vector Math.016": ("ShaderNodeVectorMath", (-140.88, -10.23), None, (("Vector", "Vector Math.015", "Vector"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (22.25, 13.48), None, (("Vector", "Reroute.002", "Output"), ("Vector#1", "Vector Math.016", "Vector"), )),
            "Vector Math.018": ("ShaderNodeVectorMath", (191.62, -32.05), None, (("Vector", "Vector Math.017", "Vector"), ("Vector#1", "Group Input", "Vector"), )),
            "Vector Math.019": ("ShaderNodeVectorMath", (385.69, -2.87), None, (("Scale", "Vector Math.018", "Value"), ("Vector", "Vector Math.017", "Vector"), )),
        }