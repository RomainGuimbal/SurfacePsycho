from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierSegmentList import SPEvaluateBezierSegmentList
from nodebpy_lib.SPEvaluateCircle import SPEvaluateCircle
from nodebpy_lib.SPEvaluateCircleArc import SPEvaluateCircleArc
from nodebpy_lib.SPEvaluateEllipse import SPEvaluateEllipse
from nodebpy_lib.SPEvaluateEllipseArc import SPEvaluateEllipseArc
from nodebpy_lib.SPEvaluateNURBSSegment import SPEvaluateNURBSSegment


class SPEvaluateSegment(CustomGeometryGroup):
    _name = "SP - Evaluate Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_evaluate_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        lines_as_2_points = tree.inputs.boolean("Lines as 2 points", False)
        use_custom_evaluation_points = tree.inputs.boolean("Use Custom Evaluation Points", False)
        custom_evaluation_points = tree.inputs.float("Custom Evaluation Points", 0.0)
        segment_info = tree.inputs.bundle("Segment Info")
        meshed = tree.outputs.geometry("Meshed")
        arcs_info = tree.outputs.bundle("Arcs Info")

        reroute = g.Reroute(input=use_custom_evaluation_points).props(width=19.0)
        reroute_1 = g.Reroute(input=custom_evaluation_points).props(width=19.0)
        reroute_2 = g.Reroute(input=segment_cp).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info, define_signature=True)
        separate_bundle.items.string("Type")
        segment_type = separate_bundle.items.integer("Segment Type")
        separate_bundle.items.integer("Point Count")
        degree = separate_bundle.items.integer("Degree")
        resolution = separate_bundle.items.integer("Resolution")
        separate_bundle.items.geometry("Knot Support")
        knot = separate_bundle.items.float("Knot")
        separate_bundle.items.float("Unique Knot")
        separate_bundle.items.integer("Multiplicity")
        separate_bundle.items.integer("Compact Knot Length")
        separate_bundle.items.matrix("Scaled Basis")
        min_parameter = separate_bundle.items.float("Min Parameter")
        max_parameter = separate_bundle.items.float("Max Parameter")
        separate_bundle.items.boolean("Rational")
        clamped = separate_bundle.items.boolean("Clamped")
        cyclic = separate_bundle.items.boolean("Cyclic")
        reroute_3 = g.Reroute(input=resolution.output).props(width=19.0)
        sp_evaluate_circle_arc = SPEvaluateCircleArc(**{"Segment CP": reroute_2}, Resolution=reroute_3, **{"Use Custom t": reroute, "Custom t Angle": reroute_1}).props(width=268.49)
        sp_evaluate_circle = SPEvaluateCircle(**{"Segment CP": reroute_2}, Resolution=reroute_3, **{"Use Custom t": reroute, "Custom t Angle": reroute_1}).props(width=272.83)
        sp_evaluate_ellipse = SPEvaluateEllipse(**{"Segment CP": reroute_2}, Resolution=reroute_3, **{"Use Custom t": reroute, "Custom t": reroute_1}).props(width=276.74)
        sp_evaluate_bezier_segment_list = SPEvaluateBezierSegmentList(**{"Control Geometry": reroute_2}, Resolution=reroute_3, **{"Use Custom Evaluation Points": reroute, "Custom Evaluation Points": reroute_1}).props(width=264.33)
        with g.Frame("straight lines"):
            reroute_4 = g.Reroute(input=segment_cp).props(width=19.0)
            domain_size = g.DomainSize(reroute_4).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            boolean_math = (g.Compare.integer.equal(domain_size.o.point_count, 2).o.result & lines_as_2_points).props(hide=True)
            remove_named_attribute = g.RemoveNamedAttribute(geometry=reroute_4, pattern_mode="Wildcard", name="*").props(width=170.0, warning_propagation="NONE")
            switch = boolean_math.switch.geometry(sp_evaluate_bezier_segment_list, remove_named_attribute)
        sp_evaluate_ellipse_arc = SPEvaluateEllipseArc(**{"Segment CP": reroute_2}, Resolution=reroute_3, **{"Use Custom t": reroute, "Custom t": reroute_1}).props(width=276.74)
        sp_evaluate_nurbs_segment = SPEvaluateNURBSSegment(**{"Control Geom": reroute_2}, Resolution=reroute_3, Degree=degree.output, Knot=knot.output, Clamped=clamped.output, Cyclic=cyclic.output, **{"Use Custom t": reroute, "Custom t": reroute_1, "Min Parameter": min_parameter.output, "Max Parameter": max_parameter.output}).props(width=266.42)
        reroute_5 = g.Reroute(input=g.Reroute(input=segment_type.output).props(width=19.0).o.output).props(width=19.0)
        index_switch = g.IndexSwitch.vector(reroute_5, ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), sp_evaluate_circle_arc.o.center, sp_evaluate_circle.o.center, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))).props(hide_inputs=["0", "1", "4", "5", ""])
        index_switch_1 = g.IndexSwitch.float(reroute_5, (0.0, 0.0, sp_evaluate_circle_arc.o.radius, sp_evaluate_circle.o.raduis, 0.0, 0.0)).props(hide_inputs=["0", "1", "4", "5", ""])
        index_switch_2 = g.IndexSwitch.float(reroute_5, (0.0, 0.0, 0.0, 0.0, sp_evaluate_ellipse_arc.o.a_radius, sp_evaluate_ellipse.o.a_radius)).props(hide_inputs=["0", "1", "2", "3", ""])
        index_switch_3 = g.IndexSwitch.float(reroute_5, (0.0, 0.0, 0.0, 0.0, sp_evaluate_ellipse_arc.o.b_radius, sp_evaluate_ellipse.o.b_radius)).props(hide_inputs=["0", "1", "2", "3", ""])
        index_switch_4 = g.IndexSwitch.matrix(reroute_5, (None, None, None, None, sp_evaluate_ellipse_arc.o.basis, sp_evaluate_ellipse.o.basis)).props(hide_inputs=["0", "1", "2", "3", ""])
        index_switch_5 = g.IndexSwitch.matrix(reroute_5, (None, None, sp_evaluate_circle_arc.o.scaled_basis, sp_evaluate_circle.o.scaled_basis, sp_evaluate_ellipse_arc.o.scaled_basis, sp_evaluate_ellipse.o.scaled_basis)).props(hide_inputs=["0", "1", ""])
        combine_bundle = g.CombineBundle()
        combine_bundle.items.vector(index_switch, "Center")
        combine_bundle.items.float(index_switch_1, "Radius")
        combine_bundle.items.matrix(index_switch_4, "Basis")
        combine_bundle.items.matrix(index_switch_5, "Scaled Basis")
        combine_bundle.items.float(index_switch_2, "a radius")
        combine_bundle.items.float(index_switch_3, "b radius")
        (
            g.IndexSwitch.geometry(reroute_5, (switch, sp_evaluate_nurbs_segment, sp_evaluate_circle_arc, sp_evaluate_circle, sp_evaluate_ellipse_arc, sp_evaluate_ellipse))
            >> meshed
        )

        combine_bundle.o.bundle >> arcs_info

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (441.13, -89.43), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "Lines as 2 points"), )),
            "Combine Bundle": ("NodeCombineBundle", (905.92, -89.28), None, (("Basis", "Index Switch.007", "Output"), ("Center", "Index Switch.003", "Output"), ("Radius", "Index Switch.004", "Output"), ("Scaled Basis", "Index Switch.008", "Output"), ("a radius", "Index Switch.005", "Output"), ("b radius", "Index Switch.006", "Output"), )),
            "Compare": ("FunctionNodeCompare", (235.01, -36.21), "Frame", (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (70.71, -135.26), "Frame", (("Geometry", "Reroute.001", "Output"), )),
            "Frame": ("NodeFrame", (-353.97, 965.68), None, ()),
            "Group": ("GeometryNodeGroup", (-50.71, 99.96), None, (("Custom t Angle", "Reroute.006", "Output"), ("Resolution", "Reroute.002", "Output"), ("Segment CP", "Reroute.014", "Output"), ("Use Custom t", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-956.06, 402.28), None, ()),
            "Group Output": ("NodeGroupOutput", (1102.8, 71.4), None, (("Arcs Info", "Combine Bundle", "Bundle"), ("Meshed", "Index Switch.002", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-46.54, -141.04), None, (("Custom t Angle", "Reroute.006", "Output"), ("Resolution", "Reroute.002", "Output"), ("Segment CP", "Reroute.014", "Output"), ("Use Custom t", "Reroute.004", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-51.82, -639.35), None, (("Custom t", "Reroute.006", "Output"), ("Resolution", "Reroute.002", "Output"), ("Segment CP", "Reroute.014", "Output"), ("Use Custom t", "Reroute.004", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (-51.39, 587.67), None, (("Control Geometry", "Reroute.014", "Output"), ("Custom Evaluation Points", "Reroute.006", "Output"), ("Resolution", "Reroute.002", "Output"), ("Use Custom Evaluation Points", "Reroute.004", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (-49.19, -380.43), None, (("Custom t", "Reroute.006", "Output"), ("Resolution", "Reroute.002", "Output"), ("Segment CP", "Reroute.014", "Output"), ("Use Custom t", "Reroute.004", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (-50.27, 412.9), None, (("Clamped", "Separate Bundle", "Clamped"), ("Control Geom", "Reroute.014", "Output"), ("Custom t", "Reroute.006", "Output"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Resolution", "Reroute.002", "Output"), ("Use Custom t", "Reroute.004", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (596.43, 614.56), None, (("0", "Switch", "Output"), ("1", "Group.009", "Geometry"), ("2", "Group", "Meshed Arc"), ("3", "Group.001", "Mesh"), ("4", "Group.007", "Meshed Ellipse"), ("5", "Group.004", "Meshed Ellipse"), ("Index", "Reroute.005", "Output"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (603.38, 330.91), None, (("2", "Group", "Center"), ("3", "Group.001", "Center"), ("Index", "Reroute.005", "Output"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (604.2, 134.99), None, (("2", "Group", "Radius"), ("3", "Group.001", "Raduis"), ("Index", "Reroute.005", "Output"), )),
            "Index Switch.005": ("GeometryNodeIndexSwitch", (585.73, -425.65), None, (("4", "Group.007", "a radius"), ("5", "Group.004", "a radius"), ("Index", "Reroute.005", "Output"), )),
            "Index Switch.006": ("GeometryNodeIndexSwitch", (577.7, -612.08), None, (("4", "Group.007", "b radius"), ("5", "Group.004", "b radius"), ("Index", "Reroute.005", "Output"), )),
            "Index Switch.007": ("GeometryNodeIndexSwitch", (598.77, -39.19), None, (("4", "Group.007", "Basis"), ("5", "Group.004", "Basis"), ("Index", "Reroute.005", "Output"), )),
            "Index Switch.008": ("GeometryNodeIndexSwitch", (592.4, -211.48), None, (("2", "Group", "Scaled Basis"), ("3", "Group.001", "Scaled Basis"), ("4", "Group.007", "Scaled Basis"), ("5", "Group.004", "Scaled Basis"), ("Index", "Reroute.005", "Output"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (438.4, -157.04), "Frame", (("Geometry", "Reroute.001", "Output"), )),
            "Reroute": ("NodeReroute", (-119.76, 642.92), None, (("Input", "Separate Bundle", "Segment Type"), )),
            "Reroute.001": ("NodeReroute", (35.21, -191.75), "Frame", (("Input", "Group Input", "Segment CP"), )),
            "Reroute.002": ("NodeReroute", (-263.7, 253.3), None, (("Input", "Separate Bundle", "Resolution"), )),
            "Reroute.004": ("NodeReroute", (-381.0, -248.17), None, (("Input", "Group Input", "Use Custom Evaluation Points"), )),
            "Reroute.005": ("NodeReroute", (431.36, 643.4), None, (("Input", "Reroute", "Output"), )),
            "Reroute.006": ("NodeReroute", (-381.0, -271.1), None, (("Input", "Group Input", "Custom Evaluation Points"), )),
            "Reroute.014": ("NodeReroute", (-263.7, 406.98), None, (("Input", "Group Input", "Segment CP"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-533.4, 316.67), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (663.49, -93.64), "Frame", (("False", "Group.006", "Meshed Bezier Segment"), ("Switch", "Boolean Math", "Boolean"), ("True", "Remove Named Attribute", "Geometry"), )),
        }