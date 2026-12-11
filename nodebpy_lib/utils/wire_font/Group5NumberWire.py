from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Group5NumberWire(CustomGeometryGroup):
    _name = "5 Number Wire"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(g.Index(), ((-0.09, 0.03, 0.0), (-0.065, 0.01, 0.0), (-0.030000005, 0.00000000745058, 0.0), (0.03, 0.0, 0.0), (0.065, 0.01, 0.0), (0.09, 0.02999999, 0.0), (0.1, 0.07000002, 0.0), (0.1, 0.12, 0.0), (0.075, 0.155, 0.0), (0.03, 0.17, 0.0), (-0.06, 0.17, 0.0), (-0.06, 0.26, 0.0), (0.1, 0.26, 0.0)))
        g.MeshLine(13) >> g.SetPosition(position=index_switch) >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Output": ("NodeGroupOutput", (984.48, 69.44), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-353.06, 55.6), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-60.33, -78.6), None, (("Index", "Index", "Index"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (510.17, 311.32), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (794.48, 13.41), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch", "Output"), )),
        }