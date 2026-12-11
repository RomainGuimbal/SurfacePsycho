from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPRetrieveSegmentKnot(CustomGeometryGroup):
    _name = "SP - Retrieve Segment Knot"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_retrieve_segment_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment = tree.inputs.geometry("Segment")
        knot_name = tree.inputs.string("Knot Name", "Knot", optional_label=True)
        multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity", optional_label=True)
        custom_knot_unique = tree.outputs.float("Custom Knot Unique")
        custom_knot_exists = tree.outputs.boolean("Custom knot exists")
        custom_multiplicity = tree.outputs.integer("Custom Multiplicity")
        uses_existing_mult = tree.outputs.boolean("Uses Existing Mult")

        with g.Frame():
            integer_math = g.DomainSize(segment).o.point_count - 1
            compare = g.Index() >= integer_math
            integer_math_1 = (g.Index().props(hide=True).o.index - integer_math).props(hide=True)
        named_attribute = g.NamedAttribute.float(knot_name)
        compare_1 = g.Compare.float.equal(named_attribute.o.attribute, 340_282_350_000_000_000_000_000_000_000_000_000_000.0, 0.0).props(width=100.0, hide=True)
        boolean_math = ((~compare_1.o.result).props(width=100.0, hide=True) & named_attribute.o.exists).props(width=100.0, hide=True)
        reroute = g.Reroute(input=segment).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.boolean(reroute_1, boolean_math).props(hide=True)
        with g.Frame("Get existing mult"):
            named_attribute_1 = g.NamedAttribute.integer(multiplicity_name).props(width=108.65)
            reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.integer(reroute_2, named_attribute_1.o.attribute, g.Index().props(hide=True)).props(hide=True)
            (
                (sample_index.o.value & g.SampleIndex.point.boolean(reroute_2, named_attribute_1.o.exists).props(hide=True)).props(width=100.0, hide=True)
                >> uses_existing_mult
            )
            named_attribute_2 = g.NamedAttribute.integer(g.JoinStrings((multiplicity_name, g.String("_extension"))).props(hide=True)).props(width=108.65)
            sample_index_2 = g.SampleIndex.point.integer(reroute_2, named_attribute_2.o.attribute, integer_math_1).props(hide=True)
            compare.switch.integer(sample_index_1, sample_index_2) >> custom_multiplicity
        sample_index_3 = g.SampleIndex.point.float(reroute_1, named_attribute.o.attribute, g.Index().props(hide=True)).props(hide=True)
        named_attribute_3 = g.NamedAttribute.float(g.JoinStrings((knot_name, g.String("_extension"))).props(hide=True))
        sample_index_4 = g.SampleIndex.point.float(reroute_1, named_attribute_3.o.attribute, integer_math_1).props(hide=True)
        reroute_3 = g.Reroute(input=compare.switch.float(sample_index_3, sample_index_4)).props(width=19.0)
        compare_2 = g.Compare.float.equal(reroute_3, 340_282_350_000_000_000_000_000_000_000_000_000_000.0, 0.0).props(width=100.0, hide=True)
        (
            compare_2.o.result.switch.float(reroute_3, 1.0).props(hide=True)
            >> custom_knot_unique
        )

        sample_index >> custom_knot_exists