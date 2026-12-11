from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPConvertCirclesAndEllipsesToSplines import SPConvertCirclesAndEllipsesToSplines


class SPConvertCirclesAndEllipsesToSplinesTool(CustomGeometryGroup):
    _name = "SP - Convert Circles and Ellipses to Splines [Tool]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 310, "node_tool_idname": "geometry.sp_convert_circles_and_ellipses_to_splines", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_object": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        curve_type = tree.inputs.menu("Curve Type", "Bezier", expanded=True, optional_label=True)
        degree = tree.inputs.integer("Degree", 6, min_value=1, max_value=16)
        segment_count = tree.inputs.integer("Segment Count", 6, min_value=1, max_value=11)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            SPConvertCirclesAndEllipsesToSplines(Geometry=geometry, **{"Curve Type": curve_type}, Degree=degree, **{"Segment Count": segment_count}).props(width=259.48)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (332.19, -657.81), None, ()),
            "Group Output": ("NodeGroupOutput", (852.37, -665.37), None, (("Geometry", "Group.006", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (542.19, -631.33), None, (("Curve Type", "Group Input", "Curve Type"), ("Degree", "Group Input", "Degree"), ("Geometry", "Group Input", "Geometry"), ("Segment Count", "Group Input", "Segment Count"), )),
        }