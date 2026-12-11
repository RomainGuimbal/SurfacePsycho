from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Group0NumberWire(CustomGeometryGroup):
    _name = "0 Number Wire"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(g.Index(), ((0.1, 0.2, 0.0), (0.1, 0.06, 0.0), (0.09, 0.03, 0.0), (0.065, 0.01, 0.0), (0.03, 0.0, 0.0), (-0.03, 0.0, 0.0), (-0.065, 0.01, 0.0), (-0.09, 0.03, 0.0), (-0.1, 0.06, 0.0), (-0.1, 0.2, 0.0), (-0.09, 0.23, 0.0), (-0.065, 0.25, 0.0), (-0.03, 0.26, 0.0), (0.03, 0.26, 0.0), (0.065, 0.25, 0.0), (0.09, 0.23, 0.0)))
        set_position = g.SetPosition(geometry=g.MeshCircle(16), position=index_switch)
        viewer = g.Viewer()
        viewer.items.geometry(set_position, "Geometry")

        set_position >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Output": ("NodeGroupOutput", (370.07, 77.99), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-199.93, -106.9), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-9.93, -62.54), None, (("Index", "Index", "Index"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (-9.93, 100.75), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (180.07, 19.11), None, (("Geometry", "Mesh Circle", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (370.07, -39.78), None, (("Geometry", "Set Position", "Geometry"), )),
        }