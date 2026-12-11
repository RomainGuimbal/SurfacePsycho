from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCylindricalMeshing import SPCylindricalMeshing
from nodebpy_lib.SPRebuildCylinder import SPRebuildCylinder


class PROTO4sfd4g4g(CustomGeometryGroup):
    _name = "PROTO 4sfd4g4g"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.geometry_nodes", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object", optional_label=True)
        object_1 = tree.inputs.object("Object", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_cylindrical_meshing = SPCylindricalMeshing().props(width=213.43)
        geometry >> g.JoinGeometry() >> geometry_1
        _sp_rebuild_cylinder = SPRebuildCylinder(Geometry=g.ObjectInfo(object).o.geometry).props(width=160.0)
        _sp_rebuild_cylinder_1 = SPRebuildCylinder(Geometry=g.ObjectInfo(object_1).o.geometry).props(width=160.0)
        _set_position = g.SetPosition(g.MeshLine(64))

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (-101.65, -202.3), None, (("Geometry", "Object Info.002", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-674.79, -34.28), None, ()),
            "Group Output": ("NodeGroupOutput", (878.85, -46.92), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (776.7, -247.71), None, ()),
            "Group.002": ("GeometryNodeGroup", (-99.2, -378.94), None, (("Geometry", "Object Info.003", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (627.2, -34.75), None, (("Geometry", "Group Input", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (306.85, -481.1), None, ()),
            "Object Info.002": ("GeometryNodeObjectInfo", (-310.68, -187.79), None, (("Object", "Group Input", "Object"), )),
            "Object Info.003": ("GeometryNodeObjectInfo", (-311.68, -410.82), None, (("Object", "Group Input", "Object#1"), )),
            "Set Position": ("GeometryNodeSetPosition", (532.4, -462.19), None, (("Geometry", "Mesh Line", "Mesh"), )),
        }