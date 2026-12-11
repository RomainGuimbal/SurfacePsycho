from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPRealizeNURBSSegmentInfo(CustomGeometryGroup):
    _name = "SP - Realize NURBS Segment Info"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment = tree.inputs.geometry("Segment")
        segment_info = tree.inputs.bundle("Segment Info")
        segment_1 = tree.outputs.geometry("Segment")

        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        (
            SPStoreSegmentKnot(**{"Segment CP": segment, "Knot support": knot_support.output, "Unique Knot": unique_knot.output}, Multiplicity=multiplicity.output).props(width=180.0)
            >> g.StoreNamedAttribute.point.integer(name="Degree", value=g.Compare.integer.equal(g.Index(), 0).o.result.switch.integer(true=degree.output))
            >> segment_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (134.79, -8.98), None, (("A", "Index", "Index"), )),
            "Group Input": ("NodeGroupInput", (-575.85, 9.09), None, ()),
            "Group Output": ("NodeGroupOutput", (1079.68, -87.82), None, (("Segment", "Store Named Attribute", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-32.33, -44.84), None, ()),
            "SP - Segment Iterator.001": ("GeometryNodeGroup", (32.2, 240.44), None, (("Knot support", "Separate Bundle", "Knot Support"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Segment CP", "Group Input", "Segment"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-254.92, -9.01), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (598.13, 12.92), None, (("Geometry", "SP - Segment Iterator.001", "Segment CP"), ("Value", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (301.89, -159.33), None, (("Switch", "Compare", "Result"), ("True", "Separate Bundle", "Degree"), )),
        }