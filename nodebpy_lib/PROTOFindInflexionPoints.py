from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFindInflexionPoints import SPFindInflexionPoints
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOFindInflexionPoints(CustomGeometryGroup):
    _name = "PROTO find inflexion points"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.proto_find_inflexion_points", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        _distance_from_origin = tree.inputs.float("Distance from Origin", 0.5, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        mesh_line = g.MeshLine(32)
        math_1 = g.Index().o.index / (g.DomainSize(mesh_line).props(hide=True).o.point_count - 1).props(hide=True)
        curve_to_mesh = geometry >> g.MeshToCurve() >> g.CurveToMesh()
        sp_find_inflexion_points = SPFindInflexionPoints(Points=mesh_line, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": math_1}, CP=curve_to_mesh).props(width=283.83, warning_propagation="ERRORS")
        with g.Frame():
            _reroute = g.Reroute().props(label="Count - 3 solutions", width=19.0)
            reroute_1 = g.Reroute(input=sp_find_inflexion_points.o.parameter).props(width=19.0)
            with g.Frame("Clamped points"):
                boolean_math = (g.Compare.float.equal(reroute_1, 0.0, 0.0).props(hide=True).o.result | g.Compare.float.equal(reroute_1, 1.0, 0.0).props(hide=True)).props(hide=True)
            boolean_math_1 = g.Reroute(input=sp_find_inflexion_points.o.achieved_tolerance).props(width=19.0).o.output & (~boolean_math).props(hide=True)
            capture = g.CaptureAttribute.point(geometry=g.Reroute(input=sp_find_inflexion_points.o.points).props(width=19.0))
            parameter = capture.items.float(reroute_1, "Parameter")
            separate_geometry = (
                capture.o.geometry
                >> g.SeparateGeometry.point(selection=boolean_math_1)
            )
            integer_math = (g.DomainSize(separate_geometry.o.selection).props(hide=True).o.point_count - 1).props(hide=True)
            reroute_2 = g.Reroute(input=g.SampleIndex.point.float(separate_geometry.o.selection, parameter.output, g.Index()).o.value).props(width=19.0)
        sp_curve_meshing = SPCurveMeshing(Geometry=curve_to_mesh, Resolution=54, Combs=True, Scale=0.11000001, Compress=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh, "Fallback Resolution": 0}).props(width=210.0)
        separate_bundle = g.SeparateBundle(sp_segment_info)
        type = separate_bundle.items.integer("Type")
        point_count = separate_bundle.items.integer("Point Count")
        degree = separate_bundle.items.integer("Degree")
        separate_bundle.items.integer("Resolution")
        knot_support = separate_bundle.items.geometry("Knot Support")
        knot = separate_bundle.items.float("Knot")
        unique_knot = separate_bundle.items.float("Unique Knot")
        multiplicity = separate_bundle.items.integer("Multiplicity")
        compact_knot_length = separate_bundle.items.integer("Compact Knot Length")
        scaled_basis = separate_bundle.items.matrix("Scaled Basis")
        min_parameter = separate_bundle.items.float("Min Parameter")
        max_parameter = separate_bundle.items.float("Max Parameter")
        rational = separate_bundle.items.boolean("Rational")
        clamped = separate_bundle.items.boolean("Clamped")
        cyclic = separate_bundle.items.boolean("Cyclic")
        combine_bundle = g.CombineBundle()
        combine_bundle.items.integer(type.output, "Type")
        combine_bundle.items.integer(point_count.output, "Point Count")
        combine_bundle.items.integer(degree.output, "Degree")
        combine_bundle.items.integer(integer_math, "Resolution")
        combine_bundle.items.geometry(knot_support.output, "Knot Support")
        combine_bundle.items.float(knot.output, "Knot")
        combine_bundle.items.float(unique_knot.output, "Unique Knot")
        combine_bundle.items.integer(multiplicity.output, "Multiplicity")
        combine_bundle.items.integer(compact_knot_length.output, "Compact Knot Length")
        combine_bundle.items.matrix(scaled_basis.output, "Scaled Basis")
        combine_bundle.items.float(min_parameter.output, "Min Parameter")
        combine_bundle.items.float(max_parameter.output, "Max Parameter")
        combine_bundle.items.boolean(rational.output, "Rational")
        combine_bundle.items.boolean(clamped.output, "Clamped")
        combine_bundle.items.boolean(cyclic.output, "Cyclic")
        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": curve_to_mesh, "Use Custom Evaluation Points": True, "Custom Evaluation Points": reroute_2, "Segment Info": combine_bundle.o.bundle}).props(width=253.7)
        with g.Frame("Cannot use tolerence here"):
            merge_by_distance = sp_evaluate_segment >> g.MergeByDistance(distance=0.00001)
        mesh_to_points = (
            (g.DomainSize(curve_to_mesh).props(hide=True).o.point_count <= 3).switch.geometry(merge_by_distance)
            >> g.MeshToPoints(radius=0.02)
        )
        join_geometry = g.JoinGeometry((sp_curve_meshing, mesh_to_points))
        join_strings = g.JoinStrings((g.DomainSize(merge_by_distance).o.point_count.to_string(), g.String("Solutions found")), delimiter=" ")
        _warning = g.Warning.info(message=join_strings)

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (186.03, -67.42), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (596.47, -190.47), "Frame.002", (("Boolean", "Reroute.003", "Output"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (412.86, -286.67), "Frame.002", (("Boolean", "Boolean Math", "Boolean"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (99.93, -62.76), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Parameter", "Reroute.004", "Output"), )),
            "Combine Bundle": ("NodeCombineBundle", (1848.35, -503.37), None, (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Point Count", "Separate Bundle", "Point Count"), ("Rational", "Separate Bundle", "Rational"), ("Resolution", "Integer Math.002", "Value"), ("Scaled Basis", "Separate Bundle", "Scaled Basis"), ("Type", "Separate Bundle", "Type"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Compare": ("FunctionNodeCompare", (32.47, -45.04), "Frame", (("A", "Reroute.004", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.27, -90.23), "Frame", (("A", "Reroute.004", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (543.95, 247.27), None, (("A", "Domain Size.003", "Point Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-436.97, 1.34), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (2697.29, -556.81), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-74.89, -476.97), None, (("Geometry", "Mesh Line", "Mesh"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (155.2, 119.99), None, (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (923.64, -472.22), "Frame.002", (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame": ("NodeFrame", (67.02, -338.62), "Frame.002", ()),
            "Frame.001": ("NodeFrame", (2318.82, -362.73), None, ()),
            "Frame.002": ("NodeFrame", (672.04, 87.24), None, ()),
            "Group Input": ("NodeGroupInput", (-799.9, -75.35), None, ()),
            "Group Output": ("NodeGroupOutput", (3644.8, -5.23), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (322.38, -70.45), None, (("CP", "Curve to Mesh", "Mesh"), ("Initial Guess", "Math", "Value"), ("Iterations", "Group Input", "Iterations"), ("Points", "Mesh Line", "Mesh"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.012": ("GeometryNodeGroup", (2045.61, -209.09), None, (("Custom Evaluation Points", "Reroute.002", "Output"), ("Segment CP", "Curve to Mesh", "Mesh"), ("Segment Info", "Combine Bundle", "Bundle"), )),
            "Index": ("GeometryNodeInputIndex", (-86.4, -577.65), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (1080.16, -362.21), "Frame.002", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-67.37, -515.24), None, (("Value", "Domain Size.002", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (931.16, -510.48), "Frame.002", (("Value", "Domain Size.004", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3462.57, -1.81), None, (("Geometry", "Mesh to Points", "Points"), ("Geometry", "SP - Crop or Extend Curve.001", "Geometry"), )),
            "Join Strings": ("GeometryNodeStringJoin", (3382.9, -595.1), None, (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (89.6, -470.46), None, (("Value", "Index", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (30.37, -56.23), "Frame.001", (("Geometry", "Group.012", "Meshed"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-353.23, -347.28), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-636.5, -9.96), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (3137.74, -302.76), None, (("Mesh", "Switch", "Output"), )),
            "Reroute.001": ("NodeReroute", (615.93, -510.53), "Frame.002", ()),
            "Reroute.002": ("NodeReroute", (1261.76, -348.56), "Frame.002", (("Input", "Sample Index.004", "Value"), )),
            "Reroute.003": ("NodeReroute", (35.21, -229.46), "Frame.002", (("Input", "Group.003", "Achieved Tolerance"), )),
            "Reroute.004": ("NodeReroute", (39.55, -208.59), "Frame.002", (("Input", "Group.003", "Parameter"), )),
            "Reroute.005": ("NodeReroute", (40.57, -184.27), "Frame.002", (("Input", "Group.003", "Points"), )),
            "SP - Crop or Extend Curve.001": ("GeometryNodeGroup", (3097.71, 104.59), None, (("Geometry", "Curve to Mesh", "Mesh"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (368.21, -468.16), None, (("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1092.71, -142.51), "Frame.002", (("Geometry", "Separate Geometry", "Selection"), ("Index", "Index.004", "Index"), ("Value", "Capture Attribute", "Parameter"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1538.74, -520.54), None, (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (826.1, -49.94), "Frame.002", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "String": ("FunctionNodeInputString", (3118.73, -759.89), None, ()),
            "Switch": ("GeometryNodeSwitch", (2771.51, -110.64), None, (("False", "Merge by Distance", "Geometry"), ("Switch", "Compare.002", "Result"), )),
            "Value to String": ("FunctionNodeValueToString", (3031.99, -613.19), None, (("Value", "Domain Size", "Point Count"), )),
            "Warning": ("GeometryNodeWarning", (3677.83, -516.37), None, (("Message", "Join Strings", "String"), )),
        }