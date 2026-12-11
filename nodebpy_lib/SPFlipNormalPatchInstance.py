from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPFlipNormalPatchInstance(CustomGeometryGroup):
    _name = "SP - Flip Normal Patch Instance"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to store a new attribute with the given name on")
        value = tree.inputs.boolean("Value", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            geometry
            >> g.StoreNamedAttribute.instance.boolean(name="Flip_Normal", value=value)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-206.11, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (187.7, -22.46), None, (("Geometry", "Store Named Attribute.003", "Geometry"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (-6.11, -17.25), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Group Input", "Value"), )),
        }