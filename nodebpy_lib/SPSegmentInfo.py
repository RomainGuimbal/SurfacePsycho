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