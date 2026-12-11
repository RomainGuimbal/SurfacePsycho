from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPFilletPolylineWithCircles(CustomGeometryGroup):
    _name = "SP - Fillet Polyline with Circles"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_fillet_polyline_with_circles", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 0.020000193, min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        limit_radius = tree.inputs.boolean("Limit Radius", True)
        factor = tree.inputs.float("Factor", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Polyline check"):
            mesh_island = g.MeshIsland()
            points = g.Points(g.SampleIndex.point.integer(geometry, mesh_island.o.island_count).props(hide=True)).props(hide=True)
            for_each = g.ForEachGeometryElementZone(geometry=points)
            sum = for_each.main_items.float(name="Sum")
            for_each.generated_items.geometry(name="Geometry")
            with g.Frame("Isolate wire"):
                separate_geometry = g.SeparateGeometry.point(geometry, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index).props(hide=True))
            sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=180.0)
            for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire.o.segment_count).props(hide=True))
            boolean = for_each_1.main_items.boolean(name="Boolean")
            for_each_1.generated_items.geometry(name="Geometry")
            compare = g.Compare.integer.equal(for_each_1.index, sp_prepare_wire.o.segment_index).props(hide=True)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": (sp_prepare_wire >> g.SeparateGeometry.edge(selection=compare)).o.selection, "Fallback Resolution": 0, "Segment Count": sp_prepare_wire.o.segment_count}).props(width=210.0)
            separate_bundle = g.SeparateBundle(sp_segment_info)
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
            boolean_math = ((segment_type.output > 1) | g.Compare.integer.not_equal(point_count.output, 2)).props(hide=True)
            boolean_math >> boolean.input
            attribute_statistic = (for_each_1.output >> g.AttributeStatistic.point.float(attribute=boolean.output)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            attribute_statistic.o.sum >> sum.input
            attribute_statistic_1 = (for_each.output >> g.AttributeStatistic.point.float(attribute=sum.output)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            compare_1 = attribute_statistic_1.o.sum > 0.0
        reroute = g.Reroute(input=radius * factor).props(width=19.0)
        reroute_1 = g.Reroute(input=geometry).props(width=19.0)
        attribute_statistic_2 = g.AttributeStatistic.point.float(reroute_1, attribute=reroute).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        capture = g.CaptureAttribute.point(geometry=g.MeshToCurve(reroute_1))
        result = capture.items.boolean(g.Compare.float.not_equal(reroute, 0.0, 0.0), "Result")
        capture.items.float(g.Index().o.index + 1.7, "Output")
        compare_2 = g.Compare.integer.equal(g.AccumulateField.point.integer(result.output).o.trailing % 3, 1)
        reroute_2 = g.Reroute(input=(compare_2.o.result & result.output).props(mute=True)).props(width=19.0)
        curve_to_mesh = (
            ((capture.o.geometry >> g.FilletCurve(radius=reroute, limit_radius=g.Reroute(input=limit_radius).props(width=19.0), mode="Poly", count=2) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=(~reroute_2.o.output).props(hide=True))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=reroute_2, name="Type", value=2)).props(width=140.0)
            >> g.CurveToMesh()
        )
        (
            SPPassTrough(Geom=curve_to_mesh, All=reroute_1, **{"Skip Condition": g.Compare.float.equal(attribute_statistic_2.o.sum, 0.0, 0.0)}).props(width=160.0)
            >> geometry_1
        )
        _warning = g.Warning(show=compare_1, message="Not all segments are strait").props(width=282.4)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (3941.61, -1382.74), None, (("Value", "Capture Attribute", "Result"), )),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (5718.98, -694.93), None, (("Attribute", "Reroute", "Output"), ("Geometry", "Reroute.001", "Output"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (2772.16, -157.39), "Frame", (("Attribute", "For Each Geometry Element Output.001", "Boolean"), ("Geometry", "For Each Geometry Element Output.001", "Geometry"), )),
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (3130.63, -162.69), "Frame", (("Attribute", "For Each Geometry Element Output", "Sum"), ("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (5297.3, -1334.47), None, (("Boolean", "Reroute.004", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (2390.07, -164.54), "Frame", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (4516.01, -1392.8), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Capture Attribute", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (3619.62, -934.17), None, (("Geometry", "Mesh to Curve.001", "Curve"), ("Output", "Math", "Value"), ("Result", "Compare.006", "Result"), )),
            "Compare": ("FunctionNodeCompare", (4328.89, -1438.24), None, (("A", "Integer Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (5906.31, -676.77), None, (("A", "Attribute Statistic", "Sum"), )),
            "Compare.002": ("FunctionNodeCompare", (2208.28, -35.84), "Frame", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.003": ("FunctionNodeCompare", (2200.85, -192.28), "Frame", (("A", "Separate Bundle", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (31.7, -40.14), "Frame.001", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island.003", "Island Index"), )),
            "Compare.005": ("FunctionNodeCompare", (3304.87, -148.87), "Frame", (("A", "Attribute Statistic.002", "Sum"), )),
            "Compare.006": ("FunctionNodeCompare", (3375.82, -1076.18), None, (("A", "Reroute", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (1410.56, -282.28), "Frame", (("A", "For Each Geometry Element Input.001", "Index"), ("B", "Group.001", "Segment Index"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (5951.88, -964.34), None, (("Curve", "Store Named Attribute.001", "Geometry"), )),
            "Fillet Curve": ("GeometryNodeFilletCurve", (3824.71, -1041.21), None, (("Curve", "Capture Attribute", "Geometry"), ("Limit Radius", "Reroute.002", "Output"), ("Radius", "Reroute", "Output"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (368.51, -289.12), "Frame", (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (1246.03, -261.2), "Frame", (("Geometry", "Points.004", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2942.58, -151.7), "Frame", (("Sum", "Attribute Statistic.001", "Sum"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (2594.91, -157.81), "Frame", (("Boolean", "Boolean Math.001", "Boolean"), )),
            "Frame": ("NodeFrame", (1908.53, -62.44), None, ()),
            "Frame.001": ("NodeFrame", (603.0, -174.39), "Frame", ()),
            "Group": ("GeometryNodeGroup", (1775.78, -66.52), "Frame", (("Segment CP", "Separate Geometry.004", "Selection"), ("Segment Count", "Group.001", "Segment Count"), )),
            "Group Input": ("NodeGroupInput", (1655.72, -797.3), None, ()),
            "Group Output": ("NodeGroupOutput", (6388.16, -832.46), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (837.68, -214.95), "Frame", (("Wire", "Separate Geometry.003", "Selection"), )),
            "Index.001": ("GeometryNodeInputIndex", (3160.16, -1299.16), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (4159.36, -1434.71), None, (("Value", "Accumulate Field", "Trailing"), )),
            "Math": ("ShaderNodeMath", (3380.38, -1245.48), None, (("Value", "Index.001", "Index"), )),
            "Math.001": ("ShaderNodeMath", (2193.17, -824.05), None, (("Value", "Group Input", "Radius"), ("Value#1", "Group Input", "Factor"), )),
            "Mesh Island.003": ("GeometryNodeInputMeshIsland", (29.98, -75.13), "Frame", ()),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (3327.26, -898.26), None, (("Mesh", "Reroute.001", "Output"), )),
            "Points.003": ("GeometryNodePoints", (194.33, -235.4), "Frame", (("Count", "Sample Index.003", "Value"), )),
            "Points.004": ("GeometryNodePoints", (1056.6, -336.95), "Frame", (("Count", "Group.001", "Segment Count"), )),
            "Reroute": ("NodeReroute", (2998.12, -857.81), None, (("Input", "Math.001", "Value"), )),
            "Reroute.001": ("NodeReroute", (3003.64, -832.89), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (2990.22, -891.42), None, (("Input", "Group Input", "Limit Radius"), )),
            "Reroute.004": ("NodeReroute", (5272.8, -1502.99), None, (("Input", "Boolean Math.002", "Boolean"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (6160.89, -772.41), None, (("All", "Reroute.001", "Output"), ("Geom", "Curve to Mesh", "Mesh"), ("Skip Condition", "Compare.001", "Result"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (195.13, -184.77), "Frame", (("Geometry", "Group Input", "Geometry"), ("Value", "Mesh Island.003", "Island Count"), )),
            "Separate Bundle": ("NodeSeparateBundle", (2047.85, -137.34), "Frame", (("Bundle", "Group", "Segment Info"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (30.01, -86.57), "Frame.001", (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare.004", "Result"), )),
            "Separate Geometry.004": ("GeometryNodeSeparateGeometry", (1573.69, -149.15), "Frame", (("Geometry", "Group.001", "Wire"), ("Selection", "Compare.007", "Result"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (5586.88, -1007.42), None, (("Geometry", "Fillet Curve", "Curve"), ("Value", "Boolean Math", "Boolean"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (5778.42, -992.18), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Reroute.004", "Output"), )),
            "Warning": ("GeometryNodeWarning", (5488.06, -246.42), None, (("Show", "Compare.005", "Result"), )),
        }