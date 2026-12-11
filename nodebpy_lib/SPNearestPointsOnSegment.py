from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern
from nodebpy_lib.SPNearestPointsOnLine import SPNearestPointsOnLine
from nodebpy_lib.SPNearestPointsOnSegmentNewton import SPNearestPointsOnSegmentNewton


class SPNearestPointsOnSegment(CustomGeometryGroup):
    _name = "SP - Nearest Points on Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        segment = tree.inputs.geometry("Segment")
        segment_info = tree.inputs.bundle("Segment Info")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -5, min_value=-10, max_value=16)
        initial_guess = tree.inputs.float("Initial Guess", 0.0)
        parameter = tree.outputs.float("Parameter")

        sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": segment, "Segment Info": segment_info}).props(width=355.66, mute=True)
        reroute = g.Reroute(input=segment).props(width=19.0)
        reroute_1 = g.Reroute(input=points).props(width=19.0)
        sp_nearest_points_on_line = SPNearestPointsOnLine(Points=reroute_1, **{"Line Segment": reroute, "Clamp Range": True}).props(width=260.0)
        sp_nearest_points_on_segment_newton = SPNearestPointsOnSegmentNewton(Points=reroute_1, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": initial_guess, "Segment CP": reroute, "Segment Info": segment_info}).props(width=260.0)
        with g.Frame():
            separate_bundle = g.SeparateBundle(segment_info)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle.items.float("Knot", structure_type="FIELD")
            separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            boolean_math = ((segment_type.output <= 1).props(hide=True) & g.Compare.integer.equal(point_count.output, 2).props(hide=True)).props(hide=True)
        split_to_instances = g.SplitToInstances.edge(sp_nurbs_segment_to_bezier_segments_intern.o.bezier_chain, group_id=sp_nurbs_segment_to_bezier_segments_intern.o.segment_index).props(mute=True)
        _convex_hull = g.ConvexHull(split_to_instances).props(mute=True)
        (
            boolean_math.switch.float(sp_nearest_points_on_segment_newton.o.parameter, sp_nearest_points_on_line)
            >> parameter
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (362.45, -76.84), "Frame.003", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Compare.003": ("FunctionNodeCompare", (197.61, -100.21), "Frame.003", (("A", "Separate Bundle.003", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (195.06, -60.39), "Frame.003", (("A", "Separate Bundle.003", "Segment Type"), )),
            "Convex Hull": ("GeometryNodeConvexHull", (97.79, 128.14), None, (("Geometry", "Split to Instances", "Instances"), )),
            "Frame.003": ("NodeFrame", (-555.35, -84.71), None, ()),
            "Group": ("GeometryNodeGroup", (-372.52, -312.87), None, (("Line Segment", "Reroute", "Output"), ("Points", "Reroute.013", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1027.72, -351.15), None, ()),
            "Group Output": ("NodeGroupOutput", (227.38, -308.34), None, (("Parameter", "Switch.003", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-369.33, -468.9), None, (("Initial Guess", "Group Input", "Initial Guess"), ("Iterations", "Group Input", "Iterations"), ("Points", "Reroute.013", "Output"), ("Segment CP", "Reroute", "Output"), ("Segment Info", "Group Input", "Segment Info"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.007": ("GeometryNodeGroup", (-585.69, 131.03), None, (("NURBS Segment", "Group Input", "Segment"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Reroute": ("NodeReroute", (-507.09, -478.38), None, (("Input", "Group Input", "Segment"), )),
            "Reroute.013": ("NodeReroute", (-482.06, -431.98), None, (("Input", "Group Input", "Points"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (30.35, -30.32), "Frame.003", (("Bundle", "Group Input", "Segment Info"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-106.45, 140.89), None, (("Geometry", "Group.007", "Bezier Chain"), ("Group ID", "Group.007", "Segment Index"), )),
            "Switch.003": ("GeometryNodeSwitch", (57.12, -330.14), None, (("False", "Group.003", "Parameter"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Group", "Parameter"), )),
        }