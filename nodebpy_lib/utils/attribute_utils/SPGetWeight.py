from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPGetWeight(CustomGeometryGroup):
    _name = "SP - Get Weight"
    _color_tag = "INPUT"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to sample a value on")
        weights = tree.outputs.float("Weights")
        exists = tree.outputs.boolean("Exists")

        named_attribute = g.NamedAttribute.float("Weight")
        compare = g.Compare.float.equal(named_attribute.o.attribute, 0.0, 0.0).props(width=100.0, hide=True)
        boolean_math = (compare.o.result | (~named_attribute.o.exists).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        (
            (geometry >> g.SampleIndex.point.boolean(value=named_attribute.o.exists)).props(hide=True)
            >> exists
        )
        boolean_math.switch.float(named_attribute.o.attribute, 1.0) >> weights