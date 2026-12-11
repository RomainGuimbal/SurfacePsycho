from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPOverlaysPassThrough(CustomGeometryGroup):
    _name = "SP - Overlays Pass Through"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_overlays_pass_through", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        enable = tree.inputs.boolean("Enable", True)
        output = tree.outputs.geometry("Output")

        separate_components = g.SeparateComponents(geometry).props(width=140.0, hide_outputs=["Mesh", "Curve", "Grease Pencil", "Point Cloud", "Volume"])
        enable.switch.geometry(true=separate_components.o.instances) >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-805.2, 178.63), None, ()),
            "Group Output": ("NodeGroupOutput", (-147.59, 195.87), None, (("Output", "Switch.006", "Output"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-596.98, 104.8), None, (("Geometry", "Group Input", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (-325.38, 201.01), None, (("Switch", "Group Input", "Enable"), ("True", "Separate Components", "Instances"), )),
        }