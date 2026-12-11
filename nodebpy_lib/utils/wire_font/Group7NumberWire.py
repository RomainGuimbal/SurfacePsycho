from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Group7NumberWire(CustomGeometryGroup):
    _name = "7 Number Wire"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(g.Index(), ((0.1, 0.13, 0.0), (-0.1, 0.13, 0.0), (-0.1, 0.26, 0.0), (0.1, 0.26, 0.0), (-0.09999999, 0.0, 0.0)))
        (
            g.JoinGeometry((g.MeshLine(count=2, offset=(1.0, 0.0, 0.0)).props(hide=True), g.MeshLine(count=3, offset=(1.0, 0.0, 0.0))))
            >> g.SetPosition(position=index_switch)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Output": ("NodeGroupOutput", (543.06, 0.0), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-243.72, -182.02), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-53.72, -137.59), None, (("Index", "Index", "Index"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (-53.72, 171.5), None, (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Mesh Line.001", "Mesh"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-243.72, 206.5), None, ()),
            "Mesh Line.001": ("GeometryNodeMeshLine", (-243.72, 127.39), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (136.28, 38.75), None, (("Geometry", "Join Geometry", "Geometry"), ("Position", "Index Switch", "Output"), )),
        }