from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ZLetterWire(CustomGeometryGroup):
    _name = "Z Letter Wire"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(g.Index(), ((-0.5, 1.0, 0.0), (0.5, 1.0, 0.0), (-0.5, 0.0, 0.0), (0.5, 0.0, 0.0)))
        (
            g.MeshLine(count=4, offset=(1.0, 0.0, 0.0))
            >> g.SetPosition(position=index_switch.o.output * 0.1)
            >> geometry
        )