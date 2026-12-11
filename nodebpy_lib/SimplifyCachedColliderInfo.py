from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ForEachTypedBundle import ForEachTypedBundle


class SimplifyCachedColliderInfo(CustomGeometryGroup):
    _name = "Simplify Cached Collider Info"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        world_1 = tree.outputs.bundle("World")

        with g.Frame("Delete points when the collider doens't deform"):
            closure_zone = g.ClosureZone()
            world_2 = closure_zone.inputs.bundle("World")
            item = closure_zone.inputs.bundle("Item")
            closure_zone.inputs.string("Path")
            world_3 = closure_zone.outputs.bundle("World")
            item_1 = closure_zone.outputs.bundle("Item")
            separate_bundle = g.SeparateBundle(item.output)
            deforming = separate_bundle.items.boolean("deforming")
            geometry = separate_bundle.items.geometry("geometry")
            remove_named_attribute = (deforming.output.switch.geometry(g.DeleteGeometry.point(geometry.output), g.DeleteGeometry.only_edges_faces(geometry.output)) >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="*")).props(width=170.0, warning_propagation="NONE")
            combine_bundle = g.CombineBundle()
            combine_bundle.items.geometry(remove_named_attribute, "geometry")
            world_2.output >> world_3.input
            combine_bundle.o.bundle >> item_1.input
            (
                ForEachTypedBundle(World=world, Type="Blender.Collider.Mesh", Closure=closure_zone.closure).props(width=160.0)
                >> world_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (30.0, -135.8), "Frame", ()),
            "Closure Output": ("NodeClosureOutput", (1130.0, -135.8), "Frame", (("Item", "Combine Bundle", "Bundle"), ("World", "Closure Input", "World"), )),
            "Combine Bundle": ("NodeCombineBundle", (950.0, -215.8), "Frame", (("geometry", "Remove Named Attribute", "Geometry"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (390.0, -215.8), "Frame", (("Geometry", "Separate Bundle.001", "geometry"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (390.0, -395.8), "Frame", (("Geometry", "Separate Bundle.001", "geometry"), )),
            "For Each Typed Bundle": ("GeometryNodeGroup", (1310.0, -35.8), "Frame", (("Closure", "Closure Output", "Closure"), ("World", "Group Input", "World"), )),
            "Frame": ("NodeFrame", (-270.0, 175.8), None, ()),
            "Group Input": ("NodeGroupInput", (860.0, 280.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1260.0, 140.0), None, (("World", "For Each Typed Bundle", "World"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (750.0, -215.8), "Frame", (("Geometry", "Switch", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (210.0, -215.8), "Frame", (("Bundle", "Closure Input", "Item"), )),
            "Switch": ("GeometryNodeSwitch", (570.0, -215.8), "Frame", (("False", "Delete Geometry", "Geometry"), ("Switch", "Separate Bundle.001", "deforming"), ("True", "Delete Geometry.001", "Geometry"), )),
        }