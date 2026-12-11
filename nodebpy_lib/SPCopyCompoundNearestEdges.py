from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCopyCompoundNearestShapes import SPCopyCompoundNearestShapes
from nodebpy_lib.SPCopyCompoundShapesNearestEdges import SPCopyCompoundShapesNearestEdges


class SPCopyCompoundNearestEdges(CustomGeometryGroup):
    _name = "SP - Copy Compound Nearest Edges"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        compound = tree.inputs.object("Compound", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_copy_compound_shapes_nearest_edges = SPCopyCompoundShapesNearestEdges(**{"Position Source": geometry, "Compound Shapes": SPCopyCompoundNearestShapes(Geometry=geometry, Compound=compound).props(width=314.58)}).props(width=314.58)
        with g.Frame("To diagnose"):
            (
                sp_copy_compound_shapes_nearest_edges
                >> g.RemoveNamedAttribute(name="Weight")
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (621.0, 64.09), None, ()),
            "Group": ("GeometryNodeGroup", (274.56, 42.12), None, (("Compound Shapes", "Group.001", "Geometry"), ("Position Source", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (896.59, 21.48), None, (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-129.57, -50.44), None, (("Compound", "Group Input", "Compound"), ("Geometry", "Group Input", "Geometry"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (29.92, -36.3), "Frame", (("Geometry", "Group", "Geometry"), )),
        }