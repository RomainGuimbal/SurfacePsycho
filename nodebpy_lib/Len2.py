from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Len2(CustomGeometryGroup):
    _name = "len2"
    _tree_properties = {"default_group_node_width": 90, "node_tool_idname": "geometry.len2", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        value = tree.outputs.float("Value")

        reroute = g.Reroute(input=vector).props(width=16.0)
        vector_1 = reroute.o.output * reroute
        ((vector_1.x + vector_1.y).props(hide=True) + vector_1.z).props(hide=True) >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-432.43, -3.51), None, ()),
            "Group Output": ("NodeGroupOutput", (269.17, 18.5), None, (("Value", "Math.001", "Value"), )),
            "Math": ("ShaderNodeMath", (99.76, 17.9), None, (("Value", "Separate XYZ", "X"), ("Value#1", "Separate XYZ", "Y"), )),
            "Math.001": ("ShaderNodeMath", (98.86, -26.22), None, (("Value", "Math", "Value"), ("Value#1", "Separate XYZ", "Z"), )),
            "Reroute": ("NodeReroute", (-255.14, -56.3), None, (("Input", "Group Input", "Vector"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-69.6, 45.05), None, (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-226.42, 45.07), None, (("Vector", "Reroute", "Output"), ("Vector#1", "Reroute", "Output"), )),
        }