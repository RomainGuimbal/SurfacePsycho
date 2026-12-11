from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPDetectedSegmentTypesToType(CustomGeometryGroup):
    _name = "SP - Detected Segment Types to Type"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_dectected_segment_types_to_type", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        is_ellipse = tree.inputs.boolean("Is Ellipse", False)
        is_ellipse_arc = tree.inputs.boolean("Is Ellipse Arc", False)
        is_circle = tree.inputs.boolean("Is Circle", False)
        is_arc = tree.inputs.boolean("Is Arc", False)
        is_nurbs = tree.inputs.boolean("Is NURBS", False)
        segment_type = tree.outputs.integer("Segment Type")

        with g.Frame():
            _reroute = g.Reroute().props(label="0 Bezier", width=9.5)
            _reroute_1 = g.Reroute().props(label="1 Nurbs", width=9.5)
            _reroute_2 = g.Reroute().props(label="2 Circle Arc", width=9.5)
            _reroute_3 = g.Reroute().props(label="3 Circle", width=9.5)
            _reroute_4 = g.Reroute().props(label="4 Ellipse Arc", width=9.5)
            _reroute_5 = g.Reroute().props(label="5 Ellipse", width=9.5)
        switch = is_ellipse_arc.switch.integer(is_circle.switch.integer(is_arc.switch.integer(is_nurbs.switch.integer(true=1), 2), 3), 4)
        is_ellipse.switch.integer(switch, 5) >> segment_type