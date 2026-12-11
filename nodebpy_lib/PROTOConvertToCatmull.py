from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOConvertToCatmull(CustomGeometryGroup):
    _name = "PROTO convert to catmull"
    _tree_properties = {"default_group_node_width": 180, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        geometry >> g.SetSplineType.catmull_rom() >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-235.7, 9.86), None, ()),
            "Group Output": ("NodeGroupOutput", (150.75, -6.96), None, (("Geometry", "Set Spline Type", "Curve"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (-48.96, -0.29), None, (("Curve", "Group Input", "Geometry"), )),
        }