from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTO55(CustomGeometryGroup):
    _name = "PROTO 55"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.geometry_nodes_046", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            geometry
            >> g.SetPosition(offset=g.VectorMath.scale((0.0, 1.0, 4.3), scale).o.vector)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (551.16, 14.77), None, (("Geometry", "Set Position", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (289.63, 30.11), None, (("Geometry", "Group Input", "Geometry"), ("Offset", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (74.65, -81.16), None, (("Scale", "Group Input", "Scale"), )),
        }