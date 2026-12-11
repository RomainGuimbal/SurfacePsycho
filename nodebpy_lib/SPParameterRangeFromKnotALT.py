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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-543.56, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (290.93, 9.34), None, (("t", "Map Range", "Result"), )),
            "Map Range": ("ShaderNodeMapRange", (50.95, 76.85), None, (("From Max", "Group Input", "From Max"), ("From Min", "Group Input", "From Min"), ("To Max", "Sample Index.006", "Value"), ("To Min", "Sample Index.001", "Value"), ("Value", "Group Input", "t"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-159.78, 51.83), None, (("Geometry", "Group Input", "Knot Support"), ("Index", "Group Input", "Degree"), ("Value", "Group Input", "Knot"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (-161.96, -170.07), None, (("Geometry", "Group Input", "Knot Support"), ("Index", "Group Input", "CP Count"), ("Value", "Group Input", "Knot"), )),
        }