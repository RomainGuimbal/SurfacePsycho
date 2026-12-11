import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.SPCircleInfo import SPCircleInfo
from nodebpy_lib.SPEllipseArcInfo import SPEllipseArcInfo
from nodebpy_lib.SPEllipseInfo import SPEllipseInfo
from nodebpy_lib.SPPrepareKnot import SPPrepareKnot
from nodebpy_lib.SPSegmentType import SPSegmentType
from nodebpy_lib.utils.SPIsRational import SPIsRational


class SPSegmentInfo(CustomGeometryGroup):
    _name = "SP - Segment Info"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_segment_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        fallback_resolution = tree.inputs.integer("Fallback Resolution", 16, description="Which element to retrieve a value from on the geometry", min_value=1, structure_type="SINGLE", force_non_field=True)
        segment_count = tree.inputs.integer("Segment Count", 1, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True)
        on_closed_wire = tree.inputs.boolean("On Closed Wire", False)
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, min_value=0, max_value=10, structure_type="SINGLE", force_non_field=True)
        overwrite_knot = tree.inputs.boolean("Overwrite Knot", False, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.outputs.bundle("Segment Info")

        sp_is_rational = SPIsRational(Geometry=segment_cp).props(width=180.0)
        sp_segment_type = SPSegmentType(**{"Segment CP": segment_cp, "Segment Count": segment_count}, Clamped=clamped, **{"Closed Wire": on_closed_wire, "Is Rational": sp_is_rational}).props(width=226.91)
        reroute = g.Reroute(input=segment_cp).props(width=19.0)
        with g.Frame("Resolution"):
            named_attribute = g.NamedAttribute.integer("segment_resolution")
            switch = g.SampleIndex.point.boolean(reroute, named_attribute.o.exists).props(hide=True).o.value.switch.integer(fallback_resolution, g.SampleIndex.point.integer(reroute, named_attribute.o.attribute).props(hide=True))
        domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        with g.Frame():
            _reroute_1 = g.Reroute().props(label="0 Bezier", width=19.0)
            _reroute_2 = g.Reroute().props(label="1 Nurbs", width=19.0)
            _reroute_3 = g.Reroute().props(label="2 Circle Arc", width=19.0)
            _reroute_4 = g.Reroute().props(label="3 Circle", width=19.0)
            _reroute_5 = g.Reroute().props(label="4 Ellipse Arc", width=19.0)
            _reroute_6 = g.Reroute().props(label="5 Ellipse", width=19.0)
        reroute_7 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        reroute_8 = g.Reroute(input=sp_segment_type.o.degree).props(width=19.0)
        with g.Frame():
            reroute_9 = g.Reroute(input=sp_segment_type.o.segment_type).props(width=19.0)
            compare = g.Compare.integer.equal(reroute_9, 1)
            with g.Frame("Knot"):
                reroute_10 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
                reroute_11 = g.Reroute(input=sp_segment_type.o.cyclic).props(width=19.0)
                reroute_12 = g.Reroute(input=clamped).props(width=19.0)
                reroute_13 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_14 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
                sp_prepare_knot = SPPrepareKnot(**{"Segment CP": reroute_13}, Count=reroute_10, Degree=reroute_14, Clamped=reroute_12, Cyclic=reroute_11, **{"Auto Knot Method": auto_knot_method, "Overwrite Knot": overwrite_knot}).props(width=199.34)
            switch_1 = compare.o.result.switch.geometry(true=sp_prepare_knot)
            switch_2 = compare.o.result.switch.float(true=sp_prepare_knot.o.knot)
            switch_3 = compare.o.result.switch.float(true=sp_prepare_knot.o.unique_knot)
            switch_4 = compare.o.result.switch.integer(true=sp_prepare_knot.o.multiplicity)
            switch_5 = compare.o.result.switch.integer(true=sp_prepare_knot.o.compact_knot_length)
        with g.Frame():
            reroute_15 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            sp_arc_info = SPArcInfo(Geometry=reroute_15).props(width=180.0)
            sp_ellipse_arc_info = SPEllipseArcInfo(CP=reroute_15).props(width=182.81)
            reroute_16 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            index_switch = g.IndexSwitch.matrix(reroute_16, (None, None, sp_arc_info.o.scaled_basis, SPCircleInfo(Input=reroute_15).props(width=180.0).o.scaled_basis, sp_ellipse_arc_info.o.scaled_basis, SPEllipseInfo(Input=reroute_15).props(width=186.11).o.scaled_basis))
            index_switch_1 = g.IndexSwitch.float(reroute_16, (0.0, sp_prepare_knot.o.min_parameter, sp_arc_info.o.start_angle, -math.pi, sp_ellipse_arc_info.o.start_angle_before_perspective, -math.pi))
            index_switch_2 = g.IndexSwitch.float(reroute_16, (1.0, sp_prepare_knot.o.max_parameter, sp_arc_info.o.end_angle, math.pi, sp_ellipse_arc_info.o.range_angle_before_perspective, math.pi))
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.string("SegmentInfo", "Type")
        combine_bundle.items.integer(reroute_9, "Segment Type", structure_type="SINGLE")
        combine_bundle.items.integer(reroute_10, "Point Count", structure_type="SINGLE")
        combine_bundle.items.integer(reroute_14, "Degree", structure_type="SINGLE")
        combine_bundle.items.integer(g.Reroute(input=switch).props(width=19.0), "Resolution", structure_type="SINGLE")
        combine_bundle.items.geometry(switch_1, "Knot Support")
        combine_bundle.items.float(switch_2, "Knot")
        combine_bundle.items.float(switch_3, "Unique Knot")
        combine_bundle.items.integer(switch_4, "Multiplicity")
        combine_bundle.items.integer(switch_5, "Compact Knot Length", structure_type="SINGLE")
        combine_bundle.items.matrix(index_switch, "Scaled Basis", structure_type="SINGLE")
        combine_bundle.items.float(index_switch_1, "Min Parameter", structure_type="SINGLE")
        combine_bundle.items.float(index_switch_2, "Max Parameter", structure_type="SINGLE")
        combine_bundle.items.boolean(sp_is_rational, "Rational", structure_type="SINGLE")
        combine_bundle.items.boolean(reroute_12, "Clamped", structure_type="SINGLE")
        combine_bundle.items.boolean(reroute_11, "Cyclic", structure_type="SINGLE")
        _warning = g.Warning(show=sp_segment_type.o.degree > 25, message="Degree cannot exceed 25").props(width=174.53)

        combine_bundle.o.bundle >> segment_info

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle.002": ("NodeCombineBundle", (2401.79, 161.29), None, (("Clamped", "Reroute.035", "Output"), ("Compact Knot Length", "Switch.009", "Output"), ("Cyclic", "Reroute.034", "Output"), ("Degree", "Reroute.023", "Output"), ("Knot", "Switch.002", "Output"), ("Knot Support", "Switch", "Output"), ("Max Parameter", "Index Switch.001", "Output"), ("Min Parameter", "Index Switch", "Output"), ("Multiplicity", "Switch.008", "Output"), ("Point Count", "Reroute.028", "Output"), ("Rational", "Group", "Is Rational"), ("Resolution", "Reroute.009", "Output"), ("Scaled Basis", "Index Switch.002", "Output"), ("Segment Type", "Reroute.004", "Output"), ("Unique Knot", "Switch.006", "Output"), )),
            "Compare": ("FunctionNodeCompare", (363.83, -86.73), "Frame.009", (("A", "Reroute.004", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (746.57, 372.35), None, (("A", "Group.002", "Degree"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (657.28, -131.4), None, (("Geometry", "Reroute.001", "Output"), )),
            "Frame": ("NodeFrame", (461.12, -525.67), None, ()),
            "Frame.003": ("NodeFrame", (30.18, -400.73), "Frame.009", ()),
            "Frame.004": ("NodeFrame", (596.83, 499.56), None, ()),
            "Frame.009": ("NodeFrame", (1202.13, 309.71), None, ()),
            "Frame.011": ("NodeFrame", (1429.88, -581.29), None, ()),
            "Group": ("GeometryNodeGroup", (142.6, 117.45), None, (("Geometry", "Group Input", "Segment CP"), )),
            "Group Input": ("NodeGroupInput", (-171.39, -55.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2640.34, 164.09), None, (("Segment Info", "Combine Bundle.002", "Bundle"), )),
            "Group.001": ("GeometryNodeGroup", (155.24, -36.03), "Frame.003", (("Auto Knot Method", "Group Input", "Auto Knot Method"), ("Clamped", "Reroute.035", "Output"), ("Count", "Reroute.028", "Output"), ("Cyclic", "Reroute.034", "Output"), ("Degree", "Reroute.023", "Output"), ("Overwrite Knot", "Group Input", "Overwrite Knot"), ("Segment CP", "Reroute.036", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (451.07, 196.8), None, (("Clamped", "Group Input", "Clamped"), ("Closed Wire", "Group Input", "On Closed Wire"), ("Is Rational", "Group", "Is Rational"), ("Segment CP", "Group Input", "Segment CP"), ("Segment Count", "Group Input", "Segment Count"), )),
            "Group.011": ("GeometryNodeGroup", (98.69, -30.03), "Frame.011", (("Geometry", "Reroute.022", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (101.24, -300.03), "Frame.011", (("Input", "Reroute.022", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (101.24, -472.86), "Frame.011", (("CP", "Reroute.022", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (101.24, -756.92), "Frame.011", (("Input", "Reroute.022", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (407.75, -348.28), "Frame.011", (("1", "Group.001", "Min Parameter"), ("2", "Group.011", "Start Angle"), ("4", "Group.014", "Start Angle before perspective"), ("Index", "Reroute.038", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (409.99, -642.97), "Frame.011", (("1", "Group.001", "Max Parameter"), ("2", "Group.011", "End Angle"), ("4", "Group.014", "Range Angle before perspective"), ("Index", "Reroute.038", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (408.85, -50.59), "Frame.011", (("2", "Group.011", "Scaled Basis"), ("3", "Group.012", "Scaled Basis"), ("4", "Group.014", "Scaled Basis"), ("5", "Group.017", "Scaled Basis"), ("Index", "Reroute.038", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.05, -64.46), "Frame", ()),
            "Reroute.001": ("NodeReroute", (569.49, -152.92), None, (("Input", "Group Input", "Segment CP"), )),
            "Reroute.002": ("NodeReroute", (36.14, -35.21), "Frame.004", ()),
            "Reroute.003": ("NodeReroute", (36.14, -71.33), "Frame.004", ()),
            "Reroute.004": ("NodeReroute", (216.4, -256.33), "Frame.009", (("Input", "Group.002", "Segment Type"), )),
            "Reroute.005": ("NodeReroute", (36.14, -106.8), "Frame.004", ()),
            "Reroute.006": ("NodeReroute", (36.14, -144.46), "Frame.004", ()),
            "Reroute.009": ("NodeReroute", (1994.15, -537.53), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.015": ("NodeReroute", (936.22, -202.33), None, (("Input", "Domain Size.002", "Point Count"), )),
            "Reroute.020": ("NodeReroute", (35.21, -181.75), "Frame.004", ()),
            "Reroute.021": ("NodeReroute", (35.21, -219.4), "Frame.004", ()),
            "Reroute.022": ("NodeReroute", (35.21, -396.59), "Frame.011", (("Input", "Reroute.036", "Output"), )),
            "Reroute.023": ("NodeReroute", (35.21, -242.58), "Frame.003", (("Input", "Reroute.055", "Output"), )),
            "Reroute.028": ("NodeReroute", (35.21, -209.58), "Frame.003", (("Input", "Reroute.015", "Output"), )),
            "Reroute.034": ("NodeReroute", (35.21, -341.58), "Frame.003", (("Input", "Group.002", "Cyclic"), )),
            "Reroute.035": ("NodeReroute", (35.21, -308.58), "Frame.003", (("Input", "Group Input", "Clamped"), )),
            "Reroute.036": ("NodeReroute", (35.21, -275.58), "Frame.003", (("Input", "Reroute.001", "Output"), )),
            "Reroute.038": ("NodeReroute", (332.67, -68.9), "Frame.011", (("Input", "Reroute.004", "Output"), )),
            "Reroute.055": ("NodeReroute", (924.61, -230.64), None, (("Input", "Group.002", "Degree"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (256.87, -122.37), "Frame", (("Geometry", "Reroute.001", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (254.53, -166.58), "Frame", (("Geometry", "Reroute.001", "Output"), ("Value", "Named Attribute", "Attribute"), )),
            "Switch": ("GeometryNodeSwitch", (583.51, -30.09), "Frame.009", (("Switch", "Compare", "Result"), ("True", "Group.001", "Support"), )),
            "Switch.001": ("GeometryNodeSwitch", (459.21, -36.06), "Frame", (("False", "Group Input", "Fallback Resolution"), ("Switch", "Sample Index", "Value"), ("True", "Sample Index.001", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (583.51, -187.52), "Frame.009", (("Switch", "Compare", "Result"), ("True", "Group.001", "Knot"), )),
            "Switch.006": ("GeometryNodeSwitch", (583.51, -344.95), "Frame.009", (("Switch", "Compare", "Result"), ("True", "Group.001", "Unique Knot"), )),
            "Switch.008": ("GeometryNodeSwitch", (583.51, -501.23), "Frame.009", (("Switch", "Compare", "Result"), ("True", "Group.001", "Multiplicity"), )),
            "Switch.009": ("GeometryNodeSwitch", (583.51, -661.87), "Frame.009", (("Switch", "Compare", "Result"), ("True", "Group.001", "Compact Knot Length"), )),
            "Warning": ("GeometryNodeWarning", (908.94, 372.76), None, (("Show", "Compare.001", "Result"), )),
        }