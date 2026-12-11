from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPFlipCompoundFace(CustomGeometryGroup):
    _name = "SP - Flip Compound Face"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        face = tree.inputs.integer("Face", 0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            geometry
            >> g.StoreNamedAttribute.instance.boolean(selection=g.Compare.integer.equal(face, g.Index()), name="Flip_Normal", value=True)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-239.99, -74.85), None, (("A", "Group Input", "Face"), ("B", "Index", "Index"), )),
            "Group Input": ("NodeGroupInput", (-460.57, -3.67), None, ()),
            "Group Output": ("NodeGroupOutput", (200.0, 0.0), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-393.62, -181.98), None, ()),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (-28.55, 9.71), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), )),
        }