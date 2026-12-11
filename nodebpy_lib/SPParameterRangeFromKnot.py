from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPParameterRangeFromKnot(CustomGeometryGroup):
    _name = "SP - Parameter Range from Knot"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_parameter_range_from_knot_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        degree = tree.inputs.integer("Degree", 0, description="Which element to retrieve a value from on the geometry")
        p_count_virtual = tree.inputs.integer("P Count (virtual)", 0)
        support = tree.inputs.geometry("Support")
        knot = tree.inputs.float("Knot", 0.0)
        min = tree.outputs.float("Min")
        max = tree.outputs.float("Max")

        sample_index = g.SampleIndex.point.float(support, knot, p_count_virtual)
        sample_index_1 = g.SampleIndex.point.float(support, knot, degree)

        sample_index_1 >> min
        sample_index >> max