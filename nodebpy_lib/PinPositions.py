from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PinPositions(CustomGeometryGroup):
    _name = "Pin Positions"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        selection = tree.inputs.boolean("Selection", True, hide_value=True, structure_type="FIELD")
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), structure_type="FIELD")
        compliance = tree.inputs.float("Compliance", 0.0, min_value=0.0, structure_type="FIELD")
        with tree.inputs.panel("Filter", default_closed=True):
            filter = tree.inputs.string("Filter", "", optional_label=True, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Debug", default_closed=True):
            error_threshold = tree.inputs.float("Error Threshold", 0.001, min_value=0.00001, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
            lambda_ = tree.inputs.string("Lambda", "", optional_label=True, structure_type="SINGLE", force_non_field=True)
        constraint = tree.outputs.bundle("Constraint")

        combine_bundle = g.CombineBundle()
        combine_bundle.items.string("Blender.Constraint.PinPosition", "Type")
        combine_bundle.items.string(filter, "filter")
        combine_bundle.items.boolean(selection, "selection")
        combine_bundle.items.vector(position, "position")
        combine_bundle.items.float(compliance, "compliance")
        combine_bundle.items.float(error_threshold, "error_threshold")
        combine_bundle.items.string(lambda_, "lambda_attribute")

        combine_bundle.o.bundle >> constraint

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle.004": ("NodeCombineBundle", (0.0, 0.0), None, (("compliance", "Group Input", "Compliance"), ("error_threshold", "Group Input", "Error Threshold"), ("filter", "Group Input", "Filter"), ("lambda_attribute", "Group Input", "Lambda"), ("position", "Group Input", "Position"), ("selection", "Group Input", "Selection"), )),
            "Group Input": ("NodeGroupInput", (-180.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (240.0, 0.0), None, (("Constraint", "Combine Bundle.004", "Bundle"), )),
        }