from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.SPEvaluateCircle import SPEvaluateCircle
from nodebpy_lib.SPEvaluateCircleArc import SPEvaluateCircleArc
from nodebpy_lib.SPEvaluateEllipse import SPEvaluateEllipse
from nodebpy_lib.SPEvaluateEllipseArc import SPEvaluateEllipseArc
from nodebpy_lib.SPEvaluateNURBSSegment import SPEvaluateNURBSSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class OLDSampleSegment(CustomGeometryGroup):
    _name = "OLD Sample Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_sample_segment_old", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        segment_count = tree.inputs.integer("Segment Count", 0)
        clamped = tree.inputs.boolean("Clamped", True)
        periodic = tree.inputs.boolean("Periodic", False)
        resolution = tree.inputs.integer("Resolution", 0)
        skip_straight = tree.inputs.boolean("Skip Straight", False)
        output = tree.outputs.geometry("Output")

        sp_segment_info = SPSegmentInfo(**{"Segment CP": cp, "Fallback Resolution": 0, "Segment Count": segment_count}, Clamped=clamped, **{"On Closed Wire": periodic}).props(width=182.32)
        with g.Frame("Uniform"):
            index = g.Index()
            reroute = g.Reroute(input=resolution).props(width=19.0)
            sample_index = g.SampleIndex.point.float(g.MeshLine((reroute.o.output + 1).props(hide=True)).props(hide=True), (index.o.index / reroute).props(hide=True), index).props(hide=True)
        reroute_1 = g.Reroute(input=resolution).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=cp).props(width=19.0)
        separate_bundle = g.SeparateBundle(sp_segment_info)
        type = separate_bundle.items.integer("Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="")
        knot = separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        map_range = sample_index.o.value.map_range(to_min=min_parameter.output, to_max=max_parameter.output, clamp=False)
        sp_evaluate_circle_arc = SPEvaluateCircleArc(**{"Segment CP": reroute_3}, Resolution=reroute_2, **{"Use Custom t": True, "Custom t Angle": map_range}).props(width=220.43)
        sp_evaluate_circle = SPEvaluateCircle(**{"Segment CP": reroute_3}, Resolution=reroute_2, **{"Use Custom t": True, "Custom t Angle": map_range}).props(width=198.3)
        sp_evaluate_ellipse_arc = SPEvaluateEllipseArc(**{"Segment CP": reroute_3}, Resolution=reroute_2, **{"Use Custom t": True, "Custom t": map_range}).props(width=220.43)
        sp_evaluate_ellipse = SPEvaluateEllipse(**{"Segment CP": reroute_3}, Resolution=reroute_2, **{"Use Custom t": True, "Custom t": map_range}).props(width=198.3)
        sp_evaluate_bezier_segment = SPEvaluateBezierSegment(**{"Control Geometry": reroute_3, "CP Count": point_count.output}, Resolution=reroute_1, **{"Use Custom Evaluation Points": True, "Custom Evaluation Points": map_range}).props(width=251.23)
        sp_evaluate_nurbs_segment = SPEvaluateNURBSSegment(**{"Control Geom": reroute_3}, Resolution=reroute_1, Degree=degree.output, Knot=knot.output, Cyclic=periodic, **{"Use Custom t": True, "Custom t": map_range}).props(width=253.42)
        index_switch = g.IndexSwitch.geometry(type.output, (sp_evaluate_bezier_segment, sp_evaluate_nurbs_segment, sp_evaluate_circle_arc, sp_evaluate_circle, sp_evaluate_ellipse_arc, sp_evaluate_ellipse))
        (
            (g.Compare.integer.equal(point_count.output, 2).o.result & skip_straight).switch.geometry(index_switch, reroute_3)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (611.61, 767.41), None, (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Group Input", "Skip Straight"), )),
            "Compare.001": ("FunctionNodeCompare", (406.81, 770.02), None, (("A", "Separate Bundle", "Point Count"), )),
            "Frame.001": ("NodeFrame", (-696.52, -183.35), None, ()),
            "Group": ("GeometryNodeGroup", (388.06, -117.79), None, (("Custom t Angle", "Map Range.001", "Result"), ("Resolution", "Reroute", "Output"), ("Segment CP", "Reroute.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1340.38, 328.59), None, ()),
            "Group Output": ("NodeGroupOutput", (1391.13, 131.7), None, (("Output", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (395.89, -353.61), None, (("Custom t Angle", "Map Range.001", "Result"), ("Resolution", "Reroute", "Output"), ("Segment CP", "Reroute.003", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (387.31, -590.17), None, (("Custom t", "Map Range.001", "Result"), ("Resolution", "Reroute", "Output"), ("Segment CP", "Reroute.003", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-528.02, 41.01), None, (("Clamped", "Group Input", "Clamped"), ("On Closed Wire", "Group Input", "Periodic"), ("Segment CP", "Group Input", "CP"), ("Segment Count", "Group Input", "Segment Count"), )),
            "Group.004": ("GeometryNodeGroup", (401.58, -853.91), None, (("Custom t", "Map Range.001", "Result"), ("Resolution", "Reroute", "Output"), ("Segment CP", "Reroute.003", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (371.54, 437.55), None, (("CP Count", "Separate Bundle", "Point Count"), ("Control Geometry", "Reroute.003", "Output"), ("Custom Evaluation Points", "Map Range.001", "Result"), ("Resolution", "Reroute.001", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (369.57, 190.78), None, (("Control Geom", "Reroute.003", "Output"), ("Custom t", "Map Range.001", "Result"), ("Cyclic", "Group Input", "Periodic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Resolution", "Reroute.001", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (61.07, -80.26), "Frame.001", ()),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (780.59, 211.72), None, (("0", "Group.005", "Meshed Bezier Segment"), ("1", "Group.009", "Geometry"), ("2", "Group", "Meshed Arc"), ("3", "Group.001", "Mesh"), ("4", "Group.002", "Meshed Ellipse"), ("5", "Group.004", "Meshed Ellipse"), ("Index", "Separate Bundle", "Type"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (62.67, -40.02), "Frame.001", (("Value", "Reroute.002", "Output"), )),
            "Map Range.001": ("ShaderNodeMapRange", (-18.18, -18.55), None, (("To Max", "Separate Bundle", "Max Parameter"), ("To Min", "Separate Bundle", "Min Parameter"), ("Value", "Sample Index", "Value"), )),
            "Math": ("ShaderNodeMath", (232.68, -111.18), "Frame.001", (("Value", "Index", "Index"), ("Value#1", "Reroute.002", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (240.32, -52.26), "Frame.001", (("Count", "Integer Math", "Value"), )),
            "Reroute": ("NodeReroute", (106.48, -596.45), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (121.95, 203.18), None, (("Input", "Group Input", "Resolution"), )),
            "Reroute.002": ("NodeReroute", (35.21, -125.92), "Frame.001", (("Input", "Group Input", "Resolution"), )),
            "Reroute.003": ("NodeReroute", (259.72, 479.91), None, (("Input", "Group Input", "CP"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (441.39, -90.83), "Frame.001", (("Geometry", "Mesh Line", "Mesh"), ("Index", "Index", "Index"), ("Value", "Math", "Value"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-250.68, 293.75), None, (("Bundle", "Group.003", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (932.66, 711.52), None, (("False", "Index Switch.001", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Reroute.003", "Output"), )),
        }