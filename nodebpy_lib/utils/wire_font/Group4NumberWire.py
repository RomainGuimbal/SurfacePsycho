from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Group4NumberWire(CustomGeometryGroup):
    _name = "4 Number Wire"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(g.Index(), ((0.0, 0.0, 0.0), (0.0, 0.13, 0.0), (0.0, 0.26, 0.0), (-0.1, 0.07, 0.0), (0.1, 0.07, 0.0)))
        _mesh_line = g.MeshLine(count=2, offset=(1.0, 0.0, 0.0)).props(hide=True)
        (
            g.JoinGeometry((g.MeshLine(count=2, offset=(1.0, 0.0, 0.0)).props(hide=True), g.MeshLine(count=3, offset=(1.0, 0.0, 0.0))))
            >> g.SetPosition(position=index_switch)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Output": ("NodeGroupOutput", (543.06, 0.0), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-428.66, -186.39), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-237.37, -156.79), None, (("Index", "Index", "Index"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (67.4, 173.39), None, (("Geometry", "Mesh Line.001", "Mesh"), ("Geometry", "Mesh Line.002", "Mesh"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-141.68, -846.39), None, ()),
            "Mesh Line.001": ("GeometryNodeMeshLine", (-141.68, 234.84), None, ()),
            "Mesh Line.002": ("GeometryNodeMeshLine", (-145.37, 189.5), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (275.38, 5.58), None, (("Geometry", "Join Geometry", "Geometry"), ("Position", "Index Switch", "Output"), )),
        }