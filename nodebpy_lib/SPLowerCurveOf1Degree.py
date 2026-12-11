from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPLowerCurveOf1Degree(CustomGeometryGroup):
    _name = "SP - Lower Curve of 1 degree"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_lower_curve_of_1_degree", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        input = tree.inputs.vector("Input", (0.0, 0.0, 0.0))
        point_count = tree.inputs.integer("Point count", 0)
        i_1 = tree.inputs.integer("i+1", 0)
        geometry_1 = tree.outputs.geometry("Geometry")
        result = tree.outputs.vector("Result")

        index = g.Index()
        integer_math = point_count - i_1
        integer_math_1 = (integer_math - index).props(hide=True)
        reroute = g.Reroute(input=index.o.index).props(width=19.0)
        integer_math_2 = reroute.o.output - 1
        reroute_1 = g.Reroute(input=integer_math).props(width=19.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            compare = g.Compare.integer.equal(reroute_2, 3)
            switch = compare.o.result.switch.float((reroute_2.o.output - 2.0).props(label="-2", hide=True), (reroute_2.o.output - 1.0).props(label="-1", hide=True))
            map_range = g.MapRange.float(g.Index(), compare.o.result.switch.float(1.0), switch)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        math_1 = (reroute_3.o.output / (reroute_3.o.output - reroute).props(hide=True)).props(hide=True)
        reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=input).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=geometry)
        value = capture.items.vector(reroute_5, "Value")
        value_001 = capture.items.vector(reroute_5.o.output.point.at(integer_math_1).props(hide=True), "Value.001")
        repeat_zone = g.RepeatZone(integer_math)
        geometry_2 = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
        pos = repeat_zone.items.vector(value.output, "pos")
        pos_flipped_index = repeat_zone.items.vector(value_001.output, "pos flipped index")
        compare_1 = g.Compare.integer.equal((repeat_zone.iteration + 1).props(hide=True), reroute).props(hide=True)
        reroute_6 = g.Reroute(input=pos_flipped_index.current).props(width=19.0)
        evaluate_at_index = reroute_6.o.output.point.at(integer_math_2).props(hide=True)
        reroute_7 = g.Reroute(input=pos.current).props(width=19.0)
        evaluate_at_index_1 = reroute_7.o.output.point.at(integer_math_2).props(hide=True)
        vector_math = (reroute_7.o.output.point.at(reroute_4).props(hide=True) - evaluate_at_index_1).props(hide=True)
        vector_math_1 = (reroute_6.o.output.point.at(reroute_4).props(hide=True) - evaluate_at_index).props(hide=True)
        switch_1 = compare_1.o.result.switch.vector(pos.current, ((vector_math * math_1).props(hide=True) + evaluate_at_index_1).props(hide=True)).props(hide=True)
        capture_1 = g.CaptureAttribute.point(geometry=geometry_2.current)
        value_1 = capture_1.items.vector(switch_1, "Value")
        switch_2 = compare_1.o.result.switch.vector(pos_flipped_index.current, ((vector_math_1 * math_1).props(hide=True) + evaluate_at_index).props(hide=True)).props(hide=True)
        capture_2 = g.CaptureAttribute.point(geometry=capture_1.o.geometry)
        value_2 = capture_2.items.vector(switch_2, "Value")
        capture_2.o.geometry >> geometry_2.next
        value_1.output >> pos.next
        value_2.output >> pos_flipped_index.next
        evaluate_at_index_2 = pos_flipped_index.result.point.at((integer_math_1 - 1).props(hide=True)).props(hide=True)
        map_range.o.result.mix.vector(pos.result, evaluate_at_index_2) >> result

        geometry_2.result >> geometry_1