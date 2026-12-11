from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFractalIndex import SPFractalIndex
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class PROTOOsloAlgorithmFAIL(CustomGeometryGroup):
    _name = "PROTO Oslo Algorithm FAIL"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_oslo_algorithm_fail", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Current Knot"):
            current_knot_support = tree.inputs.geometry("Current Knot Support")
            current_knot_count = tree.inputs.integer("Current Knot Count", 0)
            current_knot = tree.inputs.float("Current Knot", 0.0)
        with tree.inputs.panel("New Knot"):
            new_knot_support = tree.inputs.geometry("New Knot Support")
            new_knot_count = tree.inputs.integer("New Knot Count", 0)
            new_knot = tree.inputs.float("New Knot", 0.0, hide_value=True)
        basis_support = tree.outputs.geometry("Basis Support")
        basis = tree.outputs.float("Basis")

        _sp_matrix_viewer = SPMatrixViewer()
        reroute = g.Reroute(input=current_knot).props(label="tau", width=19.0)
        reroute_1 = g.Reroute(input=new_knot).props(label="t", width=19.0)
        reroute_2 = g.Reroute(input=degree).props(label="Degree", width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=current_knot_support).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=new_knot_support).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=g.Reroute(input=reroute_7.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=g.Reroute(input=reroute_9.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=g.Reroute(input=reroute_13.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=(reroute_2.o.output + 1).props(width=100.0, hide=True)).props(label="k", width=19.0)
        reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        integer_math = g.Reroute(input=new_knot_count).props(width=19.0).o.output - reroute_21
        reroute_22 = g.Reroute(input=integer_math).props(label="n2", width=19.0)
        reroute_23 = g.Reroute(input=g.Reroute(input=reroute_20.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=g.Reroute(input=current_knot_count).props(width=19.0).o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_25.o.output - reroute_21).props(label="n1", width=19.0)
        with g.Frame():
            sp_fractal_index = SPFractalIndex(**{"Level 1 Length": g.Reroute(input=reroute_22.o.output).props(width=19.0), "Level 2 Length": g.Reroute(input=reroute_26.o.output).props(width=19.0)}, Index=g.Index())
            boolean_math = g.Compare.integer.equal(sp_fractal_index.o.level_1_index, reroute_4).o.result & g.Compare.integer.equal(sp_fractal_index.o.level_2_index, 0)
            switch = boolean_math.switch.float(true=1.0)
        reroute_27 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        reroute_30 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        reroute_31 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
        reroute_32 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
        reroute_33 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
        reroute_34 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
        reroute_35 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
        reroute_36 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
        reroute_37 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
        reroute_38 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
        reroute_39 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
        reroute_40 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
        _reroute_41 = g.Reroute(input=reroute_40.o.output).props(width=19.0)
        reroute_42 = g.Reroute(input=g.Reroute(input=reroute_31.o.output).props(width=19.0).o.output).props(width=19.0)
        _reroute_43 = g.Reroute(input=reroute_42.o.output).props(width=19.0)
        _reroute_44 = g.Reroute(input=integer_math - 1).props(label="j count", width=19.0)
        reroute_45 = g.Reroute(input=g.Reroute(input=g.Integer(6).props(label="j").o.integer).props(width=19.0).o.output).props(width=19.0)
        reroute_46 = g.Reroute(input=g.Reroute(input=reroute_45.o.output).props(width=19.0).o.output).props(label="j", width=19.0)
        reroute_47 = g.Reroute(input=reroute_46.o.output).props(label="j", width=19.0)
        with g.Frame("mu prime"):
            reroute_48 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
            _integer_math_1 = (current_knot_count - reroute_48).props(width=100.0, hide=True)
            integer_math_2 = (g.Reroute(input=reroute_46.o.output).props(width=19.0).o.output + 1).props(width=100.0, hide=True)
            repeat_zone = g.RepeatZone(new_knot_count)
            geometry = repeat_zone.items.geometry(g.Points().props(width=100.0, hide=True), "Geometry")
            mu = repeat_zone.items.integer(3, "mu'")
            i = repeat_zone.items.integer(integer_math_2, "i")
            boolean = repeat_zone.items.boolean(name="Boolean")
            compare = (i.current < (reroute_47.o.output + reroute_48).props(label="j+k", width=100.0, hide=True)).props(width=100.0, hide=True)
            sample_index = (g.Reroute(input=reroute_11.o.output).props(width=19.0) >> g.SampleIndex.point.float(value=g.Reroute(input=reroute_1.o.output).props(width=19.0), index=g.Reroute(input=(i.current - 1).props(width=100.0, hide=True)).props(width=19.0))).props(hide=True)
            sample_index_1 = (g.Reroute(input=reroute_8.o.output).props(width=19.0) >> g.SampleIndex.point.float(value=g.Reroute(input=reroute.o.output).props(width=19.0), index=g.Reroute(input=(mu.current - 1).props(width=100.0, hide=True)).props(width=19.0))).props(hide=True)
            compare_1 = g.Compare.float.equal(sample_index_1, sample_index, 0.00001).props(width=100.0, hide=True)
            boolean_math_1 = (compare & compare_1).props(width=100.0, hide=True)
            with g.Frame("Break"):
                boolean_math_2 = ((~boolean.current).props(width=100.0, hide=True) & boolean_math_1).props(width=100.0, hide=True)
            reroute_49 = g.Reroute(input=boolean_math_2).props(width=19.0)
            geometry.current >> geometry.next
            (
                g.IntegerMath.subtract(mu.current, reroute_49).props(width=100.0, hide=True)
                >> mu.next
            )
            (
                g.IntegerMath(value=i.current, value_001=reroute_49).props(width=100.0, hide=True)
                >> i.next
            )
            reroute_49 >> boolean.next
            sample_index_2 = g.SampleIndex.point.integer(geometry.result, mu.result).props(width=100.0, hide=True)
            reroute_50 = g.Reroute(input=sample_index_2.o.value).props(label="mu'", width=19.0)
        reroute_51 = g.Reroute(input=reroute_47.o.output).props(width=19.0)
        with g.Frame("4 : xi, v"):
            reroute_52 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            repeat_zone_1 = g.RepeatZone(reroute_52)
            repeat_zone_1.output.node.inspection_index = 1
            geometry_1 = repeat_zone_1.items.geometry(g.Points(reroute_52).props(width=100.0, hide=True), "Geometry")
            v = repeat_zone_1.items.integer(name="v")
            xi = repeat_zone_1.items.float(name="xi")
            ih = repeat_zone_1.items.integer((reroute_50.o.output + 1).props(width=100.0, hide=True), "ih")
            integer_math_3 = (reroute_51.o.output + repeat_zone_1.iteration).props(label="j+p", width=100.0, hide=True)
            sample_index_3 = (reroute_12 >> g.SampleIndex.point.float(value=g.Reroute(input=reroute_6.o.output).props(width=19.0), index=(integer_math_3 - 1).props(width=100.0, hide=True))).props(hide=True)
            sample_index_4 = g.SampleIndex.point.float(reroute_9, g.Reroute(input=reroute_7.o.output).props(width=19.0), (ih.current - 1).props(width=100.0, hide=True)).props(hide=True)
            compare_2 = g.Compare.float.equal(sample_index_4, sample_index_3, 0.00001).props(hide=True)
            boolean_math_3 = (~compare_2.o.result).props(width=100.0, hide=True)
            integer_math_4 = g.IntegerMath(value=v.current, value_001=boolean_math_3).props(width=100.0, hide=True)
            compare_3 = g.Compare.integer.equal(g.Index().props(width=100.0, hide=True), integer_math_4).props(width=100.0, hide=True)
            switch_1 = (boolean_math_3 & compare_3).props(width=100.0, hide=True).switch.float(g.Reroute(input=xi.current).props(width=19.0), sample_index_3)
            geometry_1.current >> geometry_1.next
            integer_math_4 >> v.next
            switch_1 >> xi.next
            (
                g.IntegerMath(value=compare_2, value_001=ih.current).props(width=100.0, hide=True)
                >> ih.next
            )
            reroute_53 = g.Reroute(input=g.SampleIndex.point.integer(geometry_1.result, v.result).props(width=100.0, hide=True).o.value).props(label="v", width=19.0)
        _reroute_54 = g.Reroute(input=geometry.result).props(width=19.0)
        reroute_55 = g.Reroute(input=reroute_50.o.output).props(width=19.0)
        reroute_56 = g.Reroute(input=reroute_55.o.output).props(width=19.0)
        reroute_57 = g.Reroute(input=reroute_56.o.output).props(width=19.0)
        reroute_58 = g.Reroute(input=reroute_57.o.output).props(width=19.0)
        _reroute_59 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
        reroute_60 = g.Reroute(input=reroute_53.o.output).props(width=19.0)
        integer_math_5 = (g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output - g.Reroute(input=reroute_60.o.output).props(width=19.0)).props(hide=True)
        repeat_zone_2 = g.RepeatZone(reroute_53)
        geometry_2 = repeat_zone_2.items.geometry(g.Points(count=reroute_30.o.output * reroute_29, radius=0.0), "Geometry")
        ah = repeat_zone_2.items.float(switch, "ah")
        reroute_61 = g.Reroute(input=repeat_zone_2.iteration).props(label="p", width=19.0)
        reroute_62 = g.Reroute(input=g.Reroute(input=ah.current).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            evaluate_at_index = reroute_62.o.output.point.at((reroute_27.o.output + 1 - reroute_57) * reroute_33 + reroute_61)
        reroute_63 = g.Reroute(input=reroute_61.o.output).props(width=19.0)
        reroute_64 = g.Reroute(input=reroute_63.o.output).props(width=19.0)
        reroute_65 = g.Reroute(input=reroute_64.o.output).props(width=19.0)
        reroute_66 = g.Reroute(input=reroute_65.o.output).props(width=19.0)
        reroute_67 = g.Reroute(input=reroute_61.o.output).props(width=19.0)
        with g.Frame():
            reroute_68 = g.Reroute(input=reroute_55.o.output).props(width=19.0)
            reroute_69 = g.Reroute(input=reroute_67.o.output).props(width=19.0)
            integer_math_6 = (reroute_68.o.output - reroute_69 + 1).max(g.Reroute(input=reroute_32.o.output).props(width=19.0))
            integer_math_7 = g.Reroute(input=reroute_35.o.output).props(width=19.0).o.output + reroute_60 - reroute_69
            reroute_70 = g.Reroute(input=integer_math_6).props(label="il", width=19.0)
            reroute_71 = g.Reroute(input=reroute_68.o.output.min(integer_math_7)).props(label="iu", width=19.0)
            reroute_72 = g.Reroute(input=reroute_71.o.output).props(width=19.0)
        reroute_73 = g.Reroute(input=reroute_71.o.output).props(width=19.0)
        reroute_74 = g.Reroute(input=reroute_70.o.output).props(width=19.0)
        reroute_75 = g.Reroute(input=g.SampleIndex.point.float(geometry_1.result, xi.result, reroute_61).o.value).props(label="tj", width=19.0)
        reroute_76 = g.Reroute(input=reroute_75.o.output).props(width=19.0)
        with g.Frame():
            reroute_77 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            reroute_78 = g.Reroute(input=reroute_77.o.output).props(width=19.0)
            reroute_79 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            integer_math_8 = (reroute_33.o.output - 1).props(hide=True)
            sample_index_5 = (
                g.Reroute(input=reroute_79.o.output).props(width=19.0)
                >> g.SampleIndex.point.float(value=reroute_78, index=integer_math_8)
            )
            sample_index_6 = g.SampleIndex.point.float(reroute_79, g.Reroute(input=reroute_77.o.output).props(width=19.0), integer_math_8)
            sample_index_7 = g.SampleIndex.point.float(reroute_79, g.Reroute(input=reroute_77.o.output).props(width=19.0), ((reroute_67.o.output + reroute_27).props(hide=True) - reroute_60).props(hide=True))
            math_1 = ((evaluate_at_index * (reroute_76.o.output - sample_index_5)).props(hide=True) / (sample_index_7.o.value - sample_index_6).props(hide=True)).props(hide=True)
        reroute_80 = g.Reroute(input=g.Reroute(input=reroute_78.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_81 = g.Reroute(input=g.Reroute(input=reroute_76.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_82 = g.Reroute(input=reroute_81.o.output).props(width=19.0)
        reroute_83 = g.Reroute(input=reroute_81.o.output).props(width=19.0)
        switch_2 = (reroute_63 <= g.Reroute(input=reroute_56.o.output).props(width=19.0)).switch.float(g.Integer().props(label="beta1"), math_1)
        repeat_zone_3 = g.RepeatZone(g.Reroute(input=reroute_72.o.output).props(width=19.0).o.output - reroute_74)
        geometry_3 = repeat_zone_3.items.geometry(g.Reroute(input=geometry_2.current).props(width=19.0), "Geometry")
        ah_1 = repeat_zone_3.items.float(name="ah")
        beta1 = repeat_zone_3.items.float(g.Reroute(input=switch_2).props(label="beta1", width=19.0), "beta1")
        reroute_84 = g.Reroute(input=(repeat_zone_3.iteration + reroute_74).props(hide=True)).props(label="i", width=19.0)
        integer_math_9 = (reroute_84.o.output - 1).props(hide=True)
        integer_math_10 = (integer_math_9 + g.Reroute(input=reroute_64.o.output).props(width=19.0)).props(hide=True)
        integer_math_11 = (g.Reroute(input=reroute_24.o.output).props(width=19.0).o.output + g.Reroute(input=reroute_84.o.output).props(width=19.0)).props(hide=True)
        integer_math_12 = (integer_math_11 - reroute_58).props(hide=True)
        integer_math_13 = (integer_math_12 * g.Reroute(input=reroute_36.o.output).props(width=19.0)).props(hide=True)
        integer_math_14 = (((integer_math_12 - 1).props(hide=True) * reroute_37).props(hide=True) + (reroute_65.o.output + 1).props(hide=True)).props(hide=True)
        reroute_85 = g.Reroute(input=ah_1.current).props(width=19.0)
        evaluate_at_index_1 = reroute_85.o.output.point.at((integer_math_13 + reroute_65).props(hide=True)).props(hide=True)
        math_2 = (reroute_83.o.output - g.SampleIndex.point.float(reroute_18, reroute_17, integer_math_9).props(hide=True)).props(hide=True)
        reroute_86 = g.Reroute(input=math_2).props(label="d1", width=19.0)
        sample_index_8 = g.SampleIndex.point.float(reroute_18, reroute_17, (integer_math_10 + integer_math_5).props(hide=True)).props(hide=True)
        reroute_87 = g.Reroute(input=(sample_index_8.o.value - reroute_83).props(hide=True)).props(label="d2", width=19.0)
        math_3 = (evaluate_at_index_1 / (reroute_86.o.output + reroute_87).props(hide=True)).props(hide=True)
        reroute_88 = g.Reroute(input=math_3).props(label="beta", width=19.0)
        math_4 = (g.Reroute(input=beta1.current).props(width=19.0).o.output * (reroute_88.o.output * reroute_87).props(hide=True)).props(hide=True)
        switch_3 = g.Compare.integer.equal(g.Index(), integer_math_14).props(hide=True).o.result.switch.float(reroute_85, g.Reroute(input=math_4).props(width=19.0))
        geometry_3.current >> geometry_3.next
        switch_3 >> ah_1.next
        (
            g.Reroute(input=(reroute_86.o.output * reroute_88).props(hide=True)).props(width=19.0)
            >> beta1.next
        )
        with g.Frame("6.5"):
            reroute_89 = g.Reroute(input=reroute_58.o.output).props(width=19.0)
            reroute_90 = g.Reroute(input=reroute_73.o.output).props(width=19.0)
            integer_math_15 = (g.Reroute(input=reroute_28.o.output).props(width=19.0).o.output + reroute_90).props(hide=True)
            integer_math_16 = (integer_math_15 - reroute_89).props(hide=True)
            integer_math_17 = ((integer_math_16 * reroute_39).props(hide=True) + (reroute_66.o.output + 1).props(hide=True)).props(hide=True)
            compare_4 = g.Compare.integer.equal(g.Index(), integer_math_17)
            reroute_91 = g.Reroute(input=beta1.result).props(label="beta1", width=19.0)
            reroute_92 = g.Reroute(input=ah_1.result).props(width=19.0)
            switch_4 = compare_4.o.result.switch.float(reroute_92, reroute_91)
        with g.Frame("6.6"):
            reroute_93 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            reroute_94 = g.Reroute(input=reroute_80.o.output).props(width=19.0)
            sample_index_9 = g.SampleIndex.point.float(reroute_93, reroute_94, (reroute_40.o.output + reroute_10).props(hide=True))
            integer_math_18 = ((integer_math_16 + 1).props(hide=True) * reroute_39).props(hide=True)
            _integer_math_19 = (integer_math_18 + reroute_66).props(hide=True)
            math_5 = (sample_index_9.o.value - g.SampleIndex.point.float(reroute_93, reroute_94, reroute_73)).props(hide=True)
            evaluate_at_index_2 = g.Reroute(input=reroute_92.o.output).props(width=19.0).o.output.point.at(integer_math_18)
            math_6 = (evaluate_at_index_2 * (sample_index_9.o.value - reroute_82).props(hide=True)).props(hide=True)
            reroute_95 = g.Reroute(input=g.Reroute(input=reroute_91.o.output).props(width=19.0).o.output).props(width=19.0)
            _math_7 = (reroute_95.o.output + math_6).props(width=100.0, hide=True)
            switch_5 = (compare_4.o.result & (reroute_90 < reroute_89).props(hide=True)).props(hide=True).switch.float(g.Reroute(input=switch_4).props(width=19.0), (reroute_95.o.output + math_6 / math_5).props(width=100.0, hide=True))
        geometry_3.result >> geometry_2.next
        switch_5 >> ah.next
        sample_index_10 = g.SampleIndex.point.float(geometry_2.result, ah.result, g.Index())
        viewer = g.Viewer()
        viewer.items.geometry(geometry.result, "Geometry")
        viewer.items.integer(sample_index_2, "Value")

        geometry_2.result >> basis_support
        sample_index_10 >> basis

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1415.35, -102.69), "Frame.001", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1045.76, -93.49), "Frame.001", (("Boolean", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (646.83, -193.42), "Frame.004", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (767.94, -225.87), "Frame.005", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (431.85, -226.24), "Frame.008", (("Boolean", "Compare.010", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (157.48, -42.68), "Frame.009", (("Boolean", "Boolean Math.006", "Boolean"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (30.18, -40.29), "Frame.009", (("Boolean", "Repeat Input.002", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (267.53, -234.66), "Frame.008", (("A", "Reroute.093", "Output"), ("B", "Reroute.095", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (1294.66, -128.18), "Frame.001", (("A", "Index", "Index"), ("B", "Integer Math.009", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (866.75, -123.04), "Frame.001", (("A", "Sample Index.001", "Value"), ("B", "Sample Index", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (461.05, -31.62), "Frame.004", (("A", "Group", "Level 1 Index"), ("B", "Reroute.016", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (456.66, -196.08), "Frame.004", (("A", "Group", "Level 2 Index"), )),
            "Compare.006": ("FunctionNodeCompare", (765.65, -263.35), "Frame.005", (("A", "Repeat Input.002", "i"), ("B", "Integer Math.011", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (767.59, -300.15), "Frame.005", (("A", "Sample Index.009", "Value"), ("B", "Sample Index.006", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (1452.97, -421.74), None, (("A", "Reroute.096", "Output"), ("B", "Reroute.045", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (2644.7, -189.04), "Frame", (("A", "Index.006", "Index"), ("B", "Integer Math.040", "Value"), )),
            "Compare.010": ("FunctionNodeCompare", (320.65, -95.0), "Frame.007", (("A", "Index.007", "Index"), ("B", "Integer Math.044", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (680.31, -30.44), "Frame.003", (("Index", "Integer Math.018", "Value"), ("Value", "Reroute.079", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (4215.04, -864.52), None, (("Index", "Integer Math.036", "Value"), ("Value", "Reroute.090", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (672.06, -347.26), "Frame.008", (("Index", "Integer Math.048", "Value"), ("Value", "Reroute.098", "Output"), )),
            "Frame": ("NodeFrame", (2310.58, -444.27), None, ()),
            "Frame.001": ("NodeFrame", (-2660.81, -1036.02), None, ()),
            "Frame.002": ("NodeFrame", (1075.85, -920.24), None, ()),
            "Frame.003": ("NodeFrame", (816.88, -680.29), None, ()),
            "Frame.004": ("NodeFrame", (-1422.0, -575.06), None, ()),
            "Frame.005": ("NodeFrame", (-4361.6, -772.06), None, ()),
            "Frame.006": ("NodeFrame", (1252.68, -1629.78), None, ()),
            "Frame.007": ("NodeFrame", (5618.69, -658.53), None, ()),
            "Frame.008": ("NodeFrame", (6359.29, -673.11), None, ()),
            "Frame.009": ("NodeFrame", (622.9, -112.24), "Frame.005", ()),
            "Group": ("GeometryNodeGroup", (261.71, -50.17), "Frame.004", (("Index", "Index.001", "Index"), ("Level 1 Length", "Reroute.014", "Output"), ("Level 2 Length", "Reroute.033", "Output"), )),
            "Group Input": ("NodeGroupInput", (-4684.96, 2.3), None, ()),
            "Group Output": ("NodeGroupOutput", (9025.38, -618.51), None, (("Basis", "Sample Index.004", "Value"), ("Basis Support", "Repeat Output.003", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (8773.01, -379.92), None, ()),
            "Index": ("GeometryNodeInputIndex", (1174.12, -121.63), "Frame.001", ()),
            "Index.001": ("GeometryNodeInputIndex", (29.96, -194.79), "Frame.004", ()),
            "Index.002": ("GeometryNodeInputIndex", (8312.18, -798.74), None, ()),
            "Index.006": ("GeometryNodeInputIndex", (2477.52, -136.59), "Frame", ()),
            "Index.007": ("GeometryNodeInputIndex", (142.92, -157.67), "Frame.007", ()),
            "Integer": ("FunctionNodeInputInt", (1845.75, -634.97), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1413.68, -369.79), None, (("Value", "Reroute.113", "Output"), ("Value#1", "Reroute.112", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (366.26, -112.33), "Frame.001", (("Value", "Reroute.039", "Output"), ("Value#1", "Repeat Input.001", "Iteration"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (268.89, -269.11), "Frame.008", (("Value", "Integer Math.047", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-4458.82, 3.88), None, (("Value", "Reroute.027", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-2125.77, -244.05), None, (("Value", "Reroute.107", "Output"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-2114.15, -371.27), None, (("Value", "Reroute.042", "Output"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (-1896.76, -495.26), None, (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (37.68, -248.93), "Frame.001", (("Value", "Reroute.044", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1168.71, -267.19), "Frame.001", (("Value", "Compare.003", "Result"), ("Value#1", "Repeat Input.001", "ih"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (1170.26, -222.01), "Frame.001", (("Value", "Repeat Input.001", "v"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (960.1, -149.73), "Frame.005", (("Value", "Repeat Input.002", "mu'"), ("Value#1", "Reroute.141", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (257.18, -40.1), "Frame.005", (("Value", "Reroute.038", "Output"), ("Value#1", "Reroute.125", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (958.69, -187.19), "Frame.005", (("Value", "Repeat Input.002", "i"), ("Value#1", "Reroute.141", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (88.08, -241.68), "Frame.005", (("Value", "Reroute.043", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (40.26, -306.07), "Frame.002", (("Value", "Reroute.052", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (30.25, -41.51), "Frame.003", (("Value", "Reroute.108", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (192.77, -41.51), "Frame.003", (("Value", "Integer Math.015", "Value"), ("Value#1", "Reroute.123", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (355.28, -41.51), "Frame.003", (("Value", "Integer Math.016", "Value"), ("Value#1", "Reroute.052", "Output"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (517.8, -41.51), "Frame.003", (("Value", "Integer Math.017", "Value"), ("Value#1", "Reroute.073", "Output"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (53.94, -401.8), "Frame.002", (("Value", "Reroute.101", "Output"), ("Value#1", "Reroute.108", "Output"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (53.24, -440.79), "Frame.002", (("Value", "Integer Math.019", "Value"), ("Value#1", "Reroute.066", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (104.8, -41.9), "Frame.006", (("Value", "Reroute.063", "Output"), ("Value#1", "Reroute.065", "Output"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (259.42, -44.17), "Frame.006", (("Value", "Integer Math.021", "Value"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (419.17, -35.36), "Frame.006", (("Value", "Integer Math.022", "Value"), ("Value#1", "Reroute.111", "Output"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (409.88, -222.54), "Frame.006", (("Value", "Reroute.063", "Output"), ("Value#1", "Integer Math.026", "Value"), )),
            "Integer Math.025": ("FunctionNodeIntegerMath", (82.01, -210.35), "Frame.006", (("Value", "Reroute.109", "Output"), ("Value#1", "Reroute.066", "Output"), )),
            "Integer Math.026": ("FunctionNodeIntegerMath", (246.06, -221.3), "Frame.006", (("Value", "Integer Math.025", "Value"), ("Value#1", "Reroute.065", "Output"), )),
            "Integer Math.027": ("FunctionNodeIntegerMath", (73.34, -263.41), "Frame", (("Value", "Reroute.138", "Output"), ("Value#1", "Reroute.137", "Output"), )),
            "Integer Math.028": ("FunctionNodeIntegerMath", (447.19, -317.58), "Frame", (("Value", "Repeat Input.004", "Iteration"), ("Value#1", "Reroute.137", "Output"), )),
            "Integer Math.029": ("FunctionNodeIntegerMath", (3358.78, -852.77), None, (("Value", "Reroute.072", "Output"), )),
            "Integer Math.030": ("FunctionNodeIntegerMath", (3360.25, -901.17), None, (("Value", "Integer Math.029", "Value"), ("Value#1", "Reroute.081", "Output"), )),
            "Integer Math.031": ("FunctionNodeIntegerMath", (3350.6, -982.87), None, (("Value", "Reroute.082", "Output"), ("Value#1", "Reroute.136", "Output"), )),
            "Integer Math.032": ("FunctionNodeIntegerMath", (3358.35, -942.02), None, (("Value", "Integer Math.030", "Value"), ("Value#1", "Integer Math.031", "Value"), )),
            "Integer Math.033": ("FunctionNodeIntegerMath", (1654.2, -60.4), "Frame", (("Value", "Reroute.087", "Output"), ("Value#1", "Reroute.085", "Output"), )),
            "Integer Math.034": ("FunctionNodeIntegerMath", (1650.55, -97.92), "Frame", (("Value", "Integer Math.033", "Value"), ("Value#1", "Reroute.084", "Output"), )),
            "Integer Math.035": ("FunctionNodeIntegerMath", (1648.63, -135.81), "Frame", (("Value", "Integer Math.034", "Value"), ("Value#1", "Reroute.092", "Output"), )),
            "Integer Math.036": ("FunctionNodeIntegerMath", (1640.81, -173.41), "Frame", (("Value", "Integer Math.035", "Value"), ("Value#1", "Reroute.091", "Output"), )),
            "Integer Math.037": ("FunctionNodeIntegerMath", (30.42, -593.49), "Frame.008", (("Value", "Reroute.080", "Output"), ("Value#1", "Reroute.037", "Output"), )),
            "Integer Math.038": ("FunctionNodeIntegerMath", (91.62, -203.08), "Frame.005", (("Value", "Group Input", "Current Knot Count"), ("Value#1", "Reroute.125", "Output"), )),
            "Integer Math.039": ("FunctionNodeIntegerMath", (2317.15, -161.47), "Frame", (("Value", "Integer Math.041", "Value"), ("Value#1", "Reroute.025", "Output"), )),
            "Integer Math.040": ("FunctionNodeIntegerMath", (2310.74, -200.48), "Frame", (("Value", "Integer Math.039", "Value"), ("Value#1", "Integer Math.042", "Value"), )),
            "Integer Math.041": ("FunctionNodeIntegerMath", (2153.45, -158.27), "Frame", (("Value", "Integer Math.034", "Value"), )),
            "Integer Math.042": ("FunctionNodeIntegerMath", (2153.57, -193.89), "Frame", (("Value", "Reroute.091", "Output"), )),
            "Integer Math.043": ("FunctionNodeIntegerMath", (78.29, -319.73), "Frame.007", (("Value", "Integer Math.047", "Value"), ("Value#1", "Reroute.058", "Output"), )),
            "Integer Math.044": ("FunctionNodeIntegerMath", (71.88, -358.73), "Frame.007", (("Value", "Integer Math.043", "Value"), ("Value#1", "Integer Math.045", "Value"), )),
            "Integer Math.045": ("FunctionNodeIntegerMath", (77.5, -398.51), "Frame.007", (("Value", "Reroute.004", "Output"), )),
            "Integer Math.046": ("FunctionNodeIntegerMath", (82.98, -241.95), "Frame.007", (("Value", "Reroute.074", "Output"), ("Value#1", "Reroute.093", "Output"), )),
            "Integer Math.047": ("FunctionNodeIntegerMath", (80.24, -281.75), "Frame.007", (("Value", "Integer Math.046", "Value"), ("Value#1", "Reroute.095", "Output"), )),
            "Integer Math.048": ("FunctionNodeIntegerMath", (436.54, -283.0), "Frame.008", (("Value", "Integer Math.002", "Value"), ("Value#1", "Reroute.058", "Output"), )),
            "Integer Math.049": ("FunctionNodeIntegerMath", (433.2, -320.02), "Frame.008", (("Value", "Integer Math.048", "Value"), ("Value#1", "Reroute.004", "Output"), )),
            "Integer Math.050": ("FunctionNodeIntegerMath", (522.83, -156.65), "Frame.001", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.051": ("FunctionNodeIntegerMath", (524.16, -112.44), "Frame.001", (("Value", "Repeat Input.001", "ih"), )),
            "Integer Math.052": ("FunctionNodeIntegerMath", (446.04, -383.81), "Frame.005", (("Value", "Repeat Input.002", "i"), )),
            "Integer Math.053": ("FunctionNodeIntegerMath", (446.64, -324.09), "Frame.005", (("Value", "Repeat Input.002", "mu'"), )),
            "Integer.001": ("FunctionNodeInputInt", (-3745.02, -656.99), None, ()),
            "Math": ("ShaderNodeMath", (481.11, -57.35), "Frame.002", (("Value", "Reroute.001", "Output"), ("Value#1", "Sample Index.011", "Value"), )),
            "Math.001": ("ShaderNodeMath", (684.08, -72.52), "Frame.002", (("Value", "Evaluate at Index", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (848.69, -118.86), "Frame.002", (("Value", "Math.001", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (630.82, -405.51), "Frame.002", (("Value", "Sample Index.012", "Value"), ("Value#1", "Sample Index.013", "Value"), )),
            "Math.004": ("ShaderNodeMath", (1399.79, -374.07), "Frame.008", (("Value", "Reroute.069", "Output"), ("Value#1", "Math.009", "Value"), )),
            "Math.005": ("ShaderNodeMath", (3996.32, -887.32), None, (("Value", "Reroute.075", "Output"), ("Value#1", "Reroute.076", "Output"), )),
            "Math.006": ("ShaderNodeMath", (456.05, -556.98), "Frame.008", (("Value", "Sample Index.016", "Value"), ("Value#1", "Reroute.131", "Output"), )),
            "Math.007": ("ShaderNodeMath", (3782.02, -933.26), None, (("Value", "Sample Index.015", "Value"), ("Value#1", "Reroute.135", "Output"), )),
            "Math.008": ("ShaderNodeMath", (864.15, -461.61), "Frame.008", (("Value", "Evaluate at Index.002", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Math.009": ("ShaderNodeMath", (1212.64, -387.71), "Frame.008", (("Value", "Math.008", "Value"), ("Value#1", "Math.010", "Value"), )),
            "Math.010": ("ShaderNodeMath", (457.28, -600.24), "Frame.008", (("Value", "Sample Index.016", "Value"), ("Value#1", "Sample Index.017", "Value"), )),
            "Math.011": ("ShaderNodeMath", (1059.86, -378.8), "Frame.008", (("Value", "Reroute.069", "Output"), ("Value#1", "Math.008", "Value"), )),
            "Math.012": ("ShaderNodeMath", (3788.43, -852.05), None, (("Value", "Reroute.135", "Output"), ("Value#1", "Sample Index.014", "Value"), )),
            "Math.015": ("ShaderNodeMath", (4389.46, -899.46), None, (("Value", "Evaluate at Index.001", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.019": ("ShaderNodeMath", (4645.72, -848.22), None, (("Value", "Reroute.075", "Output"), ("Value#1", "Reroute.086", "Output"), )),
            "Math.021": ("ShaderNodeMath", (4644.42, -921.75), None, (("Value", "Reroute.086", "Output"), ("Value#1", "Reroute.076", "Output"), )),
            "Math.022": ("ShaderNodeMath", (4642.83, -885.15), None, (("Value", "Reroute.088", "Output"), ("Value#1", "Math.021", "Value"), )),
            "Points": ("GeometryNodePoints", (-1222.9, -363.33), None, (("Count", "Integer Math", "Value"), )),
            "Points.001": ("GeometryNodePoints", (49.11, -188.67), "Frame.001", (("Count", "Reroute.026", "Output"), )),
            "Points.002": ("GeometryNodePoints", (94.74, -140.41), "Frame.005", ()),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (164.89, -118.48), "Frame.001", (("Geometry", "Points.001", "Points"), ("Iterations", "Reroute.026", "Output"), ("ih", "Integer Math.007", "Value"), )),
            "Repeat Input.002": ("GeometryNodeRepeatInput", (229.58, -80.01), "Frame.005", (("Geometry", "Points.002", "Points"), ("Iterations", "Group Input", "New Knot Count"), ("i", "Integer Math.013", "Value"), )),
            "Repeat Input.003": ("GeometryNodeRepeatInput", (106.29, -310.85), None, (("Geometry", "Points", "Points"), ("Iterations", "Reroute.028", "Output"), ("ah", "Switch.002", "Output"), )),
            "Repeat Input.004": ("GeometryNodeRepeatInput", (270.83, -183.9), "Frame", (("Geometry", "Reroute.068", "Output"), ("Iterations", "Integer Math.027", "Value"), ("beta1", "Reroute.062", "Output"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1747.55, -177.32), "Frame.001", (("Geometry", "Repeat Input.001", "Geometry"), ("ih", "Integer Math.008", "Value"), ("v", "Integer Math.009", "Value"), ("xi", "Switch.001", "Output"), )),
            "Repeat Output.002": ("GeometryNodeRepeatOutput", (1208.97, -90.71), "Frame.005", (("Boolean", "Reroute.141", "Output"), ("Geometry", "Repeat Input.002", "Geometry"), ("i", "Integer Math.012", "Value"), ("mu'", "Integer Math.010", "Value"), )),
            "Repeat Output.003": ("GeometryNodeRepeatOutput", (8245.92, -614.0), None, (("Geometry", "Repeat Output.004", "Geometry"), ("ah", "Switch.007", "Output"), )),
            "Repeat Output.004": ("GeometryNodeRepeatOutput", (3101.07, -189.28), "Frame", (("Geometry", "Repeat Input.004", "Geometry"), ("ah", "Switch.005", "Output"), ("beta1", "Reroute.132", "Output"), )),
            "Reroute": ("NodeReroute", (614.7, -42.53), "Frame.001", (("Input", "Reroute.034", "Output"), )),
            "Reroute.001": ("NodeReroute", (1431.03, -622.31), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.002": ("NodeReroute", (-1929.37, -338.68), None, (("Input", "Integer Math.004", "Value"), )),
            "Reroute.003": ("NodeReroute", (-4164.72, -109.53), None, (("Input", "Group Input", "Current Knot"), )),
            "Reroute.004": ("NodeReroute", (5599.67, -1066.25), None, (("Input", "Reroute.091", "Output"), )),
            "Reroute.005": ("NodeReroute", (-2378.08, -33.83), None, (("Input", "Reroute.105", "Output"), )),
            "Reroute.006": ("NodeReroute", (-4173.77, -168.22), None, (("Input", "Group Input", "New Knot"), )),
            "Reroute.007": ("NodeReroute", (709.48, -75.58), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.008": ("NodeReroute", (250.96, -152.64), "Frame.002", (("Input", "Reroute.059", "Output"), )),
            "Reroute.009": ("NodeReroute", (1445.31, -258.61), "Frame.001", (("Input", "Repeat Input.001", "xi"), )),
            "Reroute.010": ("NodeReroute", (230.69, -176.88), "Frame.002", (("Input", "Reroute.057", "Output"), )),
            "Reroute.011": ("NodeReroute", (-1926.97, -374.44), None, (("Input", "Integer Math.005", "Value"), )),
            "Reroute.012": ("NodeReroute", (291.94, -919.17), None, (("Input", "Reroute.115", "Output"), )),
            "Reroute.013": ("NodeReroute", (322.08, -899.22), None, (("Input", "Reroute.114", "Output"), )),
            "Reroute.014": ("NodeReroute", (186.86, -191.01), "Frame.004", (("Input", "Reroute.011", "Output"), )),
            "Reroute.015": ("NodeReroute", (-2856.66, -58.48), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.016": ("NodeReroute", (-999.91, -71.56), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.017": ("NodeReroute", (602.68, -151.48), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.018": ("NodeReroute", (-2149.38, -426.66), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.019": ("NodeReroute", (3314.04, -212.65), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.020": ("NodeReroute", (582.02, -66.88), "Frame.001", (("Input", "Reroute.030", "Output"), )),
            "Reroute.021": ("NodeReroute", (6186.15, -277.36), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.022": ("NodeReroute", (-136.96, -149.78), None, (("Input", "Reroute.034", "Output"), )),
            "Reroute.023": ("NodeReroute", (3299.34, -236.33), None, (("Input", "Reroute.048", "Output"), )),
            "Reroute.024": ("NodeReroute", (3815.73, -272.79), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.025": ("NodeReroute", (4565.93, -334.19), None, (("Input", "Reroute.121", "Output"), )),
            "Reroute.026": ("NodeReroute", (35.21, -174.65), "Frame.001", (("Input", "Reroute.015", "Output"), )),
            "Reroute.027": ("NodeReroute", (-4494.92, -32.86), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.028": ("NodeReroute", (2121.62, -250.76), "Frame.001", (("Input", "Sample Index.002", "Value"), )),
            "Reroute.029": ("NodeReroute", (718.13, -605.86), None, (("Input", "Sample Index.003", "Value"), )),
            "Reroute.030": ("NodeReroute", (-3035.12, -187.96), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.031": ("NodeReroute", (-3031.41, -145.8), None, (("Input", "Reroute.040", "Output"), )),
            "Reroute.032": ("NodeReroute", (-3031.41, -105.61), None, (("Input", "Group Input", "Current Knot Count"), )),
            "Reroute.033": ("NodeReroute", (192.64, -170.45), "Frame.004", (("Input", "Reroute.002", "Output"), )),
            "Reroute.034": ("NodeReroute", (-3031.41, -125.71), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.035": ("NodeReroute", (-4160.63, -69.34), None, (("Input", "Group Input", "Current Knot Support"), )),
            "Reroute.036": ("NodeReroute", (-3031.41, -85.52), None, (("Input", "Reroute.035", "Output"), )),
            "Reroute.037": ("NodeReroute", (5843.66, -183.98), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.038": ("NodeReroute", (-4211.05, -793.54), None, (("Input", "Reroute.041", "Output"), )),
            "Reroute.039": ("NodeReroute", (-2550.98, -801.19), None, (("Input", "Reroute.038", "Output"), )),
            "Reroute.040": ("NodeReroute", (-4169.71, -127.67), None, (("Input", "Group Input", "New Knot Support"), )),
            "Reroute.041": ("NodeReroute", (-4487.09, -792.2), None, (("Input", "Reroute.127", "Output"), )),
            "Reroute.042": ("NodeReroute", (-2253.29, -177.76), None, (("Input", "Group Input", "New Knot Count"), )),
            "Reroute.043": ("NodeReroute", (48.11, -243.98), "Frame.005", (("Input", "Reroute.041", "Output"), )),
            "Reroute.044": ("NodeReroute", (1508.7, -140.91), "Frame.005", (("Input", "Sample Index.010", "Value"), )),
            "Reroute.045": ("NodeReroute", (1042.41, -543.44), None, (("Input", "Reroute.129", "Output"), )),
            "Reroute.046": ("NodeReroute", (-1844.67, -774.89), None, (("Input", "Reroute.128", "Output"), )),
            "Reroute.047": ("NodeReroute", (571.05, -334.55), "Frame.005", (("Input", "Integer Math.053", "Value"), )),
            "Reroute.048": ("NodeReroute", (582.42, -179.6), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.049": ("NodeReroute", (169.44, -562.86), "Frame.008", (("Input", "Reroute.051", "Output"), )),
            "Reroute.050": ("NodeReroute", (182.15, -534.49), "Frame.008", (("Input", "Reroute.021", "Output"), )),
            "Reroute.051": ("NodeReroute", (6175.75, -303.48), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.052": ("NodeReroute", (948.89, -928.8), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.053": ("NodeReroute", (-1264.57, -95.82), None, (("Input", "Reroute.036", "Output"), )),
            "Reroute.054": ("NodeReroute", (417.74, -36.39), None, (("Input", "Reroute.106", "Output"), )),
            "Reroute.055": ("NodeReroute", (213.24, -1029.01), None, (("Input", "Reroute.044", "Output"), )),
            "Reroute.056": ("NodeReroute", (5561.7, -1408.35), None, (("Input", "Reroute.067", "Output"), )),
            "Reroute.057": ("NodeReroute", (35.21, -168.15), "Frame.002", (("Input", "Reroute.048", "Output"), )),
            "Reroute.058": ("NodeReroute", (5604.26, -975.4), None, (("Input", "Reroute.089", "Output"), )),
            "Reroute.059": ("NodeReroute", (64.02, -125.98), "Frame.002", (("Input", "Reroute.017", "Output"), )),
            "Reroute.060": ("NodeReroute", (413.38, -343.02), "Frame.002", (("Input", "Reroute.057", "Output"), )),
            "Reroute.061": ("NodeReroute", (419.96, -548.54), "Frame.002", (("Input", "Reroute.057", "Output"), )),
            "Reroute.062": ("NodeReroute", (2300.52, -622.45), None, (("Input", "Switch.003", "Output"), )),
            "Reroute.063": ("NodeReroute", (50.91, -170.33), "Frame.006", (("Input", "Reroute.055", "Output"), )),
            "Reroute.064": ("NodeReroute", (611.63, -66.57), "Frame.006", (("Input", "Integer Math.023", "Value"), )),
            "Reroute.065": ("NodeReroute", (46.58, -211.25), "Frame.006", (("Input", "Reroute.101", "Output"), )),
            "Reroute.066": ("NodeReroute", (816.52, -1617.73), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.067": ("NodeReroute", (576.66, -257.24), "Frame.006", (("Input", "Integer Math.024", "Value"), )),
            "Reroute.068": ("NodeReroute", (2257.19, -387.55), None, (("Input", "Repeat Input.003", "Geometry"), )),
            "Reroute.069": ("NodeReroute", (998.6, -273.44), "Frame.008", (("Input", "Reroute.140", "Output"), )),
            "Reroute.070": ("NodeReroute", (3549.97, -857.37), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.071": ("NodeReroute", (3557.79, -846.7), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.072": ("NodeReroute", (651.59, -378.58), "Frame", (("Input", "Integer Math.028", "Value"), )),
            "Reroute.073": ("NodeReroute", (300.32, -350.5), None, (("Input", "Repeat Input.003", "Iteration"), )),
            "Reroute.074": ("NodeReroute", (35.6, -224.33), "Frame.007", (("Input", "Reroute.110", "Output"), )),
            "Reroute.075": ("NodeReroute", (3968.43, -859.09), None, (("Input", "Math.012", "Value"), )),
            "Reroute.076": ("NodeReroute", (3965.44, -939.58), None, (("Input", "Math.007", "Value"), )),
            "Reroute.077": ("NodeReroute", (3720.75, -1236.33), None, (("Input", "Reroute.130", "Output"), )),
            "Reroute.078": ("NodeReroute", (486.17, -406.94), None, (("Input", "Repeat Input.003", "ah"), )),
            "Reroute.079": ("NodeReroute", (1261.23, -405.49), None, (("Input", "Reroute.078", "Output"), )),
            "Reroute.080": ("NodeReroute", (5986.24, -377.18), None, (("Input", "Reroute.089", "Output"), )),
            "Reroute.081": ("NodeReroute", (718.64, -466.17), "Frame", (("Input", "Reroute.097", "Output"), )),
            "Reroute.082": ("NodeReroute", (706.77, -540.0), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.083": ("NodeReroute", (-2904.72, -725.19), None, (("Input", "Repeat Output.002", "Geometry"), )),
            "Reroute.084": ("NodeReroute", (1600.84, -126.07), "Frame", (("Input", "Reroute.123", "Output"), )),
            "Reroute.085": ("NodeReroute", (1597.44, -100.37), "Frame", (("Input", "Reroute.072", "Output"), )),
            "Reroute.086": ("NodeReroute", (4568.57, -866.32), None, (("Input", "Math.015", "Value"), )),
            "Reroute.087": ("NodeReroute", (1598.51, -68.77), "Frame", (("Input", "Reroute.094", "Output"), )),
            "Reroute.088": ("NodeReroute", (2255.37, -291.62), "Frame", (("Input", "Repeat Input.004", "beta1"), )),
            "Reroute.089": ("NodeReroute", (5589.84, -360.83), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.090": ("NodeReroute", (1746.1, -275.46), "Frame", (("Input", "Repeat Input.004", "ah"), )),
            "Reroute.091": ("NodeReroute", (1587.18, -208.82), "Frame", (("Input", "Reroute.097", "Output"), )),
            "Reroute.092": ("NodeReroute", (1587.25, -155.75), "Frame", (("Input", "Reroute.121", "Output"), )),
            "Reroute.093": ("NodeReroute", (35.21, -251.41), "Frame.007", (("Input", "Reroute.056", "Output"), )),
            "Reroute.094": ("NodeReroute", (3794.95, -104.74), None, (("Input", "Reroute.054", "Output"), )),
            "Reroute.095": ("NodeReroute", (40.26, -288.76), "Frame.007", (("Input", "Reroute.084", "Output"), )),
            "Reroute.096": ("NodeReroute", (1129.3, -448.8), None, (("Input", "Reroute.073", "Output"), )),
            "Reroute.097": ("NodeReroute", (469.65, -41.06), "Frame", (("Input", "Reroute.096", "Output"), )),
            "Reroute.098": ("NodeReroute", (524.74, -41.06), "Frame.008", (("Input", "Reroute.100", "Output"), )),
            "Reroute.099": ("NodeReroute", (457.5, -66.88), "Frame.007", (("Input", "Repeat Output.004", "beta1"), )),
            "Reroute.100": ("NodeReroute", (466.57, -41.06), "Frame.007", (("Input", "Repeat Output.004", "ah"), )),
            "Reroute.101": ("NodeReroute", (933.54, -1343.84), None, (("Input", "Reroute.073", "Output"), )),
            "Reroute.102": ("NodeReroute", (589.32, -50.93), "Frame.006", (("Input", "Reroute.067", "Output"), )),
            "Reroute.103": ("NodeReroute", (8636.78, -478.0), None, (("Input", "Reroute.122", "Output"), )),
            "Reroute.104": ("NodeReroute", (8639.2, -500.6), None, (("Input", "Reroute.080", "Output"), )),
            "Reroute.105": ("NodeReroute", (-4318.87, -5.94), None, (("Input", "Integer Math.003", "Value"), )),
            "Reroute.106": ("NodeReroute", (-1055.41, -29.92), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.107": ("NodeReroute", (-2234.79, -115.48), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.108": ("NodeReroute", (437.48, -816.46), None, (("Input", "Reroute.054", "Output"), )),
            "Reroute.109": ("NodeReroute", (35.21, -58.8), "Frame.006", (("Input", "Reroute.012", "Output"), )),
            "Reroute.110": ("NodeReroute", (5595.35, -150.4), None, (("Input", "Reroute.094", "Output"), )),
            "Reroute.111": ("NodeReroute", (71.47, -35.21), "Frame.006", (("Input", "Reroute.013", "Output"), )),
            "Reroute.112": ("NodeReroute", (-1568.37, -348.79), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.113": ("NodeReroute", (-1551.23, -321.65), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.114": ("NodeReroute", (-305.33, -229.6), None, (("Input", "Reroute.113", "Output"), )),
            "Reroute.115": ("NodeReroute", (-324.27, -255.64), None, (("Input", "Reroute.112", "Output"), )),
            "Reroute.116": ("NodeReroute", (571.05, -383.08), "Frame.005", (("Input", "Reroute.006", "Output"), )),
            "Reroute.117": ("NodeReroute", (571.05, -372.81), "Frame.005", (("Input", "Reroute.040", "Output"), )),
            "Reroute.118": ("NodeReroute", (571.05, -324.28), "Frame.005", (("Input", "Reroute.003", "Output"), )),
            "Reroute.119": ("NodeReroute", (571.05, -314.0), "Frame.005", (("Input", "Reroute.035", "Output"), )),
            "Reroute.120": ("NodeReroute", (3553.98, -286.0), None, (("Input", "Reroute.114", "Output"), )),
            "Reroute.121": ("NodeReroute", (3814.09, -312.61), None, (("Input", "Reroute.115", "Output"), )),
            "Reroute.122": ("NodeReroute", (5615.78, -336.19), None, (("Input", "Reroute.120", "Output"), )),
            "Reroute.123": ("NodeReroute", (1181.44, -587.51), None, (("Input", "Reroute.129", "Output"), )),
            "Reroute.124": ("NodeReroute", (-1662.03, -649.73), None, (("Input", "Integer Math.006", "Value"), )),
            "Reroute.125": ("NodeReroute", (35.21, -67.45), "Frame.005", (("Input", "Reroute.105", "Output"), )),
            "Reroute.126": ("NodeReroute", (571.05, -393.36), "Frame.005", (("Input", "Integer Math.052", "Value"), )),
            "Reroute.127": ("NodeReroute", (-4487.81, -769.95), None, (("Input", "Reroute.046", "Output"), )),
            "Reroute.128": ("NodeReroute", (-1844.62, -706.84), None, (("Input", "Integer.001", "Integer"), )),
            "Reroute.129": ("NodeReroute", (964.59, -581.72), None, (("Input", "Reroute.055", "Output"), )),
            "Reroute.130": ("NodeReroute", (2831.54, -1224.19), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.131": ("NodeReroute", (5530.69, -1244.93), None, (("Input", "Reroute.077", "Output"), )),
            "Reroute.132": ("NodeReroute", (2759.13, -410.28), "Frame", (("Input", "Math.019", "Value"), )),
            "Reroute.133": ("NodeReroute", (-2870.43, -746.7), None, (("Input", "Sample Index.010", "Value"), )),
            "Reroute.134": ("NodeReroute", (2670.34, -434.57), "Frame", (("Input", "Math.022", "Value"), )),
            "Reroute.135": ("NodeReroute", (3763.09, -904.37), None, (("Input", "Reroute.077", "Output"), )),
            "Reroute.136": ("NodeReroute", (2247.25, -1595.03), None, (("Input", "Reroute.066", "Output"), )),
            "Reroute.137": ("NodeReroute", (45.84, -431.72), "Frame", (("Input", "Reroute.064", "Output"), )),
            "Reroute.138": ("NodeReroute", (35.21, -409.24), "Frame", (("Input", "Reroute.102", "Output"), )),
            "Reroute.139": ("NodeReroute", (1445.78, -133.81), "Frame.008", (("Input", "Switch.006", "Output"), )),
            "Reroute.140": ("NodeReroute", (865.14, -72.52), "Frame.008", (("Input", "Reroute.099", "Output"), )),
            "Reroute.141": ("NodeReroute", (911.22, -220.79), "Frame.005", (("Input", "Boolean Math.005", "Boolean"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (682.2, -148.25), "Frame.001", (("Geometry", "Reroute.031", "Output"), ("Index", "Integer Math.050", "Value"), ("Value", "Reroute.020", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (681.13, -90.28), "Frame.001", (("Geometry", "Reroute.036", "Output"), ("Index", "Integer Math.051", "Value"), ("Value", "Reroute", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1955.93, -240.06), "Frame.001", (("Geometry", "Repeat Output.001", "Geometry"), ("Value", "Repeat Output.001", "v"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (492.53, -528.75), None, (("Geometry", "Repeat Output.001", "Geometry"), ("Index", "Reroute.073", "Output"), ("Value", "Repeat Output.001", "xi"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (8502.18, -695.94), None, (("Geometry", "Repeat Output.003", "Geometry"), ("Index", "Index.002", "Index"), ("Value", "Repeat Output.003", "ah"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (604.91, -372.38), "Frame.005", (("Geometry", "Reroute.117", "Output"), ("Index", "Reroute.126", "Output"), ("Value", "Reroute.116", "Output"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (602.48, -314.0), "Frame.005", (("Geometry", "Reroute.119", "Output"), ("Index", "Reroute.047", "Output"), ("Value", "Reroute.118", "Output"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (1379.92, -130.93), "Frame.005", (("Geometry", "Repeat Output.002", "Geometry"), ("Value", "Repeat Output.002", "mu'"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (305.01, -50.05), "Frame.002", (("Geometry", "Reroute.008", "Output"), ("Index", "Integer Math.014", "Value"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (454.49, -224.99), "Frame.002", (("Geometry", "Reroute.059", "Output"), ("Index", "Integer Math.020", "Value"), ("Value", "Reroute.060", "Output"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (455.7, -426.94), "Frame.002", (("Geometry", "Reroute.059", "Output"), ("Index", "Integer Math.014", "Value"), ("Value", "Reroute.061", "Output"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (3621.93, -851.17), None, (("Geometry", "Reroute.071", "Output"), ("Index", "Integer Math.029", "Value"), ("Value", "Reroute.070", "Output"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (3605.58, -930.53), None, (("Geometry", "Reroute.071", "Output"), ("Index", "Integer Math.032", "Value"), ("Value", "Reroute.070", "Output"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (253.06, -361.94), "Frame.008", (("Geometry", "Reroute.050", "Output"), ("Index", "Integer Math.037", "Value"), ("Value", "Reroute.049", "Output"), )),
            "Sample Index.017": ("GeometryNodeSampleIndex", (253.78, -576.41), "Frame.008", (("Geometry", "Reroute.050", "Output"), ("Index", "Reroute.056", "Output"), ("Value", "Reroute.049", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1545.25, -36.17), "Frame.001", (("False", "Reroute.009", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Sample Index", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (841.55, -151.04), "Frame.004", (("Switch", "Boolean Math.002", "Boolean"), )),
            "Switch.003": ("GeometryNodeSwitch", (2077.2, -576.31), None, (("False", "Integer", "Integer"), ("Switch", "Compare.008", "Result"), ("True", "Math.002", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (2884.47, -167.49), "Frame", (("False", "Reroute.090", "Output"), ("Switch", "Compare.009", "Result"), ("True", "Reroute.134", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (539.03, -86.97), "Frame.007", (("False", "Reroute.100", "Output"), ("Switch", "Compare.010", "Result"), ("True", "Reroute.099", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (1559.06, -138.81), "Frame.008", (("False", "Reroute.139", "Output"), ("Switch", "Boolean Math.004", "Boolean"), ("True", "Math.004", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (-2892.31, -586.82), None, (("Geometry", "Repeat Output.002", "Geometry"), ("Value", "Sample Index.010", "Value"), )),
        }