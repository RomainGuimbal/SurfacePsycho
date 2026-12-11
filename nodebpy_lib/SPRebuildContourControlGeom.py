from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildWire import SPRebuildWire


class SPRebuildContourControlGeom(CustomGeometryGroup):
    _name = "SP - Rebuild Contour Control Geom"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_rebuild_contour_control_geom", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target_meshed_curve = tree.inputs.geometry("Target meshed Curve")
        keep_position_global = tree.inputs.boolean("Keep Position Global", False, structure_type="SINGLE", force_non_field=True)
        degree_name = tree.inputs.string("Degree Name", "Degree")
        isclamped_name = tree.inputs.string("IsClamped Name", "IsClamped")
        prepared_wires = tree.outputs.geometry("Prepared Wires", description="Result of joining generated geometries from each iteration")

        with g.Frame():
            named_attribute = g.NamedAttribute.vector("CP_planar").props(width=255.69)
            named_attribute_1 = g.NamedAttribute.vector("CP_trim_contour_UV").props(width=255.69)
            switch = named_attribute.o.exists.switch.vector(g.NamedAttribute.vector("CP_curve").props(width=255.69).o.attribute, named_attribute.o.attribute)
            switch_1 = named_attribute_1.o.exists.switch.vector(switch, named_attribute_1.o.attribute)
        named_attribute_2 = g.NamedAttribute.integer("Wire")
        with g.Frame():
            reroute = g.Reroute(input=target_meshed_curve).props(width=19.0)
            attribute_statistic = g.AttributeStatistic.point.float(reroute, attribute=g.Compare.integer.not_equal(named_attribute_2.o.attribute, 0)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(float=attribute_statistic.o.sum, rounding_mode="FLOOR")
            with g.Frame("Is mirrored, false positives on other repeating structure"):
                reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
                domain_size = g.DomainSize(reroute_1).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                reroute_3 = g.Reroute(input=switch_1).props(width=19.0)
                compare = g.Compare(a=g.SampleIndex.point.vector(reroute_2, reroute_3), b=g.SampleIndex.point.vector(reroute_2, reroute_3, domain_size.o.point_count // 2), operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
                boolean_math = (compare.o.result & g.Compare.integer.equal(float_to_integer.o.integer % 2, 0)).props(hide=True)
                boolean_math_1 = (boolean_math & (g.SampleIndex.point.integer(reroute_2, g.MeshIsland().o.island_count) > 1)).props(hide=True)
            delete_geometry = g.DeleteGeometry.point(reroute, boolean_math_1 & (g.Index() >= float_to_integer.o.integer // 2))
        sample_index = g.SampleIndex.point.boolean(target_meshed_curve, named_attribute_2.o.exists).props(label="no wire index case", width=147.33, hide=True)
        reroute_4 = g.Reroute(input=delete_geometry.o.geometry).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        with g.Frame("Get knot as lists"):
            index = g.Index()
            named_attribute_3 = g.NamedAttribute.float("Knot")
            named_attribute_4 = g.NamedAttribute.integer("Multiplicity")
            named_attribute_5 = g.NamedAttribute.integer("knot_segment")
            boolean_math_2 = ((named_attribute_5.o.exists | named_attribute_3.o.exists).props(width=100.0, hide=True) | named_attribute_4.o.exists).props(width=100.0, hide=True)
            reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_6).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sample_index_1 = g.SampleIndex.point.float(reroute_6, named_attribute_3.o.attribute, index).props(hide=True)
            sample_index_2 = g.SampleIndex.point.integer(reroute_6, named_attribute_4.o.attribute, index).props(hide=True)
            sample_index_3 = g.SampleIndex.point.integer(reroute_6, named_attribute_5.o.attribute, index).props(hide=True)
            field_to_list = g.FieldToList(count=domain_size_1.o.point_count, items={"Segment": sample_index_3, "Knot": sample_index_1, "Multiplicity": sample_index_2})
            sample_index_4 = g.SampleIndex.point.boolean(reroute_6, boolean_math_2).props(width=100.0, hide=True)
        with g.Frame("Segment aligned att"):
            named_attribute_6 = g.NamedAttribute.integer("Type")
            with g.Frame("CP count per segment"):
                named_attribute_7 = g.NamedAttribute.integer("CP_count_trim_contour_UV")
                switch_2 = named_attribute_7.o.exists.switch.integer(g.NamedAttribute.integer("CP_count").o.attribute, named_attribute_7.o.attribute)
                reroute_7 = g.Reroute(input=switch_2).props(label="CP Count per seg", width=19.0)
            reroute_8 = g.Reroute(input=keep_position_global).props(width=19.0)
            named_attribute_8 = g.NamedAttribute.integer(g.Reroute(input=degree_name).props(width=19.0))
            named_attribute_9 = g.NamedAttribute.boolean(g.Reroute(input=isclamped_name).props(width=19.0))
            reroute_9 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        domain_size_2 = g.DomainSize(reroute_9).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_10 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        with g.Frame("CP support"):
            reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            with g.Frame("Single Wire CP domain geom"):
                reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
                sample_index_5 = g.SampleIndex.point.vector(reroute_12, switch_1, g.Index()).props(label="no wire index case")
                compare_1 = g.Compare(a=sample_index_5, b=(0.0, 0.0, 0.0), operation="NOT_EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
                separate_geometry = g.SeparateGeometry.point(reroute_12, compare_1).props(hide=True)
                domain_size_3 = g.DomainSize(separate_geometry.o.selection).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                geometry_to_instance = g.GeometryToInstance(separate_geometry.o.selection)
            with g.Frame("No \"wire\" att (Legacy)"):
                reroute_13 = g.Reroute(input=named_attribute_2.o.attribute).props(width=19.0)
                reroute_14 = g.Reroute(input=sample_index.o.value).props(width=19.0)
                separate_geometry_1 = (g.Reroute(input=g.Reroute(input=reroute_11.o.output).props(width=19.0).o.output).props(width=19.0) >> g.SeparateGeometry.point(selection=(reroute_14.o.output & g.Compare.integer.not_equal(reroute_13, 0)).props(hide=True))).props(label="speed up")
                domain_size_4 = g.DomainSize(separate_geometry_1.o.selection).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                split_to_instances = g.SplitToInstances.point(separate_geometry_1.o.selection, group_id=abs(reroute_13.o.output))
            switch_3 = reroute_14.o.output.switch.geometry(geometry_to_instance, split_to_instances)
            switch_4 = reroute_14.o.output.switch.integer(domain_size_3.o.point_count, domain_size_4.o.point_count)
        with g.Frame("Wire aligned"):
            reroute_15 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            with g.Frame("Closed Wire"):
                sample_index_6 = g.SampleIndex.point.boolean(reroute_15, g.NamedAttribute.boolean("closed").o.attribute, g.Index()).props(hide=True)
            with g.Frame("Wire segment count"):
                sample_index_7 = g.SampleIndex.point.integer(reroute_15, g.NamedAttribute.integer("seg_count_per_wire").o.attribute, g.Index().props(hide=True)).props(hide=True)
            with g.Frame("Wire aligned segment offset"):
                index_1 = g.Index()
                reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
                sample_index_8 = g.SampleIndex.point.integer(reroute_16, sample_index_7.o.value.point.leading(), index_1)
                sample_index_9 = g.SampleIndex.point.integer(reroute_16, sample_index_8, (index_1.o.index - 1).props(hide=True))
            reroute_17 = g.Reroute(input=sample_index_7.o.value).props(width=19.0)
            reroute_18 = g.Reroute(input=sample_index_6.o.value).props(width=19.0)
        with g.Frame():
            reroute_19 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            for_each = g.ForEachGeometryElementZone.instance(geometry=switch_3)
            is_closed = for_each.items.boolean(reroute_18, "Is Closed")
            segment_count = for_each.items.integer(reroute_17, "Segment Count")
            offset = for_each.items.integer(sample_index_9, "Offset")
            value = for_each.items.integer(sample_index_8, "Value")
            instances = for_each.generated_items.geometry(name="Instances")
            with g.Frame("Wire Knots"):
                reroute_20 = g.Reroute(input=field_to_list.o.segment).props(width=19.0)
                boolean_math_3 = ((reroute_20 <= value.output).props(width=143.78, hide=True) & sample_index_4).props(hide=True)
                reroute_21 = g.Reroute(input=boolean_math_3).props(width=19.0)
                filter_list = field_to_list.o.multiplicity.filter(reroute_21).props(hide=True)
                filter_list_1 = field_to_list.o.knot.filter(reroute_21).props(hide=True)
                filter_list_2 = reroute_20.o.output.filter(reroute_21).props(hide=True)
            integer_math = (g.Index().props(width=100.0, hide=True).o.index + offset.output).props(width=100.0, hide=True)
            reroute_22 = g.Reroute(input=segment_count.output).props(width=19.0)
            compare_2 = (g.Index().props(width=100.0, hide=True) >= reroute_22).props(hide=True)
            sample_index_10 = g.SampleIndex.point.integer(reroute_19, named_attribute_6.o.attribute, integer_math).props(hide=True)
            sample_index_11 = g.SampleIndex.point.integer(reroute_19, named_attribute_8.o.attribute, integer_math).props(hide=True)
            sample_index_12 = g.SampleIndex.point.boolean(reroute_19, named_attribute_9.o.attribute, integer_math).props(hide=True)
            switch_5 = compare_2.switch.integer(g.SampleIndex.point.integer(reroute_19, reroute_7, integer_math).props(hide=True))
            sp_rebuild_wire = SPRebuildWire(**{"CP support": g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True), "Keep Position Global": reroute_8, "Is Closed": is_closed.output, "Segment count": reroute_22, "Segment Offset": offset.output, "CP Count per segment": switch_5}, Type=compare_2.switch.integer(sample_index_10), Degree=compare_2.switch.integer(sample_index_11), **{"Is Clamped": compare_2.switch.boolean(sample_index_12), "Knot Segment": filter_list_2}, Knot=filter_list_1, Multiplicity=filter_list).props(width=301.69)
            g.GeometryToInstance(sp_rebuild_wire) >> instances.input
        boolean_math_4 = g.Compare.integer.equal(switch_4, 0).o.result | g.Compare.integer.equal(domain_size_2.o.point_count, 0)
        boolean_math_4.switch.geometry(instances.output) >> prepared_wires

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (216.83, -41.79), "Frame.001", (("Value", "Sample Index.002", "Value"), )),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (229.42, -941.73), "Frame.018", (("Attribute", "Compare.007", "Result"), ("Geometry", "Reroute.015", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (1165.07, -965.87), "Frame.018", (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (784.65, -592.31), "Frame.006", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (793.06, -555.51), "Frame.006", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Compare.006", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (3853.69, -465.57), None, (("Boolean", "Compare.009", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (292.01, -176.93), "Frame", (("Boolean", "Reroute.020", "Output"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (244.66, -339.13), "Frame.009", (("Boolean", "Named Attribute.015", "Exists"), ("Boolean#1", "Named Attribute.011", "Exists"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (243.93, -376.26), "Frame.009", (("Boolean", "Boolean Math.005", "Boolean"), ("Boolean#1", "Named Attribute.014", "Exists"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (55.49, -73.87), "Frame.011", (("Boolean", "Compare.013", "Result"), ("Boolean#1", "Sample Index.016", "Value"), )),
            "Compare": ("FunctionNodeCompare", (859.64, -920.54), "Frame.018", (("A", "Index.001", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (976.02, -139.3), "Frame.007", (("A", "Index.005", "Index"), ("B", "Reroute.005", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (601.39, -475.64), "Frame.006", (("A", "Sample Index.005", "Value"), ("B", "Sample Index.004", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (609.19, -674.62), "Frame.006", (("A", "Integer Math.001", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (90.72, -113.57), "Frame", (("A", "Reroute.014", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (208.79, -85.27), "Frame.002", (("A", "Sample Index.001", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (610.89, -290.25), "Frame.006", (("A", "Sample Index.006", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (30.29, -925.96), "Frame.018", (("A", "Named Attribute.004", "Attribute"), )),
            "Compare.008": ("FunctionNodeCompare", (3507.27, -1276.63), None, (("A", "Domain Size.001", "Point Count"), )),
            "Compare.009": ("FunctionNodeCompare", (3488.92, -208.77), None, (("A", "Switch.004", "Output"), )),
            "Compare.013": ("FunctionNodeCompare", (55.95, -40.31), "Frame.011", (("A", "Reroute.026", "Output"), ("B", "For Each Geometry Element Input", "Value"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1359.1, -1023.49), "Frame.018", (("Geometry", "Reroute.015", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (61.78, -543.33), "Frame.006", (("Geometry", "Reroute.016", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (3352.47, -1387.74), None, (("Geometry", "Reroute.003", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (386.05, -45.34), "Frame.002", (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (731.08, -64.63), "Frame", (("Geometry", "Separate Geometry", "Selection"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (265.53, -40.08), "Frame.009", (("Geometry", "Reroute.023", "Output"), )),
            "Field to List": ("GeometryNodeFieldToList", (463.15, -44.1), "Frame.009", (("Count", "Domain Size.004", "Point Count"), ("Knot", "Sample Index.007", "Value"), ("Multiplicity", "Sample Index.008", "Value"), ("Segment", "Sample Index.009", "Value"), )),
            "Filter List": ("GeometryNodeFilterList", (94.37, -195.48), "Frame.011", (("List", "Field to List", "Multiplicity"), ("Selection", "Reroute.025", "Output"), )),
            "Filter List.001": ("GeometryNodeFilterList", (95.02, -158.33), "Frame.011", (("List", "Field to List", "Knot"), ("Selection", "Reroute.025", "Output"), )),
            "Filter List.002": ("GeometryNodeFilterList", (94.56, -123.03), "Frame.011", (("List", "Reroute.026", "Output"), ("Selection", "Reroute.025", "Output"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (391.24, -952.46), "Frame.018", (("Float", "Attribute Statistic", "Sum"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (30.16, -50.12), "Frame.007", (("Geometry", "Switch", "Output"), ("Is Closed", "Reroute.006", "Output"), ("Offset", "Sample Index.012", "Value"), ("Segment Count", "Reroute.008", "Output"), ("Value", "Sample Index.003", "Value"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1953.96, -59.94), "Frame.007", (("Instances", "Geometry to Instance.001", "Instances"), )),
            "Frame": ("NodeFrame", (132.03, -36.04), "Frame.004", ()),
            "Frame.001": ("NodeFrame", (509.35, -312.9), "Frame.005", ()),
            "Frame.002": ("NodeFrame", (410.21, -464.47), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (-2539.06, 272.65), None, ()),
            "Frame.004": ("NodeFrame", (-859.03, 344.12), None, ()),
            "Frame.005": ("NodeFrame", (-479.71, -604.52), None, ()),
            "Frame.006": ("NodeFrame", (312.49, -30.18), "Frame.018", ()),
            "Frame.007": ("NodeFrame", (1287.53, -386.47), None, ()),
            "Frame.008": ("NodeFrame", (959.82, -1373.45), None, ()),
            "Frame.009": ("NodeFrame", (1085.29, -2058.85), None, ()),
            "Frame.011": ("NodeFrame", (1061.82, -663.0), "Frame.007", ()),
            "Frame.012": ("NodeFrame", (56.71, -384.92), "Frame.005", ()),
            "Frame.013": ("NodeFrame", (42.41, -36.04), "Frame.005", ()),
            "Frame.014": ("NodeFrame", (30.18, -209.99), "Frame.008", ()),
            "Frame.018": ("NodeFrame", (-2650.76, -240.32), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (214.97, -133.18), "Frame.002", (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (1762.81, -112.99), "Frame.007", (("Geometry", "Group.005", "Wire"), )),
            "Group Input.001": ("NodeGroupInput", (-3530.61, -1380.7), None, ()),
            "Group Output.001": ("NodeGroupOutput", (4318.03, -704.66), None, (("Prepared Wires", "Switch.001", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1406.9, -34.3), "Frame.007", (("CP Count per segment", "Switch.007", "Output"), ("CP support", "Realize Instances.001", "Geometry"), ("Degree", "Switch.009", "Output"), ("Is Clamped", "Switch.010", "Output"), ("Is Closed", "For Each Geometry Element Input", "Is Closed"), ("Keep Position Global", "Reroute", "Output"), ("Knot", "Filter List.001", "Selection"), ("Knot Segment", "Filter List.002", "Selection"), ("Multiplicity", "Filter List", "Selection"), ("Segment Offset", "For Each Geometry Element Input", "Offset"), ("Segment count", "Reroute.005", "Output"), ("Type", "Switch.008", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (35.03, -255.55), "Frame.002", ()),
            "Index.001": ("GeometryNodeInputIndex", (668.69, -911.57), "Frame.018", ()),
            "Index.002": ("GeometryNodeInputIndex", (30.15, -167.04), "Frame.013", ()),
            "Index.003": ("GeometryNodeInputIndex", (584.12, -288.21), "Frame.007", ()),
            "Index.005": ("GeometryNodeInputIndex", (851.56, -136.39), "Frame.007", ()),
            "Index.006": ("GeometryNodeInputIndex", (30.07, -233.91), "Frame.001", ()),
            "Index.007": ("GeometryNodeInputIndex", (30.65, -171.41), "Frame.012", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.35, -419.95), "Frame.009", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (672.49, -968.22), "Frame.018", (("Value", "Float to Integer", "Integer"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (422.83, -695.58), "Frame.006", (("Value", "Float to Integer", "Integer"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (226.2, -531.29), "Frame.006", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (585.44, -325.01), "Frame.007", (("Value", "Index.003", "Index"), ("Value#1", "For Each Geometry Element Input", "Offset"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (371.55, -269.86), "Frame.001", (("Value", "Index.006", "Index"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (527.3, -247.14), "Frame", (("Value", "Reroute.014", "Output"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (258.31, -146.92), "Frame.006", ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (30.05, -35.99), "Frame.012", ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (30.32, -30.11), "Frame.003", ()),
            "Named Attribute.004": ("GeometryNodeInputNamedAttribute", (-2953.83, -345.45), None, ()),
            "Named Attribute.005": ("GeometryNodeInputNamedAttribute", (32.58, -162.15), "Frame.003", ()),
            "Named Attribute.006": ("GeometryNodeInputNamedAttribute", (722.87, -291.73), "Frame.008", (("Name", "Reroute.002", "Output"), )),
            "Named Attribute.007": ("GeometryNodeInputNamedAttribute", (722.87, -145.3), "Frame.008", ()),
            "Named Attribute.008": ("GeometryNodeInputNamedAttribute", (35.37, -35.86), "Frame.013", ()),
            "Named Attribute.009": ("GeometryNodeInputNamedAttribute", (33.48, -297.89), "Frame.003", ()),
            "Named Attribute.010": ("GeometryNodeInputNamedAttribute", (722.87, -432.34), "Frame.008", (("Name", "Reroute.022", "Output"), )),
            "Named Attribute.011": ("GeometryNodeInputNamedAttribute", (30.35, -163.88), "Frame.009", ()),
            "Named Attribute.012": ("GeometryNodeInputNamedAttribute", (30.25, -35.84), "Frame.014", ()),
            "Named Attribute.013": ("GeometryNodeInputNamedAttribute", (31.07, -167.53), "Frame.014", ()),
            "Named Attribute.014": ("GeometryNodeInputNamedAttribute", (30.35, -291.91), "Frame.009", ()),
            "Named Attribute.015": ("GeometryNodeInputNamedAttribute", (30.35, -35.84), "Frame.009", ()),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (218.31, -53.81), "Frame.007", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute": ("NodeReroute", (603.47, -62.81), "Frame.008", (("Input", "Group Input.001", "Keep Position Global"), )),
            "Reroute.001": ("NodeReroute", (35.21, -505.49), "Frame.004", (("Input", "Reroute.019", "Output"), )),
            "Reroute.002": ("NodeReroute", (603.47, -84.58), "Frame.008", (("Input", "Group Input.001", "Degree Name"), )),
            "Reroute.003": ("NodeReroute", (603.47, -41.06), "Frame.008", (("Input", "Reroute.012", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -331.09), "Frame.005", (("Input", "Reroute.019", "Output"), )),
            "Reroute.005": ("NodeReroute", (931.58, -209.14), "Frame.007", (("Input", "For Each Geometry Element Input", "Segment Count"), )),
            "Reroute.006": ("NodeReroute", (1107.05, -233.54), "Frame.005", (("Input", "Sample Index.011", "Value"), )),
            "Reroute.007": ("NodeReroute", (35.21, -42.19), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.008": ("NodeReroute", (1108.1, -256.91), "Frame.005", (("Input", "Sample Index.002", "Value"), )),
            "Reroute.009": ("NodeReroute", (372.56, -428.92), "Frame.006", (("Input", "Reroute.016", "Output"), )),
            "Reroute.010": ("NodeReroute", (370.63, -467.9), "Frame.006", (("Input", "Switch.003", "Output"), )),
            "Reroute.011": ("NodeReroute", (-1049.51, -1396.95), None, (("Input", "Delete Geometry", "Geometry"), )),
            "Reroute.012": ("NodeReroute", (639.26, -1408.3), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.013": ("NodeReroute", (795.99, -303.6), "Frame.007", (("Input", "Reroute.003", "Output"), )),
            "Reroute.014": ("NodeReroute", (35.21, -268.17), "Frame", (("Input", "Named Attribute.004", "Attribute"), )),
            "Reroute.015": ("NodeReroute", (213.01, -1111.35), "Frame.018", (("Input", "Group Input.001", "Target meshed Curve"), )),
            "Reroute.016": ("NodeReroute", (35.21, -430.14), "Frame.006", (("Input", "Reroute.015", "Output"), )),
            "Reroute.017": ("NodeReroute", (78.26, -41.78), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.018": ("NodeReroute", (370.52, -41.06), "Frame", (("Input", "Reroute.017", "Output"), )),
            "Reroute.019": ("NodeReroute", (-975.92, -1005.46), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.020": ("NodeReroute", (238.83, -79.45), "Frame", (("Input", "Sample Index", "Value"), )),
            "Reroute.021": ("NodeReroute", (489.15, -82.78), "Frame.014", (("Input", "Switch.006", "Output"), )),
            "Reroute.022": ("NodeReroute", (603.47, -105.96), "Frame.008", (("Input", "Group Input.001", "IsClamped Name"), )),
            "Reroute.023": ("NodeReroute", (198.66, -232.59), "Frame.009", (("Input", "Reroute.012", "Output"), )),
            "Reroute.024": ("NodeReroute", (143.9, -41.06), "Frame.001", (("Input", "Reroute.004", "Output"), )),
            "Reroute.025": ("NodeReroute", (59.14, -122.13), "Frame.011", (("Input", "Boolean Math.007", "Boolean"), )),
            "Reroute.026": ("NodeReroute", (35.21, -100.73), "Frame.011", (("Input", "Field to List", "Segment"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-2970.07, -296.0), None, (("Geometry", "Group Input.001", "Target meshed Curve"), ("Value", "Named Attribute.004", "Exists"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (43.16, -52.31), "Frame.002", (("Geometry", "Reroute.007", "Output"), ("Index", "Index", "Index"), ("Value", "Switch.003", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (242.55, -54.72), "Frame.012", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.007", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (384.6, -47.65), "Frame.001", (("Geometry", "Reroute.024", "Output"), ("Index", "Index.006", "Index"), ("Value", "Accumulate Field", "Leading"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (420.93, -457.65), "Frame.006", (("Geometry", "Reroute.009", "Output"), ("Index", "Integer Math.002", "Value"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (420.46, -251.9), "Frame.006", (("Geometry", "Reroute.009", "Output"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (426.1, -35.83), "Frame.006", (("Geometry", "Reroute.009", "Output"), ("Value", "Mesh Island", "Island Count"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (245.79, -184.57), "Frame.009", (("Geometry", "Reroute.023", "Output"), ("Index", "Index.008", "Index"), ("Value", "Named Attribute.011", "Attribute"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (245.79, -226.88), "Frame.009", (("Geometry", "Reroute.023", "Output"), ("Index", "Index.008", "Index"), ("Value", "Named Attribute.014", "Attribute"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (245.79, -142.26), "Frame.009", (("Geometry", "Reroute.023", "Output"), ("Index", "Index.008", "Index"), ("Value", "Named Attribute.015", "Attribute"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (832.79, -301.3), "Frame.007", (("Geometry", "Reroute.013", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Reroute.021", "Output"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (261.55, -73.62), "Frame.013", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.002", "Index"), ("Value", "Named Attribute.008", "Attribute"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (556.08, -65.75), "Frame.001", (("Geometry", "Reroute.024", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Sample Index.003", "Value"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (829.84, -351.77), "Frame.007", (("Geometry", "Reroute.013", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Named Attribute.007", "Attribute"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (833.73, -400.06), "Frame.007", (("Geometry", "Reroute.013", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Named Attribute.006", "Attribute"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (833.43, -449.41), "Frame.007", (("Geometry", "Reroute.013", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Named Attribute.010", "Attribute"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (428.34, -322.9), "Frame.009", (("Geometry", "Reroute.023", "Output"), ("Value", "Boolean Math.006", "Boolean"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (530.88, -85.04), "Frame", (("Geometry", "Reroute.018", "Output"), ("Selection", "Boolean Math.004", "Boolean"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (211.85, -40.25), "Frame.002", (("Geometry", "Reroute.007", "Output"), ("Selection", "Compare.005", "Result"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (723.11, -102.55), "Frame", (("Geometry", "Separate Geometry", "Selection"), ("Group ID", "Integer Math.014", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (1156.55, -350.49), "Frame.004", (("False", "Geometry to Instance", "Instances"), ("Switch", "Reroute.020", "Output"), ("True", "Split to Instances", "Instances"), )),
            "Switch.001": ("GeometryNodeSwitch", (4116.71, -699.05), None, (("False", "For Each Geometry Element Output", "Instances"), ("Switch", "Boolean Math.003", "Boolean"), )),
            "Switch.002": ("GeometryNodeSwitch", (371.63, -75.31), "Frame.003", (("False", "Named Attribute.003", "Attribute"), ("Switch", "Named Attribute.005", "Exists"), ("True", "Named Attribute.005", "Attribute"), )),
            "Switch.003": ("GeometryNodeSwitch", (371.42, -229.94), "Frame.003", (("False", "Switch.002", "Output"), ("Switch", "Named Attribute.009", "Exists"), ("True", "Named Attribute.009", "Attribute"), )),
            "Switch.004": ("GeometryNodeSwitch", (1160.15, -505.09), "Frame.004", (("False", "Domain Size.002", "Point Count"), ("Switch", "Reroute.020", "Output"), ("True", "Domain Size.003", "Point Count"), )),
            "Switch.006": ("GeometryNodeSwitch", (275.29, -47.98), "Frame.014", (("False", "Named Attribute.012", "Attribute"), ("Switch", "Named Attribute.013", "Exists"), ("True", "Named Attribute.013", "Attribute"), )),
            "Switch.007": ("GeometryNodeSwitch", (1170.09, -34.46), "Frame.007", (("False", "Sample Index.010", "Value"), ("Switch", "Compare.001", "Result"), )),
            "Switch.008": ("GeometryNodeSwitch", (1162.89, -190.45), "Frame.007", (("False", "Sample Index.013", "Value"), ("Switch", "Compare.001", "Result"), )),
            "Switch.009": ("GeometryNodeSwitch", (1160.3, -344.39), "Frame.007", (("False", "Sample Index.014", "Value"), ("Switch", "Compare.001", "Result"), )),
            "Switch.010": ("GeometryNodeSwitch", (1158.1, -498.31), "Frame.007", (("False", "Sample Index.015", "Value"), ("Switch", "Compare.001", "Result"), )),
        }