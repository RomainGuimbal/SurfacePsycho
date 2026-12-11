from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotPositionFromUnique import SPKnotPositionFromUnique
from nodebpy_lib.utils.knot_and_param.SPDemultiplyKnot import SPDemultiplyKnot
from nodebpy_lib.utils.knot_and_param.SPMultiplicityLength import SPMultiplicityLength


class SPKnotRemoval(CustomGeometryGroup):
    _name = "SP - Knot Removal"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_knot_removal", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        degree = tree.inputs.integer("Degree", 1, structure_type="SINGLE", force_non_field=True)
        unique_knot = tree.inputs.float("Unique Knot", 0.0, hide_value=True)
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        removed_unique_knot_index = tree.inputs.integer("Removed Unique Knot Index", 0, min_value=0, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 1, min_value=0)
        control_geom_1 = tree.outputs.geometry("Control Geom")
        _knot_support = tree.outputs.geometry("Knot support")
        knot = tree.outputs.float("Knot", hide_value=True)
        unique_knot_1 = tree.outputs.float("Unique Knot", hide_value=True)
        multiplicity_1 = tree.outputs.integer("Multiplicity")
        effective_iteration = tree.outputs.integer("Effective Iteration")

        with g.Frame("Knot support"):
            attribute_statistic = g.AttributeStatistic.point.float(control_geom, attribute=multiplicity).props(hide=True, hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            mesh_line = g.MeshLine(attribute_statistic.o.sum).props(hide=True)
        with g.Frame("Knot, knot position"):
            sp_multiplicity_length = SPMultiplicityLength(Geometry=control_geom, Multiplicity=multiplicity)
            sp_knot_position_from_unique = SPKnotPositionFromUnique(Geometry=control_geom, Multiplicity=multiplicity, **{"Multiplicity Length": sp_multiplicity_length, "Unique Knot position": removed_unique_knot_index}).props(width=272.08)
            sp_demultiply_knot = SPDemultiplyKnot(**{"Unique Knot": unique_knot}, Multiplicity=multiplicity, **{"Multiplicity Length": sp_multiplicity_length}).props(width=194.36)
            reroute = g.Reroute(input=sp_knot_position_from_unique.o.knot_position).props(label="r", width=19.0)
        reroute_1 = g.Reroute(input=control_geom).props(label="P(0,i), Pw", width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=iterations).props(width=19.0)
        reroute_4 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=degree).props(label="Degree p", width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.float(reroute_4, unique_knot, removed_unique_knot_index).props(label="u", hide=True)
        reroute_9 = g.Reroute(input=sample_index.o.value).props(label="u", width=19.0)
        sample_index_1 = (g.Reroute(input=reroute_4.o.output).props(width=19.0) >> g.SampleIndex.point.integer(value=multiplicity, index=removed_unique_knot_index)).props(label="Knot multiplicity s", hide=True)
        reroute_10 = g.Reroute(input=sample_index_1.o.value).props(label="s", width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        with g.Frame("f_out"):
            integer_math = (((reroute_2.o.output * 2 - reroute_11).props(hide=True) - reroute_8).props(hide=True) // 2).props(label="fout")
        reroute_12 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_3.o.output.min((reroute_10.o.output - 1).props(hide=True)).props(hide=True)).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        with g.Frame("Knot shift"):
            index = g.Index()
            reroute_15 = g.Reroute(input=g.Reroute(input=sp_demultiply_knot.o.knot).props(width=19.0).o.output).props(width=19.0)
            switch = (index >= reroute).switch.float(reroute_15, reroute_15.o.output.point.at(index.o.index + reroute_14))
        with g.Frame("Unique knot and mult update"):
            reroute_16 = g.Reroute(input=removed_unique_knot_index).props(width=19.0)
            integer_math_1 = (reroute_12.o.output - reroute_14).props(label="remaining mult s-t")
            compare = integer_math_1 <= 0
            with g.Frame("knot"):
                index_1 = g.Index()
                reroute_17 = g.Reroute(input=unique_knot).props(width=19.0)
                integer_math_2 = index_1.o.index - reroute_14
                switch_1 = (compare & (index_1 > reroute_16)).switch.float(reroute_17, reroute_17.o.output.point.at(integer_math_2)).props(label="shift or nothing")
            with g.Frame("mult"):
                compare_1 = g.Compare.integer.equal(g.Index(), reroute_16)
                reroute_18 = g.Reroute(input=multiplicity).props(width=19.0)
                switch_2 = (compare & compare_1).switch.integer(compare_1.o.result.switch.integer(reroute_18, integer_math_1), reroute_18.o.output.point.at(integer_math_2)).props(label="shift or decrease")
        reroute_19 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        repeat_zone = g.RepeatZone(reroute_19)
        geometry = repeat_zone.items.geometry(reroute_1, "Geometry")
        first = repeat_zone.items.integer((reroute_5.o.output - reroute_8).props(label="r-p (first)", hide=True), "first")
        last = repeat_zone.items.integer((reroute_5.o.output - reroute_11).props(label="r-s (last)", hide=True), "last")
        integer_math_3 = (first.current - 1).props(label="offset", width=100.0, hide=True)
        integer_math_4 = (last.current - integer_math_3).props(width=100.0, hide=True)
        with g.Frame("Init temp"):
            reroute_20 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.vector(reroute_20, g.Position(), (last.current + 1).props(width=100.0, hide=True))
            switch_3 = g.Compare.integer.equal(g.Index(), 0).o.result.switch.vector((0.0, 0.0, 0.0), g.SampleIndex.point.vector(reroute_20, g.Position(), integer_math_3)).props(hide=True)
            switch_4 = g.Compare.integer.equal(g.Index(), (integer_math_4 + 1).props(width=100.0, hide=True)).o.result.switch.vector(switch_3, sample_index_2).props(hide=True)
        reroute_21 = g.Reroute(input=(repeat_zone.iteration + 1).props(width=100.0, hide=True)).props(label="t", width=19.0)
        reroute_22 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        with g.Frame("Skip cond"):
            boolean_math = (g.Compare.integer.equal(reroute_3, 0).props(hide=True).o.result | g.Compare.integer.equal(reroute_22, 0).props(hide=True)).props(hide=True)
        reroute_23 = g.Reroute(input=integer_math_3).props(width=19.0)
        reroute_24 = g.Reroute(input=first.current).props(width=19.0)
        reroute_25 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_25.o.output).props(label="i", width=19.0)
        reroute_27 = g.Reroute(input=last.current).props(width=19.0)
        with g.Frame("Iterations"):
            integer_math_5 = ((reroute_27.o.output - reroute_24 - reroute_21 - 1) // 2).max(1)
        reroute_28 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=reroute_28.o.output).props(label="j", width=19.0)
        reroute_30 = g.Reroute(input=g.Reroute(input=integer_math_5).props(width=19.0).o.output).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=geometry.current)
        output = capture.items.vector(switch_4, "Output")
        reroute_31 = g.Reroute(input=capture.o.geometry).props(width=19.0)
        with g.Frame():
            reroute_32 = g.Reroute(input=sp_demultiply_knot.o.knot).props(width=19.0)
            reroute_33 = g.Reroute(input=mesh_line.o.mesh).props(width=19.0)
            reroute_34 = g.Reroute(input=reroute_33.o.output).props(width=19.0)
            reroute_35 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            reroute_36 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            repeat_zone_1 = g.RepeatZone(integer_math_5)
            i = repeat_zone_1.items.integer(reroute_25, "i")
            j = repeat_zone_1.items.integer(reroute_28, "j")
            ii = repeat_zone_1.items.integer(1, "ii")
            jj = repeat_zone_1.items.integer(integer_math_4, "jj")
            temp = repeat_zone_1.items.vector(output.output, "temp")
            with g.Frame():
                reroute_37 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
                reroute_38 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
                reroute_39 = g.Reroute(input=i.current).props(width=19.0)
                integer_math_6 = ((reroute_39.o.output + reroute_7).props(width=100.0, hide=True) + reroute_36).props(width=100.0, hide=True)
                sample_index_3 = g.SampleIndex.point.float(reroute_38, reroute_37, reroute_39).props(label="u_i", hide=True)
                sample_index_4 = g.SampleIndex.point.float(reroute_38, reroute_37, integer_math_6).props(label="u_(i+p+t)", hide=True)
                math_1 = ((reroute_35.o.output - sample_index_3).props(hide=True) / (sample_index_4.o.value - sample_index_3).props(hide=True)).props(hide=True)
                reroute_40 = g.Reroute(input=math_1).props(label="alpha i", width=19.0)
            with g.Frame():
                reroute_41 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
                reroute_42 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
                reroute_43 = g.Reroute(input=j.current).props(width=19.0)
                integer_math_7 = (reroute_43.o.output + (reroute_7.o.output + 1).props(label="order", width=100.0, hide=True)).props(width=100.0, hide=True)
                integer_math_8 = ((reroute_43.o.output - reroute_36).props(width=100.0, hide=True) + 1).props(width=100.0, hide=True)
                sample_index_5 = g.SampleIndex.point.float(reroute_42, reroute_41, integer_math_8).props(label="u_(j-t+1)", hide=True)
                sample_index_6 = g.SampleIndex.point.float(reroute_42, reroute_41, integer_math_7).props(label="u_(j+p+1)", hide=True)
                math_2 = ((reroute_35.o.output - sample_index_5).props(hide=True) / (sample_index_6.o.value - sample_index_5).props(hide=True)).props(hide=True)
                reroute_44 = g.Reroute(input=math_2).props(label="alpha j", width=19.0)
            reroute_45 = g.Reroute(input=temp.current).props(width=19.0)
            reroute_46 = g.Reroute(input=ii.current).props(width=19.0)
            reroute_47 = g.Reroute(input=reroute_45.o.output).props(width=19.0)
            reroute_48 = g.Reroute(input=jj.current).props(width=19.0)
            reroute_49 = g.Reroute(input=j.current).props(width=19.0)
            reroute_50 = g.Reroute(input=i.current).props(width=19.0)
            reroute_51 = g.Reroute(input=reroute_40.o.output).props(width=19.0)
            with g.Frame("temp ii"):
                reroute_52 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
                reroute_53 = g.Reroute(input=reroute_46.o.output).props(width=19.0)
                reroute_54 = g.Reroute(input=reroute_45.o.output).props(width=19.0)
                vector_math = reroute_54.o.output.point.at((reroute_53.o.output - 1).props(hide=True)) * (1.0 - reroute_51).props(hide=True)
                vector_math_1 = (g.SampleIndex.point.vector(reroute_52, g.Position(), reroute_50).o.value - vector_math) / reroute_51
                switch_5 = g.Compare.integer.equal(g.Index(), reroute_53).props(hide=True).o.result.switch.vector(reroute_47, vector_math_1)
            with g.Frame("temp jj"):
                reroute_55 = g.Reroute(input=reroute_48.o.output).props(width=19.0)
                reroute_56 = g.Reroute(input=reroute_44.o.output).props(width=19.0)
                vector_math_2 = g.SampleIndex.point.vector(reroute_52, g.Position(), reroute_49).o.value - reroute_54.o.output.point.at((reroute_55.o.output + 1).props(hide=True)) * reroute_56
                switch_6 = g.Compare.integer.equal(g.Index(), reroute_55).props(hide=True).o.result.switch.vector(switch_5, vector_math_2 / (1.0 - reroute_56).props(hide=True))
            (reroute_50.o.output + 1).props(hide=True) >> i.next
            (reroute_49.o.output - 1).props(hide=True) >> j.next
            (reroute_46.o.output + 1).props(hide=True) >> ii.next
            (reroute_48.o.output - 1).props(hide=True) >> jj.next
            switch_6 >> temp.next
        reroute_57 = g.Reroute(input=switch).props(width=19.0)
        reroute_58 = g.Reroute(input=switch_1).props(width=19.0)
        reroute_59 = g.Reroute(input=switch_2).props(width=19.0)
        capture_1 = g.CaptureAttribute.point(geometry=g.Reroute(input=reroute_31.o.output).props(width=19.0))
        temp_1 = capture_1.items.vector(temp.result, "temp")
        with g.Frame("Probably easy without loop"):
            index_2 = g.Index()
            reroute_60 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
            repeat_zone_2 = g.RepeatZone(reroute_30)
            geometry_1 = repeat_zone_2.items.geometry(capture_1.o.geometry, "Geometry")
            i_1 = repeat_zone_2.items.integer(reroute_26, "i")
            j_1 = repeat_zone_2.items.integer(reroute_29, "j")
            compare_2 = g.Compare.integer.equal(index_2, j_1.current).props(hide=True)
            boolean_math_1 = (g.Compare.integer.equal(index_2, i_1.current).props(hide=True).o.result | compare_2).props(hide=True)
            reroute_61 = g.Reroute(input=temp_1.output).props(width=19.0)
            switch_7 = compare_2.o.result.switch.vector(reroute_61.o.output.point.at((i_1.current - reroute_60).props(hide=True)), reroute_61.o.output.point.at((j_1.current - reroute_60).props(hide=True)))
            (
                g.SetPosition(geometry=geometry_1.current, selection=boolean_math_1, position=switch_7)
                >> geometry_1.next
            )
            (i_1.current + 1).props(hide=True) >> i_1.next
            (j_1.current - 1).props(hide=True) >> j_1.next
        geometry_1.result >> geometry.next
        (reroute_26.o.output - 1).props(hide=True) >> first.next
        (reroute_29.o.output + 1).props(hide=True) >> last.next
        with g.Frame("Offset end CPs"):
            reroute_62 = g.Reroute(input=reroute_22.o.output).props(label="\"t\"", width=19.0)
            integer_math_9 = (g.Reroute(input=integer_math).props(label="f_out", width=19.0).o.output - (reroute_62.o.output - 1).props(width=100.0, hide=True) // 2).props(hide=True)
            integer_math_10 = (g.Index().o.index + g.Reroute(input=reroute_62.o.output).props(width=19.0)).props(hide=True)
            set_position = g.SetPosition(geometry=geometry.result, selection=g.Index() >= integer_math_9, position=g.Position().o.position.point.at(integer_math_10))
        reroute_63 = g.Reroute(input=reroute_62.o.output).props(width=19.0)
        with g.Frame("Del end CPs"):
            reroute_64 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
            integer_math_11 = ((g.DomainSize(reroute_64).o.point_count - 1).props(hide=True) - reroute_63).props(hide=True)
            delete_geometry = g.DeleteGeometry.point(reroute_64, g.Index() > integer_math_11)
        with g.Frame():
            index_3 = g.Index()
            sample_index_7 = g.SampleIndex.point.float(reroute_33, g.Reroute(input=reroute_57.o.output).props(width=19.0), index_3)
            reroute_65 = g.Reroute(input=sample_index_7.o.value).props(width=19.0)
            reroute_66 = g.Reroute(input=delete_geometry.o.geometry).props(width=19.0)
            sample_index_8 = g.SampleIndex.point.float(reroute_66, g.Reroute(input=reroute_58.o.output).props(width=19.0), index_3)
            reroute_67 = g.Reroute(input=sample_index_8.o.value).props(width=19.0)
            sample_index_9 = g.SampleIndex.point.integer(reroute_66, g.Reroute(input=reroute_59.o.output).props(width=19.0), index_3)
            reroute_68 = g.Reroute(input=sample_index_9.o.value).props(width=19.0)
        with g.Frame("Skip"):
            reroute_69 = g.Reroute(input=boolean_math).props(width=19.0)
            reroute_69.o.output.switch.float(reroute_65, sp_demultiply_knot) >> knot
            (
                reroute_69.o.output.switch.geometry(delete_geometry, control_geom)
                >> control_geom_1
            )
            reroute_69.o.output.switch.float(reroute_67, unique_knot) >> unique_knot_1
            reroute_69.o.output.switch.integer(reroute_68, multiplicity) >> multiplicity_1
        _switch_8 = g.Compare.integer.equal(removed_unique_knot_index, 0).o.result.switch.geometry(geometry.result, set_position)
        viewer = g.Viewer()
        viewer.items.geometry(delete_geometry, "Geometry")
        viewer.items.integer(sample_index_9, "Value")

        reroute_63 >> effective_iteration

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (31.38, -60.2), "Frame.015", (("Attribute", "Group Input.003", "Multiplicity"), ("Geometry", "Group Input.003", "Control Geom"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (736.89, -241.59), "Frame.017", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (453.76, -35.8), "Frame.010", (("Boolean", "Compare.007", "Result"), ("Boolean#1", "Compare.009", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (475.37, -36.22), "Frame.009", (("Boolean", "Compare.007", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (195.29, -52.33), "Frame.014", (("Boolean", "Compare.015", "Result"), ("Boolean#1", "Compare.014", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (3940.29, -1483.5), None, (("Geometry", "Reroute.046", "Output"), ("temp", "Repeat Output.001", "temp"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (916.45, -1090.81), None, (("Geometry", "Repeat Input", "Geometry"), ("Output", "Switch.001", "Output"), )),
            "Compare": ("FunctionNodeCompare", (225.27, -35.94), "Frame.002", (("A", "Index.001", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (220.31, -408.96), "Frame.002", (("A", "Index.002", "Index"), ("B", "Integer Math.016", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (782.32, -109.42), "Frame.003", (("A", "Index.003", "Index"), ("B", "Reroute.063", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (757.95, -129.52), "Frame.004", (("A", "Index.004", "Index"), ("B", "Reroute.083", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (200.27, -52.68), "Frame.007", (("A", "Index.005", "Index"), ("B", "Reroute.017", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (553.71, -202.35), "Frame.017", (("A", "Index", "Index"), ("B", "Repeat Input.002", "i"), )),
            "Compare.006": ("FunctionNodeCompare", (550.46, -243.72), "Frame.017", (("A", "Index", "Index"), ("B", "Repeat Input.002", "j"), )),
            "Compare.007": ("FunctionNodeCompare", (331.56, -35.98), "Frame.008", (("A", "Integer Math.038", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (229.38, -137.24), "Frame.009", (("A", "Index.006", "Index"), ("B", "Reroute.055", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (230.34, -68.17), "Frame.010", (("A", "Index.007", "Index"), ("B", "Reroute.055", "Output"), )),
            "Compare.010": ("FunctionNodeCompare", (516.89, -73.08), "Frame.011", (("A", "Index.009", "Index"), ("B", "Integer Math.043", "Value"), )),
            "Compare.011": ("FunctionNodeCompare", (6635.26, -1562.16), None, (("A", "Group Input.003", "Removed Unique Knot Index"), )),
            "Compare.012": ("FunctionNodeCompare", (480.84, -36.32), "Frame.012", (("A", "Index.012", "Index"), ("B", "Integer Math.009", "Value"), )),
            "Compare.014": ("FunctionNodeCompare", (33.16, -76.58), "Frame.014", (("A", "Reroute.038", "Output"), )),
            "Compare.015": ("FunctionNodeCompare", (30.05, -40.05), "Frame.014", (("A", "Reroute.032", "Output"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (668.96, -125.13), "Frame.012", (("Geometry", "Reroute.040", "Output"), ("Selection", "Compare.012", "Result"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (101.37, -125.3), "Frame.012", (("Geometry", "Reroute.040", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (219.84, -273.26), "Frame.003", (("Index", "Integer Math.015", "Value"), ("Value", "Reroute.068", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (230.16, -241.91), "Frame.004", (("Index", "Integer Math.007", "Value"), ("Value", "Reroute.068", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (546.36, -286.81), "Frame.017", (("Index", "Integer Math.033", "Value"), ("Value", "Reroute.050", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (547.33, -416.67), "Frame.017", (("Index", "Integer Math.034", "Value"), ("Value", "Reroute.050", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (392.72, -153.04), "Frame.007", (("Index", "Integer Math.037", "Value"), ("Value", "Reroute.051", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (439.92, -192.21), "Frame.010", (("Index", "Integer Math.039", "Value"), ("Value", "Reroute.053", "Output"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (463.5, -345.77), "Frame.009", (("Index", "Integer Math.039", "Value"), ("Value", "Reroute.058", "Output"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (509.61, -392.12), "Frame.011", (("Index", "Integer Math.045", "Value"), ("Value", "Position.004", "Position"), )),
            "Frame": ("NodeFrame", (183.42, -450.06), "Frame.019", ()),
            "Frame.001": ("NodeFrame", (177.67, -695.71), "Frame.019", ()),
            "Frame.002": ("NodeFrame", (274.24, -1584.49), None, ()),
            "Frame.003": ("NodeFrame", (1126.04, -245.08), "Frame.019", ()),
            "Frame.004": ("NodeFrame", (1123.13, -733.85), "Frame.019", ()),
            "Frame.005": ("NodeFrame", (-558.0, -691.38), None, ()),
            "Frame.006": ("NodeFrame", (223.41, -1215.49), None, ()),
            "Frame.007": ("NodeFrame", (765.0, -2787.85), None, ()),
            "Frame.008": ("NodeFrame", (652.15, -3275.44), None, ()),
            "Frame.009": ("NodeFrame", (90.62, -639.0), "Frame.008", ()),
            "Frame.010": ("NodeFrame", (112.33, -215.47), "Frame.008", ()),
            "Frame.011": ("NodeFrame", (5872.95, -997.51), None, ()),
            "Frame.012": ("NodeFrame", (6920.72, -1076.79), None, ()),
            "Frame.013": ("NodeFrame", (8401.24, -633.67), None, ()),
            "Frame.014": ("NodeFrame", (20.65, -828.71), None, ()),
            "Frame.015": ("NodeFrame", (-1469.12, -1298.94), None, ()),
            "Frame.016": ("NodeFrame", (-1613.12, -1674.08), None, ()),
            "Frame.017": ("NodeFrame", (4151.65, -1319.79), None, ()),
            "Frame.018": ("NodeFrame", (7869.71, -1261.59), None, ()),
            "Frame.019": ("NodeFrame", (1128.71, -1170.0), None, ()),
            "Group": ("GeometryNodeGroup", (194.74, -255.09), "Frame.016", (("Geometry", "Group Input.003", "Control Geom"), ("Multiplicity", "Group Input.003", "Multiplicity"), ("Multiplicity Length", "Group.001", "Length"), ("Unique Knot position", "Group Input.003", "Removed Unique Knot Index"), )),
            "Group Input.003": ("NodeGroupInput", (-2536.0, -1440.11), None, ()),
            "Group Output.001": ("NodeGroupOutput", (8952.41, -962.87), None, (("Control Geom", "Switch.009", "Output"), ("Effective Iteration", "Reroute.045", "Output"), ("Knot", "Switch.010", "Output"), ("Multiplicity", "Switch.012", "Output"), ("Unique Knot", "Switch.011", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (30.43, -165.78), "Frame.016", (("Geometry", "Group Input.003", "Control Geom"), ("Multiplicity", "Group Input.003", "Multiplicity"), )),
            "Group.008": ("GeometryNodeGroup", (236.59, -56.07), "Frame.016", (("Multiplicity", "Group Input.003", "Multiplicity"), ("Multiplicity Length", "Group.001", "Length"), ("Unique Knot", "Group Input.003", "Unique Knot"), )),
            "Index": ("GeometryNodeInputIndex", (383.24, -195.09), "Frame.017", ()),
            "Index.001": ("GeometryNodeInputIndex", (34.79, -114.32), "Frame.002", ()),
            "Index.002": ("GeometryNodeInputIndex", (29.98, -471.43), "Frame.002", ()),
            "Index.003": ("GeometryNodeInputIndex", (779.86, -35.81), "Frame.003", ()),
            "Index.004": ("GeometryNodeInputIndex", (763.62, -50.81), "Frame.004", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.33, -102.98), "Frame.007", ()),
            "Index.006": ("GeometryNodeInputIndex", (29.92, -146.64), "Frame.009", ()),
            "Index.007": ("GeometryNodeInputIndex", (29.99, -202.07), "Frame.010", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.28, -208.3), "Frame.018", ()),
            "Index.009": ("GeometryNodeInputIndex", (361.01, -123.98), "Frame.011", ()),
            "Index.012": ("GeometryNodeInputIndex", (293.19, -35.87), "Frame.012", ()),
            "Index.013": ("GeometryNodeInputIndex", (330.66, -416.07), "Frame.011", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-447.4, -1189.47), None, (("Value", "Reroute.077", "Output"), ("Value#1", "Reroute.071", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (2333.88, -128.01), "Frame.019", (("Value", "Reroute.031", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-447.58, -1226.34), None, (("Value", "Reroute.077", "Output"), ("Value#1", "Reroute.019", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (2333.88, -150.32), "Frame.019", (("Value", "Reroute.030", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (68.28, -136.97), "Frame", (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (72.88, -178.14), "Frame", (("Value", "Integer Math.004", "Value"), ("Value#1", "Reroute.009", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (97.64, -152.46), "Frame.001", (("Value", "Reroute.023", "Output"), ("Value#1", "Integer Math.024", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (58.25, -332.2), "Frame.004", (("Value", "Reroute.083", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (93.8, -108.3), "Frame.001", (("Value", "Reroute.023", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (291.68, -131.05), "Frame.012", (("Value", "Integer Math.018", "Value"), ("Value#1", "Reroute.045", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (244.15, -1105.9), None, (("Value", "Repeat Input", "Iteration"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (2333.88, -172.63), "Frame.019", (("Value", "Reroute.025", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (191.15, -1431.66), None, (("Value", "Repeat Input", "first"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (189.09, -1467.1), None, (("Value", "Repeat Input", "last"), ("Value#1", "Integer Math.012", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (81.81, -752.46), "Frame.002", (("Value", "Repeat Input", "last"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (42.64, -311.93), "Frame.003", (("Value", "Reroute.063", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (67.72, -540.53), "Frame.002", (("Value", "Integer Math.013", "Value"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (2333.88, -194.94), "Frame.019", (("Value", "Reroute.028", "Output"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (289.14, -97.54), "Frame.012", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (67.23, -129.04), "Frame.011", (("Value", "Reroute.060", "Output"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (30.88, -178.45), "Frame.005", (("Value", "Integer Math.022", "Value"), ("Value#1", "Reroute.019", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (30.29, -216.11), "Frame.005", (("Value", "Integer Math.020", "Value"), ("Value#1", "Reroute.071", "Output"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (30.82, -36.08), "Frame.005", (("Value", "Reroute.018", "Output"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (36.86, -256.11), "Frame.005", (("Value", "Integer Math.021", "Value"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (94.19, -188.67), "Frame.001", (("Value", "Reroute.006", "Output"), )),
            "Integer Math.025": ("FunctionNodeIntegerMath", (-754.61, -1678.29), None, (("Value", "Reroute.032", "Output"), ("Value#1", "Integer Math.040", "Value"), )),
            "Integer Math.026": ("FunctionNodeIntegerMath", (186.98, -37.24), "Frame.006", (("Value", "Integer Math.027", "Value"), ("Value#1", "Reroute.003", "Output"), )),
            "Integer Math.027": ("FunctionNodeIntegerMath", (30.2, -35.84), "Frame.006", (("Value", "Reroute.065", "Output"), ("Value#1", "Reroute.064", "Output"), )),
            "Integer Math.028": ("FunctionNodeIntegerMath", (500.28, -44.32), "Frame.006", (("Value", "Integer Math.030", "Value"), )),
            "Integer Math.029": ("FunctionNodeIntegerMath", (149.49, -176.55), "Frame.011", (("Value", "Integer Math.019", "Value"), )),
            "Integer Math.030": ("FunctionNodeIntegerMath", (340.09, -37.24), "Frame.006", (("Value", "Integer Math.026", "Value"), )),
            "Integer Math.031": ("FunctionNodeIntegerMath", (950.29, -64.54), "Frame.017", (("Value", "Repeat Input.002", "i"), )),
            "Integer Math.032": ("FunctionNodeIntegerMath", (952.79, -98.86), "Frame.017", (("Value", "Repeat Input.002", "j"), )),
            "Integer Math.033": ("FunctionNodeIntegerMath", (375.14, -372.36), "Frame.017", (("Value", "Repeat Input.002", "i"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.034": ("FunctionNodeIntegerMath", (378.77, -492.42), "Frame.017", (("Value", "Repeat Input.002", "j"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.035": ("FunctionNodeIntegerMath", (5284.0, -1162.36), None, (("Value", "Reroute.044", "Output"), )),
            "Integer Math.036": ("FunctionNodeIntegerMath", (5285.86, -1183.6), None, (("Value", "Reroute.043", "Output"), )),
            "Integer Math.037": ("FunctionNodeIntegerMath", (199.85, -221.67), "Frame.007", (("Value", "Index.005", "Index"), ("Value#1", "Reroute.059", "Output"), )),
            "Integer Math.038": ("FunctionNodeIntegerMath", (77.45, -45.08), "Frame.008", (("Value", "Reroute.076", "Output"), ("Value#1", "Reroute.059", "Output"), )),
            "Integer Math.039": ("FunctionNodeIntegerMath", (216.05, -244.99), "Frame.010", (("Value", "Index.007", "Index"), ("Value#1", "Reroute.059", "Output"), )),
            "Integer Math.040": ("FunctionNodeIntegerMath", (-750.12, -1636.65), None, (("Value", "Reroute.039", "Output"), )),
            "Integer Math.041": ("FunctionNodeIntegerMath", (97.75, -73.28), "Frame.001", (("Value", "Integer Math.008", "Value"), )),
            "Integer Math.043": ("FunctionNodeIntegerMath", (341.88, -193.27), "Frame.011", (("Value", "Reroute.057", "Output"), ("Value#1", "Integer Math.029", "Value"), )),
            "Integer Math.045": ("FunctionNodeIntegerMath", (332.17, -482.3), "Frame.011", (("Value", "Index.013", "Index"), ("Value#1", "Reroute.047", "Output"), )),
            "Integer Math.047": ("FunctionNodeIntegerMath", (655.77, -43.69), "Frame.006", (("Value", "Integer Math.028", "Value"), )),
            "Math": ("ShaderNodeMath", (589.99, -63.26), "Frame", (("Value", "Math.001", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.001": ("ShaderNodeMath", (425.97, -45.5), "Frame", (("Value", "Reroute.037", "Output"), ("Value#1", "Sample Index.001", "Value"), )),
            "Math.002": ("ShaderNodeMath", (422.86, -83.97), "Frame", (("Value", "Sample Index.002", "Value"), ("Value#1", "Sample Index.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (609.28, -65.37), "Frame.001", (("Value", "Math.004", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.004": ("ShaderNodeMath", (447.17, -48.77), "Frame.001", (("Value", "Reroute.037", "Output"), ("Value#1", "Sample Index.003", "Value"), )),
            "Math.005": ("ShaderNodeMath", (448.52, -93.49), "Frame.001", (("Value", "Sample Index.004", "Value"), ("Value#1", "Sample Index.003", "Value"), )),
            "Math.006": ("ShaderNodeMath", (419.62, -429.71), "Frame.003", (("Value#1", "Reroute.034", "Output"), )),
            "Math.007": ("ShaderNodeMath", (573.74, -387.01), "Frame.004", (("Value#1", "Reroute.033", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (30.42, -102.87), "Frame.015", (("Count", "Attribute Statistic.001", "Sum"), )),
            "Position": ("GeometryNodeInputPosition", (222.32, -173.14), "Frame.003", ()),
            "Position.001": ("GeometryNodeInputPosition", (38.32, -324.51), "Frame.002", ()),
            "Position.002": ("GeometryNodeInputPosition", (44.16, -684.29), "Frame.002", ()),
            "Position.003": ("GeometryNodeInputPosition", (217.72, -158.99), "Frame.004", ()),
            "Position.004": ("GeometryNodeInputPosition", (334.35, -351.27), "Frame.011", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-65.17, -1072.86), None, (("Geometry", "Reroute.007", "Output"), ("Iterations", "Reroute.075", "Output"), ("first", "Integer Math", "Value"), ("last", "Integer Math.002", "Value"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (30.36, -50.26), "Frame.019", (("Iterations", "Integer Math.047", "Value"), ("i", "Reroute.042", "Output"), ("j", "Reroute.041", "Output"), ("jj", "Integer Math.013", "Value"), ("temp", "Capture Attribute.001", "Output"), )),
            "Repeat Input.002": ("GeometryNodeRepeatInput", (30.26, -59.49), "Frame.017", (("Geometry", "Capture Attribute", "Geometry"), ("Iterations", "Reroute.069", "Output"), ("i", "Reroute.044", "Output"), ("j", "Reroute.043", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (5602.12, -1333.34), None, (("Geometry", "Repeat Output.002", "Geometry"), ("first", "Integer Math.035", "Value"), ("last", "Integer Math.036", "Value"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (2578.59, -102.51), "Frame.019", (("i", "Integer Math.001", "Value"), ("ii", "Integer Math.011", "Value"), ("j", "Integer Math.003", "Value"), ("jj", "Integer Math.017", "Value"), ("temp", "Switch.003", "Output"), )),
            "Repeat Output.002": ("GeometryNodeRepeatOutput", (1144.94, -56.26), "Frame.017", (("Geometry", "Set Position", "Geometry"), ("i", "Integer Math.031", "Value"), ("j", "Integer Math.032", "Value"), )),
            "Reroute": ("NodeReroute", (297.57, -425.11), "Frame.017", (("Input", "Reroute.062", "Output"), )),
            "Reroute.001": ("NodeReroute", (-1863.0, -1549.07), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.002": ("NodeReroute", (772.66, -71.57), "Frame", (("Input", "Math", "Value"), )),
            "Reroute.003": ("NodeReroute", (375.54, -1116.04), None, (("Input", "Integer Math.010", "Value"), )),
            "Reroute.004": ("NodeReroute", (788.89, -78.78), "Frame.001", (("Input", "Math.003", "Value"), )),
            "Reroute.005": ("NodeReroute", (35.21, -122.36), "Frame", (("Input", "Repeat Input.001", "i"), )),
            "Reroute.006": ("NodeReroute", (1166.65, -1808.37), None, (("Input", "Reroute.061", "Output"), )),
            "Reroute.007": ("NodeReroute", (-313.62, -1464.71), None, (("Input", "Group Input.003", "Control Geom"), )),
            "Reroute.008": ("NodeReroute", (178.92, -434.64), "Frame.002", (("Input", "Reroute.007", "Output"), )),
            "Reroute.009": ("NodeReroute", (134.49, -672.54), "Frame.019", (("Input", "Reroute.003", "Output"), )),
            "Reroute.010": ("NodeReroute", (175.5, -61.02), "Frame", (("Input", "Reroute.022", "Output"), )),
            "Reroute.012": ("NodeReroute", (177.4, -78.19), "Frame", (("Input", "Reroute.021", "Output"), )),
            "Reroute.013": ("NodeReroute", (-1518.18, -1521.04), None, (("Input", "Reroute.073", "Output"), )),
            "Reroute.014": ("NodeReroute", (213.36, -35.76), "Frame.001", (("Input", "Reroute.022", "Output"), )),
            "Reroute.015": ("NodeReroute", (2514.04, -1150.41), None, (("Input", "Capture Attribute.001", "Geometry"), )),
            "Reroute.016": ("NodeReroute", (208.44, -53.94), "Frame.001", (("Input", "Reroute.021", "Output"), )),
            "Reroute.017": ("NodeReroute", (524.84, -291.97), "Frame.016", (("Input", "Group", "Knot position"), )),
            "Reroute.018": ("NodeReroute", (-703.62, -1190.3), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.019": ("NodeReroute", (-702.13, -1244.49), None, (("Input", "Reroute.039", "Output"), )),
            "Reroute.020": ("NodeReroute", (396.15, -60.94), "Frame.018", (("Input", "Sample Index.010", "Value"), )),
            "Reroute.021": ("NodeReroute", (241.64, -431.25), "Frame.019", (("Input", "Group.008", "Knot"), )),
            "Reroute.022": ("NodeReroute", (251.56, -413.44), "Frame.019", (("Input", "Reroute.036", "Output"), )),
            "Reroute.023": ("NodeReroute", (35.21, -39.08), "Frame.001", (("Input", "Repeat Input.001", "j"), )),
            "Reroute.024": ("NodeReroute", (1283.2, -217.49), "Frame.019", (("Input", "Repeat Input.001", "temp"), )),
            "Reroute.025": ("NodeReroute", (1138.12, -173.8), "Frame.019", (("Input", "Repeat Input.001", "ii"), )),
            "Reroute.027": ("NodeReroute", (2037.9, -216.54), "Frame.019", (("Input", "Reroute.024", "Output"), )),
            "Reroute.028": ("NodeReroute", (1107.63, -197.21), "Frame.019", (("Input", "Repeat Input.001", "jj"), )),
            "Reroute.030": ("NodeReroute", (1439.88, -151.09), "Frame.019", (("Input", "Repeat Input.001", "j"), )),
            "Reroute.031": ("NodeReroute", (1462.1, -127.5), "Frame.019", (("Input", "Repeat Input.001", "i"), )),
            "Reroute.032": ("NodeReroute", (-896.68, -1650.13), None, (("Input", "Group Input.003", "Iterations"), )),
            "Reroute.033": ("NodeReroute", (317.99, -415.44), "Frame.004", (("Input", "Reroute.004", "Output"), )),
            "Reroute.034": ("NodeReroute", (1445.8, -700.79), "Frame.019", (("Input", "Reroute.002", "Output"), )),
            "Reroute.035": ("NodeReroute", (130.74, -263.18), "Frame.013", (("Input", "Boolean Math.003", "Boolean"), )),
            "Reroute.036": ("NodeReroute", (203.99, -263.07), "Frame.019", (("Input", "Mesh Line", "Mesh"), )),
            "Reroute.037": ("NodeReroute", (506.51, -388.88), "Frame.019", (("Input", "Reroute.001", "Output"), )),
            "Reroute.038": ("NodeReroute", (-26.68, -1009.77), None, (("Input", "Reroute.075", "Output"), )),
            "Reroute.039": ("NodeReroute", (-845.9, -1577.28), None, (("Input", "Sample Index.009", "Value"), )),
            "Reroute.040": ("NodeReroute", (35.21, -209.68), "Frame.012", (("Input", "Set Position.001", "Geometry"), )),
            "Reroute.041": ("NodeReroute", (957.19, -1191.81), None, (("Input", "Reroute.065", "Output"), )),
            "Reroute.042": ("NodeReroute", (964.27, -1172.16), None, (("Input", "Reroute.064", "Output"), )),
            "Reroute.043": ("NodeReroute", (3936.09, -1188.45), None, (("Input", "Reroute.041", "Output"), )),
            "Reroute.044": ("NodeReroute", (3945.81, -1167.13), None, (("Input", "Reroute.042", "Output"), )),
            "Reroute.045": ("NodeReroute", (7117.98, -1057.63), None, (("Input", "Reroute.060", "Output"), )),
            "Reroute.046": ("NodeReroute", (3843.14, -1150.41), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.047": ("NodeReroute", (44.46, -495.59), "Frame.011", (("Input", "Reroute.060", "Output"), )),
            "Reroute.048": ("NodeReroute", (46.61, -389.1), "Frame.018", (("Input", "Reroute.054", "Output"), )),
            "Reroute.049": ("NodeReroute", (287.35, -78.09), "Frame.003", (("Input", "Reroute.015", "Output"), )),
            "Reroute.050": ("NodeReroute", (465.47, -429.79), "Frame.017", (("Input", "Capture Attribute", "temp"), )),
            "Reroute.051": ("NodeReroute", (364.17, -143.98), "Frame.007", (("Input", "Reroute.072", "Output"), )),
            "Reroute.052": ("NodeReroute", (1984.0, -3495.57), None, (("Input", "Switch.004", "Output"), )),
            "Reroute.053": ("NodeReroute", (421.45, -179.63), "Frame.010", (("Input", "Group Input.003", "Unique Knot"), )),
            "Reroute.054": ("NodeReroute", (1984.62, -3524.72), None, (("Input", "Switch.007", "Output"), )),
            "Reroute.055": ("NodeReroute", (35.21, -685.5), "Frame.008", (("Input", "Group Input.003", "Removed Unique Knot Index"), )),
            "Reroute.056": ("NodeReroute", (1986.01, -3549.3), None, (("Input", "Switch.008", "Output"), )),
            "Reroute.057": ("NodeReroute", (37.09, -41.06), "Frame.011", (("Input", "Integer Math.023", "Value"), )),
            "Reroute.058": ("NodeReroute", (42.25, -293.44), "Frame.009", (("Input", "Group Input.003", "Multiplicity"), )),
            "Reroute.059": ("NodeReroute", (617.16, -3316.28), None, (("Input", "Reroute.081", "Output"), )),
            "Reroute.060": ("NodeReroute", (35.21, -67.56), "Frame.011", (("Input", "Reroute.038", "Output"), )),
            "Reroute.061": ("NodeReroute", (781.5, -1502.98), None, (("Input", "Reroute.099", "Output"), )),
            "Reroute.062": ("NodeReroute", (3862.64, -1487.37), None, (("Input", "Integer Math.012", "Value"), )),
            "Reroute.063": ("NodeReroute", (35.21, -123.54), "Frame.003", (("Input", "Reroute.025", "Output"), )),
            "Reroute.064": ("NodeReroute", (190.09, -1172.12), None, (("Input", "Repeat Input", "first"), )),
            "Reroute.065": ("NodeReroute", (206.31, -1193.82), None, (("Input", "Repeat Input", "last"), )),
            "Reroute.066": ("NodeReroute", (47.38, -412.18), "Frame.018", (("Input", "Reroute.056", "Output"), )),
            "Reroute.067": ("NodeReroute", (45.82, -365.37), "Frame.018", (("Input", "Reroute.052", "Output"), )),
            "Reroute.068": ("NodeReroute", (162.12, -407.81), "Frame.003", (("Input", "Reroute.024", "Output"), )),
            "Reroute.069": ("NodeReroute", (4038.24, -1217.44), None, (("Input", "Reroute.070", "Output"), )),
            "Reroute.070": ("NodeReroute", (1096.11, -1217.44), None, (("Input", "Integer Math.047", "Value"), )),
            "Reroute.071": ("NodeReroute", (-653.76, -1209.9), None, (("Input", "Reroute.099", "Output"), )),
            "Reroute.072": ("NodeReroute", (359.35, -48.34), "Frame.007", (("Input", "Group.008", "Knot"), )),
            "Reroute.073": ("NodeReroute", (-2132.55, -1519.95), None, (("Input", "Group Input.003", "Control Geom"), )),
            "Reroute.074": ("NodeReroute", (396.15, -334.13), "Frame.018", (("Input", "Sample Index.012", "Value"), )),
            "Reroute.075": ("NodeReroute", (-113.79, -1130.71), None, (("Input", "Reroute.081", "Output"), )),
            "Reroute.076": ("NodeReroute", (-543.28, -1576.9), None, (("Input", "Reroute.039", "Output"), )),
            "Reroute.077": ("NodeReroute", (-489.82, -1187.07), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.079": ("NodeReroute", (396.15, -197.53), "Frame.018", (("Input", "Sample Index.011", "Value"), )),
            "Reroute.080": ("NodeReroute", (122.75, -365.44), "Frame.018", (("Input", "Delete Geometry.001", "Geometry"), )),
            "Reroute.081": ("NodeReroute", (-518.78, -1670.86), None, (("Input", "Integer Math.025", "Value"), )),
            "Reroute.083": ("NodeReroute", (35.21, -147.43), "Frame.004", (("Input", "Reroute.028", "Output"), )),
            "Reroute.099": ("NodeReroute", (-769.21, -1490.02), None, (("Input", "Group Input.003", "Degree"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-2056.15, -1537.75), None, (("Geometry", "Reroute.073", "Output"), ("Index", "Group Input.003", "Removed Unique Knot Index"), ("Value", "Group Input.003", "Unique Knot"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (251.19, -59.38), "Frame", (("Geometry", "Reroute.010", "Output"), ("Index", "Reroute.005", "Output"), ("Value", "Reroute.012", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (252.77, -99.57), "Frame", (("Geometry", "Reroute.010", "Output"), ("Index", "Integer Math.005", "Value"), ("Value", "Reroute.012", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (276.16, -59.19), "Frame.001", (("Geometry", "Reroute.014", "Output"), ("Index", "Integer Math.041", "Value"), ("Value", "Reroute.016", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (271.33, -100.91), "Frame.001", (("Geometry", "Reroute.014", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Reroute.016", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (218.17, -202.74), "Frame.002", (("Geometry", "Reroute.008", "Output"), ("Index", "Integer Math.012", "Value"), ("Value", "Position.001", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (217.12, -577.03), "Frame.002", (("Geometry", "Reroute.008", "Output"), ("Index", "Integer Math.014", "Value"), ("Value", "Position.002", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (413.77, -70.34), "Frame.003", (("Geometry", "Reroute.049", "Output"), ("Index", "Reroute.031", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (409.17, -56.18), "Frame.004", (("Geometry", "Reroute.049", "Output"), ("Index", "Reroute.030", "Output"), ("Value", "Position.003", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (-1418.67, -1564.05), None, (("Geometry", "Reroute.013", "Output"), ("Index", "Group Input.003", "Removed Unique Knot Index"), ("Value", "Group Input.003", "Multiplicity"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (207.59, -30.41), "Frame.018", (("Geometry", "Reroute.036", "Output"), ("Index", "Index.008", "Index"), ("Value", "Reroute.067", "Output"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (201.56, -230.96), "Frame.018", (("Geometry", "Reroute.080", "Output"), ("Index", "Index.008", "Index"), ("Value", "Reroute.048", "Output"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (200.06, -431.51), "Frame.018", (("Geometry", "Reroute.080", "Output"), ("Index", "Index.008", "Index"), ("Value", "Reroute.066", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (943.16, -148.7), "Frame.017", (("Geometry", "Repeat Input.002", "Geometry"), ("Position", "Switch.005", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (708.18, -335.9), "Frame.011", (("Geometry", "Repeat Output", "Geometry"), ("Position", "Evaluate at Index.007", "Value"), ("Selection", "Compare.010", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (404.27, -173.2), "Frame.002", (("Switch", "Compare", "Result"), ("True", "Sample Index.005", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (403.1, -214.72), "Frame.002", (("False", "Switch", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Sample Index.006", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (948.32, -46.13), "Frame.003", (("False", "Reroute.027", "Output"), ("Switch", "Compare.002", "Result"), ("True", "Vector Math", "Vector"), )),
            "Switch.003": ("GeometryNodeSwitch", (949.34, -76.91), "Frame.004", (("False", "Switch.002", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Vector Math.003", "Vector"), )),
            "Switch.004": ("GeometryNodeSwitch", (569.08, -36.23), "Frame.007", (("False", "Reroute.051", "Output"), ("Switch", "Compare.004", "Result"), ("True", "Evaluate at Index.004", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (742.05, -282.9), "Frame.017", (("False", "Evaluate at Index.002", "Value"), ("Switch", "Compare.006", "Result"), ("True", "Evaluate at Index.003", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (465.24, -181.52), "Frame.009", (("False", "Reroute.058", "Output"), ("Switch", "Compare.008", "Result"), ("True", "Integer Math.038", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (671.01, -93.79), "Frame.010", (("False", "Reroute.053", "Output"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Evaluate at Index.005", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (677.18, -111.6), "Frame.009", (("False", "Switch.006", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Evaluate at Index.006", "Value"), )),
            "Switch.009": ("GeometryNodeSwitch", (208.98, -219.02), "Frame.013", (("False", "Delete Geometry.001", "Geometry"), ("Switch", "Reroute.035", "Output"), ("True", "Group Input.004", "Control Geom"), )),
            "Switch.010": ("GeometryNodeSwitch", (209.66, -377.78), "Frame.013", (("False", "Reroute.020", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Group.008", "Knot"), )),
            "Switch.011": ("GeometryNodeSwitch", (208.01, -529.79), "Frame.013", (("False", "Reroute.079", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Group Input.004", "Unique Knot"), )),
            "Switch.012": ("GeometryNodeSwitch", (207.19, -684.28), "Frame.013", (("False", "Reroute.074", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Group Input.004", "Multiplicity"), )),
            "Switch.013": ("GeometryNodeSwitch", (6879.5, -1586.99), None, (("False", "Repeat Output", "Geometry"), ("Switch", "Compare.011", "Result"), ("True", "Set Position.001", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (758.45, -162.23), "Frame.003", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Reroute.034", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (425.18, -290.36), "Frame.003", (("Scale", "Math.006", "Value"), ("Vector", "Evaluate at Index", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (592.01, -175.81), "Frame.003", (("Vector", "Sample Index.007", "Value"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (751.91, -183.89), "Frame.004", (("Vector", "Vector Math.005", "Vector"), ("Vector#1", "Math.007", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (410.27, -268.73), "Frame.004", (("Scale", "Reroute.033", "Output"), ("Vector", "Evaluate at Index.001", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (585.48, -197.47), "Frame.004", (("Vector", "Sample Index.008", "Value"), ("Vector#1", "Vector Math.004", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (8244.74, -1044.28), None, (("Geometry", "Delete Geometry.001", "Geometry"), ("Value", "Sample Index.012", "Value"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.004",
                "location": (29.96, -36.21),
                "parent": "Frame.013",
                "links": [
                    ("Control Geom", "Switch.009", "True"),
                    ("Multiplicity", "Switch.012", "True"),
                    ("Unique Knot", "Switch.011", "True"),
                ],
            },
        ]