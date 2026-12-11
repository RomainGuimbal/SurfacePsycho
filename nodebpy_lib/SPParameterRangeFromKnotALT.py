from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPParameterRangeFromKnotALT(CustomGeometryGroup):
    _name = "SP - Parameter Range from Knot [ALT]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_parameter_range_from_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        t = tree.inputs.float("t", 0.0)
        knot_support = tree.inputs.geometry("Knot Support")
        knot = tree.inputs.float("Knot", 0.0)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        cp_count = tree.inputs.integer("CP Count", 0, structure_type="SINGLE", force_non_field=True)
        from_min = tree.inputs.float("From Min", 0.0, min_value=-10_000.0, max_value=10_000.0)
        from_max = tree.inputs.float("From Max", 1.0, min_value=-10_000.0, max_value=10_000.0)
        t_1 = tree.outputs.float("t")

        (
            t.map_range(from_min, from_max, g.SampleIndex.point.float(knot_support, knot, degree), g.SampleIndex.point.float(knot_support, knot, cp_count))
            >> t_1
        )