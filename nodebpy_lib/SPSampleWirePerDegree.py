from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.SPEvaluateCircle import SPEvaluateCircle
from nodebpy_lib.SPEvaluateCircleArc import SPEvaluateCircleArc
from nodebpy_lib.SPEvaluateNURBSSegment import SPEvaluateNURBSSegment
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPSampleWirePerDegree(CustomGeometryGroup):
    _name = "SP - Sample Wire Per Degree"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_sample_wire_per_degree", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire = tree.inputs.geometry("Wire")
        segment_index = tree.inputs.integer("Segment Index", 0)
        segment_count = tree.inputs.integer("Segment Count", 1, min_value=0)
        fallback_resolution = tree.inputs.integer("Fallback Resolution", 0)
        clamped = tree.inputs.boolean("Clamped", True)
        closed_wire = tree.inputs.boolean("Closed Wire", False)
        parametrisation_method = tree.inputs.integer("Parametrisation Method", 0, min_value=0, max_value=1)
        meshed_wire = tree.outputs.geometry("Meshed Wire")

        for_each = g.ForEachGeometryElementZone(geometry=g.Points(segment_count).props(hide=True))
        mesh = for_each.generated_items.geometry(name="Mesh")
        sp_isolate_segment = SPIsolateSegment(Wire=wire, **{"Segment index": segment_index, "Segment Count": segment_count, "Closed Wire": closed_wire}, Segment=for_each.index).props(width=160.0)
        sp_parametrize_segment_samples = SPParametrizeSegmentSamples(**{"Segment CP": sp_isolate_segment.o.segment}, Method=parametrisation_method).props(width=285.56)
        reroute = g.Reroute(input=fallback_resolution).props(width=19.0)
        reroute_1 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        domain_size = g.DomainSize(reroute_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = (domain_size.o.point_count - 1).props(hide=True)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        sp_evaluate_bezier_segment = SPEvaluateBezierSegment(**{"Control Geometry": reroute_2}, Resolution=integer_math, **{"Use Custom Evaluation Points": True, "Custom Evaluation Points": sp_parametrize_segment_samples.o.t_k}).props(width=251.23)
        reroute_3 = g.Reroute(input=closed_wire).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Fallback Resolution": fallback_resolution, "Segment Count": segment_count}, Clamped=g.Reroute(input=clamped).props(width=19.0), **{"On Closed Wire": reroute_3}).props(width=182.32)
        separate_bundle = g.SeparateBundle(sp_segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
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
        sp_evaluate_nurbs_segment = SPEvaluateNURBSSegment(**{"Control Geom": reroute_2}, Resolution=integer_math, Degree=degree.output, Cyclic=reroute_3).props(width=253.42)
        index_switch = g.IndexSwitch.geometry(segment_type.output, (sp_evaluate_bezier_segment, sp_evaluate_nurbs_segment, SPEvaluateCircleArc(**{"Segment CP": reroute_2}, Resolution=reroute).props(width=220.43), SPEvaluateCircle(**{"Segment CP": reroute_2}, Resolution=reroute).props(width=198.3)))
        index_switch >> mesh.input

        mesh.output >> meshed_wire

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1080.24, -79.98), None, (("Geometry", "Reroute.002", "Output"), )),
            "For Each Geometry Element Input.004": ("GeometryNodeForeachGeometryElementInput", (264.12, -20.3), None, (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output.004": ("GeometryNodeForeachGeometryElementOutput", (2011.77, -284.83), None, (("Mesh", "Index Switch.001", "Output"), )),
            "Group": ("GeometryNodeGroup", (1439.55, -540.15), None, (("Resolution", "Reroute", "Output"), ("Segment CP", "Reroute.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-154.72, -314.81), None, ()),
            "Group Output": ("NodeGroupOutput", (2198.6, -294.54), None, (("Meshed Wire", "For Each Geometry Element Output.004", "Mesh"), )),
            "Group.001": ("GeometryNodeGroup", (1452.96, -787.39), None, (("Resolution", "Reroute", "Output"), ("Segment CP", "Reroute.003", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (892.86, -202.11), None, (("Clamped", "Reroute.005", "Output"), ("Fallback Resolution", "Group Input", "Fallback Resolution"), ("On Closed Wire", "Reroute.004", "Output"), ("Segment CP", "Group.006", "Segment"), ("Segment Count", "Group Input", "Segment Count"), )),
            "Group.004": ("GeometryNodeGroup", (990.54, 141.28), None, (("Method", "Group Input", "Parametrisation Method"), ("Segment CP", "Group.006", "Segment"), )),
            "Group.005": ("GeometryNodeGroup", (1408.93, 46.71), None, (("Control Geometry", "Reroute.003", "Output"), ("Custom Evaluation Points", "Group.004", "t_k"), ("Resolution", "Integer Math", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (583.3, -22.88), None, (("Closed Wire", "Group Input", "Closed Wire"), ("Segment", "For Each Geometry Element Input.004", "Index"), ("Segment Count", "Group Input", "Segment Count"), ("Segment index", "Group Input", "Segment Index"), ("Wire", "Group Input", "Wire"), )),
            "Group.009": ("GeometryNodeGroup", (1408.65, -208.47), None, (("Control Geom", "Reroute.003", "Output"), ("Cyclic", "Reroute.004", "Output"), ("Degree", "Separate Bundle.002", "Degree"), ("Resolution", "Integer Math", "Value"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1823.01, -305.94), None, (("0", "Group.005", "Meshed Bezier Segment"), ("1", "Group.009", "Geometry"), ("2", "Group", "Meshed Arc"), ("3", "Group.001", "Mesh"), ("Index", "Separate Bundle.002", "Segment Type"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (1079.89, -116.22), None, (("Value", "Domain Size.001", "Point Count"), )),
            "Points.003": ("GeometryNodePoints", (78.44, -113.82), None, (("Count", "Group Input", "Segment Count"), )),
            "Reroute": ("NodeReroute", (1341.1, -751.46), None, (("Input", "Group Input", "Fallback Resolution"), )),
            "Reroute.002": ("NodeReroute", (1005.91, -45.21), None, (("Input", "Group.006", "Segment"), )),
            "Reroute.003": ("NodeReroute", (1272.01, -64.44), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.004": ("NodeReroute", (729.87, -409.92), None, (("Input", "Group Input", "Closed Wire"), )),
            "Reroute.005": ("NodeReroute", (726.72, -387.4), None, (("Input", "Group Input", "Clamped"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (1119.53, -249.47), None, (("Bundle", "Group.003", "Segment Info"), )),
        }