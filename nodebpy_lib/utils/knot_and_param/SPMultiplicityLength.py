from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMultiplicityLength(CustomGeometryGroup):
    _name = "SP - Multiplicity length"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_multiplicity_length", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        multiplicity = tree.inputs.integer("Multiplicity", 0, description="Must not have parasit tail")
        length = tree.outputs.integer("Length")

        with g.Frame("Mult length"):
            attribute_statistic = g.AttributeStatistic.point.float(geometry, attribute=multiplicity > 0).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(float=attribute_statistic.o.sum, rounding_mode="FLOOR")

        float_to_integer >> length