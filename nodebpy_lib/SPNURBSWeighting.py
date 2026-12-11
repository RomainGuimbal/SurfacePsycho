from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPNURBSWeighting(CustomGeometryGroup):
    _name = "SP - NURBS Weighting"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_nurbs_weighting", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        weigth_group = tree.inputs.float("Weigth Group", 1.0, description="Since vertex group are between 0 and 1", min_value=0.0, max_value=10_000.0)
        exponent = tree.inputs.float("Exponent", 1.0, min_value=-10.0, max_value=100.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            (geometry >> g.StoreNamedAttribute.point.float(name="Weight", value=weigth_group ** exponent)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-403.7, -18.9), None, ()),
            "Group Output": ("NodeGroupOutput", (232.45, 14.51), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Math.001": ("ShaderNodeMath", (-146.23, 8.42), None, (("Value", "Group Input", "Weigth Group"), ("Value#1", "Group Input", "Exponent"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (47.0, 54.72), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Math.001", "Value"), )),
        }