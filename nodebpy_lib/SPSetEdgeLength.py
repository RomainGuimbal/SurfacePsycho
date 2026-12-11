from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.EdgeLength import EdgeLength


class SPSetEdgeLength(CustomGeometryGroup):
    _name = "SP - Set Edge Length"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_set_edge_length", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        lengh = tree.inputs.float("Lengh", 0.1, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            geometry
            >> g.ScaleElements.edge(selection=g.Selection().o.boolean, scale=lengh / EdgeLength())
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Edge Length": ("GeometryNodeGroup", (-134.36, -252.21), None, ()),
            "Group Input": ("NodeGroupInput", (-338.83, 30.9), None, ()),
            "Group Output": ("NodeGroupOutput", (646.21, 20.11), None, (("Geometry", "Scale Elements", "Geometry"), )),
            "Math": ("ShaderNodeMath", (41.25, -153.77), None, (("Value", "Group Input", "Lengh"), ("Value#1", "Edge Length", "Length"), )),
            "Scale Elements": ("GeometryNodeScaleElements", (319.66, -106.96), None, (("Geometry", "Group Input", "Geometry"), ("Scale", "Math", "Value"), ("Selection", "Selection", "Boolean"), )),
            "Selection": ("GeometryNodeToolSelection", (-56.54, 91.88), None, ()),
        }