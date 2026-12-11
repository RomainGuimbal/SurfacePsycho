from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotRemoval import SPKnotRemoval
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPNURBSCurveDegreeElevation(CustomGeometryGroup):
    _name = "SP - NURBS Curve Degree Elevation"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_nurbs_curve_degree_elevation", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        segment_info = tree.inputs.bundle("Segment Info")
        elevation = tree.inputs.integer("Elevation", 0)
        geometry = tree.outputs.geometry("Geometry")

        sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": segment_cp, "Segment Info": segment_info}).props(width=330.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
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
        with g.Frame("Make elevated nurbs"):
            reroute = g.Reroute(input=g.Reroute(input=elevation).props(label="Iterations", width=19.0).o.output).props(width=19.0)
            reroute_1 = g.Reroute(input=sp_nurbs_segment_to_bezier_segments_intern.o.segment_count).props(width=19.0)
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_3 = g.Reroute(input=sp_nurbs_segment_to_bezier_segments_intern.o.nurbs_form).props(width=19.0)
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            with g.Frame("Raise degree of beziers"):
                for_each = g.ForEachGeometryElementZone(geometry=g.Points(reroute_1).props(hide=True))
                geometry_1 = for_each.generated_items.geometry(name="Geometry")
                compare = g.Compare.integer.equal(for_each.index, sp_nurbs_segment_to_bezier_segments_intern.o.segment_index)
                sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=g.SeparateGeometry.edge(reroute_4, compare).o.selection, Iterations=reroute).props(width=290.0)
                sp_raise_degree_bezier_segment >> geometry_1.input
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=g.Reroute(input=degree.output).props(label="degree", width=19.0).o.output).props(width=19.0)
            with g.Frame("Knot and mult"):
                integer_math = (reroute_2.o.output + 1).props(label="Mult length", hide=True)
                with g.Frame("+1 at ends"):
                    index = g.Index().props(width=100.0, hide=True)
                    integer_math_1 = (integer_math - 1).props(hide=True)
                    boolean_math = (g.Compare.integer.equal(index, 0).props(hide=True).o.result | g.Compare.integer.equal(index, integer_math_1).props(hide=True)).props(width=100.0, hide=True)
                integer_math_2 = (reroute_6.o.output + reroute).props(label="New degree", width=100.0, hide=True)
                integer_math_3 = g.IntegerMath(value=integer_math_2, value_001=boolean_math).props(width=100.0, hide=True)
                with g.Frame("crop tail"):
                    switch = (g.Index().props(hide=True) > integer_math_1).props(hide=True).switch.integer(integer_math_3)
            reroute_7 = g.Reroute(input=g.Reroute(input=unique_knot.output).props(width=19.0).o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=geometry_1.output).props(width=19.0)
            with g.Frame("Rebuild"):
                index_1 = g.Index()
                reroute_9 = g.Reroute(input=reroute.o.output).props(width=19.0)
                domain_size = (reroute_5 >> g.DomainSize()).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                integer_math_4 = (domain_size.o.point_count + (reroute_2.o.output * reroute_9).props(hide=True)).props(hide=True)
                integer_math_5 = ((reroute_6.o.output + 1).props(label="count per seg", hide=True) + reroute_9).props(hide=True)
                integer_math_6 = (index_1.o.index // (integer_math_5 - 1).props(width=134.38, hide=True)).props(hide=True)
                integer_math_7 = (index_1.o.index + integer_math_6).props(hide=True)
                with g.Frame("Clamp last"):
                    domain_size_1 = g.DomainSize(reroute_8).props(width=100.0, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                    integer_math_8 = integer_math_7.min((domain_size_1.o.point_count - 1).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                set_position = g.SetPosition(geometry=g.MeshLine(integer_math_4).props(hide=True), position=g.SampleIndex.point.vector(reroute_8, g.Position(), integer_math_8))
            reroute_10 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
            reroute_11 = g.Reroute(input=switch).props(width=19.0)
        reroute_12 = g.Reroute(input=g.Reroute(input=integer_math_2).props(width=19.0).o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        repeat_zone = g.RepeatZone((integer_math - 2).props(label="-2", hide=True))
        geometry_2 = repeat_zone.items.geometry(reroute_13, "Geometry")
        unique_knot_1 = repeat_zone.items.float(g.Reroute(input=reroute_7.o.output).props(width=19.0), "Unique Knot")
        mult = repeat_zone.items.integer(reroute_14, "Mult")
        reroute_15 = g.Reroute(input=(repeat_zone.iteration + 1).props(width=100.0, hide=True)).props(label="Index unique", width=19.0)
        sample_index = g.SampleIndex.point.integer(reroute_13, (reroute_14.o.output - multiplicity.output).props(hide=True), reroute_15)
        sp_knot_removal = SPKnotRemoval(**{"Control Geom": geometry_2.current}, Degree=integer_math_2, **{"Unique Knot": unique_knot_1.current}, Multiplicity=mult.current, **{"Removed Unique Knot Index": reroute_15}, Iterations=(sample_index.o.value - reroute).min(3)).props(width=227.4)
        sp_knot_removal >> geometry_2.next
        sp_knot_removal.o.unique_knot >> unique_knot_1.next
        sp_knot_removal.o.multiplicity >> mult.next
        (
            (SPStoreSegmentKnot(**{"Segment CP": geometry_2.result, "Unique Knot": unique_knot_1.result}, Multiplicity=mult.result).props(width=220.0) >> g.StoreNamedAttribute.point.integer(name="Degree", value=reroute_12)).props(width=140.0)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (367.12, -68.41), "Frame.011", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Compare.004": ("FunctionNodeCompare", (409.84, -57.09), "Frame.008", (("A", "For Each Geometry Element Input.001", "Index"), ("B", "Group.003", "Segment Index"), )),
            "Compare.005": ("FunctionNodeCompare", (204.29, -45.72), "Frame.011", (("A", "Index.004", "Index"), )),
            "Compare.006": ("FunctionNodeCompare", (207.17, -82.28), "Frame.011", (("A", "Index.004", "Index"), ("B", "Integer Math.027", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (30.35, -75.95), "Frame.012", (("A", "Index.005", "Index"), ("B", "Integer Math.027", "Value"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (73.36, -68.81), "Frame.009", (("Geometry", "Reroute.035", "Output"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (29.93, -40.0), "Frame.013", (("Geometry", "Reroute.042", "Output"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (198.12, -61.78), "Frame.008", (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1194.77, -56.71), "Frame.008", (("Geometry", "Group.006", "Geometry"), )),
            "Frame.007": ("NodeFrame", (-1588.7, 290.72), None, ()),
            "Frame.008": ("NodeFrame", (87.29, -36.04), "Frame.007", ()),
            "Frame.009": ("NodeFrame", (975.05, -731.1), "Frame.007", ()),
            "Frame.010": ("NodeFrame", (1220.76, -345.39), "Frame.007", ()),
            "Frame.011": ("NodeFrame", (140.29, -178.45), "Frame.010", ()),
            "Frame.012": ("NodeFrame", (663.35, -36.04), "Frame.010", ()),
            "Frame.013": ("NodeFrame", (578.71, -239.56), "Frame.009", ()),
            "Group Input": ("NodeGroupInput", (-2480.44, 142.12), None, ()),
            "Group Output": ("NodeGroupOutput", (2782.67, 115.02), None, (("Geometry", "Store Named Attribute.013", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (-2127.76, -39.9), None, (("NURBS Segment", "Group Input", "Segment CP"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group.005": ("GeometryNodeGroup", (1656.61, 207.33), None, (("Control Geom", "Repeat Input.001", "Geometry"), ("Degree", "Integer Math.024", "Value"), ("Iterations", "Integer Math.035", "Value"), ("Multiplicity", "Repeat Input.001", "Mult"), ("Removed Unique Knot Index", "Reroute.038", "Output"), ("Unique Knot", "Repeat Input.001", "Unique Knot"), )),
            "Group.006": ("GeometryNodeGroup", (812.16, -71.15), "Frame.008", (("Geometry", "Separate Geometry.001", "Selection"), ("Iterations", "Reroute.031", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (223.0, -232.62), "Frame.009", ()),
            "Index.004": ("GeometryNodeInputIndex", (51.75, -40.11), "Frame.011", ()),
            "Index.005": ("GeometryNodeInputIndex", (32.3, -40.03), "Frame.012", ()),
            "Integer Math.015": ("FunctionNodeIntegerMath", (74.37, -189.05), "Frame.009", (("Value", "Reroute.033", "Output"), ("Value#1", "Reroute.032", "Output"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (229.72, -156.85), "Frame.009", (("Value", "Domain Size.003", "Point Count"), ("Value#1", "Integer Math.015", "Value"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (62.95, -274.46), "Frame.009", (("Value", "Reroute.027", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (383.79, -335.35), "Frame.009", (("Value", "Index.003", "Index"), ("Value#1", "Integer Math.031", "Value"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (386.62, -295.16), "Frame.009", (("Value", "Index.003", "Index"), ("Value#1", "Integer Math.021", "Value"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (218.96, -305.03), "Frame.009", (("Value", "Integer Math.020", "Value"), ("Value#1", "Reroute.032", "Output"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (311.33, -71.33), "Frame.010", (("Value", "Reroute.027", "Output"), ("Value#1", "Reroute.031", "Output"), )),
            "Integer Math.025": ("FunctionNodeIntegerMath", (30.43, -121.47), "Frame.010", (("Value", "Reroute.033", "Output"), )),
            "Integer Math.026": ("FunctionNodeIntegerMath", (541.18, -78.44), "Frame.010", (("Value", "Integer Math.024", "Value"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Integer Math.027": ("FunctionNodeIntegerMath", (30.17, -80.86), "Frame.011", (("Value", "Integer Math.025", "Value"), )),
            "Integer Math.028": ("FunctionNodeIntegerMath", (726.28, 194.76), None, (("Value", "Integer Math.025", "Value"), )),
            "Integer Math.029": ("FunctionNodeIntegerMath", (1178.56, 208.56), None, (("Value", "Repeat Input.001", "Iteration"), )),
            "Integer Math.030": ("FunctionNodeIntegerMath", (1009.27, -131.77), None, (("Value", "Reroute.041", "Output"), ("Value#1", "Separate Bundle", "Multiplicity"), )),
            "Integer Math.031": ("FunctionNodeIntegerMath", (223.1, -344.37), "Frame.009", (("Value", "Integer Math.023", "Value"), )),
            "Integer Math.032": ("FunctionNodeIntegerMath", (35.07, -112.34), "Frame.013", (("Value", "Integer Math.022", "Value"), ("Value#1", "Integer Math.033", "Value"), )),
            "Integer Math.033": ("FunctionNodeIntegerMath", (31.44, -76.53), "Frame.013", (("Value", "Domain Size.004", "Point Count"), )),
            "Integer Math.034": ("FunctionNodeIntegerMath", (1406.5, -165.91), None, (("Value", "Sample Index.003", "Value"), ("Value#1", "Reroute.031", "Output"), )),
            "Integer Math.035": ("FunctionNodeIntegerMath", (1577.25, -161.46), None, (("Value", "Integer Math.034", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (757.44, -44.94), "Frame.009", (("Count", "Integer Math.019", "Value"), )),
            "Points.001": ("GeometryNodePoints", (30.35, -137.82), "Frame.008", (("Count", "Reroute.034", "Output"), )),
            "Position.001": ("GeometryNodeInputPosition", (386.85, -166.85), "Frame.009", ()),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (966.4, 239.15), None, (("Geometry", "Reroute.039", "Output"), ("Iterations", "Integer Math.028", "Value"), ("Mult", "Reroute.041", "Output"), ("Unique Knot", "Reroute.040", "Output"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1949.69, 160.18), None, (("Geometry", "Group.005", "Control Geom"), ("Mult", "Group.005", "Multiplicity"), ("Unique Knot", "Group.005", "Unique Knot"), )),
            "Reroute": ("NodeReroute", (796.43, -363.41), None, (("Input", "Integer Math.024", "Value"), )),
            "Reroute.024": ("NodeReroute", (35.21, -395.86), "Frame.007", (("Input", "Group Input", "Elevation"), )),
            "Reroute.025": ("NodeReroute", (35.21, -369.24), "Frame.007", (("Input", "Separate Bundle", "Degree"), )),
            "Reroute.026": ("NodeReroute", (631.86, -344.43), "Frame.007", (("Input", "Reroute.036", "Output"), )),
            "Reroute.027": ("NodeReroute", (794.73, -371.98), "Frame.007", (("Input", "Reroute.025", "Output"), )),
            "Reroute.028": ("NodeReroute", (2141.62, -335.09), "Frame.007", (("Input", "Switch.001", "Output"), )),
            "Reroute.029": ("NodeReroute", (2134.26, -319.36), "Frame.007", (("Input", "Reroute.030", "Output"), )),
            "Reroute.030": ("NodeReroute", (35.21, -316.01), "Frame.007", (("Input", "Separate Bundle", "Unique Knot"), )),
            "Reroute.031": ("NodeReroute", (754.05, -393.64), "Frame.007", (("Input", "Reroute.024", "Output"), )),
            "Reroute.032": ("NodeReroute", (35.21, -324.62), "Frame.009", (("Input", "Reroute.031", "Output"), )),
            "Reroute.033": ("NodeReroute", (854.13, -431.08), "Frame.007", (("Input", "Reroute.034", "Output"), )),
            "Reroute.034": ("NodeReroute", (35.21, -422.48), "Frame.007", (("Input", "Group.003", "Segment Count"), )),
            "Reroute.035": ("NodeReroute", (836.83, -341.97), "Frame.007", (("Input", "Reroute.026", "Output"), )),
            "Reroute.036": ("NodeReroute", (35.21, -342.62), "Frame.007", (("Input", "Group.003", "NURBS Form"), )),
            "Reroute.037": ("NodeReroute", (2124.13, -297.73), "Frame.007", (("Input", "Set Position.001", "Geometry"), )),
            "Reroute.038": ("NodeReroute", (1179.11, -32.98), None, (("Input", "Integer Math.029", "Value"), )),
            "Reroute.039": ("NodeReroute", (830.33, 75.64), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.040": ("NodeReroute", (837.31, 51.52), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.041": ("NodeReroute", (845.44, 35.24), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.042": ("NodeReroute", (1519.7, -671.25), "Frame.007", (("Input", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "Reroute.043": ("NodeReroute", (1841.65, -368.22), None, (("Input", "Reroute", "Output"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (2233.34, 247.02), None, (("Multiplicity", "Repeat Output.001", "Mult"), ("Segment CP", "Repeat Output.001", "Geometry"), ("Unique Knot", "Repeat Output.001", "Unique Knot"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (762.42, -88.25), "Frame.009", (("Geometry", "Reroute.042", "Output"), ("Index", "Integer Math.032", "Value"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (1209.53, -61.3), None, (("Geometry", "Reroute.039", "Output"), ("Index", "Reroute.038", "Output"), ("Value", "Integer Math.030", "Value"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-2051.09, 543.12), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (608.77, -35.97), "Frame.008", (("Geometry", "Reroute.026", "Output"), ("Selection", "Compare.004", "Result"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (924.68, -49.34), "Frame.009", (("Geometry", "Mesh Line.001", "Mesh"), ("Position", "Sample Index.002", "Value"), )),
            "Store Named Attribute.013": ("GeometryNodeStoreNamedAttribute", (2530.33, 180.16), None, (("Geometry", "SP - Store Segment Knot", "Segment CP"), ("Value", "Reroute.043", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (31.24, -116.41), "Frame.012", (("False", "Integer Math.026", "Value"), ("Switch", "Compare.007", "Result"), )),
        }