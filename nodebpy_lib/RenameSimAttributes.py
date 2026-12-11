from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ForEachSimGeometry import ForEachSimGeometry


class RenameSimAttributes(CustomGeometryGroup):
    _name = "Rename Sim Attributes"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        mode = tree.inputs.menu("Mode", "Single", optional_label=True)
        old = tree.inputs.string("Old", "", optional_label=True)
        new = tree.inputs.string("New", "", optional_label=True)
        world_1 = tree.outputs.bundle("World")

        closure_zone = g.ClosureZone()
        world_2 = closure_zone.inputs.bundle("World", structure_type="SINGLE")
        geometry = closure_zone.inputs.geometry("Geometry", structure_type="SINGLE")
        closure_zone.inputs.string("Path", structure_type="SINGLE")
        world_3 = closure_zone.outputs.bundle("World", structure_type="SINGLE")
        geometry_1 = closure_zone.outputs.geometry("Geometry", structure_type="SINGLE")
        world_2.output >> world_3.input
        (
            g.RenameAttribute(geometry=geometry.output, mode=mode, old=old, new=new, overwrite=True)
            >> geometry_1.input
        )
        (
            ForEachSimGeometry(World=world, Closure=closure_zone.closure).props(width=160.0)
            >> world_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (-540.0, -120.0), None, ()),
            "Closure Output": ("NodeClosureOutput", (-180.0, -120.0), None, (("Geometry", "Rename Attribute", "Geometry"), ("World", "Closure Input", "World"), )),
            "For Each Sim Geometry": ("GeometryNodeGroup", (0.0, 0.0), None, (("Closure", "Closure Output", "Closure"), ("World", "Group Input", "World"), )),
            "Group Input": ("NodeGroupInput", (-180.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (200.0, 0.0), None, (("World", "For Each Sim Geometry", "World"), )),
            "Rename Attribute": ("GeometryNodeRenameAttribute", (-360.0, -180.0), None, (("Geometry", "Closure Input", "Geometry"), ("Mode", "Group Input.001", "Mode"), ("New", "Group Input.001", "New"), ("Old", "Group Input.001", "Old"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-540.0, -260.0),
                "parent": None,
                "links": [
                    ("Mode", "Rename Attribute", "Mode"),
                    ("New", "Rename Attribute", "New"),
                    ("Old", "Rename Attribute", "Old"),
                ],
            },
        ]