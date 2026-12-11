from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInsetIsh import SPInsetIsh
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.utils.SPAutoCloseWire import SPAutoCloseWire


class SPInsetFlatPatch(CustomGeometryGroup):
    _name = "SP - Inset FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_inset_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        width = tree.inputs.float("Width", 0.05, subtype="DISTANCE")
        even = tree.inputs.boolean("Even", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=SPAutoCloseWire(Wires=geometry).props(width=208.0).o.wires).props(width=19.0)
        join_geometry = g.JoinGeometry((reroute, SPInsetIsh(Even=even, _named_links=[("Input", reroute), ("Input", width)])))
        SPPassTrough(Geom=join_geometry, All=geometry).props(width=236.83) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (347.62, 237.06), None, (("Wires", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-355.3, 136.19), None, ()),
            "Group Output": ("NodeGroupOutput", (1544.54, 229.86), None, (("Geometry", "Group.027", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (876.86, 153.59), None, (("Even", "Group Input", "Even"), ("Input", "Reroute.001", "Output"), ("Input#1", "Group Input", "Width"), )),
            "Group.027": ("GeometryNodeGroup", (1273.65, 245.97), None, (("All", "Group Input", "Geometry"), ("Geom", "Join Geometry", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1078.38, 246.47), None, (("Geometry", "Group.001", "Mesh"), ("Geometry", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (841.56, 234.1), None, (("Input", "Group", "Wires"), )),
        }