from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPEvaluateBezierPatchLoop(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier Patch [loop]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_evaluate_bezier_patch_loop", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_grid = tree.inputs.geometry("Control Grid")
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        cp = tree.inputs.vector("CP", (0.0, 0.0, 0.0), hide_value=True, subtype="TRANSLATION", default_input="POSITION")
        uv_space_geometry = tree.inputs.geometry("UV Space Geometry")
        geometry = tree.outputs.geometry("Geometry")
        position = tree.outputs.vector("Position")

        with g.Frame():
            index = g.Index()
            integer_math = (index.o.index + 1).props(hide=True)
            integer_math_1 = (index.o.index + u_count).props(hide=True)
        reroute = g.Reroute(input=u_count).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=uv_space_geometry).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=v_count).props(width=19.0)
        integer_math_2 = (reroute.o.output * reroute_4).props(label="CP Count", hide=True)
        with g.Frame():
            reroute_5 = g.Reroute(input=integer_math_2).props(width=19.0)
            value = g.SampleIndex.point.vector(reroute_3, g.Position(), g.Index().o.index // reroute_5).o.value
        with g.Frame("CP Position"):
            integer_math_3 = (g.Index().o.index % integer_math_2).props(hide=True)
            reroute_6 = g.Reroute(input=control_grid).props(width=19.0)
            with g.Frame():
                reroute_7 = g.Reroute(input=cp).props(width=19.0)
                sp_get_weight = SPGetWeight(Geometry=reroute_6).props(width=174.0)
                switch = sp_get_weight.o.exists.switch.vector(reroute_7, (reroute_7.o.output * sp_get_weight.o.weights).props(hide=True))
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            sample_index = g.SampleIndex.point.float(reroute_8, sp_get_weight.o.weights, integer_math_3).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute_8, switch, integer_math_3).props(hide=True)
        integer_math_4 = (g.Index().o.index * reroute_5).props(hide=True)
        reroute_9 = g.Reroute(input=sp_get_weight.o.exists).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        compare = reroute_1 < reroute_10
        reroute_11 = g.Reroute(input=integer_math_1).props(width=19.0)
        reroute_12 = g.Reroute(input=integer_math).props(width=19.0)
        with g.Frame("Support geom"):
            reroute_13 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            domain_size = g.DomainSize(reroute_13).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_1 = g.DomainSize(geometry=reroute_13, component="CURVE").props(hide=True, hide_outputs=["Spline Count"])
            integer_math_5 = (integer_math_2 * (domain_size_1.o.point_count + domain_size.o.point_count).props(hide=True)).props(hide=True)
            points = g.Points(integer_math_5).props(hide=True)
        with g.Frame():
            reroute_14 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            integer_math_6 = reroute_14.o.output.min(reroute_15).props(hide=True)
            integer_math_7 = (integer_math_6 - 1).props(hide=True)
            integer_math_8 = (reroute_14.o.output.max(reroute_15).props(hide=True) - integer_math_6).props(hide=True)
        reroute_16 = g.Reroute(input=integer_math_8).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=points)
        x = capture.items.float(value.x, "X")
        y = capture.items.float(value.y, "Y")
        with g.Frame("Pyramid part (square grid)"):
            reroute_17 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_18 = g.Reroute(input=x.output).props(width=19.0)
            reroute_19 = g.Reroute(input=y.output).props(width=19.0)
            repeat_zone = g.RepeatZone(integer_math_7)
            geometry_1 = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
            cp_1 = repeat_zone.items.vector(sample_index_1, "CP")
            weight = repeat_zone.items.float(sample_index, "Weight")
            with g.Frame("Weight"):
                reroute_20 = g.Reroute(input=integer_math_1).props(width=19.0)
                reroute_21 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
                reroute_22 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
                reroute_23 = g.Reroute(input=weight.current).props(width=19.0)
                mix = g.Mix.float(reroute_21, reroute_23, reroute_23.o.output.point.at(reroute_17).props(hide=True), clamp_factor=False)
                mix_1 = g.Mix.float(reroute_22, mix.o.result_float, mix.o.result_float.point.at(reroute_20).props(hide=True), clamp_factor=False)
            mix_2 = g.Mix.vector(reroute_21, cp_1.current, cp_1.current.point.at(reroute_17).props(hide=True), clamp_factor=False)
            mix_3 = g.Mix.vector(reroute_22, mix_2.o.result_vector, mix_2.o.result_vector.point.at(reroute_20).props(hide=True), clamp_factor=False)
            capture_1 = g.CaptureAttribute.point(geometry=geometry_1.current)
            cp_2 = capture_1.items.vector(mix_3.o.result_vector, "CP")
            result = capture_1.items.float(mix_1.o.result_float, "Result")
            capture_1.o.geometry >> geometry_1.next
            cp_2.output >> cp_1.next
            result.output >> weight.next
        capture_2 = g.CaptureAttribute.point(geometry=geometry_1.result)
        x_1 = capture_2.items.float(g.Reroute(input=value.x).props(width=19.0), "X")
        y_1 = capture_2.items.float(g.Reroute(input=value.y).props(width=19.0), "Y")
        with g.Frame("Triangle part (difference between degrees)"):
            reroute_24 = g.Reroute(input=g.Reroute(input=compare).props(width=19.0).o.output).props(width=19.0)
            switch_1 = reroute_24.o.output.switch.integer(reroute_12, reroute_11)
            repeat_zone_1 = g.RepeatZone(reroute_16)
            geometry_2 = repeat_zone_1.items.geometry(capture_2.o.geometry, "Geometry")
            cp_3 = repeat_zone_1.items.vector(cp_1.result, "CP")
            weight_1 = repeat_zone_1.items.float(weight.result, "Weight")
            switch_2 = reroute_24.o.output.switch.float(g.Reroute(input=x_1.output).props(width=19.0), g.Reroute(input=y_1.output).props(width=19.0))
            mix_4 = g.Mix.vector(switch_2, cp_3.current, cp_3.current.point.at(switch_1).props(hide=True), clamp_factor=False)
            mix_5 = g.Mix.float(switch_2, weight_1.current, weight_1.current.point.at(switch_1).props(hide=True), clamp_factor=False)
            capture_3 = g.CaptureAttribute.point(geometry=geometry_2.current)
            cp_4 = capture_3.items.vector(mix_4.o.result_vector, "CP")
            weight_2 = capture_3.items.float(mix_5.o.result_float, "Weight")
            capture_3.o.geometry >> geometry_2.next
            cp_4.output >> cp_3.next
            weight_2.output >> weight_1.next
        with g.Frame():
            reroute_25 = g.Reroute(input=cp_3.result).props(width=19.0)
            switch_3 = reroute_9.o.output.switch.vector(reroute_25, (reroute_25.o.output / weight_1.result).props(width=100.0, hide=True))
        _sample_index_2 = g.SampleIndex.point.float(geometry_2.result, weight_1.result, integer_math_4)
        sample_index_3 = g.SampleIndex.point.vector(geometry_2.result, switch_3, integer_math_4)
        set_position = g.SetPosition(geometry=reroute_3, position=sample_index_3)

        set_position >> geometry
        sample_index_3 >> position