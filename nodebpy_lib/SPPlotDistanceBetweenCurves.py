from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPG0Graph import SPG0Graph
from nodebpy_lib.SPGraphStatistics import SPGraphStatistics
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPNearestPointsOnSegment import SPNearestPointsOnSegment
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom


class SPPlotDistanceBetweenCurves(CustomGeometryGroup):
    _name = "SP - Plot Distance Between Curves"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_distance_between_curves", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_curve = tree.inputs.object("Target Curve")
        target_distance = tree.inputs.float("Target distance", 0.1, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0)
        statistic_graph = tree.inputs.boolean("Statistic Graph", True)
        graph_range = tree.inputs.float("Graph Range", 0.02, min_value=0.0, subtype="DISTANCE")
        color_per_sign = tree.inputs.boolean("Color per Sign", True)
        with tree.inputs.panel("Refine", description="If disabled, it just samples the mesh", default_closed=True):
            refine = tree.inputs.boolean("Refine", False, is_panel_toggle=True)
            segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
            tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=target_curve, transform_space="RELATIVE")
        separate_components = g.SeparateComponents(object_info.o.geometry).props(width=140.0, hide_outputs=["Curve", "Grease Pencil", "Point Cloud", "Volume", "Instances"])
        with g.Frame():
            reroute = g.Reroute(input=geometry).props(width=19.0)
            with g.Frame("Initial guess from mesh"):
                reroute_1 = g.Reroute(input=separate_components.o.mesh).props(width=19.0)
                domain_size = g.DomainSize(reroute_1).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                reroute_2 = g.Reroute(input=g.SampleNearest.point(reroute_1).o.index / (domain_size.o.point_count - 1)).props(label="Param", width=19.0)
                sample_index = g.SampleIndex.point.float(reroute, reroute_2, g.Index()).props(hide=True)
            reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_3).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=SPRebuildContourControlGeom(**{"Target meshed Curve": reroute_1}).props(width=401.76), Segment=segment).props(width=401.76)
            sp_nearest_points_on_segment = SPNearestPointsOnSegment(Points=reroute_3, Segment=sp_isolate_segment_from_flat_list.o.segment, **{"Segment Info": sp_isolate_segment_from_flat_list.o.segment_info, "Tolerence Exponent": g.Reroute(input=tolerence_exponent).props(width=19.0), "Initial Guess": sample_index}).props(width=283.83)
            separate_bundle = g.SeparateBundle(sp_isolate_segment_from_flat_list.o.segment_info)
            type = separate_bundle.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            knot = separate_bundle.items.float("Knot", structure_type="FIELD")
            unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            combine_bundle = g.CombineBundle()
            combine_bundle.items.string(type.output, "Type", structure_type="SINGLE")
            combine_bundle.items.integer(segment_type.output, "Segment Type", structure_type="SINGLE")
            combine_bundle.items.integer(point_count.output, "Point Count", structure_type="SINGLE")
            combine_bundle.items.integer(degree.output, "Degree", structure_type="SINGLE")
            combine_bundle.items.integer(domain_size_1.o.point_count - 1, "Resolution", structure_type="SINGLE")
            combine_bundle.items.geometry(knot_support.output, "Knot Support", structure_type="SINGLE")
            combine_bundle.items.float(knot.output, "Knot", structure_type="FIELD")
            combine_bundle.items.float(unique_knot.output, "Unique Knot", structure_type="FIELD")
            combine_bundle.items.integer(multiplicity.output, "Multiplicity", structure_type="FIELD")
            combine_bundle.items.integer(compact_knot_length.output, "Compact Knot Length", structure_type="SINGLE")
            combine_bundle.items.matrix(scaled_basis.output, "Scaled Basis", structure_type="SINGLE")
            combine_bundle.items.float(min_parameter.output, "Min Parameter", structure_type="SINGLE")
            combine_bundle.items.float(max_parameter.output, "Max Parameter", structure_type="SINGLE")
            combine_bundle.items.boolean(rational.output, "Rational", structure_type="SINGLE")
            combine_bundle.items.boolean(clamped.output, "Clamped", structure_type="SINGLE")
            combine_bundle.items.boolean(cyclic.output, "Cyclic", structure_type="SINGLE")
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_isolate_segment_from_flat_list.o.segment, "Use Custom Evaluation Points": True, "Custom Evaluation Points": sp_nearest_points_on_segment, "Segment Info": combine_bundle.o.bundle}).props(width=210.0)
        sp_g0_graph = SPG0Graph(**{"Mesh 1": geometry, "Mesh 2": refine.switch.geometry(separate_components.o.mesh, sp_evaluate_segment), "Target Distance": target_distance}, Scale=scale, **{"Color per Sign": color_per_sign}).props(width=176.15)
        with g.Frame():
            sp_graph_statistics = SPGraphStatistics(Geometry=sp_g0_graph.o.att_support, Attribute=sp_g0_graph.o.distance, Range=graph_range).props(width=160.0)
            set_geometry_name = (
                statistic_graph.switch.geometry(true=sp_graph_statistics).props(hide=True)
                >> g.SetGeometryName(name="Statistic Graph")
            )
        geometry_to_instance = g.GeometryToInstance(sp_g0_graph.o.combs, set_geometry_name)
        with g.Frame("skip"):
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
            switch = compare.o.result.switch.geometry(geometry_to_instance)
        join_geometry = g.JoinGeometry((geometry, switch))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (1729.31, -295.46), "Frame", (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Point Count", "Separate Bundle", "Point Count"), ("Rational", "Separate Bundle", "Rational"), ("Resolution", "Integer Math.001", "Value"), ("Scaled Basis", "Separate Bundle", "Scaled Basis"), ("Segment Type", "Separate Bundle", "Segment Type"), ("Type", "Separate Bundle", "Type"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Compare.001": ("FunctionNodeCompare", (30.31, -204.81), "Frame.004", (("A", "Object Info", "Scale"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1473.95, -100.96), "Frame", (("Geometry", "Reroute.002", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (107.9, -196.32), "Frame.002", (("Geometry", "Reroute.003", "Output"), )),
            "Frame": ("NodeFrame", (1122.25, -531.0), None, ()),
            "Frame.001": ("NodeFrame", (4038.88, -165.12), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -305.96), "Frame", ()),
            "Frame.004": ("NodeFrame", (4549.76, -95.26), None, ()),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (4536.66, 76.77), None, (("Geometry", "Group.001", "Combs"), ("Geometry", "Set Geometry Name.001", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (30.41, -58.79), "Frame.001", (("Attribute", "Group.001", "Distance"), ("Geometry", "Group.001", "Att Support"), ("Range", "Group Input", "Graph Range"), )),
            "Group Input": ("NodeGroupInput", (450.15, 6.17), None, ()),
            "Group Output": ("NodeGroupOutput", (5235.73, -60.8), None, (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (3722.26, 99.62), None, (("Color per Sign", "Group Input", "Color per Sign"), ("Mesh 1", "Group Input", "Geometry"), ("Mesh 2", "Switch.003", "Output"), ("Scale", "Group Input", "Scale"), ("Target Distance", "Group Input", "Target distance"), )),
            "Group.002": ("GeometryNodeGroup", (61.42, -754.64), "Frame", (("Target meshed Curve", "Reroute.003", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (1121.32, -183.99), "Frame", (("Initial Guess", "Sample Index.002", "Value"), ("Points", "Reroute.002", "Output"), ("Segment", "Group.006", "Segment"), ("Segment Info", "Group.006", "Segment Info"), ("Tolerence Exponent", "Reroute.001", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1919.96, -29.95), "Frame", (("Custom Evaluation Points", "Group.004", "Parameter"), ("Segment CP", "Group.006", "Segment"), ("Segment Info", "Combine Bundle", "Bundle"), )),
            "Group.006": ("GeometryNodeGroup", (513.96, -744.69), "Frame", (("Segment", "Group Input", "Segment"), ("Wires", "Group.002", "Prepared Wires"), )),
            "Index.002": ("GeometryNodeInputIndex", (457.48, -234.1), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (272.08, -188.01), "Frame.002", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1473.79, -135.72), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (5048.13, -59.35), None, (("Geometry", "Group Input", "Geometry"), ("Geometry", "Switch.002", "Output"), )),
            "Math.002": ("ShaderNodeMath", (438.02, -38.57), "Frame.002", (("Value", "Sample Nearest.001", "Index"), ("Value#1", "Integer Math", "Value"), )),
            "Object Info": ("GeometryNodeObjectInfo", (736.39, -335.82), None, (("Object", "Group Input", "Target Curve"), )),
            "Reroute": ("NodeReroute", (620.47, -154.44), "Frame", (("Input", "Group Input", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (818.29, -132.79), "Frame", (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.002": ("NodeReroute", (909.54, -158.66), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (35.21, -195.88), "Frame.002", (("Input", "Separate Components.001", "Mesh"), )),
            "Reroute.007": ("NodeReroute", (610.59, -75.95), "Frame.002", (("Input", "Math.002", "Value"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (654.46, -251.52), "Frame.002", (("Geometry", "Reroute", "Output"), ("Index", "Index.002", "Index"), ("Value", "Reroute.007", "Output"), )),
            "Sample Nearest.001": ("GeometryNodeSampleNearest", (139.06, -36.05), "Frame.002", (("Geometry", "Reroute.003", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1476.31, -310.96), "Frame", (("Bundle", "Group.006", "Segment Info"), )),
            "Separate Components.001": ("GeometryNodeSeparateComponents", (950.91, -338.46), None, (("Geometry", "Object Info", "Geometry"), )),
            "Set Geometry Name.001": ("GeometryNodeSetGeometryName", (246.36, -94.7), "Frame.001", (("Geometry", "Switch.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (250.56, -39.22), "Frame.001", (("Switch", "Group Input", "Statistic Graph"), ("True", "Group", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (256.37, -35.99), "Frame.004", (("False", "Geometry to Instance.001", "Instances"), ("Switch", "Compare.001", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (3492.63, -267.46), None, (("False", "Separate Components.001", "Mesh"), ("Switch", "Group Input", "Refine"), ("True", "Group.005", "Meshed"), )),
        }