from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPEvaluateBezierSegment(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_evaluate_bezier_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry")
        cp_count = tree.inputs.integer("CP Count", 0, description="Optional", min_value=0, structure_type="SINGLE", force_non_field=True)
        resolution = tree.inputs.integer("Resolution", 0, subtype="")
        use_custom_evaluation_points = tree.inputs.boolean("Use Custom Evaluation Points", False, structure_type="SINGLE", force_non_field=True)
        custom_evaluation_points = tree.inputs.float("Custom Evaluation Points", 0.0)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), default_input="POSITION")
        meshed_bezier_segment = tree.outputs.geometry("Meshed Bezier Segment")
        value = tree.outputs.vector("Value")

        with g.Frame():
            domain_size = g.DomainSize(control_geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            switch = (cp_count <= 0).props(hide=True).switch.integer(cp_count, domain_size.o.point_count).props(hide=True)
        index = g.Index()
        integer_math = resolution + 1
        with g.Frame("Weigths"):
            reroute = g.Reroute(input=position).props(width=19.0)
            sp_get_weight = SPGetWeight(Geometry=control_geometry)
            switch_1 = sp_get_weight.o.exists.switch.vector(reroute, (reroute.o.output * sp_get_weight.o.weights).props(hide=True)).props(width=100.0, hide=True)
        reroute_1 = g.Reroute(input=switch).props(width=19.0)
        with g.Frame("Spline parameter"):
            reroute_2 = g.Reroute(input=g.Reroute(input=resolution).props(width=19.0).o.output).props(width=19.0)
            integer_math_1 = (g.Index().props(width=100.0, hide=True).o.index // reroute_1).props(hide=True)
            evaluate_at_index = g.Reroute(input=custom_evaluation_points).props(width=19.0).o.output.point.at(integer_math_1)
            math_1 = integer_math_1 / reroute_2
        with g.Frame():
            integer_math_2 = (g.Index().o.index + 1).props(hide=True)
            reroute_3 = g.Reroute(input=control_geometry).props(width=19.0)
            reroute_4 = g.Reroute(input=use_custom_evaluation_points).props(width=19.0)
            integer_math_3 = (g.Index().props(width=100.0, hide=True).o.index % switch).props(hide=True)
            reroute_5 = g.Reroute(input=switch).props(width=19.0)
            sample_index = g.SampleIndex.point.float(reroute_3, sp_get_weight.o.weights, integer_math_3).props(hide=True)
            switch_2 = reroute_4.o.output.switch.float(math_1, evaluate_at_index)
            repeat_zone = g.RepeatZone((reroute_5.o.output - 1).props(hide=True))
            geometry = repeat_zone.items.geometry(g.Points(count=(integer_math * reroute_5).props(hide=True), radius=0.0).props(hide=True), "Geometry")
            result = repeat_zone.items.vector(g.SampleIndex.point.vector(reroute_3, switch_1, integer_math_3).props(hide=True), "Result")
            weight = repeat_zone.items.float(sample_index, "Weight")
            mix = g.Mix.vector(switch_2, result.current, result.current.point.at(integer_math_2), clamp_factor=False)
            mix_1 = g.Mix.float(switch_2, weight.current, weight.current.point.at(integer_math_2), clamp_factor=False)
            capture = g.CaptureAttribute.point(geometry=geometry.current)
            value_1 = capture.items.vector(mix.o.result_vector, "Value")
            result_1 = capture.items.float(mix_1.o.result_float, "Result")
            capture.o.geometry >> geometry.next
            value_1.output >> result.next
            result_1.output >> weight.next
        reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        with g.Frame():
            with g.Frame():
                switch_3 = sp_get_weight.o.exists.switch.vector(result.result, result.result / weight.result)
            sample_index_1 = g.SampleIndex.point.vector(geometry.result, switch_3, (g.Index().o.index * reroute_7).props(hide=True))
        with g.Frame("Bezier with native nurbs evaluator"):
            with g.Frame("Postion not matching CP"):
                with g.Frame("Position length not matching CP"):
                    delete_geometry = g.DeleteGeometry.point(control_geometry, g.Index() >= reroute_1)
                reroute_8 = g.Reroute(input=reroute.o.output).props(width=19.0)
                set_position = g.SetPosition(geometry=delete_geometry, position=reroute_8)
            _reroute_9 = g.Reroute().props(label="All this mess will be replaced by lists/a custom node", width=19.0)
            reroute_10 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.vector(delete_geometry, reroute_8)
            curve_to_mesh = (
                ((set_position >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="Endpoints")).props(width=170.0, warning_propagation="NONE") >> g.MeshToCurve() >> g.SetSplineType.nurbs() >> g.SetSplineResolution(resolution=g.Reroute(input=resolution).props(width=19.0))).props(width=140.0)
                >> g.SetNURBSOrder(order=reroute_10)
                >> g.SetNURBSWeight(weight=g.Reroute(input=sp_get_weight.o.weights).props(width=19.0))
                >> g.CurveToMesh()
            )
            switch_4 = g.Compare.integer.equal(reroute_10, 1).o.result.switch.geometry(curve_to_mesh, g.MeshLine.end_points(integer_math, sample_index_2, sample_index_2))
        set_position_1 = g.SetPosition(geometry=g.MeshLine(integer_math).props(hide=True), position=sample_index_1).props(hide=True)
        switch_5 = reroute_6.o.output.switch.geometry(switch_4, set_position_1)
        switch_6 = reroute_6.o.output.switch.vector(g.SampleIndex.point.vector(switch_4, g.Position(), index).props(hide=True), g.SampleIndex.point.vector(geometry.result, sample_index_1, index).props(hide=True))
        sample_index_3 = g.SampleIndex.point.vector(switch_5, switch_6, g.Index())

        switch_5 >> meshed_bezier_segment
        sample_index_3 >> value