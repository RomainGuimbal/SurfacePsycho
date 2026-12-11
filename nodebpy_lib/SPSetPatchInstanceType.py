from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPSetPatchInstanceType(CustomGeometryGroup):
    _name = "SP - Set Patch Instance Type"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_set_patch_instance_type", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to store a new attribute with the given name on")
        menu = tree.inputs.menu("Menu", "Plane", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            (geometry >> g.StoreNamedAttribute.instance.integer(name="SP_type", value=SPObjectTypeID(**{"Object Type": menu}).props(width=160.0))).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-446.74, -52.27), None, ()),
            "Group Output": ("NodeGroupOutput", (98.26, -49.56), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "SP - Object Type ID": ("GeometryNodeGroup", (-264.85, -118.47), None, (("Object Type", "Group Input", "Menu"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (-70.0, 0.0), None, (("Geometry", "Group Input", "Geometry"), ("Value", "SP - Object Type ID", "ID"), )),
        }