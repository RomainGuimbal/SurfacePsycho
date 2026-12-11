from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPDetectedSegmentTypesToType import SPDetectedSegmentTypesToType


class SPSegmentType(CustomGeometryGroup):
    _name = "SP - Segment Type"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_segment_type", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        segment_count = tree.inputs.integer("Segment Count", 0, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True, structure_type="SINGLE", force_non_field=True)
        closed_wire = tree.inputs.boolean("Closed Wire", False, structure_type="SINGLE", force_non_field=True)
        is_rational = tree.inputs.boolean("Is Rational", False, structure_type="SINGLE", force_non_field=True)
        segment_type = tree.outputs.integer("Segment Type")
        degree = tree.outputs.integer("Degree")
        cyclic = tree.outputs.boolean("Cyclic")

        with g.Frame("Is Cycilc"):
            sample_index = g.SampleIndex.spline.boolean(g.MeshToCurve(segment_cp).props(hide=True), g.IsSplineCyclic()).props(hide=True)
            boolean_math = ((segment_count <= 1).props(hide=True) & (closed_wire | sample_index).props(hide=True)).props(width=100.0, hide=True)
        domain_size = g.DomainSize(segment_cp).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        named_attribute = g.NamedAttribute.integer("Type")
        reroute = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        with g.Frame("Degree"):
            named_attribute_1 = g.NamedAttribute.integer("Degree")
            reroute_1 = g.Reroute(input=clamped).props(width=19.0)
            reroute_2 = g.Reroute(input=segment_cp).props(width=19.0)
            boolean_math_1 = (~g.SampleIndex.point.boolean(reroute_2, named_attribute_1.o.exists).props(hide=True).o.value).props(width=100.0, hide=True)
            reroute_3 = g.Reroute(input=boolean_math_1).props(label="Doesn't exist", width=19.0)
            boolean_math_2 = (~(reroute_1.o.output & boolean_math).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            sample_index_1 = g.SampleIndex.point.integer(reroute_2, named_attribute_1.o.attribute).props(hide=True)
            with g.Frame("Clamp Degree"):
                integer_math = g.IntegerMath.subtract(reroute, boolean_math_2).props(hide=True)
                reroute_4 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
                switch = g.Compare.integer.equal(reroute_4, 0).props(hide=True).o.result.switch.integer(reroute_4.o.output.min(integer_math).props(hide=True), integer_math).props(width=141.39, hide=True)
                compare = g.Compare.integer.equal(integer_math, switch).props(width=100.0, hide=True)
        compare_1 = g.Compare.integer.equal(reroute, 2).props(label="=2", width=100.0, hide=True)
        reroute_5 = g.Reroute(input=g.Reroute(input=is_rational).props(width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        with g.Frame("Is Bezier"):
            boolean_math_3 = (reroute_6.o.output & (~boolean_math).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            reroute_7 = g.Reroute(input=boolean_math).props(width=19.0)
            boolean_math_4 = ((reroute_4 < 2).props(label="<2", width=100.0, hide=True) & (~reroute_7.o.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            boolean_math_5 = (boolean_math_3 & (compare.o.result | reroute_3).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            boolean_math_6 = (boolean_math_5 & (~reroute_5.o.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            boolean_math_7 = ((boolean_math_6 | compare_1).props(width=100.0, hide=True) | boolean_math_4).props(width=100.0, hide=True)
            reroute_8 = g.Reroute(input=boolean_math_7).props(label="Is Bezier", width=19.0)
        reroute_9 = g.Reroute(input=segment_cp).props(width=19.0)
        with g.Frame("Circle"):
            with g.Frame("Arc if several segments"):
                reroute_10 = g.Reroute(input=(segment_count > 1).props(width=100.0, hide=True)).props(label="S", width=19.0)
            with g.Frame("Count"):
                reroute_11 = g.Reroute(input=reroute.o.output).props(width=19.0)
                compare_2 = g.Compare.integer.equal(reroute_11, 2).props(label="=2", width=100.0, hide=True)
                compare_3 = g.Compare.integer.equal(reroute_11, 3).props(label="=3", width=100.0, hide=True)
            reroute_12 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.integer(reroute_12, named_attribute.o.attribute, 1)
            with g.Frame("Circle Arc"):
                compare_4 = g.Compare.integer.equal(sample_index_2, 2)
            sample_index_3 = g.SampleIndex.point.integer(reroute_12, named_attribute.o.attribute)
            with g.Frame("Circle"):
                boolean_math_8 = (g.Compare.integer.equal(sample_index_2, 3).o.result | g.Compare.integer.equal(sample_index_3, 3)).props(hide=True)
            with g.Frame("Attr"):
                reroute_13 = g.Reroute(input=compare_4.o.result).props(label="Aa", width=19.0)
                reroute_14 = g.Reroute(input=boolean_math_8).props(label="Ac", width=19.0)
            with g.Frame():
                boolean_math_9 = ((~reroute_13.o.output).props(width=100.0, hide=True) & compare_3).props(width=100.0, hide=True)
                boolean_math_10 = ((boolean_math_9 | compare_2).props(width=100.0, hide=True) & (~reroute_10.o.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                reroute_15 = g.Reroute(input=(reroute_14.o.output & boolean_math_10).props(width=100.0, hide=True)).props(label="Is circle", width=19.0)
            with g.Frame():
                boolean_math_11 = (reroute_13.o.output | (reroute_14.o.output & reroute_10).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                reroute_16 = g.Reroute(input=(boolean_math_11 & compare_3).props(width=100.0, hide=True)).props(label="Is arc", width=19.0)
        with g.Frame("Ellipse"):
            boolean_math_12 = (g.Compare.integer.equal(named_attribute.o.attribute, 4).o.result | g.Compare.integer.equal(named_attribute.o.attribute, 5)).props(width=100.0, hide=True)
            reroute_17 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_18 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            boolean_math_13 = (g.SampleIndex.point.boolean(reroute_18, boolean_math_12, 1).o.value | g.SampleIndex.point.boolean(reroute_18, boolean_math_12)).props(hide=True)
            boolean_math_14 = (g.SampleIndex.point.boolean(reroute_18, boolean_math_12, 3).o.value | g.SampleIndex.point.boolean(reroute_18, boolean_math_12, 2)).props(hide=True)
            boolean_math_15 = (boolean_math_14 | boolean_math_13).props(hide=True)
            boolean_math_16 = (boolean_math_15 & g.Compare.integer.equal(reroute_17, 5)).props(hide=True)
            boolean_math_17 = (boolean_math_15 & g.Compare.integer.equal(reroute_17, 3)).props(hide=True)
        g.Reroute(input=reroute_7.o.output).props(width=19.0) >> cyclic
        reroute_19 = g.Reroute(input=(~reroute_8.o.output).props(width=100.0, hide=True)).props(label="Is Nurbs", width=19.0)
        sp_detected_segment_types_to_type = SPDetectedSegmentTypesToType(**{"Is Ellipse": boolean_math_17, "Is Ellipse Arc": boolean_math_16, "Is Circle": reroute_15, "Is Arc": reroute_16, "Is NURBS": reroute_19}).props(width=301.42)
        with g.Frame("Bezier degree"):
            compare_5 = g.Compare.integer.equal(sp_detected_segment_types_to_type, 0)
            switch_1 = compare_5.o.result.switch.integer(g.Reroute(input=switch).props(width=19.0), (reroute.o.output - 1).props(hide=True))
        with g.Frame("Other degree"):
            boolean_math_18 = (compare_5.o.result | g.Compare.integer.equal(sp_detected_segment_types_to_type, 1)).props(hide=True)
            boolean_math_18.switch.integer(true=switch_1) >> degree

        sp_detected_segment_types_to_type >> segment_type