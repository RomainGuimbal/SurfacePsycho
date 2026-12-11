from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class HomogeneousPosition(CustomGeometryGroup):
    _name = "Homogeneous Position"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.homogeneous_position", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.outputs.vector("Vector")
        cartesian_x = tree.outputs.float("cartesian X")
        cartesian_y = tree.outputs.float("cartesian Y")

        position = g.Position()
        g.Reroute(input=position.o.position.x).props(label="xi", width=19.0) >> cartesian_x
        g.Reroute(input=position.o.position.y).props(label="yi", width=19.0) >> cartesian_y
        (
            g.Reroute(input=(position.o.position * (1.0, 1.0, 0.0) + (0.0, 0.0, 1.0)) * SPGetWeight().o.weights).props(label="P_i", width=19.0)
            >> vector
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (35.79, -29.64), None, ()),
            "Group Input": ("NodeGroupInput", (-399.19, 19.88), None, ()),
            "Group Output": ("NodeGroupOutput", (588.57, 0.0), None, (("Vector", "Reroute.014", "Output"), ("cartesian X", "Reroute.016", "Output"), ("cartesian Y", "Reroute.018", "Output"), )),
            "Position.003": ("GeometryNodeInputPosition", (-319.64, 132.24), None, ()),
            "Reroute.014": ("NodeReroute", (491.33, 25.0), None, (("Input", "Vector Math.005", "Vector"), )),
            "Reroute.016": ("NodeReroute", (219.08, -199.53), None, (("Input", "Separate XYZ.001", "X"), )),
            "Reroute.018": ("NodeReroute", (221.16, -224.58), None, (("Input", "Separate XYZ.001", "Y"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (35.69, -167.25), None, (("Vector", "Position.003", "Position"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (253.29, 59.58), None, (("Scale", "Group", "Weights"), ("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (63.1, 251.89), None, (("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (-100.35, 250.59), None, (("Vector", "Position.003", "Position"), )),
        }