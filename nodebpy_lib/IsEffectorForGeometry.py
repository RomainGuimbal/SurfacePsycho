from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class IsEffectorForGeometry(CustomGeometryGroup):
    _name = "Is Effector for Geometry"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        effector = tree.inputs.bundle("Effector")
        _effector_path = tree.inputs.string("Effector Path", "", optional_label=True, structure_type="SINGLE", force_non_field=True)
        geometry = tree.inputs.geometry("Geometry")
        _geometry_path = tree.inputs.string("Geometry Path", "", optional_label=True, structure_type="SINGLE", force_non_field=True)
        affects_geometry = tree.outputs.boolean("Affects Geometry")

        separate_bundle = g.SeparateBundle(effector)
        filter = separate_bundle.items.string("filter")
        tag_filter = g.TagFilter(tag_filter=filter.output, tags=geometry.bundle().get.string("tags").props(warning_propagation="NONE"))

        tag_filter >> affects_geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Get Bundle Item": ("NodeGetBundleItem", (-320.0, -60.0), None, (("Bundle", "Get Geometry Bundle", "Bundle"), )),
            "Get Geometry Bundle": ("GeometryNodeGetGeometryBundle", (-520.0, -60.0), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-700.0, -60.0), None, ()),
            "Group Output": ("NodeGroupOutput", (40.0, 20.0), None, (("Affects Geometry", "Tag Filter", "Match"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-320.0, 80.0), None, (("Bundle", "Group Input.001", "Effector"), )),
            "Tag Filter": ("GeometryNodeTagFilter", (-140.0, 20.0), None, (("Tag Filter", "Separate Bundle", "filter"), ("Tags", "Get Bundle Item", "Item"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-500.0, 80.0),
                "parent": None,
                "links": [
                    ("Effector", "Separate Bundle", "Bundle"),
                ],
            },
        ]