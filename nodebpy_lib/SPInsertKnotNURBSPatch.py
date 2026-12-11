from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareKnot import SPPrepareKnot
from nodebpy_lib.SPSingleKnotInsertion import SPSingleKnotInsertion
from nodebpy_lib.SPTransferNURBSAttributes import SPTransferNURBSAttributes
from nodebpy_lib.utils.SPLimitDegree import SPLimitDegree
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.SPSmoothShadingPassThrough import SPSmoothShadingPassThrough
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPInsertKnotNURBSPatch(CustomGeometryGroup):
    _name = "SP - Insert Knot NURBS Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_insert_knot_nurbs_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        degree_u = tree.inputs.integer("Degree U", 3, min_value=1, max_value=20, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 3, min_value=1, max_value=20, structure_type="SINGLE", force_non_field=True)
        direction = tree.inputs.menu("Direction", "U", expanded=True, optional_label=True)
        new_knot = tree.inputs.float("New Knot", 0.5, min_value=0.0, max_value=1.0, structure_type="SINGLE", force_non_field=True)
        auto_knot_method = tree.inputs.menu("Auto Knot Method", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        boolean_math = (g.Compare.float.equal(new_knot, 0.0, 0.0).props(hide=True).o.result | g.Compare.float.equal(new_knot, 1.0, 0.0).props(hide=True)).props(width=100.0, hide=True)
        menu_switch = g.MenuSwitch.integer(auto_knot_method, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2})
        with g.Frame():
            separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.float("Trim Contour").o.attribute > 0.6)
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=198.67)
            combine_bundle = g.CombineBundle()
            combine_bundle.items.geometry(name="Grid", structure_type="SINGLE")
            combine_bundle.items.integer(degree_u, "Degree U", structure_type="SINGLE")
            combine_bundle.items.integer(degree_v, "Degree V", structure_type="SINGLE")
            combine_bundle.items.integer(sp_retrieve_grid_size.o.u_count, "U Count", structure_type="SINGLE")
            combine_bundle.items.integer(sp_retrieve_grid_size.o.v_count, "V Count", structure_type="SINGLE")
            combine_bundle.items.boolean(name="Clamped U", structure_type="SINGLE")
            combine_bundle.items.boolean(name="Clamped V", structure_type="SINGLE")
            combine_bundle.items.boolean(name="Cyclic U", structure_type="SINGLE")
            combine_bundle.items.boolean(name="Cyclic V", structure_type="SINGLE")
            remove_named_attribute = ((((g.RemoveNamedAttribute(geometry=separate_geometry.o.inverted, name="Trim Contour").props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Endpoints")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Degree")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Knot")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Multiplicity")).props(width=170.0, warning_propagation="NONE")
            separate_bundle = g.SeparateBundle(SPLimitDegree(**{"Geom Info": combine_bundle.o.bundle}).props(width=152.95))
            separate_bundle.items.geometry("Grid")
            degree_u_1 = separate_bundle.items.integer("Degree U")
            degree_v_1 = separate_bundle.items.integer("Degree V")
            separate_bundle.items.integer("U Count")
            separate_bundle.items.integer("V Count")
            separate_bundle.items.boolean("Clamped U")
            separate_bundle.items.boolean("Clamped V")
            separate_bundle.items.boolean("Cyclic U")
            separate_bundle.items.boolean("Cyclic V")
        reroute = g.Reroute(input=g.MenuSwitch.boolean(direction, {"U": False, "V": True}).o.output).props(label="U/V", width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        _boolean_math_1 = False & ~g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output
        reroute_3 = g.Reroute(input=sp_retrieve_grid_size.o.v_count).props(width=19.0)
        reroute_4 = g.Reroute(input=remove_named_attribute.o.geometry).props(width=19.0)
        with g.Frame():
            index = g.Index()
            named_attribute = g.NamedAttribute.float("Weight")
            reroute_5 = g.Reroute(input=g.Reroute(input=menu_switch.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_7 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)}).props(hide=True)
            points = g.Points(count=g.Reroute(input=sp_retrieve_grid_size.o.v_count).props(width=19.0), radius=0.0).props(hide=True)
            for_each = g.ForEachGeometryElementZone(geometry=points)
            segment_count = for_each.main_items.integer(name="Segment Count")
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            unique_knot = for_each.generated_items.float(name="Unique Knot")
            multiplicity = for_each.generated_items.integer(name="Multiplicity")
            compact_knot_length = for_each.generated_items.integer(name="Compact Knot Length")
            reroute_8 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=degree_u_1.output).props(width=19.0)
            separate_geometry_1 = g.SeparateGeometry.point(reroute_7, g.Compare.integer.equal(for_each.index, sp_grid_coordinates.o.index_v).props(hide=True))
            reroute_10 = g.Reroute(input=g.String("Knot U").o.string).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=g.String("Multiplicity U").o.string).props(width=19.0)
            sp_transfer_nurbs_attributes = SPTransferNURBSAttributes(From=reroute_7, To=separate_geometry_1.o.selection, Knot=reroute_10, Multiplicity=reroute_12).props(width=280.08)
            domain_size = g.DomainSize(sp_transfer_nurbs_attributes).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sp_prepare_knot = SPPrepareKnot(**{"Segment CP": sp_transfer_nurbs_attributes}, Count=domain_size.o.point_count, Degree=reroute_9, **{"Knot Name": reroute_10, "Multiplicity Name": reroute_12, "Auto Knot Method": reroute_5}).props(width=362.79)
            sp_single_knot_insertion = SPSingleKnotInsertion(**{"Control Geom": sp_transfer_nurbs_attributes}, Degree=reroute_9, **{"Unique Knot": sp_prepare_knot.o.unique_knot}, Multiplicity=sp_prepare_knot.o.multiplicity, **{"Compact Knot Length": sp_prepare_knot.o.compact_knot_length, "New Knot": new_knot}).props(width=362.79)
            domain_size_1 = g.DomainSize(sp_single_knot_insertion).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_1 >> segment_count.input
            sp_single_knot_insertion >> geometry_2.input
            sp_single_knot_insertion.o.unique_knot >> unique_knot.input
            sp_single_knot_insertion.o.multiplicity >> multiplicity.input
            sp_single_knot_insertion.o.compact_knot_length >> compact_knot_length.input
            reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            sample_index = g.SampleIndex.point.integer(geometry_2.output, compact_knot_length.output).props(hide=True)
            compare = (g.Index().props(hide=True) < sample_index).props(hide=True)
            sample_index_1 = (for_each.output >> g.SampleIndex.point.integer(value=segment_count.output)).props(width=100.0, hide=True)
            reroute_14 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.float(geometry_2.output, compare, reroute_11, unique_knot.output).props(width=140.0, hide=True)
            store_named_attribute_1 = g.StoreNamedAttribute.point.integer(store_named_attribute, compare, reroute_13, multiplicity.output).props(width=140.0, hide=True)
            sample_index_2 = g.SampleIndex.point.vector(store_named_attribute_1, g.Position(), index).props(hide=True)
            reroute_15 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
            sample_index_3 = g.SampleIndex.point.float(store_named_attribute_1, named_attribute.o.attribute, index).props(hide=True)
            reroute_16 = g.Reroute(input=sample_index_3.o.value).props(width=19.0)
            sample_index_4 = g.SampleIndex.point.boolean(store_named_attribute_1, named_attribute.o.exists).props(hide=True)
            reroute_17 = g.Reroute(input=sample_index_4.o.value).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)
        with g.Frame():
            named_attribute_1 = g.NamedAttribute.float("Weight")
            reroute_22 = g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)
            for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(count=reroute_22, radius=0.0).props(hide=True))
            segment_index = for_each_1.main_items.integer(name="Segment Index")
            geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
            unique_knot_1 = for_each_1.generated_items.float(name="Unique Knot")
            multiplicity_1 = for_each_1.generated_items.integer(name="Multiplicity")
            compact_knot_length_1 = for_each_1.generated_items.integer(name="Compact Knot Length")
            compare_1 = g.Compare.integer.equal(for_each_1.index, SPGridCoordinates(**{"U Count": reroute_22}).props(hide=True).o.index_u)
            reroute_23 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            reroute_24 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
            reroute_25 = g.Reroute(input=degree_v_1.output).props(width=19.0)
            separate_geometry_2 = g.SeparateGeometry.point(reroute_18, compare_1)
            domain_size_2 = g.DomainSize(separate_geometry_2.o.selection).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_26 = g.Reroute(input=g.String("Knot V").o.string).props(width=19.0)
            reroute_27 = g.Reroute(input=reroute_26.o.output).props(width=19.0, hide=True)
            reroute_28 = g.Reroute(input=g.String("Multiplicity V").o.string).props(width=19.0)
            sp_transfer_nurbs_attributes_1 = SPTransferNURBSAttributes(From=reroute_19, To=separate_geometry_2.o.selection, Knot=reroute_26, Multiplicity=reroute_28).props(width=280.19)
            sp_prepare_knot_1 = SPPrepareKnot(**{"Segment CP": sp_transfer_nurbs_attributes_1}, Count=domain_size_2.o.point_count, Degree=reroute_25, **{"Knot Name": reroute_26, "Multiplicity Name": reroute_28, "Auto Knot Method": reroute_5}).props(width=362.79)
            sp_single_knot_insertion_1 = SPSingleKnotInsertion(**{"Control Geom": sp_transfer_nurbs_attributes_1}, Degree=reroute_25, **{"Unique Knot": sp_prepare_knot_1.o.unique_knot}, Multiplicity=sp_prepare_knot_1.o.multiplicity, **{"Compact Knot Length": sp_prepare_knot_1.o.compact_knot_length, "New Knot": new_knot}).props(width=362.79)
            domain_size_3 = g.DomainSize(sp_single_knot_insertion_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_3 >> segment_index.input
            sp_single_knot_insertion_1 >> geometry_3.input
            sp_single_knot_insertion_1.o.unique_knot >> unique_knot_1.input
            sp_single_knot_insertion_1.o.multiplicity >> multiplicity_1.input
            sp_single_knot_insertion_1.o.compact_knot_length >> compact_knot_length_1.input
            reroute_29 = g.Reroute(input=reroute_28.o.output).props(width=19.0, hide=True)
            sample_index_5 = (for_each_1.output >> g.SampleIndex.point.integer(value=segment_index.output)).props(width=100.0, hide=True)
            sp_switch_u_and_v = SPSwitchUAndV(**{"U Count": g.Reroute(input=reroute_23.o.output).props(width=19.0), "V Count": g.Reroute(input=sample_index_5.o.value).props(width=19.0)}, Index=0).props(width=217.86)
            reroute_30 = g.Reroute(input=sample_index_5.o.value).props(width=19.0)
            sample_index_6 = g.SampleIndex.point.integer(geometry_3.output, compact_knot_length_1.output).props(hide=True)
            compare_2 = (g.Index().props(hide=True) < sample_index_6).props(hide=True)
            store_named_attribute_2 = g.StoreNamedAttribute.point.float(geometry_3.output, compare_2, reroute_27, unique_knot_1.output).props(width=140.0, hide=True)
            store_named_attribute_3 = g.StoreNamedAttribute.point.integer(store_named_attribute_2, compare_2, reroute_29, multiplicity_1.output).props(width=140.0, hide=True)
            reroute_31 = g.Reroute(input=store_named_attribute_3.o.geometry).props(width=19.0)
            sample_index_7 = g.SampleIndex.point.vector(reroute_31, g.Position(), sp_switch_u_and_v.o.index).props(hide=True)
            reroute_32 = g.Reroute(input=sample_index_7.o.value).props(width=19.0)
            sample_index_8 = g.SampleIndex.point.float(reroute_31, named_attribute_1.o.attribute, sp_switch_u_and_v.o.index).props(hide=True)
            reroute_33 = g.Reroute(input=sample_index_8.o.value).props(width=19.0)
            reroute_34 = g.Reroute(input=g.SampleIndex.point.boolean(reroute_31, named_attribute_1.o.exists).props(hide=True).o.value).props(width=19.0)
        with g.Frame("New Geom"):
            reroute_35 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            switch = reroute_35.o.output.switch.integer(g.Reroute(input=reroute_14.o.output).props(width=19.0), g.Reroute(input=reroute_24.o.output).props(width=19.0))
            switch_1 = reroute_35.o.output.switch.integer(g.Reroute(input=reroute_8.o.output).props(width=19.0), g.Reroute(input=reroute_30.o.output).props(width=19.0))
            switch_2 = reroute_35.o.output.switch.float(g.Reroute(input=reroute_16.o.output).props(width=19.0), g.Reroute(input=reroute_33.o.output).props(width=19.0))
            switch_3 = reroute_35.o.output.switch.vector(g.Reroute(input=reroute_15.o.output).props(width=19.0), g.Reroute(input=reroute_32.o.output).props(width=19.0))
            set_position = g.SetPosition(geometry=g.Grid(vertices_x=switch_1, vertices_y=switch), position=switch_3)
            store_named_attribute_4 = g.StoreNamedAttribute.point.float(set_position, name="Weight", value=switch_2).props(width=140.0)
            switch_4 = reroute_35.o.output.switch.boolean(g.Reroute(input=reroute_17.o.output).props(width=19.0), g.Reroute(input=reroute_34.o.output).props(width=19.0))
            switch_5 = switch_4.switch.geometry(set_position, store_named_attribute_4).props(hide=True)
        reroute_36 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_37 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        with g.Frame("Store U att"):
            index_1 = g.Index()
            reroute_38 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
            named_attribute_2 = g.NamedAttribute.float(reroute_38).props(hide=True)
            reroute_39 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
            named_attribute_3 = g.NamedAttribute.integer(reroute_39).props(hide=True)
            compare_3 = (g.Index() < reroute_14).props(hide=True)
            switch_6 = reroute_2.o.output.switch.geometry(store_named_attribute_1, reroute_20)
            sample_index_9 = g.SampleIndex.point.float(switch_6, named_attribute_2.o.attribute, index_1).props(hide=True)
            sample_index_10 = g.SampleIndex.point.integer(switch_6, named_attribute_3.o.attribute, index_1).props(hide=True)
            reroute_40 = g.Reroute(input=switch_5).props(width=19.0)
            store_named_attribute_5 = g.StoreNamedAttribute.point.float(reroute_40, compare_3, reroute_38, sample_index_9).props(width=140.0)
            switch_7 = g.SampleIndex.point.boolean(switch_6, named_attribute_2.o.exists).props(hide=True).o.value.switch.geometry(reroute_40, store_named_attribute_5).props(hide=True)
            store_named_attribute_6 = g.StoreNamedAttribute.point.integer(switch_7, compare_3, reroute_39, sample_index_10).props(width=140.0)
            switch_8 = g.SampleIndex.point.boolean(switch_6, named_attribute_3.o.exists).props(hide=True).o.value.switch.geometry(switch_7, store_named_attribute_6).props(hide=True)
        with g.Frame("Store V att"):
            index_2 = g.Index()
            reroute_41 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
            named_attribute_4 = g.NamedAttribute.float(reroute_41).props(hide=True)
            reroute_42 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
            named_attribute_5 = g.NamedAttribute.integer(reroute_42).props(hide=True)
            compare_4 = (g.Index() < reroute_30).props(hide=True)
            switch_9 = reroute_2.o.output.switch.geometry(reroute_20, geometry_3.output)
            sample_index_11 = g.SampleIndex.point.float(switch_9, named_attribute_4.o.attribute, index_2).props(hide=True)
            sample_index_12 = g.SampleIndex.point.integer(switch_9, named_attribute_5.o.attribute, index_2).props(hide=True)
            reroute_43 = g.Reroute(input=switch_8).props(width=19.0)
            store_named_attribute_7 = g.StoreNamedAttribute.point.float(reroute_43, compare_4, reroute_41, sample_index_11).props(width=140.0)
            store_named_attribute_8 = g.StoreNamedAttribute.point.integer(store_named_attribute_7, compare_4, reroute_42, sample_index_12).props(width=140.0)
            switch_10 = g.SampleIndex.point.boolean(switch_9, named_attribute_4.o.exists).props(hide=True).o.value.switch.geometry(reroute_43, store_named_attribute_7).props(hide=True)
            switch_11 = g.SampleIndex.point.boolean(switch_9, named_attribute_5.o.exists).props(hide=True).o.value.switch.geometry(switch_10, store_named_attribute_8).props(hide=True)
        sp_smooth_shading_pass_through = SPSmoothShadingPassThrough(New=g.JoinGeometry((switch_11, separate_geometry.o.selection)), Reference=geometry)
        (
            SPPassTrough(Geom=sp_smooth_shading_pass_through, All=geometry, **{"Skip Condition": boolean_math}).props(width=160.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (4933.11, -1824.36), None, (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (3713.52, -1510.54), None, (("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (3434.57, -1570.38), None, (("Boolean", "Reroute.009", "Output"), )),
            "Combine Bundle": ("NodeCombineBundle", (924.99, -106.48), "Frame.003", (("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Compare": ("FunctionNodeCompare", (455.05, -475.09), "Frame.005", (("A", "For Each Geometry Element Input.002", "Index"), ("B", "Group.001", "Index V"), )),
            "Compare.001": ("FunctionNodeCompare", (460.25, -45.09), "Frame.006", (("A", "For Each Geometry Element Input.003", "Index"), ("B", "Group.005", "Index U"), )),
            "Compare.002": ("FunctionNodeCompare", (181.6, -42.83), "Frame.003", (("A", "Named Attribute.007", "Attribute"), )),
            "Compare.003": ("FunctionNodeCompare", (363.64, -75.52), "Frame", (("A", "Index.002", "Index"), ("B", "Reroute.061", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (468.3, -73.19), "Frame.001", (("A", "Index.008", "Index"), ("B", "Reroute.053", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (4762.01, -1798.96), None, (("A", "Group Input.001", "New Knot"), )),
            "Compare.006": ("FunctionNodeCompare", (4759.78, -1844.66), None, (("A", "Group Input.001", "New Knot"), )),
            "Compare.007": ("FunctionNodeCompare", (2418.92, -464.49), "Frame.005", (("A", "Index", "Index"), ("B", "Sample Index", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (2195.52, -284.67), "Frame.006", (("A", "Index.001", "Index"), ("B", "Sample Index.017", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1158.8, -323.16), "Frame.005", (("Geometry", "Group.006", "Geometry"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (2010.22, -188.65), "Frame.005", (("Geometry", "Group.011", "Geometry"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (1843.64, -54.93), "Frame.006", (("Geometry", "Group.014", "Geometry"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (924.59, -301.26), "Frame.006", (("Geometry", "Separate Geometry.002", "Selection"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (255.95, -355.55), "Frame.005", (("Geometry", "Points.002", "Points"), )),
            "For Each Geometry Element Input.003": ("GeometryNodeForeachGeometryElementInput", (239.42, -65.11), "Frame.006", (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (2225.6, -230.75), "Frame.005", (("Compact Knot Length", "Group.011", "Compact Knot Length"), ("Geometry", "Group.011", "Geometry"), ("Multiplicity", "Group.011", "Multiplicity"), ("Segment Count", "Domain Size.001", "Point Count"), ("Unique Knot", "Group.011", "Unique Knot"), )),
            "For Each Geometry Element Output.003": ("GeometryNodeForeachGeometryElementOutput", (2019.37, -50.25), "Frame.006", (("Compact Knot Length", "Group.014", "Compact Knot Length"), ("Geometry", "Group.014", "Geometry"), ("Multiplicity", "Group.014", "Multiplicity"), ("Segment Index", "Domain Size.002", "Point Count"), ("Unique Knot", "Group.014", "Unique Knot"), )),
            "Frame": ("NodeFrame", (3205.06, -902.08), None, ()),
            "Frame.001": ("NodeFrame", (3183.35, -1725.32), None, ()),
            "Frame.003": ("NodeFrame", (-2471.82, -1477.59), None, ()),
            "Frame.005": ("NodeFrame", (-830.59, -740.65), None, ()),
            "Frame.006": ("NodeFrame", (-650.13, -1734.88), None, ()),
            "Frame.007": ("NodeFrame", (3241.41, 6.39), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (442.41, -66.22), "Frame.007", (("Vertices X", "Switch.002", "Output"), ("Vertices Y", "Switch.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2292.95, -1072.09), None, ()),
            "Group Output.002": ("NodeGroupOutput", (5362.65, -1860.09), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (247.78, -565.81), "Frame.005", (("U Count", "Reroute.033", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (684.29, -107.8), "Frame.003", (("Mesh Grid", "Separate Geometry.003", "Inverted"), )),
            "Group.005": ("GeometryNodeGroup", (220.98, -274.03), "Frame.006", (("U Count", "Reroute.014", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (815.81, -176.89), "Frame.005", (("From", "Reroute.016", "Output"), ("Knot", "Reroute.006", "Output"), ("Multiplicity", "Reroute.007", "Output"), ("To", "Separate Geometry.001", "Selection"), )),
            "Group.007": ("GeometryNodeGroup", (1102.8, -109.96), "Frame.003", (("Geom Info", "Combine Bundle", "Bundle"), )),
            "Group.010": ("GeometryNodeGroup", (917.72, -61.78), "Frame.006", (("From", "Reroute.023", "Output"), ("Knot", "Reroute.021", "Output"), ("Multiplicity", "Reroute.022", "Output"), ("To", "Separate Geometry.002", "Selection"), )),
            "Group.011": ("GeometryNodeGroup", (1811.85, -247.69), "Frame.005", (("Compact Knot Length", "Group.013", "Compact Knot Length"), ("Control Geom", "Group.006", "Geometry"), ("Degree", "Reroute.031", "Output"), ("Multiplicity", "Group.013", "Multiplicity"), ("New Knot", "Group Input", "New Knot"), ("Unique Knot", "Group.013", "Unique Knot"), )),
            "Group.013": ("GeometryNodeGroup", (1372.1, -150.65), "Frame.005", (("Auto Knot Method", "Reroute.002", "Output"), ("Count", "Domain Size", "Point Count"), ("Degree", "Reroute.031", "Output"), ("Knot Name", "Reroute.006", "Output"), ("Multiplicity Name", "Reroute.007", "Output"), ("Segment CP", "Group.006", "Geometry"), )),
            "Group.014": ("GeometryNodeGroup", (1621.23, -104.49), "Frame.006", (("Compact Knot Length", "Group.015", "Compact Knot Length"), ("Control Geom", "Group.010", "Geometry"), ("Degree", "Reroute.036", "Output"), ("Multiplicity", "Group.015", "Multiplicity"), ("New Knot", "Group Input", "New Knot"), ("Unique Knot", "Group.015", "Unique Knot"), )),
            "Group.015": ("GeometryNodeGroup", (1226.81, -114.82), "Frame.006", (("Auto Knot Method", "Reroute.002", "Output"), ("Count", "Domain Size.003", "Point Count"), ("Degree", "Reroute.036", "Output"), ("Knot Name", "Reroute.021", "Output"), ("Multiplicity Name", "Reroute.022", "Output"), ("Segment CP", "Group.010", "Geometry"), )),
            "Group.016": ("GeometryNodeGroup", (2666.71, -134.39), "Frame.006", (("U Count", "Reroute.008", "Output"), ("V Count", "Reroute.046", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (2418.92, -499.46), "Frame.005", ()),
            "Index.001": ("GeometryNodeInputIndex", (2195.52, -320.08), "Frame.006", ()),
            "Index.002": ("GeometryNodeInputIndex", (194.99, -36.18), "Frame", ()),
            "Index.004": ("GeometryNodeInputIndex", (2711.59, -478.28), "Frame.005", ()),
            "Index.006": ("GeometryNodeInputIndex", (175.22, -383.42), "Frame", ()),
            "Index.007": ("GeometryNodeInputIndex", (248.09, -277.27), "Frame.001", ()),
            "Index.008": ("GeometryNodeInputIndex", (287.04, -36.29), "Frame.001", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (4514.73, -1517.29), None, (("Geometry", "Separate Geometry.003", "Selection"), ("Geometry", "Switch.012", "Output"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-1402.58, -933.12), None, (("Menu", "Group Input", "Auto Knot Method"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (-1400.81, -731.01), None, (("Menu", "Group Input", "Direction"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (171.77, -343.1), "Frame", (("Name", "Reroute.003", "Output"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (180.46, -461.86), "Frame", (("Name", "Reroute.005", "Output"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (254.38, -238.75), "Frame.001", (("Name", "Reroute.013", "Output"), )),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (250.01, -361.89), "Frame.001", (("Name", "Reroute.017", "Output"), )),
            "Named Attribute.007": ("GeometryNodeInputNamedAttribute", (30.39, -55.11), "Frame.003", ()),
            "Named Attribute.009": ("GeometryNodeInputNamedAttribute", (2711.59, -536.57), "Frame.005", ()),
            "Named Attribute.010": ("GeometryNodeInputNamedAttribute", (2746.71, -354.39), "Frame.006", ()),
            "Points.002": ("GeometryNodePoints", (82.74, -497.8), "Frame.005", (("Count", "Reroute.034", "Output"), )),
            "Points.003": ("GeometryNodePoints", (63.08, -164.08), "Frame.006", (("Count", "Reroute.014", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (2746.71, -74.39), "Frame.006", ()),
            "Position.001": ("GeometryNodeInputPosition", (2711.59, -419.99), "Frame.005", ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (1096.79, -459.54), "Frame.003", (("Geometry", "Remove Named Attribute.004", "Geometry"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (554.24, -461.4), "Frame.003", (("Geometry", "Separate Geometry.003", "Inverted"), )),
            "Remove Named Attribute.002": ("GeometryNodeRemoveAttribute", (1275.97, -460.27), "Frame.003", (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Remove Named Attribute.003": ("GeometryNodeRemoveAttribute", (737.55, -457.65), "Frame.003", (("Geometry", "Remove Named Attribute.001", "Geometry"), )),
            "Remove Named Attribute.004": ("GeometryNodeRemoveAttribute", (918.01, -455.49), "Frame.003", (("Geometry", "Remove Named Attribute.003", "Geometry"), )),
            "Reroute": ("NodeReroute", (-1232.16, -764.95), None, (("Input", "Menu Switch.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (2985.08, -1501.11), None, (("Input", "Reroute.047", "Output"), )),
            "Reroute.002": ("NodeReroute", (1217.82, -488.33), "Frame.005", (("Input", "Reroute.025", "Output"), )),
            "Reroute.003": ("NodeReroute", (84.46, -345.78), "Frame", (("Input", "Reroute.010", "Output"), )),
            "Reroute.004": ("NodeReroute", (1817.41, -1654.13), None, (("Input", "Group.003", "V Count"), )),
            "Reroute.005": ("NodeReroute", (90.76, -383.95), "Frame", (("Input", "Reroute.011", "Output"), )),
            "Reroute.006": ("NodeReroute", (777.85, -51.64), "Frame.005", (("Input", "String", "String"), )),
            "Reroute.007": ("NodeReroute", (769.88, -75.16), "Frame.005", (("Input", "String.001", "String"), )),
            "Reroute.008": ("NodeReroute", (2608.87, -267.19), "Frame.006", (("Input", "Reroute.058", "Output"), )),
            "Reroute.009": ("NodeReroute", (3362.79, -1506.2), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.010": ("NodeReroute", (2257.13, -785.53), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.011": ("NodeReroute", (2246.81, -812.15), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.012": ("NodeReroute", (2613.24, -72.24), "Frame.005", (("Input", "Reroute.007", "Output"), )),
            "Reroute.013": ("NodeReroute", (77.91, -456.45), "Frame.001", (("Input", "Reroute.050", "Output"), )),
            "Reroute.014": ("NodeReroute", (35.21, -188.96), "Frame.006", (("Input", "Group.003", "U Count"), )),
            "Reroute.016": ("NodeReroute", (612.86, -379.6), "Frame.005", (("Input", "Reroute.024", "Output"), )),
            "Reroute.017": ("NodeReroute", (82.73, -485.67), "Frame.001", (("Input", "Reroute.049", "Output"), )),
            "Reroute.018": ("NodeReroute", (2991.64, -1522.68), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.019": ("NodeReroute", (-141.14, -1516.54), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.020": ("NodeReroute", (3145.78, -116.86), "Frame.006", (("Input", "Sample Index.004", "Value"), )),
            "Reroute.021": ("NodeReroute", (790.56, -545.28), "Frame.006", (("Input", "String.002", "String"), )),
            "Reroute.022": ("NodeReroute", (801.8, -561.79), "Frame.006", (("Input", "String.003", "String"), )),
            "Reroute.023": ("NodeReroute", (117.87, -1518.94), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.024": ("NodeReroute", (-428.06, -1514.94), None, (("Input", "Remove Named Attribute.002", "Geometry"), )),
            "Reroute.025": ("NodeReroute", (444.64, -213.17), "Frame.005", (("Input", "Menu Switch.001", "Output"), )),
            "Reroute.026": ("NodeReroute", (583.2, -81.8), "Frame", (("Input", "Switch.003", "Output"), )),
            "Reroute.027": ("NodeReroute", (3145.78, -48.86), "Frame.006", (("Input", "Reroute.058", "Output"), )),
            "Reroute.028": ("NodeReroute", (2908.36, -185.77), "Frame.006", (("Input", "Store Named Attribute.004", "Geometry"), )),
            "Reroute.029": ("NodeReroute", (37.02, -654.66), "Frame.007", (("Input", "Reroute.057", "Output"), )),
            "Reroute.030": ("NodeReroute", (2610.93, -46.28), "Frame.005", (("Input", "Reroute.006", "Output"), )),
            "Reroute.031": ("NodeReroute", (1254.96, -438.4), "Frame.005", (("Input", "Separate Bundle", "Degree U"), )),
            "Reroute.032": ("NodeReroute", (1481.92, -1632.37), None, (("Input", "Group.003", "U Count"), )),
            "Reroute.033": ("NodeReroute", (35.21, -552.43), "Frame.005", (("Input", "Group.003", "U Count"), )),
            "Reroute.034": ("NodeReroute", (40.93, -562.95), "Frame.005", (("Input", "Group.003", "V Count"), )),
            "Reroute.035": ("NodeReroute", (35.98, -345.31), "Frame.007", (("Input", "Reroute.059", "Output"), )),
            "Reroute.036": ("NodeReroute", (1209.38, -59.54), "Frame.006", (("Input", "Separate Bundle", "Degree V"), )),
            "Reroute.037": ("NodeReroute", (37.02, -596.33), "Frame.007", (("Input", "Reroute.020", "Output"), )),
            "Reroute.038": ("NodeReroute", (37.02, -625.5), "Frame.007", (("Input", "Reroute.051", "Output"), )),
            "Reroute.039": ("NodeReroute", (37.02, -567.16), "Frame.007", (("Input", "Reroute.053", "Output"), )),
            "Reroute.040": ("NodeReroute", (35.21, -441.7), "Frame.007", (("Input", "Reroute.054", "Output"), )),
            "Reroute.041": ("NodeReroute", (35.21, -464.7), "Frame.007", (("Input", "Reroute.052", "Output"), )),
            "Reroute.042": ("NodeReroute", (35.21, -418.69), "Frame.007", (("Input", "Reroute.056", "Output"), )),
            "Reroute.043": ("NodeReroute", (35.21, -395.69), "Frame.007", (("Input", "Reroute.060", "Output"), )),
            "Reroute.044": ("NodeReroute", (37.02, -538.0), "Frame.007", (("Input", "Reroute.027", "Output"), )),
            "Reroute.045": ("NodeReroute", (35.21, -372.68), "Frame.007", (("Input", "Reroute.061", "Output"), )),
            "Reroute.046": ("NodeReroute", (2594.41, -281.48), "Frame.006", (("Input", "Sample Index.006", "Value"), )),
            "Reroute.047": ("NodeReroute", (1865.9, -1497.77), None, (("Input", "Reroute.048", "Output"), )),
            "Reroute.048": ("NodeReroute", (-797.93, -1484.76), None, (("Input", "Reroute", "Output"), )),
            "Reroute.049": ("NodeReroute", (2300.4, -565.51), "Frame.006", (("Input", "Reroute.022", "Output"), )),
            "Reroute.050": ("NodeReroute", (2293.47, -539.1), "Frame.006", (("Input", "Reroute.021", "Output"), )),
            "Reroute.051": ("NodeReroute", (3145.78, -150.86), "Frame.006", (("Input", "Sample Index.012", "Value"), )),
            "Reroute.052": ("NodeReroute", (3178.84, -397.69), "Frame.005", (("Input", "Sample Index.013", "Value"), )),
            "Reroute.053": ("NodeReroute", (3145.78, -82.86), "Frame.006", (("Input", "Sample Index.006", "Value"), )),
            "Reroute.054": ("NodeReroute", (3178.84, -370.33), "Frame.005", (("Input", "Sample Index.011", "Value"), )),
            "Reroute.055": ("NodeReroute", (665.67, -107.52), "Frame.001", (("Input", "Switch.009", "Output"), )),
            "Reroute.056": ("NodeReroute", (3178.84, -342.98), "Frame.005", (("Input", "Sample Index.007", "Value"), )),
            "Reroute.057": ("NodeReroute", (3145.78, -184.86), "Frame.006", (("Input", "Sample Index.014", "Value"), )),
            "Reroute.058": ("NodeReroute", (2602.25, -50.59), "Frame.006", (("Input", "Reroute.032", "Output"), )),
            "Reroute.059": ("NodeReroute", (3178.84, -260.91), "Frame.005", (("Input", "Reroute.047", "Output"), )),
            "Reroute.060": ("NodeReroute", (3178.84, -315.62), "Frame.005", (("Input", "Reroute.004", "Output"), )),
            "Reroute.061": ("NodeReroute", (3178.84, -288.26), "Frame.005", (("Input", "Sample Index.005", "Value"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (5085.41, -1626.1), None, (("All", "Group Input.001", "Geometry"), ("Geom", "SP - Smooth Shading Pass Through", "New"), ("Skip Condition", "Boolean Math", "Boolean"), )),
            "SP - Smooth Shading Pass Through": ("GeometryNodeGroup", (4888.42, -1576.35), None, (("New", "Join Geometry", "Geometry"), ("Reference", "Group Input.001", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2418.92, -424.05), "Frame.005", (("Geometry", "For Each Geometry Element Output.002", "Geometry#1"), ("Value", "For Each Geometry Element Output.002", "Compact Knot Length"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (390.37, -285.08), "Frame", (("Geometry", "Switch.005", "Output"), ("Index", "Index.006", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (390.37, -376.62), "Frame", (("Geometry", "Switch.005", "Output"), ("Index", "Index.006", "Index"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (467.82, -214.22), "Frame.001", (("Geometry", "Switch", "Output"), ("Index", "Index.007", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (2951.0, -152.84), "Frame.006", (("Geometry", "Reroute.028", "Output"), ("Index", "Group.016", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (2692.83, -205.38), "Frame.005", (("Geometry", "For Each Geometry Element Output.002", "Geometry"), ("Value", "For Each Geometry Element Output.002", "Segment Count"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (2479.87, -61.8), "Frame.006", (("Geometry", "For Each Geometry Element Output.003", "Geometry"), ("Value", "For Each Geometry Element Output.003", "Segment Index"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (2923.76, -423.97), "Frame.005", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Index", "Index.004", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (467.82, -259.47), "Frame.001", (("Geometry", "Switch", "Output"), ("Index", "Index.007", "Index"), ("Value", "Named Attribute.003", "Attribute"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (390.37, -330.85), "Frame", (("Geometry", "Switch.005", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (390.37, -422.39), "Frame", (("Geometry", "Switch.005", "Output"), ("Value", "Named Attribute.001", "Exists"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (2923.76, -465.92), "Frame.005", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Index", "Index.004", "Index"), ("Value", "Named Attribute.009", "Attribute"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (2951.0, -195.66), "Frame.006", (("Geometry", "Reroute.028", "Output"), ("Index", "Group.016", "Index"), ("Value", "Named Attribute.010", "Attribute"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (2923.76, -507.87), "Frame.005", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Named Attribute.009", "Exists"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (2951.0, -238.47), "Frame.006", (("Geometry", "Reroute.028", "Output"), ("Value", "Named Attribute.010", "Exists"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (467.82, -304.72), "Frame.001", (("Geometry", "Switch", "Output"), ("Value", "Named Attribute.002", "Exists"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (467.82, -349.97), "Frame.001", (("Geometry", "Switch", "Output"), ("Value", "Named Attribute.003", "Exists"), )),
            "Sample Index.017": ("GeometryNodeSampleIndex", (2195.52, -243.73), "Frame.006", (("Geometry", "For Each Geometry Element Output.003", "Geometry#1"), ("Value", "For Each Geometry Element Output.003", "Compact Knot Length"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1272.09, -94.12), "Frame.003", (("Bundle", "Group.007", "Geom Info"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (626.82, -406.0), "Frame.005", (("Geometry", "Reroute.016", "Output"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (700.02, -71.78), "Frame.006", (("Geometry", "Reroute.019", "Output"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (384.95, -30.35), "Frame.003", (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare.002", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (440.08, -266.45), "Frame.007", (("Geometry", "Grid", "Mesh"), ("Position", "Switch.006", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2679.76, -287.32), "Frame.005", (("Geometry", "For Each Geometry Element Output.002", "Geometry#1"), ("Name", "Reroute.030", "Output"), ("Selection", "Compare.007", "Result"), ("Value", "For Each Geometry Element Output.002", "Unique Knot"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (661.95, -75.16), "Frame", (("Geometry", "Reroute.026", "Output"), ("Name", "Reroute.003", "Output"), ("Selection", "Compare.003", "Result"), ("Value", "Sample Index.001", "Value"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (2678.35, -359.85), "Frame.005", (("Geometry", "Store Named Attribute", "Geometry"), ("Name", "Reroute.012", "Output"), ("Selection", "Compare.007", "Result"), ("Value", "For Each Geometry Element Output.002", "Multiplicity"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (2404.72, -242.6), "Frame.006", (("Geometry", "For Each Geometry Element Output.003", "Geometry#1"), ("Name", "Reroute.050", "Output"), ("Selection", "Compare.008", "Result"), ("Value", "For Each Geometry Element Output.003", "Unique Knot"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (2407.08, -303.05), "Frame.006", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Name", "Reroute.049", "Output"), ("Selection", "Compare.008", "Result"), ("Value", "For Each Geometry Element Output.003", "Multiplicity"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (661.95, -306.98), "Frame", (("Geometry", "Switch.008", "Output"), ("Name", "Reroute.005", "Output"), ("Selection", "Compare.003", "Result"), ("Value", "Sample Index.002", "Value"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (718.52, -117.38), "Frame.001", (("Geometry", "Reroute.055", "Output"), ("Name", "Reroute.013", "Output"), ("Selection", "Compare.004", "Result"), ("Value", "Sample Index.003", "Value"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (718.52, -359.61), "Frame.001", (("Geometry", "Store Named Attribute.007", "Geometry"), ("Name", "Reroute.017", "Output"), ("Selection", "Compare.004", "Result"), ("Value", "Sample Index.008", "Value"), )),
            "Store Named Attribute.011": ("GeometryNodeStoreNamedAttribute", (435.11, -475.56), "Frame.007", (("Geometry", "Set Position", "Geometry"), ("Value", "Switch.004", "Output"), )),
            "String": ("FunctionNodeInputString", (558.54, -29.98), "Frame.005", ()),
            "String.001": ("FunctionNodeInputString", (557.29, -96.97), "Frame.005", ()),
            "String.002": ("FunctionNodeInputString", (601.1, -464.07), "Frame.006", ()),
            "String.003": ("FunctionNodeInputString", (603.44, -528.12), "Frame.006", ()),
            "Switch": ("GeometryNodeSwitch", (30.39, -178.75), "Frame.001", (("False", "Reroute.018", "Output"), ("Switch", "Reroute.001", "Output"), ("True", "For Each Geometry Element Output.003", "Geometry#1"), )),
            "Switch.001": ("GeometryNodeSwitch", (192.92, -35.98), "Frame.007", (("False", "Reroute.045", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Reroute.044", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (192.92, -191.97), "Frame.007", (("False", "Reroute.043", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Reroute.039", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (438.08, -687.75), "Frame.007", (("False", "Set Position", "Geometry"), ("Switch", "Switch.007", "Output"), ("True", "Store Named Attribute.011", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (192.92, -508.17), "Frame.007", (("False", "Reroute.040", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Reroute.038", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (29.99, -113.87), "Frame", (("False", "Store Named Attribute.002", "Geometry"), ("Switch", "Reroute.001", "Output"), ("True", "Reroute.018", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (192.92, -349.02), "Frame.007", (("False", "Reroute.042", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Reroute.037", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (192.92, -665.56), "Frame.007", (("False", "Reroute.041", "Output"), ("Switch", "Reroute.035", "Output"), ("True", "Reroute.029", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (661.95, -262.49), "Frame", (("False", "Reroute.026", "Output"), ("Switch", "Sample Index.009", "Value"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.009": ("GeometryNodeSwitch", (664.77, -495.13), "Frame", (("False", "Switch.008", "Output"), ("Switch", "Sample Index.010", "Value"), ("True", "Store Named Attribute.006", "Geometry"), )),
            "Switch.011": ("GeometryNodeSwitch", (718.52, -309.14), "Frame.001", (("False", "Reroute.055", "Output"), ("Switch", "Sample Index.015", "Value"), ("True", "Store Named Attribute.007", "Geometry"), )),
            "Switch.012": ("GeometryNodeSwitch", (717.35, -548.17), "Frame.001", (("False", "Switch.011", "Output"), ("Switch", "Sample Index.016", "Value"), ("True", "Store Named Attribute.008", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (4574.61, -1700.42),
                "parent": None,
                "links": [
                    ("Geometry", "SP - Pass Trough", "All"),
                    ("Geometry", "SP - Smooth Shading Pass Through", "Reference"),
                    ("New Knot", "Compare.005", "A"),
                    ("New Knot", "Compare.006", "A"),
                ],
            },
        ]