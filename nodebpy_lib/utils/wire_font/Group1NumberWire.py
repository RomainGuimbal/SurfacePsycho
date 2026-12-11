from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Group1NumberWire(CustomGeometryGroup):
    _name = "1 Number Wire"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(g.Index(), ((0.0, 0.0, 0.0), (0.0, 0.26, 0.0), (-0.1, 0.2, 0.0), (-0.1, 0.0, 0.0), (0.1, 0.0, 0.0)))
        mesh_line = g.MeshLine(count=2, start_location=(-0.1, 0.0, 0.0), offset=(0.1, 0.0, 0.0)).props(hide=True)
        (
            g.JoinGeometry((g.MeshLine(count=3, offset=(1.0, 0.0, 0.0)), mesh_line))
            >> g.SetPosition(position=index_switch)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Output": ("NodeGroupOutput", (543.06, 0.0), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-520.67, -212.87), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-237.37, -156.79), None, (("Index", "Index", "Index"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (71.61, 138.54), None, (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Mesh Line.001", "Mesh"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-93.23, -18.85), None, ()),
            "Mesh Line.001": ("GeometryNodeMeshLine", (-249.67, 187.16), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (275.38, 5.58), None, (("Geometry", "Join Geometry", "Geometry"), ("Position", "Index Switch", "Output"), )),
        }