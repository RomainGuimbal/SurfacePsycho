from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPEvaluateBezierSegmentList(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier Segment [List]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_evaluate_bezier_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry")
        resolution = tree.inputs.integer("Resolution", 0, subtype="")
        use_custom_evaluation_points = tree.inputs.boolean("Use Custom Evaluation Points", False, structure_type="SINGLE", force_non_field=True)
        custom_evaluation_points = tree.inputs.float("Custom Evaluation Points", 0.0)
        meshed_bezier_segment = tree.outputs.geometry("Meshed Bezier Segment")

        domain_size = g.DomainSize(control_geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = (resolution + 1).props(hide=True)
        reroute = g.Reroute(input=resolution).props(width=19.0)
        reroute_1 = g.Reroute(input=custom_evaluation_points).props(width=19.0)
        reroute_2 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        reroute_3 = g.Reroute(input=use_custom_evaluation_points).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=integer_math).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Weigths"):
            sp_get_weight = SPGetWeight(Geometry=control_geometry)
        with g.Frame():
            integer_math_1 = (g.Index().o.index + 1).props(hide=True)
            reroute_8 = g.Reroute(input=control_geometry).props(width=19.0)
            field_to_list = g.FieldToList(count=(reroute.o.output + 1).props(hide=True), items={"Output": reroute_1})
            reroute_9 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            integer_math_2 = (g.Index().props(width=100.0, hide=True).o.index // reroute_9).props(hide=True)
            reroute_10 = g.Reroute(input=g.Reroute(input=reroute_9.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            integer_math_3 = (g.Index().props(width=100.0, hide=True).o.index % reroute_11).props(hide=True)
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            integer_math_4 = (integer_math * reroute_12).props(hide=True)
            reroute_13 = g.Reroute(input=sp_get_weight.o.weights).props(width=19.0)
            reroute_14 = g.Reroute(input=sp_get_weight.o.exists).props(width=19.0)
            with g.Frame("CVs"):
                position = g.Position()
                switch = reroute_14.o.output.switch.vector(position, (position.o.position * reroute_13).props(hide=True)).props(width=100.0, hide=True)
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            switch_1 = reroute_3.o.output.switch.float(integer_math_2 / resolution, field_to_list.o.output[integer_math_2])
            reroute_16 = g.Reroute(input=g.FieldToList(count=integer_math_4, items={"Output": switch_1}).o.output).props(width=19.0)
            field_to_list_1 = g.FieldToList(count=integer_math_4, items={"Value": g.SampleIndex.point.vector(reroute_8, switch, integer_math_3).props(hide=True), "Value.001": g.SampleIndex.point.float(reroute_8, reroute_13, integer_math_3).props(hide=True)})
            repeat_zone = g.RepeatZone((reroute_12.o.output - 1).props(hide=True))
            result = repeat_zone.items.vector(field_to_list_1.o.value, "Result")
            weight = repeat_zone.items.float(field_to_list_1.o.value_001, "Weight")
            field_to_list_2 = g.FieldToList(count=integer_math_4, items={"Value": result.current[integer_math_1], "Value.001": weight.current[integer_math_1]})
            (
                g.Mix.vector(reroute_16, result.current, field_to_list_2.o.value, clamp_factor=False).o.result_vector
                >> result.next
            )
            (
                g.Mix.float(reroute_16, weight.current, field_to_list_2.o.value_001, clamp_factor=False)
                >> weight.next
            )
            with g.Frame():
                with g.Frame():
                    switch_2 = reroute_15.o.output.switch.vector(result.result, (result.result / weight.result).props(hide=True))
                get_list_item = switch_2[(g.Index().o.index * reroute_10).props(hide=True)]
            set_position = g.SetPosition(geometry=g.MeshLine(g.Reroute(input=integer_math).props(width=19.0)).props(hide=True), position=get_list_item).props(hide=True)
        reroute_17 = g.Reroute(input=g.Reroute(input=sp_get_weight.o.weights).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Bezier with native nurbs evaluator"):
            with g.Frame("Postion not matching CP"):
                with g.Frame("Position length not matching CP"):
                    delete_geometry = g.DeleteGeometry.point(control_geometry, g.Index() >= reroute_2)
                set_position_1 = g.SetPosition(geometry=delete_geometry, position=g.Position())
            curve_to_mesh = (((set_position_1 >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="Endpoints")).props(width=170.0, warning_propagation="NONE") >> g.MeshToCurve() >> g.SetSplineType.nurbs() >> g.SetSplineResolution(resolution=reroute_4)).props(width=140.0) >> g.SetNURBSOrder(order=reroute_5) >> g.SetNURBSWeight(weight=reroute_17) >> g.CurveToMesh()).props(hide=True)
        switch_3 = reroute_3.o.output.switch.geometry(curve_to_mesh, set_position)
        with g.Frame("Single CP case (for intersections ?)"):
            sample_index = g.SampleIndex.point.vector(delete_geometry, g.Position()).props(hide=True)
            (
                g.Compare.integer.equal(reroute_6, 1).o.result.switch.geometry(switch_3, g.MeshLine.end_points(reroute_7, sample_index, sample_index))
                >> meshed_bezier_segment
            )