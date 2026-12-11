from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPIsRational(CustomGeometryGroup):
    _name = "SP - Is Rational"
    _color_tag = "INPUT"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        is_rational = tree.outputs.boolean("Is Rational")

        domain_size = g.DomainSize(geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        compare = g.Compare.integer.equal((domain_size.o.point_count - 1).props(hide=True), g.Index()).props(hide=True)
        named_attribute = g.NamedAttribute.float("Weight")
        boolean_math = (g.Compare.float.not_equal(0.0, named_attribute.o.attribute, 0.0).o.result & g.Compare.float.not_equal(1.0, named_attribute.o.attribute, 0.0)).props(hide=True)
        attribute_statistic = g.AttributeStatistic.point.float(geometry, (~compare.o.result).props(hide=True), boolean_math).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        g.Compare.integer.not_equal(attribute_statistic.o.sum, 0) >> is_rational