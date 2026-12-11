from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLowerDegreeBezierSegmentMinimalIntern import SPLowerDegreeBezierSegmentMinimalIntern
from nodebpy_lib.SPMultSplitSegment import SPMultSplitSegment
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern
from nodebpy_lib.SPRebuildSegmentFromSamples import SPRebuildSegmentFromSamples
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment


class SPMakeSegmentSVGReady(CustomGeometryGroup):
    _name = "SP - Make Segment SVG Ready"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_make_segment_svg_ready", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        wire_segment_count = tree.inputs.integer("Wire Segment Count", 0)
        bezier_reduction_method = tree.inputs.menu("Bezier Reduction Method", "Fast", optional_label=True)
        segment_info = tree.inputs.bundle("Segment Info")
        output = tree.outputs.geometry("Output")

        with g.Frame():
            with g.Frame():
                _reroute = g.Reroute().props(label="3", width=19.0)
                _reroute_1 = g.Reroute().props(label=">3", width=19.0)
                _reroute_2 = g.Reroute().props(label="2", width=19.0)
                _reroute_3 = g.Reroute().props(label="None", width=19.0)
            with g.Frame():
                _reroute_4 = g.Reroute().props(label="0 Bezier", width=19.0)
                _reroute_5 = g.Reroute().props(label="1 Nurbs", width=19.0)
                _reroute_6 = g.Reroute().props(label="2 Circle Arc", width=19.0)
                _reroute_7 = g.Reroute().props(label="3 Circle", width=19.0)
                _reroute_8 = g.Reroute().props(label="4 Ellipse Arc", width=19.0)
                _reroute_9 = g.Reroute().props(label="5 Ellipse", width=19.0)
            with g.Frame():
                _reroute_10 = g.Reroute().props(label="/", width=19.0)
                _reroute_11 = g.Reroute().props(label="/", width=19.0)
                _reroute_12 = g.Reroute().props(label="/", width=19.0)
                _reroute_13 = g.Reroute().props(label="/", width=19.0)
                _reroute_14 = g.Reroute().props(label="/", width=19.0)
                _reroute_15 = g.Reroute().props(label="/", width=19.0)
                _reroute_16 = g.Reroute().props(label="/", width=19.0)
                _reroute_17 = g.Reroute().props(label="/", width=19.0)
                _reroute_18 = g.Reroute().props(label="/", width=19.0)
                _reroute_19 = g.Reroute().props(label="/", width=19.0)
                _reroute_20 = g.Reroute().props(label="/", width=19.0)
                _reroute_21 = g.Reroute().props(label="/", width=19.0)
                _reroute_22 = g.Reroute().props(label="/", width=19.0)
                _reroute_23 = g.Reroute().props(label="To Bezier then Raise", width=19.0)
                _reroute_24 = g.Reroute().props(label="/", width=19.0)
                _reroute_25 = g.Reroute().props(label="Rebuild", width=19.0)
                _reroute_26 = g.Reroute().props(label="Rebuild", width=19.0)
                _reroute_27 = g.Reroute().props(label="Rebuild", width=19.0)
                _reroute_28 = g.Reroute().props(label="Rebuild", width=19.0)
                _reroute_29 = g.Reroute().props(label="To Bezier", width=19.0)
                _reroute_30 = g.Reroute().props(label="Rebuild", width=19.0)
                _reroute_31 = g.Reroute().props(label="Pass", width=19.0)
                _reroute_32 = g.Reroute().props(label="Raise degree", width=19.0)
                _reroute_33 = g.Reroute().props(label="Split then Lower", width=19.0)
            _reroute_34 = g.Reroute().props(label="Type \\  Degree", width=19.0)
            _reroute_35 = g.Reroute().props(label="or Rebuild", width=19.0)
            _reroute_36 = g.Reroute().props(label="or to bezier then split then Lower", width=19.0)
        reroute_37 = g.Reroute(input=wire_segment_count).props(width=19.0)
        menu_switch = g.MenuSwitch.boolean(g.Reroute(input=bezier_reduction_method).props(width=19.0), {"Fast": False, "Accurate": True})
        reroute_38 = g.Reroute(input=cp).props(width=19.0)
        with g.Frame("Raise"):
            remove_named_attribute = (SPRaiseDegreeBezierSegment(Geometry=reroute_38).props(width=315.98) >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="*")).props(width=170.0, warning_propagation="NONE")
        reroute_39 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
        reroute_40 = g.Reroute(input=reroute_39.o.output).props(width=19.0)
        reroute_41 = g.Reroute(input=segment_info).props(width=19.0)
        with g.Frame("Rebuild"):
            reroute_42 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
            sp_rebuild_segment_from_samples = SPRebuildSegmentFromSamples(**{"Segment CVs": reroute_39, "Wire Segment Count": reroute_37, "New Degree": g.Integer(3), "Segment Info": reroute_42, "Skip straight": True}).props(width=291.28)
            sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": sp_rebuild_segment_from_samples, "Segment Info": reroute_42}).props(width=421.26)
            remove_named_attribute_1 = g.RemoveNamedAttribute(geometry=sp_rebuild_segment_from_samples, name="Degree").props(width=170.0)
            switch = g.Compare.integer.equal(sp_rebuild_segment_from_samples.o.type, 1).o.result.switch.geometry(remove_named_attribute_1, sp_nurbs_segment_to_bezier_segments_intern.o.bezier_chain)
        with g.Frame("To bezier"):
            sp_nurbs_segment_to_bezier_segments_intern_1 = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": reroute_40, "Segment Info": reroute_41}).props(width=421.26)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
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
        reroute_43 = g.Reroute(input=degree.output).props(label="Degree", width=19.0)
        reroute_44 = g.Reroute(input=point_count.output).props(width=19.0)
        reroute_45 = g.Reroute(input=segment_type.output).props(label="Type", width=19.0)
        with g.Frame("Rebuild"):
            reroute_46 = g.Reroute(input=reroute_45.o.output).props(width=19.0)
            boolean_math = ((g.Compare.integer.equal(reroute_46, 1).o.result & (reroute_43 > 3)).props(hide=True) | (reroute_46 > 1)).props(hide=True)
        with g.Frame("To bezier"):
            boolean_math_1 = g.Compare.integer.equal(reroute_45, 1).o.result & g.Compare.integer.equal(reroute_43, 3)
        with g.Frame("To bezier then raise"):
            boolean_math_2 = g.Compare.integer.equal(reroute_45, 1).o.result & (reroute_43 < 3)
        with g.Frame("Raise"):
            boolean_math_3 = (g.Compare.integer.equal(reroute_45, 0).o.result & g.Compare.integer.equal(reroute_43, 2)).props(hide=True)
        with g.Frame("Pass"):
            reroute_47 = g.Reroute(input=reroute_45.o.output).props(width=19.0)
            boolean_math_4 = (g.Compare.integer.equal(reroute_47, 0).o.result & g.Compare.integer.equal(g.Reroute(input=reroute_43.o.output).props(width=19.0), 3)).props(hide=True)
            boolean_math_5 = (g.Compare.integer.equal(g.Reroute(input=reroute_44.o.output).props(width=19.0), 2).o.result & (reroute_47 < 2)).props(hide=True)
            boolean_math_6 = (boolean_math_5 | boolean_math_4).props(hide=True)
        reroute_48 = g.Reroute(input=degree.output).props(width=19.0)
        with g.Frame("Bezier change degree"):
            mesh_island = g.MeshIsland()
            integer_math = (reroute_48.o.output - 3).max(0)
            sp_mult_split_segment = SPMultSplitSegment(CP=reroute_38, **{"Split Count": integer_math}).props(width=292.89)
            sample_index = g.SampleIndex.point.integer(sp_mult_split_segment, mesh_island.o.island_count).props(width=117.28, hide=True)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(sample_index).props(width=100.0, hide=True))
            geometry = for_each.generated_items.geometry(name="Geometry")
            separate_geometry = g.SeparateGeometry.point(sp_mult_split_segment, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index).props(hide=True))
            sp_lower_degree_bezier_segment_minimal_intern = SPLowerDegreeBezierSegmentMinimalIntern(CP=separate_geometry.o.selection, Iterations=integer_math, **{"Wire Segment Count": reroute_37, "Fast / Accurate": menu_switch.o.output}).props(width=297.02)
            sp_lower_degree_bezier_segment_minimal_intern >> geometry.input
            remove_named_attribute_2 = g.RemoveNamedAttribute(geometry=geometry.output, pattern_mode="Wildcard", name="*").props(width=170.0, warning_propagation="NONE")
        with g.Frame("To bezier then Raise"):
            sp_nurbs_segment_to_bezier_segments_intern_2 = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": reroute_40, "Segment Info": reroute_41}).props(width=421.26)
            points = g.Points(sp_nurbs_segment_to_bezier_segments_intern_2.o.segment_count).props(width=100.0, hide=True)
            for_each_1 = g.ForEachGeometryElementZone(geometry=points)
            geometry_1 = for_each_1.generated_items.geometry(name="Geometry")
            compare = g.Compare.integer.equal(sp_nurbs_segment_to_bezier_segments_intern_2.o.segment_index, for_each_1.index)
            separate_geometry_1 = g.SeparateGeometry.edge(sp_nurbs_segment_to_bezier_segments_intern_2.o.bezier_chain, compare)
            sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=separate_geometry_1.o.selection, Iterations=3 - g.Reroute(input=reroute_48.o.output).props(width=19.0)).props(width=304.3)
            sp_raise_degree_bezier_segment >> geometry_1.input
            remove_named_attribute_3 = g.RemoveNamedAttribute(geometry=geometry_1.output, pattern_mode="Wildcard", name="*").props(width=170.0, warning_propagation="NONE")
        switch_1 = boolean_math.switch.geometry(boolean_math_3.switch.geometry(remove_named_attribute_2, remove_named_attribute), switch)
        switch_2 = boolean_math_1.switch.geometry(switch_1, sp_nurbs_segment_to_bezier_segments_intern_1.o.bezier_chain)
        (
            g.Reroute(input=boolean_math_6).props(width=19.0).o.output.switch.geometry(boolean_math_2.switch.geometry(switch_2, remove_named_attribute_3), g.Reroute(input=cp).props(width=19.0))
            >> output
        )
        viewer = g.Viewer()
        viewer.items.geometry(sp_lower_degree_bezier_segment_minimal_intern, "Output")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (204.58, -97.61), "Frame", (("Boolean", "Compare.011", "Result"), ("Boolean#1", "Compare.010", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (270.88, -463.64), "Frame.004", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (433.89, -362.79), "Frame.004", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (429.74, -240.09), "Frame.008", (("Boolean", "Boolean Math.004", "Boolean"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (260.1, -167.15), "Frame.008", (("Boolean", "Compare.012", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (204.77, -97.92), "Frame.011", (("Boolean", "Compare.014", "Result"), ("Boolean#1", "Compare.013", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (380.35, -56.45), "Frame.013", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.015", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (276.91, -162.61), "Frame.004", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Compare": ("FunctionNodeCompare", (65.51, -196.16), "Frame.008", (("A", "Reroute.050", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (757.72, -138.65), "Frame.010", (("A", "Group.012", "Segment Index"), ("B", "For Each Geometry Element Input", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (870.38, -35.83), "Frame.003", (("A", "Group.003", "Type"), )),
            "Compare.003": ("FunctionNodeCompare", (103.06, -36.01), "Frame.004", (("A", "Reroute.004", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (103.1, -525.85), "Frame.004", (("A", "Reroute.005", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (107.14, -366.71), "Frame.004", (("A", "Reroute.006", "Output"), )),
            "Compare.006": ("FunctionNodeCompare", (30.35, -36.11), "Frame.013", (("A", "Reroute.052", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (107.6, -201.95), "Frame.004", (("A", "Reroute.006", "Output"), )),
            "Compare.008": ("FunctionNodeCompare", (66.49, -355.3), "Frame.008", (("A", "Reroute.007", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (1040.86, -45.89), "Frame.002", (("A", "For Each Geometry Element Input.001", "Index"), ("B", "Mesh Island.001", "Island Index"), )),
            "Compare.010": ("FunctionNodeCompare", (35.82, -195.66), "Frame", (("A", "Reroute.050", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (30.21, -35.95), "Frame", (("A", "Reroute.052", "Output"), )),
            "Compare.012": ("FunctionNodeCompare", (65.81, -36.11), "Frame.008", (("A", "Reroute.007", "Output"), )),
            "Compare.013": ("FunctionNodeCompare", (36.01, -195.97), "Frame.011", (("A", "Reroute.050", "Output"), )),
            "Compare.014": ("FunctionNodeCompare", (30.4, -36.26), "Frame.011", (("A", "Reroute.052", "Output"), )),
            "Compare.015": ("FunctionNodeCompare", (47.28, -197.09), "Frame.013", (("A", "Reroute.050", "Output"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (599.26, -140.23), "Frame.010", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (888.11, -92.39), "Frame.002", (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1435.91, -103.41), "Frame.010", (("Geometry", "Group.001", "Geometry"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1676.97, -96.42), "Frame.002", (("Geometry", "Group.009", "Output"), )),
            "Frame": ("NodeFrame", (1164.18, 1111.8), None, ()),
            "Frame.001": ("NodeFrame", (107.3, -30.18), "Frame.007", ()),
            "Frame.002": ("NodeFrame", (-449.47, -475.91), None, ()),
            "Frame.003": ("NodeFrame", (357.24, -1075.73), None, ()),
            "Frame.004": ("NodeFrame", (1100.9, 2246.33), None, ()),
            "Frame.005": ("NodeFrame", (102.2, -104.53), "Frame.007", ()),
            "Frame.006": ("NodeFrame", (30.18, -102.63), "Frame.007", ()),
            "Frame.007": ("NodeFrame", (2635.83, 605.12), None, ()),
            "Frame.008": ("NodeFrame", (1111.1, 695.15), None, ()),
            "Frame.009": ("NodeFrame", (1129.76, -1621.02), None, ()),
            "Frame.010": ("NodeFrame", (-177.88, -1899.49), None, ()),
            "Frame.011": ("NodeFrame", (1179.53, 1521.04), None, ()),
            "Frame.012": ("NodeFrame", (1031.82, -861.32), None, ()),
            "Frame.013": ("NodeFrame", (1134.0, 138.21), None, ()),
            "Group": ("GeometryNodeGroup", (384.76, -118.6), "Frame.002", (("CP", "Reroute.046", "Output"), ("Split Count", "Integer Math.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-1858.45, -365.37), None, ()),
            "Group Output": ("NodeGroupOutput", (3543.91, -342.32), None, (("Output", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1095.94, -101.35), "Frame.010", (("Geometry", "Separate Geometry", "Selection"), ("Iterations", "Integer Math", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (276.3, -239.52), "Frame.003", (("New Degree", "Integer", "Integer"), ("Segment CVs", "Reroute.009", "Output"), ("Segment Info", "Reroute.056", "Output"), ("Wire Segment Count", "Reroute.011", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (30.0, -40.65), "Frame.012", (("Geometry", "Reroute.046", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (1333.0, -82.21), "Frame.002", (("CP", "Separate Geometry.001", "Selection"), ("Fast / Accurate", "Menu Switch", "Output"), ("Iterations", "Integer Math.003", "Value"), ("Wire Segment Count", "Reroute.011", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (641.25, -321.51), "Frame.003", (("NURBS Segment", "Group.003", "Output"), ("Segment Info", "Reroute.056", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (30.16, -35.79), "Frame.009", (("NURBS Segment", "Reroute.012", "Output"), ("Segment Info", "Reroute.055", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (30.26, -35.93), "Frame.010", (("NURBS Segment", "Reroute.012", "Output"), ("Segment Info", "Reroute.055", "Output"), )),
            "Integer": ("FunctionNodeInputInt", (66.37, -362.27), "Frame.003", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (924.58, -220.24), "Frame.010", (("Value#1", "Reroute.010", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (30.35, -147.54), "Frame.002", (("Value", "Reroute.054", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (188.35, -149.2), "Frame.002", (("Value", "Integer Math.002", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (628.82, -798.55), None, (("Menu", "Reroute.045", "Output"), )),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (548.14, -35.86), "Frame.002", ()),
            "Points": ("GeometryNodePoints", (475.96, -203.62), "Frame.010", (("Count", "Group.012", "Segment Count"), )),
            "Points.001": ("GeometryNodePoints", (730.21, -150.12), "Frame.002", (("Count", "Sample Index.002", "Value"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (850.37, -199.96), "Frame.003", (("Geometry", "Group.003", "Output"), )),
            "Remove Named Attribute.003": ("GeometryNodeRemoveAttribute", (1849.91, -129.33), "Frame.002", (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "Remove Named Attribute.004": ("GeometryNodeRemoveAttribute", (1598.35, -107.73), "Frame.010", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Remove Named Attribute.005": ("GeometryNodeRemoveAttribute", (374.53, -36.0), "Frame.012", (("Geometry", "Group.006", "Geometry"), )),
            "Reroute": ("NodeReroute", (200.63, -35.21), "Frame.001", ()),
            "Reroute.001": ("NodeReroute", (283.34, -35.21), "Frame.001", ()),
            "Reroute.002": ("NodeReroute", (108.06, -37.67), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (44.29, -503.92), "Frame.004", (("Input", "Reroute.051", "Output"), )),
            "Reroute.005": ("NodeReroute", (55.41, -533.26), "Frame.004", (("Input", "Reroute.050", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -464.22), "Frame.004", (("Input", "Reroute.052", "Output"), )),
            "Reroute.007": ("NodeReroute", (35.21, -215.73), "Frame.008", (("Input", "Reroute.052", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -35.21), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (-511.19, -1249.53), None, (("Input", "Reroute.046", "Output"), )),
            "Reroute.010": ("NodeReroute", (74.72, -325.54), "Frame.010", (("Input", "Reroute.054", "Output"), )),
            "Reroute.011": ("NodeReroute", (-516.84, -1108.3), None, (("Input", "Group Input", "Wire Segment Count"), )),
            "Reroute.012": ("NodeReroute", (-306.21, -1710.03), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.013": ("NodeReroute", (36.14, -35.21), "Frame.006", ()),
            "Reroute.014": ("NodeReroute", (36.14, -71.33), "Frame.006", ()),
            "Reroute.015": ("NodeReroute", (36.14, -106.8), "Frame.006", ()),
            "Reroute.016": ("NodeReroute", (36.14, -144.46), "Frame.006", ()),
            "Reroute.017": ("NodeReroute", (35.21, -36.36), "Frame.005", ()),
            "Reroute.018": ("NodeReroute", (110.14, -110.21), "Frame.005", ()),
            "Reroute.019": ("NodeReroute", (199.3, -110.54), "Frame.005", ()),
            "Reroute.020": ("NodeReroute", (35.21, -181.75), "Frame.006", ()),
            "Reroute.021": ("NodeReroute", (35.21, -219.4), "Frame.006", ()),
            "Reroute.022": ("NodeReroute", (291.16, -110.54), "Frame.005", ()),
            "Reroute.023": ("NodeReroute", (110.14, -147.47), "Frame.005", ()),
            "Reroute.024": ("NodeReroute", (199.3, -147.81), "Frame.005", ()),
            "Reroute.025": ("NodeReroute", (291.16, -147.81), "Frame.005", ()),
            "Reroute.026": ("NodeReroute", (110.14, -184.74), "Frame.005", ()),
            "Reroute.027": ("NodeReroute", (199.3, -185.07), "Frame.005", ()),
            "Reroute.028": ("NodeReroute", (291.16, -185.07), "Frame.005", ()),
            "Reroute.029": ("NodeReroute", (110.14, -222.0), "Frame.005", ()),
            "Reroute.030": ("NodeReroute", (199.3, -222.33), "Frame.005", ()),
            "Reroute.031": ("NodeReroute", (291.16, -222.33), "Frame.005", ()),
            "Reroute.032": ("NodeReroute", (110.35, -73.25), "Frame.005", ()),
            "Reroute.033": ("NodeReroute", (35.21, -72.87), "Frame.005", ()),
            "Reroute.034": ("NodeReroute", (35.21, -109.37), "Frame.005", ()),
            "Reroute.035": ("NodeReroute", (35.21, -145.87), "Frame.005", ()),
            "Reroute.036": ("NodeReroute", (35.21, -182.38), "Frame.005", ()),
            "Reroute.037": ("NodeReroute", (35.21, -218.88), "Frame.005", ()),
            "Reroute.038": ("NodeReroute", (60.25, -80.98), "Frame.007", ()),
            "Reroute.039": ("NodeReroute", (202.39, -74.77), "Frame.005", ()),
            "Reroute.040": ("NodeReroute", (288.46, -75.73), "Frame.005", ()),
            "Reroute.041": ("NodeReroute", (201.65, -35.22), "Frame.005", ()),
            "Reroute.042": ("NodeReroute", (109.58, -35.62), "Frame.005", ()),
            "Reroute.043": ("NodeReroute", (290.66, -35.21), "Frame.005", ()),
            "Reroute.044": ("NodeReroute", (436.02, -151.73), "Frame.007", ()),
            "Reroute.045": ("NodeReroute", (-514.72, -1129.6), None, (("Input", "Group Input", "Bezier Reduction Method"), )),
            "Reroute.046": ("NodeReroute", (-604.21, -1036.45), None, (("Input", "Group Input", "CP"), )),
            "Reroute.047": ("NodeReroute", (3109.11, -199.23), None, (("Input", "Boolean Math.002", "Boolean"), )),
            "Reroute.048": ("NodeReroute", (3163.06, -436.98), None, (("Input", "Group Input", "CP"), )),
            "Reroute.050": ("NodeReroute", (804.65, 1017.04), None, (("Input", "Separate Bundle.001", "Degree"), )),
            "Reroute.051": ("NodeReroute", (804.65, 1050.04), None, (("Input", "Separate Bundle.001", "Point Count"), )),
            "Reroute.052": ("NodeReroute", (804.65, 1083.04), None, (("Input", "Separate Bundle.001", "Segment Type"), )),
            "Reroute.053": ("NodeReroute", (485.27, -196.19), "Frame.007", ()),
            "Reroute.054": ("NodeReroute", (-790.95, -756.3), None, (("Input", "Separate Bundle.001", "Degree"), )),
            "Reroute.055": ("NodeReroute", (-373.38, -1600.92), None, (("Input", "Group Input", "Segment Info"), )),
            "Reroute.056": ("NodeReroute", (35.21, -476.85), "Frame.003", (("Input", "Reroute.055", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (710.48, -98.12), "Frame.002", (("Geometry", "Group", "Geometry"), ("Value", "Mesh Island.001", "Island Count"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-1099.94, 282.41), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (925.27, -49.92), "Frame.010", (("Geometry", "Group.012", "Bezier Chain"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1131.77, -107.77), "Frame.002", (("Geometry", "Group", "Geometry"), ("Selection", "Compare.009", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (2641.99, -309.4), None, (("False", "Switch.003", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group.011", "Bezier Chain"), )),
            "Switch.001": ("GeometryNodeSwitch", (3243.66, -309.4), None, (("False", "Switch.002", "Output"), ("Switch", "Reroute.047", "Output"), ("True", "Reroute.048", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (2942.82, -309.4), None, (("False", "Switch", "Output"), ("Switch", "Boolean Math.005", "Boolean"), ("True", "Remove Named Attribute.004", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (2341.16, -309.4), None, (("False", "Switch.004", "Output"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Switch.008", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (2040.32, -309.4), None, (("False", "Remove Named Attribute.003", "Geometry"), ("Switch", "Boolean Math.006", "Boolean"), ("True", "Remove Named Attribute.005", "Geometry"), )),
            "Switch.008": ("GeometryNodeSwitch", (1081.59, -145.83), "Frame.003", (("False", "Remove Named Attribute.001", "Geometry"), ("Switch", "Compare.002", "Result"), ("True", "Group.010", "Bezier Chain"), )),
            "Viewer": ("GeometryNodeViewer", (1201.78, -452.71), None, (("Output", "Group.009", "Output"), )),
        }