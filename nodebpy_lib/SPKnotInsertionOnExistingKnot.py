from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPVirtualCPCount import SPVirtualCPCount
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight
from nodebpy_lib.utils.knot_and_param.SPDemultiplyKnot import SPDemultiplyKnot


class SPKnotInsertionOnExistingKnot(CustomGeometryGroup):
    _name = "SP - Knot Insertion on Existing Knot"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_knot_insertion_on_existing_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        degree = tree.inputs.integer("Degree", 1, structure_type="SINGLE", force_non_field=True)
        unique_knot = tree.inputs.float("Unique Knot", 0.0, hide_value=True)
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        compact_knot_length = tree.inputs.integer("Compact Knot Length", 0, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False, structure_type="SINGLE", force_non_field=True)
        added_unique_knot_index = tree.inputs.integer("Added Unique Knot Index", 0, structure_type="SINGLE", force_non_field=True)
        iteration = tree.inputs.integer("Iteration", 1, min_value=1)
        control_geom_1 = tree.outputs.geometry("Control Geom")
        knot_support = tree.outputs.geometry("Knot Support")
        knot = tree.outputs.float("Knot")
        unique_knot_1 = tree.outputs.float("Unique Knot", hide_value=True)
        multiplicity_1 = tree.outputs.integer("Multiplicity", description="Pass through")
        effective_iteration = tree.outputs.integer("Effective Iteration")

        index = g.Index()
        with g.Frame("Max iterations"):
            reroute = g.Reroute(input=added_unique_knot_index).props(width=19.0)
            with g.Frame("degree +1 at ends and degree elsewhere"):
                reroute_1 = g.Reroute(input=reroute.o.output).props(label="knot index", width=19.0)
                compare = g.Compare.integer.equal(reroute_1, (compact_knot_length - 1).props(hide=True)).props(hide=True)
                boolean_math = (g.Compare.integer.equal(reroute_1, 0).props(hide=True).o.result | compare).props(hide=True)
            integer_math = g.IntegerMath(value=g.Reroute(input=degree).props(label="Degree", width=19.0), value_001=boolean_math).props(hide=True)
            sample_index = g.SampleIndex.point.integer(control_geom, multiplicity, reroute).props(label="Current Mult at Index", width=158.63, hide=True)
            integer_math_1 = (integer_math.o.value - sample_index).props(hide=True)
        reroute_2 = g.Reroute(input=cyclic).props(width=19.0)
        reroute_3 = g.Reroute(input=compact_knot_length).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=added_unique_knot_index).props(label="Added knot index", width=19.0)
        reroute_6 = g.Reroute(input=degree).props(width=19.0)
        reroute_7 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_8 = g.Reroute(input=unique_knot).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=multiplicity).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(label="Degree", width=19.0).o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        sample_index_1 = g.SampleIndex.point.float(reroute_7, reroute_9, reroute_5).props(label="u", hide=True)
        reroute_18 = g.Reroute(input=sample_index_1.o.value).props(label="New Knot", width=19.0)
        integer_math_2 = integer_math_1.min(iteration).props(hide=True)
        with g.Frame("Rebuild Knot"):
            with g.Frame("Knot support"):
                attribute_statistic = g.AttributeStatistic.point.float(reroute_7, (g.Index().props(hide=True) < reroute_4).props(hide=True), reroute_11).props(hide=True, hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
                integer_math_3 = g.IntegerMath(value=integer_math_2, value_001=attribute_statistic.o.sum).props(hide=True)
                mesh_line = g.MeshLine(integer_math_3).props(hide=True)
            sp_demultiply_knot = SPDemultiplyKnot(**{"Unique Knot": reroute_8}, Multiplicity=reroute_10, **{"Multiplicity Length": reroute_3}).props(width=252.2)
            reroute_19 = g.Reroute(input=mesh_line.o.mesh).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.float(mesh_line, sp_demultiply_knot, g.Index().props(width=127.89, hide=True)).props(hide=True)
            reroute_20 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
        with g.Frame("Knot position (expanded)"):
            with g.Frame():
                domain_size = g.DomainSize(control_geom).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                reroute_21 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                sp_virtual_cp_count = SPVirtualCPCount(**{"CP Count": domain_size.o.point_count}, Degree=reroute_21, Clamped=clamped, Cyclic=cyclic).props(width=201.11)
            compare_1 = (g.Index().props(hide=True) < ((reroute_21.o.output + sp_virtual_cp_count).props(hide=True) + 1).props(hide=True)).props(hide=True)
            attribute_statistic_1 = g.AttributeStatistic.point.float(mesh_line, compare_1, (sample_index_2 <= sample_index_1).props(hide=True)).props(hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            integer_math_4 = g.IntegerMath.subtract(attribute_statistic_1.o.sum, 1).props(hide=True)
        repeat_zone = g.RepeatZone(integer_math_2)
        geometry = repeat_zone.items.geometry(g.Reroute(input=reroute_7.o.output).props(width=19.0), "Geometry")
        knot_position = repeat_zone.items.integer(integer_math_4, "Knot position")
        knot_support_1 = repeat_zone.items.geometry(reroute_19, "Knot Support")
        multiplicity_2 = repeat_zone.items.integer(reroute_11, "Multiplicity")
        knot_1 = repeat_zone.items.float(reroute_20, "Knot")
        with g.Frame("Mixing Factor (alpha)"):
            index_1 = g.Index()
            integer_math_5 = (index_1.o.index + g.Reroute(input=reroute_12.o.output).props(width=19.0)).props(width=100.0, hide=True)
            reroute_22 = g.Reroute(input=g.Reroute(input=knot_support_1.current).props(width=19.0).o.output).props(width=19.0)
            reroute_23 = g.Reroute(input=g.Reroute(input=knot_1.current).props(width=19.0).o.output).props(width=19.0)
            reroute_24 = g.Reroute(input=g.SampleIndex.point.float(reroute_22, reroute_23, index_1).o.value).props(label="U_i", width=19.0)
            reroute_25 = g.Reroute(input=g.SampleIndex.point.float(reroute_22, reroute_23, integer_math_5).o.value).props(label="U_i+p", width=19.0)
            math_1 = g.Math.divide(g.Reroute(input=reroute_18.o.output).props(width=19.0).o.output - reroute_24, reroute_25.o.output - reroute_24, use_clamp=True)
        reroute_26 = g.Reroute(input=knot_position.current).props(width=19.0)
        reroute_27 = g.Reroute(input=knot_1.current).props(width=19.0)
        integer_math_6 = (g.Reroute(input=knot_position.current).props(width=19.0).o.output + 1).props(width=100.0, hide=True)
        reroute_28 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        with g.Frame("Offset knot"):
            index_2 = g.Index()
            reroute_29 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
            switch = (index_2 > reroute_28).switch.float(reroute_29, reroute_29.o.output.point.at((index_2.o.index - 1).props(hide=True)))
        reroute_30 = g.Reroute(input=multiplicity_2.current).props(label="Mult", width=19.0)
        reroute_31 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
        with g.Frame("Mult"):
            integer_math_7 = g.IntegerMath(value=reroute_31, value_001=g.Compare.integer.equal(reroute_15, g.Index().props(hide=True)).props(hide=True)).props(label="+1 on existing knot", hide=True)
            with g.Frame("Clamp mult"):
                integer_math_8 = integer_math_7.o.value.min((reroute_17.o.output + 1).props(hide=True)).props(hide=True)
        reroute_32 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        with g.Frame("Affected CP"):
            index_3 = g.Index()
            reroute_33 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
            integer_math_9 = (reroute_33.o.output - g.Reroute(input=reroute_13.o.output).props(width=19.0)).props(hide=True)
            boolean_math_1 = (index_3 >= integer_math_9) & (index_3 < reroute_33)
        with g.Frame("Index Offset"):
            index_4 = g.Index()
            domain_size_1 = g.DomainSize(geometry.current).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math_10 = (g.IntegerMath.subtract(index_4, index_4 >= reroute_32).props(hide=True).o.value % domain_size_1.o.point_count).props(mute=True)
        with g.Frame():
            with g.Frame():
                index_5 = g.Index()
                integer_math_11 = (index_5.o.index - 1).props(label="i-1", hide=True)
            reroute_34 = g.Reroute(input=integer_math_11).props(label="i-1", width=19.0)
            reroute_35 = g.Reroute(input=index_5.o.index).props(label="i", width=19.0)
            reroute_36 = g.Reroute(input=geometry.current).props(width=19.0)
            with g.Frame("Weight"):
                reroute_37 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
                reroute_38 = g.Reroute(input=integer_math_10).props(width=19.0)
                reroute_39 = g.Reroute(input=boolean_math_1).props(width=19.0)
                sp_get_weight = SPGetWeight(Geometry=reroute_36)
                reroute_40 = g.Reroute(input=sp_get_weight.o.weights).props(width=19.0)
                sample_index_3 = g.SampleIndex.point.float(reroute_37, reroute_40, g.Index()).props(hide=True)
                with g.Frame():
                    evaluate_at_index = sample_index_3.o.value.point.at(reroute_38).props(hide=True)
                reroute_41 = g.Reroute(input=math_1.o.value).props(width=19.0)
                mix = reroute_41.o.output.mix.float(g.SampleIndex.point.float(reroute_37, reroute_40, reroute_34).props(hide=True), g.SampleIndex.point.float(reroute_37, reroute_40, reroute_35).props(hide=True))
                switch_1 = reroute_39.o.output.switch.float(evaluate_at_index, mix)
            with g.Frame("Position"):
                position = g.Position()
                reroute_42 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
                sample_index_4 = g.SampleIndex.point.vector(reroute_42, position, g.Index()).props(hide=True)
                with g.Frame("Offset End CP"):
                    evaluate_at_index_1 = sample_index_4.o.value.point.at(reroute_38).props(hide=True)
                vector_math = (position.o.position * reroute_40).props(hide=True)
                mix_1 = reroute_41.o.output.mix.vector(g.SampleIndex.point.vector(reroute_42, vector_math, reroute_34).props(hide=True), g.SampleIndex.point.vector(reroute_42, vector_math, reroute_35).props(hide=True))
                switch_2 = reroute_39.o.output.switch.vector(evaluate_at_index_1, g.Reroute(input=(mix_1 / mix).props(hide=True)).props(label="New CPs", width=19.0))
        reroute_43 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
        reroute_44 = g.Reroute(input=reroute_43.o.output).props(width=19.0)
        reroute_45 = g.Reroute(input=sp_get_weight.o.exists).props(width=19.0)
        with g.Frame("Needs +1 point"):
            compare_2 = g.SampleIndex.point.integer(reroute_43, reroute_30, reroute_14) <= reroute_16
        with g.Frame("Add point and Set position"):
            reroute_46 = g.Reroute(input=reroute_43.o.output).props(width=19.0)
            domain_size_2 = g.DomainSize(reroute_46).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare_3 = g.Compare.integer.equal((domain_size_2.o.point_count - 1).props(hide=True), g.Index()).props(hide=True)
            mesh_circle = g.MeshCircle(vertices=(domain_size_2.o.point_count + 1).props(hide=True), radius=0.0).props(hide=True)
            switch_3 = reroute_2.o.output.switch.geometry(g.ExtrudeMesh.vertices(reroute_46, compare_3, offset_scale=0.0).props(hide=True), mesh_circle).props(hide=True)
            switch_4 = compare_2.switch.geometry(reroute_44, switch_3)
            set_position = g.SetPosition(geometry=switch_4, position=switch_2)
        capture = g.CaptureAttribute.point(geometry=knot_support_1.current)
        value = capture.items.integer(integer_math_8, "Value")
        output = capture.items.float(switch, "Output")
        with g.Frame("Store Weight"):
            reroute_47 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.float(reroute_47, name="Weight", value=switch_1).props(width=140.0)
            switch_5 = reroute_45.o.output.switch.geometry(reroute_47, store_named_attribute).props(hide=True)
        switch_5 >> geometry.next
        integer_math_6 >> knot_position.next
        capture.o.geometry >> knot_support_1.next
        capture.o["Value"] >> multiplicity_2.next
        output.output >> knot_1.next
        sample_index_5 = g.SampleIndex.point.float(knot_support_1.result, reroute_9, index).props(hide=True)
        sample_index_6 = g.SampleIndex.point.integer(knot_support_1.result, multiplicity_2.result, index).props(hide=True)
        sample_index_7 = g.SampleIndex.point.float(knot_support_1.result, knot_1.result, index).props(hide=True)
        (
            (geometry.result >> g.StoreNamedAttribute.point.integer(selection=g.Compare.integer.equal(g.Index(), 0).props(hide=True), name="Degree", value=g.Reroute(input=reroute_17.o.output).props(width=19.0))).props(width=140.0)
            >> control_geom_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(switch_4, "Output")
        viewer.items.vector(switch_2, "Output.001")

        knot_support_1.result >> knot_support
        sample_index_7 >> knot
        sample_index_5 >> unique_knot_1
        sample_index_6 >> multiplicity_1
        integer_math_2 >> effective_iteration

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (765.28, -36.28), "Frame.003", (("Attribute", "Compare.004", "Result"), ("Geometry", "Mesh Line", "Mesh"), ("Selection", "Compare.005", "Result"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (35.21, -45.14), "Frame.015", (("Attribute", "Reroute.016", "Output"), ("Geometry", "Reroute.020", "Output"), ("Selection", "Compare.006", "Result"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (225.64, -51.04), "Frame.001", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (582.87, -113.45), "Frame.028", (("Boolean", "Compare.014", "Result"), ("Boolean#1", "Compare.018", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (4363.39, -1492.92), None, (("Geometry", "Repeat Input", "Knot Support"), ("Output", "Switch", "Output"), ("Value", "Integer Math.017", "Value"), )),
            "Compare": ("FunctionNodeCompare", (32.41, -91.88), "Frame.031", (("A", "Reroute.004", "Output"), ("B", "Index", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (62.48, -39.91), "Frame.001", (("A", "Reroute.014", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (61.39, -77.34), "Frame.001", (("A", "Reroute.014", "Output"), ("B", "Integer Math.006", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (243.29, -35.98), "Frame.002", (("A", "Index.001", "Index"), ("B", "Reroute.015", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (582.44, -60.45), "Frame.003", (("A", "Sample Index.005", "Value"), ("B", "Sample Index", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (578.43, -168.47), "Frame.003", (("A", "Index.004", "Index"), ("B", "Integer Math.011", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (32.85, -118.86), "Frame.015", (("A", "Index.002", "Index"), ("B", "Reroute.005", "Output"), )),
            "Compare.014": ("FunctionNodeCompare", (373.99, -44.51), "Frame.028", (("A", "Index.008", "Index"), ("B", "Integer Math.021", "Value"), )),
            "Compare.017": ("FunctionNodeCompare", (192.07, -84.37), "Frame.027", (("A", "Index.012", "Index"), ("B", "Reroute.124", "Output"), )),
            "Compare.018": ("FunctionNodeCompare", (374.07, -201.69), "Frame.028", (("A", "Index.008", "Index"), ("B", "Reroute.125", "Output"), )),
            "Compare.023": ("FunctionNodeCompare", (226.11, -80.42), "Frame.030", (("A", "Integer Math.015", "Value"), ("B", "Index.015", "Index"), )),
            "Compare.024": ("FunctionNodeCompare", (201.08, -51.19), "Frame.034", (("A", "Sample Index.019", "Value"), ("B", "Reroute.161", "Output"), )),
            "Compare.025": ("FunctionNodeCompare", (5220.58, -914.88), None, (("A", "Index.016", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (103.89, -34.24), "Frame.004", (("Geometry", "Group Input.003", "Control Geom"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (75.38, -160.94), "Frame.030", (("Geometry", "Reroute.030", "Output"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (357.41, -125.94), "Frame.027", (("Geometry", "Repeat Input", "Geometry"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (498.38, -143.96), "Frame.002", (("Index", "Integer Math.007", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (30.03, -39.91), "Frame.023", (("Index", "Reroute.102", "Output"), ("Value", "Sample Index.011", "Value"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (30.32, -34.3), "Frame.025", (("Index", "Reroute.102", "Output"), ("Value", "Sample Index.012", "Value"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (412.24, -66.79), "Frame.030", (("Mesh", "Reroute.030", "Output"), ("Selection", "Compare.023", "Result"), )),
            "Frame": ("NodeFrame", (-1842.39, -751.8), None, ()),
            "Frame.001": ("NodeFrame", (68.19, -79.55), "Frame", ()),
            "Frame.002": ("NodeFrame", (2822.82, -1791.49), None, ()),
            "Frame.003": ("NodeFrame", (-1154.66, -1755.49), None, ()),
            "Frame.004": ("NodeFrame", (30.18, -128.36), "Frame.003", ()),
            "Frame.005": ("NodeFrame", (-1203.35, -1141.06), None, ()),
            "Frame.006": ("NodeFrame", (581.82, -575.61), None, ()),
            "Frame.015": ("NodeFrame", (327.71, -133.15), "Frame.005", ()),
            "Frame.017": ("NodeFrame", (403.41, -1711.02), None, ()),
            "Frame.022": ("NodeFrame", (462.71, -30.18), "Frame.006", ()),
            "Frame.023": ("NodeFrame", (1096.94, -36.04), "Frame.022", ()),
            "Frame.024": ("NodeFrame", (493.41, -512.93), "Frame.006", ()),
            "Frame.025": ("NodeFrame", (1093.76, -73.19), "Frame.024", ()),
            "Frame.026": ("NodeFrame", (30.18, -392.89), "Frame.006", ()),
            "Frame.027": ("NodeFrame", (1500.88, -1684.02), None, ()),
            "Frame.028": ("NodeFrame", (1521.86, -1966.34), None, ()),
            "Frame.029": ("NodeFrame", (4200.36, -848.03), None, ()),
            "Frame.030": ("NodeFrame", (2972.66, -532.5), None, ()),
            "Frame.031": ("NodeFrame", (3843.53, -1255.91), None, ()),
            "Frame.034": ("NodeFrame", (2990.65, -1245.67), None, ()),
            "Frame.035": ("NodeFrame", (204.35, -36.04), "Frame.031", ()),
            "Group": ("GeometryNodeGroup", (30.27, -50.31), "Frame.005", (("Multiplicity", "Reroute.026", "Output"), ("Multiplicity Length", "Reroute.017", "Output"), ("Unique Knot", "Reroute.021", "Output"), )),
            "Group Input.003": ("NodeGroupInput", (-2498.05, -1440.11), None, ()),
            "Group Output.001": ("NodeGroupOutput", (5565.92, -1158.97), None, (("Control Geom", "Store Named Attribute", "Geometry"), ("Effective Iteration", "Integer Math.003", "Value"), ("Knot", "Sample Index.007", "Value"), ("Knot Support", "Repeat Output", "Knot Support"), ("Multiplicity", "Sample Index.006", "Value"), ("Unique Knot", "Sample Index.002", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (80.83, -89.09), "Frame.004", (("CP Count", "Domain Size", "Point Count"), ("Clamped", "Group Input.003", "Clamped"), ("Cyclic", "Group Input.003", "Cyclic"), ("Degree", "Reroute.013", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (30.06, -129.78), "Frame.031", ()),
            "Index.001": ("GeometryNodeInputIndex", (30.16, -155.71), "Frame.002", ()),
            "Index.002": ("GeometryNodeInputIndex", (30.12, -82.89), "Frame.015", ()),
            "Index.003": ("GeometryNodeInputIndex", (900.82, -39.82), "Frame.005", ()),
            "Index.004": ("GeometryNodeInputIndex", (411.62, -142.64), "Frame.003", ()),
            "Index.005": ("GeometryNodeInputIndex", (5036.06, -1460.43), None, ()),
            "Index.007": ("GeometryNodeInputIndex", (30.39, -37.81), "Frame.026", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.49, -250.98), "Frame.028", ()),
            "Index.009": ("GeometryNodeInputIndex", (366.08, -175.45), "Frame.024", ()),
            "Index.010": ("GeometryNodeInputIndex", (30.37, -40.6), "Frame.017", ()),
            "Index.012": ("GeometryNodeInputIndex", (30.14, -36.02), "Frame.027", ()),
            "Index.013": ("GeometryNodeInputIndex", (478.2, -201.32), "Frame.022", ()),
            "Index.015": ("GeometryNodeInputIndex", (72.1, -77.49), "Frame.030", ()),
            "Index.016": ("GeometryNodeInputIndex", (5066.57, -911.96), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (933.98, -82.79), "Frame.003", (("Value", "Attribute Statistic", "Sum"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (4355.72, -379.26), None, (("Value", "Reroute.010", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (347.74, -70.5), "Frame.027", (("Value", "Index.012", "Index"), ("Value#1", "Compare.017", "Result"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-845.03, -1055.17), None, (("Value", "Integer Math.010", "Value"), ("Value#1", "Group Input.003", "Iteration"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (41.52, -53.68), "Frame.031", (("Value", "Reroute.002", "Output"), ("Value#1", "Compare", "Result"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (514.76, -40.73), "Frame", (("Value", "Reroute.012", "Output"), ("Value#1", "Boolean Math", "Boolean"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (60.65, -115.36), "Frame.001", (("Value", "Group Input.003", "Compact Knot Length"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (238.37, -204.71), "Frame.002", (("Value", "Index.001", "Index"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (207.52, -52.01), "Frame.015", (("Value", "Integer Math.003", "Value"), ("Value#1", "Attribute Statistic.001", "Sum"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (405.19, -233.7), "Frame.003", (("Value", "Reroute.013", "Output"), ("Value#1", "Group.001", "Virtual CP Count"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (712.63, -62.72), "Frame", (("Value", "Integer Math.005", "Value"), ("Value#1", "Sample Index.001", "Value"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (413.23, -189.85), "Frame.003", (("Value", "Integer Math.009", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (244.59, -162.38), "Frame.030", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (220.1, -414.48), "Frame.017", (("Value", "Index.010", "Index"), ("Value#1", "Reroute.144", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (197.72, -34.43), "Frame.026", (("Value", "Index.007", "Index"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (226.61, -118.43), "Frame.030", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (545.43, -52.2), "Frame.027", (("Value", "Integer Math.002", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (31.27, -40.2), "Frame.035", (("Value", "Integer Math.004", "Value"), ("Value#1", "Integer Math.018", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (30.36, -79.21), "Frame.035", (("Value", "Reroute.175", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (162.69, -133.43), "Frame.028", (("Value", "Reroute.125", "Output"), ("Value#1", "Reroute.119", "Output"), )),
            "Math.004": ("ShaderNodeMath", (598.97, -36.26), "Frame.017", (("Value", "Reroute.109", "Output"), ("Value#1", "Reroute.087", "Output"), )),
            "Math.005": ("ShaderNodeMath", (780.07, -100.5), "Frame.017", (("Value", "Math.004", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (592.56, -201.26), "Frame.017", (("Value", "Reroute.088", "Output"), ("Value#1", "Reroute.087", "Output"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (410.36, -140.28), "Frame.030", (("Vertices", "Integer Math.012", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (377.52, -62.65), "Frame.015", (("Count", "Integer Math.008", "Value"), )),
            "Mix.002": ("ShaderNodeMix", (837.5, -82.05), "Frame.022", (("A#1", "Sample Index.016", "Value"), ("B#1", "Sample Index.014", "Value"), ("Factor", "Reroute.104", "Output"), )),
            "Mix.003": ("ShaderNodeMix", (793.38, -163.95), "Frame.024", (("A", "Sample Index.017", "Value"), ("B", "Sample Index.015", "Value"), ("Factor", "Reroute.104", "Output"), )),
            "Position.001": ("GeometryNodeInputPosition", (30.04, -134.97), "Frame.022", ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (275.32, -1398.49), None, (("Geometry", "Reroute.011", "Output"), ("Iterations", "Integer Math.003", "Value"), ("Knot", "Reroute.025", "Output"), ("Knot Support", "Reroute.024", "Output"), ("Knot position", "Integer Math", "Value"), ("Multiplicity", "Reroute.016", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (4854.54, -1063.63), None, (("Geometry", "Switch.013", "Output"), ("Knot", "Capture Attribute.001", "Output"), ("Knot Support", "Capture Attribute.001", "Geometry"), ("Knot position", "Integer Math.001", "Value"), ("Multiplicity", "Capture Attribute.001", "Value"), )),
            "Reroute": ("NodeReroute", (464.7, -97.08), "Frame.002", (("Input", "Reroute.003", "Output"), )),
            "Reroute.001": ("NodeReroute", (1352.29, -1507.6), None, (("Input", "Repeat Input", "Knot position"), )),
            "Reroute.002": ("NodeReroute", (3564.06, -1575.35), None, (("Input", "Reroute.114", "Output"), )),
            "Reroute.003": ("NodeReroute", (2941.77, -1594.72), None, (("Input", "Repeat Input", "Knot"), )),
            "Reroute.004": ("NodeReroute", (3552.52, -1626.26), None, (("Input", "Reroute.146", "Output"), )),
            "Reroute.005": ("NodeReroute", (-1007.37, -1552.84), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.006": ("NodeReroute", (601.3, -506.98), None, (("Input", "Group Input.003", "Cyclic"), )),
            "Reroute.007": ("NodeReroute", (243.14, -166.55), "Frame.024", (("Input", "SP - Get Weight", "Weights"), )),
            "Reroute.008": ("NodeReroute", (85.47, -192.31), "Frame.017", (("Input", "Repeat Input", "Knot Support"), )),
            "Reroute.009": ("NodeReroute", (68.29, -192.31), "Frame.017", (("Input", "Repeat Input", "Knot"), )),
            "Reroute.010": ("NodeReroute", (828.39, -393.72), None, (("Input", "Repeat Input", "Knot position"), )),
            "Reroute.011": ("NodeReroute", (-199.93, -1464.61), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.012": ("NodeReroute", (54.62, -41.06), "Frame", (("Input", "Group Input.003", "Degree"), )),
            "Reroute.013": ("NodeReroute", (35.21, -62.84), "Frame.004", (("Input", "Reroute.019", "Output"), )),
            "Reroute.014": ("NodeReroute", (35.21, -63.7), "Frame.001", (("Input", "Reroute.022", "Output"), )),
            "Reroute.015": ("NodeReroute", (2776.1, -1518.48), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.016": ("NodeReroute", (-1051.3, -1534.55), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.017": ("NodeReroute", (-1600.88, -1552.52), None, (("Input", "Group Input.003", "Compact Knot Length"), )),
            "Reroute.018": ("NodeReroute", (-900.17, -1622.73), None, (("Input", "Group Input.003", "Added Unique Knot Index"), )),
            "Reroute.019": ("NodeReroute", (-1500.1, -1497.57), None, (("Input", "Group Input.003", "Degree"), )),
            "Reroute.020": ("NodeReroute", (-1029.61, -1468.41), None, (("Input", "Group Input.003", "Control Geom"), )),
            "Reroute.021": ("NodeReroute", (-1593.52, -1513.66), None, (("Input", "Group Input.003", "Unique Knot"), )),
            "Reroute.022": ("NodeReroute", (35.21, -231.14), "Frame", (("Input", "Group Input.003", "Added Unique Knot Index"), )),
            "Reroute.023": ("NodeReroute", (-996.19, -1511.78), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.024": ("NodeReroute", (1099.25, -187.01), "Frame.005", (("Input", "Mesh Line", "Mesh"), )),
            "Reroute.025": ("NodeReroute", (1089.93, -207.31), "Frame.005", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.026": ("NodeReroute", (-1598.62, -1534.65), None, (("Input", "Group Input.003", "Multiplicity"), )),
            "Reroute.027": ("NodeReroute", (4613.28, -1656.76), None, (("Input", "Reroute.175", "Output"), )),
            "Reroute.028": ("NodeReroute", (4230.15, -989.97), None, (("Input", "SP - Get Weight", "Exists"), )),
            "Reroute.029": ("NodeReroute", (3579.09, -1026.71), None, (("Input", "Reroute.101", "Output"), )),
            "Reroute.030": ("NodeReroute", (35.21, -58.92), "Frame.030", (("Input", "Reroute.101", "Output"), )),
            "Reroute.087": ("NodeReroute", (543.27, -195.72), "Frame.017", (("Input", "Sample Index.010", "Value"), )),
            "Reroute.088": ("NodeReroute", (537.17, -288.07), "Frame.017", (("Input", "Sample Index.013", "Value"), )),
            "Reroute.089": ("NodeReroute", (150.13, -240.44), "Frame.017", (("Input", "Reroute.008", "Output"), )),
            "Reroute.090": ("NodeReroute", (153.59, -261.99), "Frame.017", (("Input", "Reroute.009", "Output"), )),
            "Reroute.092": ("NodeReroute", (463.73, -410.84), "Frame.006", (("Input", "Repeat Input", "Geometry"), )),
            "Reroute.094": ("NodeReroute", (1345.83, -118.7), "Frame.024", (("Input", "Boolean Math.006", "Boolean"), )),
            "Reroute.097": ("NodeReroute", (347.47, -41.06), "Frame.024", (("Input", "Reroute.092", "Output"), )),
            "Reroute.098": ("NodeReroute", (442.69, -91.85), "Frame.022", (("Input", "Reroute.092", "Output"), )),
            "Reroute.099": ("NodeReroute", (-194.74, -1486.03), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.100": ("NodeReroute", (-3.64, -1661.63), None, (("Input", "Reroute.099", "Output"), )),
            "Reroute.101": ("NodeReroute", (2897.68, -1042.36), None, (("Input", "Reroute.092", "Output"), )),
            "Reroute.102": ("NodeReroute", (1017.9, -130.08), "Frame.024", (("Input", "Integer Math.016", "Value"), )),
            "Reroute.103": ("NodeReroute", (1346.49, -186.04), "Frame.022", (("Input", "Vector Math", "Vector"), )),
            "Reroute.104": ("NodeReroute", (575.15, -264.96), "Frame.024", (("Input", "Math.005", "Value"), )),
            "Reroute.105": ("NodeReroute", (467.9, -434.09), "Frame.006", (("Input", "Integer Math.014", "Value"), )),
            "Reroute.106": ("NodeReroute", (467.16, -459.55), "Frame.006", (("Input", "Index.007", "Index"), )),
            "Reroute.109": ("NodeReroute", (148.96, -286.49), "Frame.017", (("Input", "Reroute.122", "Output"), )),
            "Reroute.114": ("NodeReroute", (2941.77, -1568.18), None, (("Input", "Repeat Input", "Multiplicity"), )),
            "Reroute.116": ("NodeReroute", (35.21, -53.23), "Frame.029", (("Input", "Set Position.001", "Geometry"), )),
            "Reroute.119": ("NodeReroute", (40.1, -41.06), "Frame.028", (("Input", "Reroute.129", "Output"), )),
            "Reroute.122": ("NodeReroute", (-98.37, -1659.61), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.124": ("NodeReroute", (1433.79, -1901.4), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.125": ("NodeReroute", (35.21, -187.86), "Frame.028", (("Input", "Reroute.124", "Output"), )),
            "Reroute.129": ("NodeReroute", (1461.08, -1659.39), None, (("Input", "Reroute.100", "Output"), )),
            "Reroute.144": ("NodeReroute", (158.08, -215.46), "Frame.017", (("Input", "Reroute.100", "Output"), )),
            "Reroute.146": ("NodeReroute", (2941.77, -1621.26), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.161": ("NodeReroute", (3096.53, -1655.36), None, (("Input", "Reroute.129", "Output"), )),
            "Reroute.175": ("NodeReroute", (3749.28, -1656.83), None, (("Input", "Reroute.161", "Output"), )),
            "SP - Get Weight": ("GeometryNodeGroup", (30.38, -134.78), "Frame.024", (("Geometry", "Reroute.092", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-798.49, -1650.63), None, (("Geometry", "Reroute.020", "Output"), ("Index", "Reroute.018", "Output"), ("Value", "Reroute.023", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (535.38, -203.42), "Frame", (("Geometry", "Group Input.003", "Control Geom"), ("Index", "Reroute.022", "Output"), ("Value", "Group Input.003", "Multiplicity"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (5231.31, -1394.87), None, (("Geometry", "Repeat Output", "Knot Support"), ("Index", "Index.005", "Index"), ("Value", "Reroute.023", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (907.81, -86.42), "Frame.005", (("Geometry", "Mesh Line", "Mesh"), ("Index", "Index.003", "Index"), ("Value", "Group", "Knot"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (5231.31, -1449.91), None, (("Geometry", "Repeat Output", "Knot Support"), ("Index", "Index.005", "Index"), ("Value", "Repeat Output", "Multiplicity"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (5231.31, -1339.83), None, (("Geometry", "Repeat Output", "Knot Support"), ("Index", "Index.005", "Index"), ("Value", "Repeat Output", "Knot"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (354.31, -47.17), "Frame.017", (("Geometry", "Reroute.089", "Output"), ("Index", "Index.010", "Index"), ("Value", "Reroute.090", "Output"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (484.05, -163.29), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Index.013", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (376.3, -130.59), "Frame.024", (("Geometry", "Reroute.097", "Output"), ("Index", "Index.009", "Index"), ("Value", "Reroute.007", "Output"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (348.62, -263.4), "Frame.017", (("Geometry", "Reroute.089", "Output"), ("Index", "Integer Math.013", "Value"), ("Value", "Reroute.090", "Output"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (484.05, -124.68), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Reroute.106", "Output"), ("Value", "Vector Math.003", "Vector"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (376.3, -91.98), "Frame.024", (("Geometry", "Reroute.097", "Output"), ("Index", "Reroute.106", "Output"), ("Value", "Reroute.007", "Output"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (484.05, -86.07), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Reroute.105", "Output"), ("Value", "Vector Math.003", "Vector"), )),
            "Sample Index.017": ("GeometryNodeSampleIndex", (376.3, -53.36), "Frame.024", (("Geometry", "Reroute.097", "Output"), ("Index", "Reroute.105", "Output"), ("Value", "Reroute.007", "Output"), )),
            "Sample Index.019": ("GeometryNodeSampleIndex", (30.11, -35.93), "Frame.034", (("Geometry", "Reroute.101", "Output"), ("Index", "Reroute.146", "Output"), ("Value", "Reroute.114", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (935.17, -126.23), "Frame.030", (("Geometry", "Switch.014", "Output"), ("Position", "Switch.005", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (5222.86, -974.64), None, (("Geometry", "Repeat Output", "Geometry"), ("Selection", "Compare.025", "Result"), ("Value", "Reroute.027", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (118.56, -151.53), "Frame.029", (("Geometry", "Reroute.116", "Output"), ("Value", "Switch.011", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (786.23, -35.82), "Frame.002", (("False", "Reroute", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Evaluate at Index.001", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (601.95, -44.99), "Frame.030", (("False", "Extrude Mesh.001", "Mesh"), ("Switch", "Reroute.006", "Output"), ("True", "Mesh Circle", "Mesh"), )),
            "Switch.005": ("GeometryNodeSwitch", (1438.97, -55.29), "Frame.022", (("False", "Evaluate at Index.004", "Value"), ("Switch", "Reroute.094", "Output"), ("True", "Reroute.103", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (1397.78, -75.23), "Frame.024", (("False", "Evaluate at Index.005", "Value"), ("Switch", "Reroute.094", "Output"), ("True", "Mix.003", "Result"), )),
            "Switch.013": ("GeometryNodeSwitch", (306.84, -45.12), "Frame.029", (("False", "Reroute.116", "Output"), ("Switch", "Reroute.028", "Output"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.014": ("GeometryNodeSwitch", (775.06, -36.83), "Frame.030", (("False", "Reroute.029", "Output"), ("Switch", "Compare.024", "Result"), ("True", "Switch.001", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1133.45, -172.7), "Frame.022", (("Vector", "Mix.002", "Result#1"), ("Vector#1", "Mix.003", "Result"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (258.8, -130.74), "Frame.022", (("Scale", "Reroute.007", "Output"), ("Vector", "Position.001", "Position"), )),
            "Viewer": ("GeometryNodeViewer", (3908.88, -494.47), None, (("Output", "Switch.014", "Output"), ("Output.001", "Switch.005", "Output"), )),
        }