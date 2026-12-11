from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLowerDegreeBezierSegment import SPLowerDegreeBezierSegment
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment


class SPRaiseOrLowerCurveDegree(CustomGeometryGroup):
    _name = "SP - Raise or Lower Curve Degree"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_raise_or_lower_curve_degree", "show_modifier_manage_panel": False, "is_modifier": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        iterations = tree.inputs.integer("Iterations", 0, description="Negative value to lower order and positive to raise", min_value=-10, max_value=10, structure_type="SINGLE", force_non_field=True)
        method = tree.inputs.menu("Method", "Accurate", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            closure_zone = g.ClosureZone()
            closure_zone.inputs.integer("Index")
            segment = closure_zone.inputs.geometry("Segment")
            segment_info = closure_zone.inputs.bundle("Segment Info")
            segment_count = closure_zone.inputs.integer("Segment Count")
            geometry_2 = closure_zone.outputs.geometry("Geometry")
            reroute = g.Reroute(input=segment.output).props(width=19.0)
            reroute_1 = g.Reroute(input=iterations).props(width=19.0)
            integer_math = abs(reroute_1.o.output).props(hide=True)
            sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=reroute, Iterations=integer_math).props(width=296.48)
            sp_lower_degree_bezier_segment = SPLowerDegreeBezierSegment(CP=reroute, Iterations=integer_math, **{"Wire Segment Count": segment_count.output}, Method=method).props(width=297.02)
            separate_bundle = g.SeparateBundle(segment_info.output)
            type = separate_bundle.items.integer("Type", structure_type="SINGLE")
            separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle.items.geometry("Knot Support", structure_type="")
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
            compare = g.Compare.integer.not_equal(type.output, 0)
            switch = (reroute_1 < 0).switch.geometry(compare.o.result.switch.geometry(sp_raise_degree_bezier_segment, reroute), sp_lower_degree_bezier_segment)
            switch >> geometry_2.input
            _warning = g.Warning.warning(compare, "Only Bezier segments supported").props(width=223.18)
        reroute_2 = g.Reroute(input=geometry).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": reroute_2}, Closure=closure_zone.closure).props(width=291.93)
        with g.Frame():
            boolean_math = g.Compare.integer.not_equal(g.Index(), 0).props(width=135.11).o.result | SPIsWireClosed(**{"Wire Control Geom": reroute_2})
            string = g.String("Endpoints")
            reroute_4 = g.Reroute(input=sp_segment_iterator.o.geometry).props(width=19.0)
            merge_by_distance = (
                (g.SampleIndex.point.boolean(reroute_4, g.NamedAttribute.float(string).o.exists).o.value.switch.geometry(reroute_4, g.RemoveNamedAttribute(geometry=reroute_4, name=string).props(width=170.0)) >> g.StoreNamedAttribute.point.float(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), name=string, value=1.0)).props(width=140.0)
                >> g.MergeByDistance(selection=boolean_math, distance=0.00001)
            )
        (
            g.SampleIndex.point.boolean(reroute_3, g.NamedAttribute.integer("CP_count").o.exists).o.value.switch.geometry(merge_by_distance, reroute_3)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1136.46, -443.3), "Frame", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Group.004", "Is Closed"), )),
            "Closure Input": ("NodeClosureInput", (30.29, -239.11), "Frame.001", ()),
            "Closure Output": ("NodeClosureOutput", (1880.24, -268.57), "Frame.001", (("Geometry", "Switch.004", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (526.48, -387.8), "Frame", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.002": ("FunctionNodeCompare", (939.86, -380.42), "Frame", (("A", "Index", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (1221.61, -358.87), "Frame.001", (("A", "Reroute.007", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (989.85, -121.81), "Frame.001", (("A", "Separate Bundle", "Type"), )),
            "Frame": ("NodeFrame", (1193.29, -220.24), None, ()),
            "Frame.001": ("NodeFrame", (-1444.24, 64.06), None, ()),
            "Group Input": ("NodeGroupInput", (-1795.29, -681.76), None, ()),
            "Group Output": ("NodeGroupOutput", (3246.45, -122.09), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (933.88, -554.3), "Frame", (("Wire Control Geom", "Reroute", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (814.67, -343.08), None, (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Reroute", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (836.74, -302.02), "Frame.001", (("Geometry", "Reroute.006", "Output"), ("Iterations", "Integer Math.001", "Value"), )),
            "Group.009": ("GeometryNodeGroup", (849.77, -544.82), "Frame.001", (("CP", "Reroute.006", "Output"), ("Iterations", "Integer Math.001", "Value"), ("Method", "Group Input", "Method"), ("Wire Segment Count", "Closure Input", "Segment Count"), )),
            "Index": ("GeometryNodeInputIndex", (742.11, -460.54), "Frame", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (560.73, -555.36), "Frame.001", (("Value", "Reroute.007", "Output"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1323.51, -164.02), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (473.9, -105.87), "Frame", (("Name", "String", "String"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (2304.49, 31.82), None, ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (699.8, -278.65), "Frame", (("Geometry", "Reroute.004", "Output"), ("Name", "String", "String"), )),
            "Reroute": ("NodeReroute", (632.19, -711.77), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (2465.18, -153.95), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (614.29, -264.97), "Frame", (("Input", "Group.005", "Geometry"), )),
            "Reroute.006": ("NodeReroute", (706.69, -511.8), "Frame.001", (("Input", "Closure Input", "Segment"), )),
            "Reroute.007": ("NodeReroute", (530.42, -631.6), "Frame.001", (("Input", "Group Input", "Iterations"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (2498.23, 96.15), None, (("Geometry", "Reroute.002", "Output"), ("Value", "Named Attribute.001", "Exists"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (709.63, -30.34), "Frame", (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Separate Bundle": ("NodeSeparateBundle", (536.45, -224.79), "Frame.001", (("Bundle", "Closure Input", "Segment Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1142.88, -182.72), "Frame", (("Geometry", "Switch.002", "Output"), ("Name", "String", "String"), ("Selection", "Compare.001", "Result"), )),
            "String": ("FunctionNodeInputString", (30.15, -301.06), "Frame", ()),
            "Switch.001": ("GeometryNodeSwitch", (3048.92, -72.45), None, (("False", "Merge by Distance", "Geometry"), ("Switch", "Sample Index.001", "Value"), ("True", "Reroute.002", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (945.61, -160.69), "Frame", (("False", "Reroute.004", "Output"), ("Switch", "Sample Index.002", "Value"), ("True", "Remove Named Attribute", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (1573.48, -386.05), "Frame.001", (("False", "Switch.005", "Output"), ("Switch", "Compare.004", "Result"), ("True", "Group.009", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (1227.95, -190.56), "Frame.001", (("False", "Group.008", "Geometry"), ("Switch", "Compare.005", "Result"), ("True", "Reroute.006", "Output"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (357.48, -436.11), "Frame", ()),
            "Warning.001": ("GeometryNodeWarning", (1252.37, -30.12), "Frame.001", (("Show", "Compare.005", "Result"), )),
        }