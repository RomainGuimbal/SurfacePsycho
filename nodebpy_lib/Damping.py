from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Damping(CustomGeometryGroup):
    _name = "Damping"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 100}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        linear = tree.inputs.float("Linear", 2.0, min_value=0.0, structure_type="FIELD")
        angular = tree.inputs.float("Angular", 2.0, min_value=0.0, structure_type="FIELD")
        with tree.inputs.panel("Filter", default_closed=True):
            filter = tree.inputs.string("Filter", "", structure_type="SINGLE", force_non_field=True)
        damping = tree.outputs.bundle("Damping")

        combine_bundle = g.CombineBundle()
        combine_bundle.items.string("Blender.Damping", "Type")
        combine_bundle.items.string(filter, "filter")
        combine_bundle.items.float(linear, "linear_damping")
        combine_bundle.items.float(angular, "angular_damping")

        combine_bundle.o.bundle >> damping

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle.006": ("NodeCombineBundle", (0.0, 0.0), None, (("angular_damping", "Group Input", "Angular"), ("filter", "Group Input", "Filter"), ("linear_damping", "Group Input", "Linear"), )),
            "Group Input": ("NodeGroupInput", (-180.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (180.0, 0.0), None, (("Damping", "Combine Bundle.006", "Bundle"), )),
        }