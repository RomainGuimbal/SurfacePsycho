from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveTorsionFromDerivatives import SPCurveTorsionFromDerivatives
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFindInflexionCurvatureMaxima import SPFindInflexionCurvatureMaxima
from nodebpy_lib.SPFindInflexionPoints import SPFindInflexionPoints
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPSegmentIndexFlatList import SPSegmentIndexFlatList
from nodebpy_lib.utils.attribute_utils.SPSetSegmentResolution import SPSetSegmentResolution
from nodebpy_lib.utils.math_utils.SPCurveNormalFromDerivatives import SPCurveNormalFromDerivatives


class SPCurveAnalysis(CustomGeometryGroup):
    _name = "SP - Curve Analysis"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 180, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        plot = tree.inputs.menu("Plot", "Torsion", optional_label=True, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.019999953, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        absolute = tree.inputs.boolean("Absolute", True, structure_type="SINGLE", force_non_field=True)
        align_to_normal = tree.inputs.boolean("Align to Normal", False, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 24, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -4, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        samples = tree.inputs.integer("Samples", 32, description="Number of vertices on the line", min_value=1, max_value=10000)
        geometry_1 = tree.outputs.geometry("Geometry")

        get_geometry_component = g.GetGeometryComponent(geometry=geometry, remove=False)
        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": get_geometry_component.o.component}).props(width=295.62)
        sp_segment_index_flat_list = SPSegmentIndexFlatList(Wires=sp_rebuild_contour_control_geom).props(width=231.87)
        with g.Frame():
            domain_size = g.DomainSize(get_geometry_component.o.component).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = g.IntegerMath.divide(domain_size.o.point_count, sp_segment_index_flat_list.o.total_segment_count)
            integer_math_1 = integer_math.o.value - 1
            math_1 = g.Index().o.index / integer_math_1
        points = g.Points(count=sp_segment_index_flat_list.o.total_segment_count, radius=0.0).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        node = for_each.generated_items.float(name="τ")
        normal = for_each.generated_items.vector(name="Normal")
        output = for_each.generated_items.geometry(name="Output")
        for_each.generated_items.geometry(name="Points")
        with g.Frame():
            index = g.Index()
            reroute = g.Reroute(input=integer_math_1).props(width=19.0)
            boolean_math = ((index <= (reroute.o.output * (for_each.index + 1).props(hide=True)).props(hide=True)) & (index >= (reroute.o.output * for_each.index).props(hide=True))).props(hide=True)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=for_each.index).props(width=295.62)
        reroute_1 = g.Reroute(input=get_geometry_component.o.component).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_isolate_segment_from_flat_list.o.segment_info).props(width=19.0)
        reroute_3 = g.Reroute(input=sp_isolate_segment_from_flat_list.o.segment).props(width=19.0)
        reroute_4 = g.Reroute(input=g.Reroute(input=scale).props(width=19.0).o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=align_to_normal).props(width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=absolute).props(width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=g.MenuSwitch.integer(plot, {"Torsion": 0, "Curvature Extrema": 1, "Inflexion": 2}).o.output).props(width=19.0)
        with g.Frame():
            _comment = g.Comment("Curvature maxima also finds the inflexion points since curvature = 0 at inflexion points. No idea if one converges faster.")
            with g.Frame():
                reroute_8 = g.Reroute(input=samples).props(width=19.0)
                math_2 = g.Math.divide((g.Index().props(hide=True).o.index + 1).props(hide=True), (reroute_8.o.output + 1).props(hide=True), use_clamp=True)
                points_to_vertices = g.PointsToVertices(g.Points(count=reroute_8, radius=0.0).props(hide=True))
            reroute_9 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            sp_find_inflexion_curvature_maxima = SPFindInflexionCurvatureMaxima(Points=points_to_vertices, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": math_2}, CP=reroute_10, **{"Segment Info": reroute_9}).props(width=240.0)
            sp_find_inflexion_points = SPFindInflexionPoints(Points=points_to_vertices, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": math_2}, CP=reroute_10, **{"Segment Info": reroute_9}).props(width=180.0)
            reroute_11 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            index_switch = g.IndexSwitch.float(reroute_11, (0.0, sp_find_inflexion_curvature_maxima.o.parameter, sp_find_inflexion_points.o.parameter))
            index_switch_1 = g.IndexSwitch.boolean(reroute_11, (False, sp_find_inflexion_curvature_maxima.o.achieved_tolerance, sp_find_inflexion_points.o.achieved_tolerance))
            index_switch_2 = g.IndexSwitch.geometry(reroute_11, (None, sp_find_inflexion_curvature_maxima, sp_find_inflexion_points))
            with g.Frame():
                reroute_12 = g.Reroute(input=index_switch.o.output).props(width=19.0)
                capture = g.CaptureAttribute.point(geometry=index_switch_2)
                parameter = capture.items.float(reroute_12, "Parameter")
                with g.Frame("Clamped points"):
                    reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
                    boolean_math_1 = (g.Compare.float.equal(reroute_13, 0.0, 0.0).props(width=100.0, hide=True).o.result | g.Compare.float.equal(reroute_13, 1.0, 0.0).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                boolean_math_2 = (~g.BooleanMath.subtract(index_switch_1, boolean_math_1).props(hide=True).o.boolean).props(hide=True)
                delete_geometry = (
                    capture.o.geometry
                    >> g.DeleteGeometry.point(selection=boolean_math_2)
                )
                sp_set_segment_resolution = SPSetSegmentResolution(**{"Segment Info": reroute_9}, Resolution=(g.DomainSize(delete_geometry).props(hide=True).o.point_count - 1).props(hide=True)).props(width=200.0)
                sample_index = g.SampleIndex.point.float(delete_geometry, parameter.output, g.Index().props(width=100.0, hide=True)).props(width=111.16, hide=True)
                mesh_to_points = (
                    SPEvaluateSegment(**{"Segment CP": reroute_10, "Use Custom Evaluation Points": True, "Custom Evaluation Points": sample_index, "Segment Info": sp_set_segment_resolution}).props(width=236.95)
                    >> g.MeshToPoints(radius=0.02)
                )
            with g.Frame("Skip constant curvature"):
                separate_bundle = g.SeparateBundle(reroute_9)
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
                with g.Frame("Lines"):
                    boolean_math_3 = g.Compare.integer.equal(segment_type.output, 0).o.result & g.Compare.integer.equal(point_count.output, 2)
                with g.Frame("Circles"):
                    boolean_math_4 = g.Compare.integer.equal(segment_type.output, 2).o.result | g.Compare.integer.equal(segment_type.output, 3)
                boolean_math_5 = boolean_math_3 | boolean_math_4
            switch = boolean_math_5.switch.geometry(mesh_to_points)
        reroute_14 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        with g.Frame():
            sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": reroute_3, "Parameter Support": reroute_1}, Parameter=math_1, **{"Segment Info": reroute_2}).props(width=180.0)
            sp_curve_torsion_from_derivatives = SPCurveTorsionFromDerivatives(Velocity=sp_segment_derivatives.o.velocity, Acceleration=sp_segment_derivatives.o.acceleration, Jerk=sp_segment_derivatives.o.jerk).props(width=295.62)
            sp_curve_normal_from_derivatives = SPCurveNormalFromDerivatives(Velocity=sp_segment_derivatives.o.velocity, Acceleration=sp_segment_derivatives.o.acceleration).props(width=295.62)
        g.SeparateGeometry.point(reroute_1, boolean_math) >> geometry_2.input
        sp_curve_torsion_from_derivatives >> node.input
        sp_curve_normal_from_derivatives >> normal.input
        switch >> output.input
        with g.Frame("Tension"):
            reroute_15 = g.Reroute(input=geometry_2.output).props(width=19.0)
            switch_1 = reroute_6.o.output.switch.float(node.output, abs(node.output).props(hide=True)).props(hide=True)
            math_3 = switch_1 * reroute_4
            switch_2 = reroute_5.o.output.switch.vector(g.Vector((0.0, 0.0, 1.0)), normal.output)
            instance_on_points = g.InstanceOnPoints(points=reroute_15, instance=g.CurveLine().props(hide=True), rotation=g.AlignRotationToVector(vector=switch_2), scale=math_3)
            set_spline_type = (
                g.SetPosition(geometry=reroute_15, offset=switch_2 * math_3)
                >> g.MeshToCurve()
                >> g.SetSplineType.catmull_rom()
            )
            join_geometry = g.JoinGeometry((set_spline_type, instance_on_points))
        reroute_16 = g.Reroute(input=output.output).props(width=19.0)
        geometry_to_instance = g.GeometryToInstance(g.IndexSwitch.geometry(reroute_14, (join_geometry, reroute_16, reroute_16)))
        join_geometry_1 = g.JoinGeometry((get_geometry_component.o.geometry, geometry_to_instance))
        _warning = g.Warning.warning(g.Compare.integer.equal(reroute_14, 1), "Experimental. Known for missing some").props(width=275.33)

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (758.03, -316.49), "Frame.001", (("Vector", "Switch", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (432.99, -102.36), "Frame.002", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (195.87, -60.65), "Frame.003", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (314.35, -56.96), "Frame.008", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (787.48, -247.05), "Frame.006", (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Boolean Math.006", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (384.06, -34.4), "Frame.010", (("Boolean", "Index Switch.002", "Output"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (384.06, -71.26), "Frame.010", (("Boolean", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (208.96, -88.39), "Frame.007", (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (221.49, -291.69), "Frame.010", (("Geometry", "Index Switch.003", "Output"), ("Parameter", "Reroute.017", "Output"), )),
            "Comment": ("NodeComment", (417.6, -570.09), "Frame.004", ()),
            "Compare": ("FunctionNodeCompare", (273.18, -29.93), "Frame.002", (("A", "Index.001", "Index"), ("B", "Integer Math.002", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (272.26, -188.26), "Frame.002", (("A", "Index.001", "Index"), ("B", "Integer Math.004", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (77.27, -45.21), "Frame.003", (("A", "Reroute.018", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (75.73, -91.96), "Frame.003", (("A", "Reroute.018", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (4648.7, 1153.91), None, (("A", "Reroute.007", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (30.36, -35.85), "Frame.008", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.006": ("FunctionNodeCompare", (31.67, -183.14), "Frame.008", (("A", "Separate Bundle", "Point Count"), )),
            "Compare.007": ("FunctionNodeCompare", (30.04, -184.11), "Frame.007", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.008": ("FunctionNodeCompare", (32.25, -36.08), "Frame.007", (("A", "Separate Bundle", "Segment Type"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (763.49, -265.52), "Frame.001", ()),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (414.61, -262.84), "Frame.010", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Boolean Math.005", "Boolean"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (29.99, -146.58), "Frame.005", (("Geometry", "Get Geometry Component", "Component"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (626.28, -454.5), "Frame.010", (("Geometry", "Delete Geometry", "Geometry"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-1440.15, 487.34), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2772.61, 808.65), None, (("Geometry", "Separate Geometry", "Selection"), ("Normal", "Group.017", "Normal"), ("Output", "Switch.002", "Output"), ("τ", "Group.015", "τ"), )),
            "Frame": ("NodeFrame", (276.35, 436.24), None, ()),
            "Frame.001": ("NodeFrame", (3253.76, 496.09), None, ()),
            "Frame.002": ("NodeFrame", (-1095.48, 384.35), None, ()),
            "Frame.003": ("NodeFrame", (30.18, -55.82), "Frame.010", ()),
            "Frame.004": ("NodeFrame", (-369.02, 52.41), None, ()),
            "Frame.005": ("NodeFrame", (-1852.41, -10.06), None, ()),
            "Frame.006": ("NodeFrame", (1485.02, -646.87), "Frame.004", ()),
            "Frame.007": ("NodeFrame", (321.88, -399.74), "Frame.006", ()),
            "Frame.008": ("NodeFrame", (259.41, -36.04), "Frame.006", ()),
            "Frame.009": ("NodeFrame", (30.18, -153.0), "Frame.004", ()),
            "Frame.010": ("NodeFrame", (1363.71, -63.21), "Frame.004", ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (4935.35, 669.33), None, (("Geometry", "Index Switch", "Output"), )),
            "Get Geometry Component": ("GeometryNodeGetGeometryComponent", (-2706.33, 730.48), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (-2002.3, 349.69), None, (("Wires", "Group.014", "Prepared Wires"), )),
            "Group Input": ("NodeGroupInput", (-3201.66, 646.0), None, ()),
            "Group Output": ("NodeGroupOutput", (5414.96, 797.89), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (802.07, -375.23), "Frame.010", (("Resolution", "Integer Math.005", "Value"), ("Segment Info", "Reroute.009", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (1048.36, -137.62), "Frame.010", (("Custom Evaluation Points", "Sample Index.004", "Value"), ("Segment CP", "Reroute.013", "Output"), ("Segment Info", "Group.001", "Bundle"), )),
            "Group.014": ("GeometryNodeGroup", (-2443.96, 542.76), None, (("Target meshed Curve", "Get Geometry Component", "Component"), )),
            "Group.015": ("GeometryNodeGroup", (253.12, -30.08), "Frame", (("Acceleration", "SP - Segment Derivatives", "Acceleration"), ("Jerk", "SP - Segment Derivatives", "Jerk"), ("Velocity", "SP - Segment Derivatives", "Velocity"), )),
            "Group.016": ("GeometryNodeGroup", (-977.06, 642.51), None, (("Segment", "For Each Geometry Element Input", "Index"), ("Wires", "Group.014", "Prepared Wires"), )),
            "Group.017": ("GeometryNodeGroup", (256.33, -203.76), "Frame", (("Acceleration", "SP - Segment Derivatives", "Acceleration"), ("Velocity", "SP - Segment Derivatives", "Velocity"), )),
            "Group.418": ("GeometryNodeGroup", (667.71, -30.31), "Frame.004", (("CP", "Reroute.013", "Output"), ("Initial Guess", "Math.003", "Value"), ("Iterations", "Group Input", "Iterations"), ("Points", "Points to Vertices", "Mesh"), ("Segment Info", "Reroute.009", "Output"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.419": ("GeometryNodeGroup", (699.44, -404.41), "Frame.004", (("CP", "Reroute.013", "Output"), ("Initial Guess", "Math.003", "Value"), ("Iterations", "Group Input", "Iterations"), ("Points", "Points to Vertices", "Mesh"), ("Segment Info", "Reroute.009", "Output"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Index": ("GeometryNodeInputIndex", (401.62, -30.32), "Frame.005", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (4756.99, 736.53), None, (("0", "Join Geometry.001", "Geometry"), ("1", "Reroute.011", "Output"), ("2", "Reroute.011", "Output"), ("Index", "Reroute.007", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1165.39, -327.43), "Frame.004", (("1", "Group.418", "Parameter"), ("2", "Group.419", "Parameter"), ("Index", "Reroute.020", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (1167.69, -531.81), "Frame.004", (("1", "Group.418", "Achieved Tolerance"), ("2", "Group.419", "Achieved Tolerance"), ("Index", "Reroute.020", "Output"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (1156.66, -132.99), "Frame.004", (("1", "Group.418", "Points"), ("2", "Group.419", "Points"), ("Index", "Reroute.020", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (80.09, -194.16), "Frame.002", ()),
            "Index.002": ("GeometryNodeInputIndex", (101.83, -201.36), "Frame.009", ()),
            "Index.004": ("GeometryNodeInputIndex", (456.6, -407.73), "Frame.010", ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (953.03, -171.76), "Frame.001", (("Instance", "Curve Line", "Curve"), ("Points", "Reroute.002", "Output"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Math.001", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (207.51, -124.87), "Frame.005", (("Value", "Domain Size", "Point Count"), ("Value#1", "Group", "Total Segment Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (406.61, -138.32), "Frame.005", (("Value", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (83.61, -156.31), "Frame.002", (("Value", "Reroute", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (81.49, -116.83), "Frame.002", (("Value", "For Each Geometry Element Input", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (84.53, -258.56), "Frame.002", (("Value", "Reroute", "Output"), ("Value#1", "For Each Geometry Element Input", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (626.64, -500.46), "Frame.010", (("Value", "Domain Size.004", "Point Count"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (103.04, -245.45), "Frame.009", (("Value", "Index.002", "Index"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (104.22, -280.25), "Frame.009", (("Value", "Reroute.001", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5184.37, 791.25), None, (("Geometry", "Geometry to Instance", "Instances"), ("Geometry", "Get Geometry Component", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1116.04, -112.43), "Frame.001", (("Geometry", "Instance on Points", "Instances"), ("Geometry", "Set Spline Type", "Curve"), )),
            "Math": ("ShaderNodeMath", (598.5, -36.8), "Frame.005", (("Value", "Index", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (264.17, -96.88), "Frame.001", (("Value", "Switch.001", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.002": ("ShaderNodeMath", (34.85, -176.07), "Frame.001", (("Value", "For Each Geometry Element Output", "τ"), )),
            "Math.003": ("ShaderNodeMath", (272.69, -160.03), "Frame.009", (("Value", "Integer Math.006", "Value"), ("Value#1", "Integer Math.007", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-2813.62, 1104.6), None, (("Menu", "Group Input", "Plot"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (779.03, -36.22), "Frame.001", (("Mesh", "Set Position", "Geometry"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (1311.48, -130.97), "Frame.010", (("Mesh", "Group.012", "Meshed"), )),
            "Points": ("GeometryNodePoints", (-1695.01, 173.52), None, (("Count", "Group", "Total Segment Count"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (282.03, -30.22), "Frame.009", (("Points", "Points.001", "Points"), )),
            "Points.001": ("GeometryNodePoints", (97.15, -73.4), "Frame.009", (("Count", "Reroute.001", "Output"), )),
            "Reroute": ("NodeReroute", (35.21, -155.87), "Frame.002", (("Input", "Integer Math.001", "Value"), )),
            "Reroute.001": ("NodeReroute", (35.21, -197.7), "Frame.009", (("Input", "Group Input", "Samples"), )),
            "Reroute.002": ("NodeReroute", (507.45, -106.03), "Frame.001", (("Input", "For Each Geometry Element Output", "Geometry#1"), )),
            "Reroute.003": ("NodeReroute", (3052.2, 952.13), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.004": ("NodeReroute", (-458.73, 684.41), None, (("Input", "Get Geometry Component", "Component"), )),
            "Reroute.005": ("NodeReroute", (30.0, 70.11), None, (("Input", "Group.016", "Segment Info"), )),
            "Reroute.006": ("NodeReroute", (3085.93, 987.75), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.007": ("NodeReroute", (4498.86, 1063.35), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.008": ("NodeReroute", (3069.98, 970.6), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.009": ("NodeReroute", (602.09, -358.49), "Frame.004", (("Input", "Reroute.005", "Output"), )),
            "Reroute.010": ("NodeReroute", (40.62, 93.82), None, (("Input", "Group.016", "Segment"), )),
            "Reroute.011": ("NodeReroute", (4605.65, 614.66), None, (("Input", "For Each Geometry Element Output", "Output"), )),
            "Reroute.012": ("NodeReroute", (-2486.34, 998.25), None, (("Input", "Group Input", "Scale"), )),
            "Reroute.013": ("NodeReroute", (601.58, -334.33), "Frame.004", (("Input", "Reroute.010", "Output"), )),
            "Reroute.014": ("NodeReroute", (-2473.6, 951.67), None, (("Input", "Group Input", "Align to Normal"), )),
            "Reroute.015": ("NodeReroute", (-2482.04, 974.59), None, (("Input", "Group Input", "Absolute"), )),
            "Reroute.016": ("NodeReroute", (405.72, 1066.24), None, (("Input", "Menu Switch", "Output"), )),
            "Reroute.017": ("NodeReroute", (51.87, -340.72), "Frame.010", (("Input", "Index Switch.001", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -57.42), "Frame.003", (("Input", "Reroute.017", "Output"), )),
            "Reroute.020": ("NodeReroute", (1072.72, -113.98), "Frame.004", (("Input", "Reroute.016", "Output"), )),
            "SP - Segment Derivatives": ("GeometryNodeGroup", (30.23, -42.23), "Frame", (("Control Geom", "Reroute.010", "Output"), ("Parameter", "Math", "Value"), ("Parameter Support", "Reroute.004", "Output"), ("Segment Info", "Reroute.005", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (599.11, -379.04), "Frame.010", (("Geometry", "Delete Geometry", "Geometry"), ("Index", "Index.004", "Index"), ("Value", "Capture Attribute", "Parameter"), )),
            "Separate Bundle": ("NodeSeparateBundle", (29.94, -365.61), "Frame.006", (("Bundle", "Reroute.009", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-130.19, 707.53), None, (("Geometry", "Reroute.004", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
            "Set Position": ("GeometryNodeSetPosition", (598.26, -58.79), "Frame.001", (("Geometry", "Reroute.002", "Output"), ("Offset", "Vector Math", "Vector"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (946.0, -50.11), "Frame.001", (("Curve", "Mesh to Curve", "Curve"), )),
            "Switch": ("GeometryNodeSwitch", (246.04, -391.32), "Frame.001", (("False", "Vector", "Vector"), ("Switch", "Reroute.003", "Output"), ("True", "For Each Geometry Element Output", "Normal"), )),
            "Switch.001": ("GeometryNodeSwitch", (30.31, -134.62), "Frame.001", (("False", "For Each Geometry Element Output", "τ"), ("Switch", "Reroute.008", "Output"), ("True", "Math.002", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (2855.7, -300.93), "Frame.004", (("False", "Mesh to Points", "Points"), ("Switch", "Boolean Math.003", "Boolean"), )),
            "Vector": ("FunctionNodeInputVector", (58.32, -466.05), "Frame.001", ()),
            "Vector Math": ("ShaderNodeVectorMath", (427.81, -145.2), "Frame.001", (("Scale", "Math.001", "Value"), ("Vector", "Switch", "Output"), )),
            "Warning": ("GeometryNodeWarning", (4833.72, 1138.66), None, (("Show", "Compare.004", "Result"), )),
        }