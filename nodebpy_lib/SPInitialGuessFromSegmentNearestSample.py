from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment


class SPInitialGuessFromSegmentNearestSample(CustomGeometryGroup):
    _name = "SP - Initial Guess from Segment Nearest Sample"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 290}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment = tree.inputs.geometry("Segment")
        segment_info = tree.inputs.bundle("Segment Info")
        initial_guess = tree.outputs.float("Initial Guess")

        sample_nearest = (
            SPEvaluateSegment(**{"Segment CP": segment, "Segment Info": segment_info}).props(width=253.7)
            >> g.SampleNearest.point()
        )
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        (
            (sample_nearest.o.index / 16.0).map_range(to_min=min_parameter.output, to_max=max_parameter.output, clamp=False)
            >> initial_guess
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-552.17, -105.74), None, ()),
            "Group Output": ("NodeGroupOutput", (579.24, 0.0), None, (("Initial Guess", "Map Range", "Result"), )),
            "Group.014": ("GeometryNodeGroup", (-288.51, 104.44), None, (("Segment CP", "Group Input", "Segment"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Map Range": ("ShaderNodeMapRange", (349.28, 46.76), None, (("To Max", "Separate Bundle", "Max Parameter"), ("To Min", "Separate Bundle", "Min Parameter"), ("Value", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (185.51, 46.17), None, (("Value", "Sample Nearest.001", "Index"), )),
            "Sample Nearest.001": ("GeometryNodeSampleNearest", (19.87, 44.94), None, (("Geometry", "Group.014", "Meshed"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-290.04, -134.18), None, (("Bundle", "Group Input", "Segment Info"), )),
        }