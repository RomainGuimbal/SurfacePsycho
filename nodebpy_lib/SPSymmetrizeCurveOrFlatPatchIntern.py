from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentIndexFlatList import SPSegmentIndexFlatList
from nodebpy_lib.utils.math_utils.DistanceFromPlane import DistanceFromPlane
from nodebpy_lib.utils.math_utils.SPMirrorPoint import SPMirrorPoint
from nodebpy_lib.utils.math_utils.SPProjectPointOnPlane import SPProjectPointOnPlane


class SPSymmetrizeCurveOrFlatPatchIntern(CustomGeometryGroup):
    _name = "SP - Symmetrize Curve or FlatPatch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 270, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        axis = tree.inputs.integer("Axis", 0, structure_type="SINGLE", force_non_field=True)
        mirror_object = tree.inputs.object("Mirror Object")
        flip = tree.inputs.boolean("Flip", False, structure_type="SINGLE", force_non_field=True)
        mode = tree.inputs.integer("Mode", 0, min_value=0, max_value=2)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        hard_split = tree.inputs.boolean("Hard Split", False, structure_type="SINGLE", force_non_field=True)
        clipping = tree.inputs.boolean("Clipping", False, structure_type="SINGLE", force_non_field=True)
        merge_distance = tree.inputs.float("Merge Distance", 0.0, subtype="DISTANCE")
        output = tree.outputs.geometry("Output")

        with g.Frame("To hide option"):
            switch = g.Compare.integer.not_equal(mode, 2).props(hide=True).o.result.switch.integer(segment).props(label="Segment", hide=True)
        with g.Frame():
            position = g.Position()
            with g.Frame("Mirror Plane"):
                index_switch = g.IndexSwitch.vector(g.Reroute(input=axis).props(width=19.0), ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))).props(label="Axis Selector", hide=True)
                object_info = g.ObjectInfo(object=g.Reroute(input=mirror_object).props(width=19.0), transform_space="RELATIVE").props(hide=True)
                reroute = g.Reroute(input=object_info.o.transform.translation).props(label="Origin", width=19.0)
                reroute_1 = g.Reroute(input=index_switch.o.output.rotate(object_info.o.transform.rotation)).props(label="Normal", width=19.0)
                _vector_math = ((1.0, 1.0, 1.0) - index_switch).props(hide=True)
            distance_from_plane = DistanceFromPlane(Point=position, **{"Plane Normal": reroute_1, "Plane Point": reroute}).props(width=293.36)
            sp_mirror_point = SPMirrorPoint(Point=position, **{"Plane Normal": reroute_1, "Plane Origin": reroute}).props(width=294.53)
            sp_project_point_on_plane = SPProjectPointOnPlane(**{"Point postion": position}, Normal=reroute_1, Origin=reroute).props(width=294.53)
        reroute_2 = g.Reroute(input=clipping).props(width=19.0)
        reroute_3 = g.Reroute(input=flip).props(width=19.0)
        reroute_4 = g.Reroute(input=merge_distance).props(width=19.0)
        _reroute_5 = g.Reroute().props(label="0 : Mirror Bisect", width=19.0)
        reroute_6 = g.Reroute(input=((input >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True).o.mesh).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=hard_split).props(width=19.0).o.output).props(width=19.0)
        _reroute_8 = g.Reroute().props(label="1 : Symmetrize Control Points", width=19.0)
        _reroute_9 = g.Reroute().props(label="2 : Symmetrize Segment", width=19.0)
        reroute_10 = g.Reroute(input=g.Reroute(input=distance_from_plane.o.distance).props(width=19.0).o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=g.Reroute(input=distance_from_plane.o.signed_distance).props(width=19.0).o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=g.Reroute(input=sp_mirror_point.o.result).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Symmetrize segment"):
            index = g.Index()
            reroute_13 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_14 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            split_to_instances = (
                g.Reroute(input=reroute_6.o.output).props(width=19.0)
                >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
            )
            sp_segment_index_flat_list = SPSegmentIndexFlatList(Wires=split_to_instances).props(width=231.87)
            reroute_15 = g.Reroute(input=sp_segment_index_flat_list.o.realized_wires).props(width=19.0)
            domain_size = g.DomainSize(reroute_15).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = g.Compare.integer.equal(switch, sp_segment_index_flat_list.o.segment_index).props(hide=True)
            evaluate_on_domain = compare.o.result.edge.evaluate().props(hide=True).point.evaluate().props(hide=True)
            with g.Frame("Affected"):
                compare_1 = (reroute_14 > 0.0).props(width=100.0, hide=True)
                switch_1 = reroute_13.o.output.switch.boolean(compare_1, (~compare_1).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                boolean_math = (switch_1 & evaluate_on_domain).props(width=100.0, hide=True)
            field_min_max = evaluate_on_domain.switch.integer(2147483647, index).point.min()
            integer_math = evaluate_on_domain.switch.integer(true=index).point.max() - field_min_max - (g.Index().o.index - field_min_max).props(hide=True)
            evaluate_at_index = g.Reroute(input=reroute_12.o.output).props(width=19.0).o.output.point.at(((integer_math + field_min_max) % domain_size.o.point_count).props(hide=True))
            set_position = g.SetPosition(geometry=reroute_15, selection=g.Reroute(input=boolean_math).props(width=19.0), position=evaluate_at_index)
        reroute_16 = g.Reroute(input=g.Reroute(input=sp_project_point_on_plane.o.projected_position).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Mirror Bisect"):
            with g.Frame("For degree preservation. Never worked"):
                mesh_island = g.MeshIsland()
                reroute_17 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                points = g.Points(g.SampleIndex.point.integer(reroute_17, mesh_island.o.island_count).props(hide=True)).props(hide=True)
                for_each = g.ForEachGeometryElementZone(geometry=points)
                geometry = for_each.generated_items.geometry(name="Geometry")
                value = for_each.generated_items.integer(name="Value")
                separate_geometry = g.SeparateGeometry.point(reroute_17, g.Compare.integer.equal(mesh_island.o.island_index, for_each.index))
                sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=180.0)
                capture = g.CaptureAttribute.point(geometry=sp_prepare_wire)
                degree = capture.items.integer(g.NamedAttribute.integer("Degree").o.attribute, "Degree")
                index_1 = capture.items.integer(g.Index(), "Index")
                sort_elements = (
                    capture.o.geometry
                    >> g.SortElements.point(sort_weight=(0.0 - sp_prepare_wire.o.is_endpoint).props(hide=True))
                )
                sample_index = g.SampleIndex.point.integer(sort_elements, degree.output, (g.Index().o.index - 1) % sp_prepare_wire.o.segment_count)
                _store_named_attribute = g.StoreNamedAttribute.point.integer(name="Degree").props(width=140.0, mute=True)
                _store_named_attribute_1 = g.StoreNamedAttribute.point.integer(name="Degree").props(width=140.0, mute=True)
                capture_1 = g.CaptureAttribute.point(geometry=sort_elements)
                value_1 = capture_1.items.integer((g.Index() >= sp_prepare_wire.o.segment_count).switch.integer(sample_index), "Value")
                sample_index_1 = (
                    capture_1.o.geometry
                    >> g.SortElements.point(group_id=index_1.output)
                    >> g.SampleIndex.point.integer(value=value_1.output, index=g.Index())
                )
                sp_prepare_wire >> geometry.input
                sample_index_1 >> value.input
                _sample_index_2 = g.SampleIndex.point.integer(geometry.output, value.output, g.Index())
            reroute_18 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            compare_2 = g.Reroute(input=reroute_10.o.output).props(width=19.0) < reroute_18
            reroute_20 = g.Reroute(input=compare_2).props(width=19.0)
            reroute_21 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            with g.Frame("Clippping"):
                compare_3 = reroute_21 < 0.0
                switch_2 = reroute_3.o.output.switch.boolean(compare_3, (~compare_3).props(hide=True)).props(hide=True)
                boolean_math_1 = (switch_2 & reroute_2).props(hide=True)
                capture_2 = g.CaptureAttribute.point(geometry=reroute_6)
                boolean = capture_2.items.boolean(boolean_math_1, "Boolean")
                set_position_1 = (
                    capture_2.o.geometry
                    >> g.SetPosition(selection=boolean_math_1, position=g.Reroute(input=reroute_16.o.output).props(width=19.0))
                )
            separate_geometry_1 = (
                set_position_1
                >> g.SeparateGeometry.edge(selection=compare_2.point.evaluate().props(hide=True))
            )
            store_named_attribute_2 = ((g.JoinGeometry((separate_geometry_1.o.inverted, g.SetPosition(geometry=separate_geometry_1.o.inverted, position=reroute_12))).props(hide=True) >> g.MergeByDistance(selection=reroute_20, distance=(reroute_18.o.output * 2.0).props(hide=True)) >> g.StoreNamedAttribute.point.boolean(selection=(boolean.output & reroute_19).props(hide=True), name="Endpoints", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=(reroute_20.o.output & (~reroute_19.o.output).props(hide=True)).props(hide=True), name="Endpoints")).props(width=140.0)
        with g.Frame("Symmetrize existing CP"):
            split_to_instances_1 = g.SplitToInstances.point(reroute_6, group_id=g.MeshIsland().props(hide=True).o.island_index).props(hide=True)
            for_each_1 = g.ForEachGeometryElementZone.instance(geometry=split_to_instances_1.o.instances)
            geometry_1 = for_each_1.generated_items.geometry(name="Geometry")
            realize_instances = g.RealizeInstances(for_each_1.input.o.element).props(hide=True)
            domain_size_1 = g.DomainSize(realize_instances).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            with g.Frame("Inverted index"):
                integer_math_1 = ((domain_size_1.o.point_count - 1).props(hide=True) - g.Index()).props(hide=True)
            integer_math_2 = (domain_size_1.o.point_count // 2).props(hide=True)
            with g.Frame("Affected"):
                compare_4 = g.Index() >= integer_math_2
                switch_3 = reroute_3.o.output.switch.boolean(compare_4, (~compare_4).props(width=100.0, hide=True))
            with g.Frame("Positions"):
                set_position_2 = g.SetPosition(geometry=realize_instances, selection=switch_3, position=reroute_12.o.output.point.at(integer_math_1))
            with g.Frame("Mid point"):
                boolean_math_2 = g.Compare.integer.equal(domain_size_1.o.point_count % 2, 1).o.result & g.Compare.integer.equal(g.Index(), integer_math_2).props(hide=True)
                set_position_3 = (
                    set_position_2
                    >> g.SetPosition(selection=boolean_math_2, position=reroute_16)
                )
            with g.Frame("Endpoints"):
                store_named_attribute_3 = (set_position_3 >> g.StoreNamedAttribute.point.boolean(selection=switch_3, name="Endpoints", value=g.NamedAttribute.boolean("Endpoints").o.attribute.point.at(integer_math_1))).props(width=140.0)
            store_named_attribute_3 >> geometry_1.input
        (
            g.IndexSwitch.geometry(mode, (store_named_attribute_2, geometry_1.output, set_position))
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (376.5, -219.94), "Frame.001", (("Boolean", "Switch", "Output"), ("Boolean#1", "Reroute.006", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (212.07, -192.67), "Frame.001", (("Boolean", "Compare.001", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (2770.45, -1257.67), "Frame.011", (("Boolean", "Reroute.002", "Output"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (2592.55, -1287.39), "Frame.011", (("Boolean", "Reroute.009", "Output"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (2573.45, -1185.02), "Frame.011", (("Boolean", "Capture Attribute", "Boolean"), ("Boolean#1", "Reroute.009", "Output"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (146.57, -67.34), "Frame.018", (("Boolean", "Compare.006", "Result"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (403.04, -63.68), "Frame.018", (("Boolean", "Switch.006", "Output"), ("Boolean#1", "Evaluate on Domain.001", "Value"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (389.03, -95.78), "Frame.006", (("Boolean", "Compare.012", "Result"), ("Boolean#1", "Compare.011", "Result"), )),
            "Boolean Math.012": ("FunctionNodeBooleanMath", (372.09, -153.95), "Frame.013", (("Boolean", "Compare.010", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (529.2, -194.12), "Frame.001", (("Boolean", "Boolean Math", "Boolean"), ("Geometry", "Reroute.026", "Output"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1283.57, -53.98), "Frame.012", (("Degree", "Named Attribute", "Attribute"), ("Geometry", "Group.006", "Wire"), ("Index", "Index.001", "Index"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (2174.53, -96.88), "Frame.012", (("Geometry", "Sort Elements", "Geometry"), ("Value", "Switch.003", "Output"), )),
            "Compare": ("FunctionNodeCompare", (1438.8, -1053.28), "Frame.011", (("A", "Reroute.020", "Output"), ("B", "Reroute.010", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (44.49, -143.07), "Frame.001", (("A", "Reroute.035", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (442.96, -296.05), "Frame.012", (("A", "Mesh Island", "Island Index"), ("B", "For Each Geometry Element Input", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (1827.72, -380.82), "Frame.012", (("A", "Index.003", "Index"), ("B", "Group.006", "Segment Count"), )),
            "Compare.005": ("FunctionNodeCompare", (30.08, -40.2), "Frame.019", (("A", "Group Input", "Mode"), )),
            "Compare.006": ("FunctionNodeCompare", (30.43, -43.09), "Frame.018", (("A", "Reroute.023", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (636.51, -289.24), "Frame.007", (("A", "Switch.001", "Output"), ("B", "Group.003", "Segment Index"), )),
            "Compare.010": ("FunctionNodeCompare", (208.0, -38.45), "Frame.013", (("A", "Index.008", "Index"), ("B", "Integer Math.011", "Value"), )),
            "Compare.011": ("FunctionNodeCompare", (192.86, -232.29), "Frame.006", (("A", "Index.010", "Index"), ("B", "Integer Math.011", "Value"), )),
            "Compare.012": ("FunctionNodeCompare", (190.24, -35.87), "Frame.006", (("A", "Integer Math", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1070.22, 120.75), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (394.24, -370.34), "Frame.010", (("Geometry", "Realize Instances", "Geometry"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (1740.4, -335.34), "Frame.007", (("Geometry", "Reroute", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (214.19, -143.66), "Frame.009", (("Index", "Integer Math.010", "Value"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (30.04, -67.51), "Frame.008", (("Index", "Integer Math.010", "Value"), ("Value", "Reroute.030", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (2073.42, -258.2), "Frame.007", (("Index", "Integer Math.005", "Value"), ("Value", "Reroute.029", "Output"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (1662.8, -916.28), "Frame.011", (("Value", "Compare", "Result"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (636.6, -362.27), "Frame.007", (("Value", "Evaluate on Domain.002", "Value"), )),
            "Evaluate on Domain.002": ("GeometryNodeFieldOnDomain", (636.28, -325.58), "Frame.007", (("Value", "Compare.007", "Result"), )),
            "Field Min & Max": ("GeometryNodeFieldMinAndMax", (1119.34, -459.95), "Frame.007", (("Value", "Switch.002", "Output"), )),
            "Field Min & Max.001": ("GeometryNodeFieldMinAndMax", (1119.34, -282.86), "Frame.007", (("Value", "Switch.004", "Output"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (276.6, -202.15), "Frame.012", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (220.67, -181.51), "Frame.010", (("Geometry", "Split to Instances.001", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2847.93, -280.91), "Frame.012", (("Geometry", "Group.006", "Wire"), ("Value", "Sample Index.004", "Value"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (2048.57, -401.19), "Frame.010", (("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Frame.001": ("NodeFrame", (514.12, -659.15), "Frame.011", ()),
            "Frame.003": ("NodeFrame", (30.18, -225.32), "Frame.014", ()),
            "Frame.006": ("NodeFrame", (965.12, -36.04), "Frame.010", ()),
            "Frame.007": ("NodeFrame", (2123.47, -901.4), None, ()),
            "Frame.008": ("NodeFrame", (1030.24, -350.62), "Frame.010", ()),
            "Frame.009": ("NodeFrame", (1427.82, -341.62), "Frame.010", ()),
            "Frame.010": ("NodeFrame", (2291.29, 16.48), None, ()),
            "Frame.011": ("NodeFrame", (1888.34, 1609.48), None, ()),
            "Frame.012": ("NodeFrame", (30.18, -36.04), "Frame.011", ()),
            "Frame.013": ("NodeFrame", (560.12, -641.68), "Frame.010", ()),
            "Frame.014": ("NodeFrame", (-115.77, 864.94), None, ()),
            "Frame.017": ("NodeFrame", (631.59, -450.25), "Frame.010", ()),
            "Frame.018": ("NodeFrame", (623.12, -105.45), "Frame.007", ()),
            "Frame.019": ("NodeFrame", (-76.24, -78.53), None, ()),
            "Group Input": ("NodeGroupInput", (-323.76, 161.59), None, ()),
            "Group Output": ("NodeGroupOutput", (5526.16, 111.45), None, (("Output", "Index Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (893.59, -414.58), "Frame.014", (("Plane Normal", "Reroute.039", "Output"), ("Plane Point", "Reroute.038", "Output"), ("Point", "Position.001", "Position"), )),
            "Group.003": ("GeometryNodeGroup", (355.16, -221.83), "Frame.007", (("Wires", "Split to Instances", "Instances"), )),
            "Group.005": ("GeometryNodeGroup", (892.88, -232.48), "Frame.014", (("Plane Normal", "Reroute.039", "Output"), ("Plane Origin", "Reroute.038", "Output"), ("Point", "Position.001", "Position"), )),
            "Group.006": ("GeometryNodeGroup", (802.12, -229.36), "Frame.012", (("Wire", "Separate Geometry.001", "Selection"), )),
            "Group.008": ("GeometryNodeGroup", (892.88, -50.38), "Frame.014", (("Normal", "Reroute.039", "Output"), ("Origin", "Reroute.038", "Output"), ("Point postion", "Position.001", "Position"), )),
            "Index": ("GeometryNodeInputIndex", (1308.72, -338.46), "Frame.007", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (361.61, -108.64), "Frame.003", (("Index", "Reroute.012", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (5208.06, 132.14), None, (("0", "Store Named Attribute", "Geometry"), ("1", "For Each Geometry Element Output.001", "Geometry#1"), ("2", "Set Position.005", "Geometry"), ("Index", "Group Input", "Mode"), )),
            "Index.001": ("GeometryNodeInputIndex", (1056.96, -163.12), "Frame.012", ()),
            "Index.002": ("GeometryNodeInputIndex", (2843.29, -499.99), "Frame.012", ()),
            "Index.003": ("GeometryNodeInputIndex", (1665.05, -442.49), "Frame.012", ()),
            "Index.004": ("GeometryNodeInputIndex", (2405.66, -306.71), "Frame.012", ()),
            "Index.005": ("GeometryNodeInputIndex", (1221.89, -396.99), "Frame.012", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.29, -58.99), "Frame.013", ()),
            "Index.009": ("GeometryNodeInputIndex", (30.2, -80.04), "Frame.017", ()),
            "Index.010": ("GeometryNodeInputIndex", (30.18, -176.1), "Frame.006", ()),
            "Index.011": ("GeometryNodeInputIndex", (789.28, -407.38), "Frame.007", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (33.33, -42.67), "Frame.006", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1533.05, -394.14), "Frame.007", (("Value", "Integer Math.019", "Value"), ("Value#1", "Integer Math.017", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1388.62, -355.23), "Frame.012", (("Value", "Index.005", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1562.28, -313.66), "Frame.012", (("Value", "Integer Math.002", "Value"), ("Value#1", "Group.006", "Segment Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (1913.06, -403.9), "Frame.007", (("Value", "Integer Math.018", "Value"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (31.53, -40.24), "Frame.017", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (189.57, -75.67), "Frame.017", (("Value", "Integer Math.009", "Value"), ("Value#1", "Index.009", "Index"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (394.24, -403.27), "Frame.010", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (1313.74, -407.82), "Frame.007", (("Value", "Index", "Index"), ("Value#1", "Field Min & Max", "Min"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (1727.36, -384.88), "Frame.007", (("Value", "Integer Math.001", "Value"), ("Value#1", "Field Min & Max", "Min"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (1307.73, -455.19), "Frame.007", (("Value", "Field Min & Max.001", "Max"), ("Value#1", "Field Min & Max", "Min"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2263.71, -846.5), "Frame.011", (("Geometry", "Separate Geometry", "Inverted"), ("Geometry", "Set Position", "Geometry"), )),
            "Math": ("ShaderNodeMath", (2569.14, -1133.76), "Frame.011", (("Value", "Reroute.010", "Output"), )),
            "Math.001": ("ShaderNodeMath", (1284.54, -264.06), "Frame.012", (("Value#1", "Group.006", "Is Endpoint"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2567.54, -999.54), "Frame.011", (("Distance", "Math", "Value"), ("Geometry", "Join Geometry", "Geometry"), ("Selection", "Reroute.002", "Output"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (111.1, -350.05), "Frame.012", ()),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (30.08, -318.68), "Frame.007", ()),
            "Mesh Island.002": ("GeometryNodeInputMeshIsland", (30.22, -265.5), "Frame.010", ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1074.98, 173.57), None, (("Mesh", "Group Input", "Input"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1056.87, -36.08), "Frame.012", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.0, -54.54), "Frame.009", ()),
            "Object Info": ("GeometryNodeObjectInfo", (87.15, -54.9), "Frame.003", (("Object", "Reroute.014", "Output"), )),
            "Points": ("GeometryNodePoints", (110.43, -265.61), "Frame.012", (("Count", "Sample Index", "Value"), )),
            "Position.001": ("GeometryNodeInputPosition", (656.73, -109.17), "Frame.014", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (392.07, -321.78), "Frame.010", (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (1611.45, -251.06), "Frame.007", (("Input", "Group.003", "Realized Wires"), )),
            "Reroute.001": ("NodeReroute", (1337.66, 237.0), None, (("Input", "Group.008", "Projected Position"), )),
            "Reroute.002": ("NodeReroute", (2355.53, -1213.53), "Frame.011", (("Input", "Compare", "Result"), )),
            "Reroute.003": ("NodeReroute", (1745.35, 128.59), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.004": ("NodeReroute", (1745.35, 162.59), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -114.11), "Frame.001", (("Input", "Reroute.032", "Output"), )),
            "Reroute.006": ("NodeReroute", (1745.35, -30.73), None, (("Input", "Group Input", "Clipping"), )),
            "Reroute.007": ("NodeReroute", (1745.35, 66.73), None, (("Input", "Group Input", "Flip"), )),
            "Reroute.008": ("NodeReroute", (35.21, -453.39), "Frame.012", (("Input", "Reroute.026", "Output"), )),
            "Reroute.009": ("NodeReroute", (2461.76, -1252.74), "Frame.011", (("Input", "Reroute.028", "Output"), )),
            "Reroute.010": ("NodeReroute", (1390.32, -1224.44), "Frame.011", (("Input", "Reroute.016", "Output"), )),
            "Reroute.011": ("NodeReroute", (190.93, -83.99), "Frame.007", (("Input", "Reroute.007", "Output"), )),
            "Reroute.012": ("NodeReroute", (35.21, -354.83), "Frame.003", (("Input", "Group Input", "Axis"), )),
            "Reroute.014": ("NodeReroute", (35.41, -327.65), "Frame.003", (("Input", "Group Input", "Mirror Object"), )),
            "Reroute.016": ("NodeReroute", (1745.35, -64.73), None, (("Input", "Group Input", "Merge Distance"), )),
            "Reroute.017": ("NodeReroute", (1745.35, 3.27), None, (("Input", "Group Input", "Hard Split"), )),
            "Reroute.018": ("NodeReroute", (5289.78, 226.92), None, ()),
            "Reroute.020": ("NodeReroute", (439.88, -1151.24), "Frame.011", (("Input", "Reroute.003", "Output"), )),
            "Reroute.021": ("NodeReroute", (1337.66, 203.0), None, (("Input", "Group.005", "Result"), )),
            "Reroute.022": ("NodeReroute", (1337.66, 135.0), None, (("Input", "Group.002", "Distance"), )),
            "Reroute.023": ("NodeReroute", (217.71, -57.23), "Frame.007", (("Input", "Reroute.004", "Output"), )),
            "Reroute.024": ("NodeReroute", (2161.76, -186.03), "Frame.007", (("Input", "Boolean Math.010", "Boolean"), )),
            "Reroute.025": ("NodeReroute", (1337.66, 169.0), None, (("Input", "Group.002", "Signed Distance"), )),
            "Reroute.026": ("NodeReroute", (1747.26, 99.93), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.027": ("NodeReroute", (203.03, -68.04), "Frame.007", (("Input", "Reroute.026", "Output"), )),
            "Reroute.028": ("NodeReroute", (3363.57, 52.28), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.029": ("NodeReroute", (231.47, -41.06), "Frame.007", (("Input", "Reroute.030", "Output"), )),
            "Reroute.030": ("NodeReroute", (1745.35, 196.59), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.031": ("NodeReroute", (5291.08, 191.5), None, ()),
            "Reroute.032": ("NodeReroute", (1745.35, 230.59), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.033": ("NodeReroute", (5291.08, 156.5), None, ()),
            "Reroute.035": ("NodeReroute", (433.07, -1139.36), "Frame.011", (("Input", "Reroute.004", "Output"), )),
            "Reroute.038": ("NodeReroute", (706.23, -251.94), "Frame.003", (("Input", "Separate Transform", "Translation"), )),
            "Reroute.039": ("NodeReroute", (719.19, -231.48), "Frame.003", (("Input", "Rotate Vector", "Vector"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (543.79, -112.87), "Frame.003", (("Rotation", "Separate Transform", "Rotation"), ("Vector", "Index Switch", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (109.97, -311.65), "Frame.012", (("Geometry", "Reroute.008", "Output"), ("Value", "Mesh Island", "Island Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1808.79, -150.43), "Frame.012", (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math.004", "Value"), ("Value", "Capture Attribute.001", "Degree"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (3023.58, -356.7), "Frame.012", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Index", "Index.002", "Index"), ("Value", "For Each Geometry Element Output", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (2610.81, -103.5), "Frame.012", (("Geometry", "Sort Elements.001", "Geometry"), ("Index", "Index.004", "Index"), ("Value", "Capture Attribute.002", "Value"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1827.88, -794.43), "Frame.011", (("Geometry", "Set Position.001", "Geometry"), ("Selection", "Evaluate on Domain", "Value"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (629.8, -347.03), "Frame.012", (("Geometry", "Reroute.008", "Output"), ("Selection", "Compare.002", "Result"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (361.47, -168.02), "Frame.003", (("Transform", "Object Info", "Transform"), )),
            "Set Position": ("GeometryNodeSetPosition", (2069.51, -864.02), "Frame.011", (("Geometry", "Separate Geometry", "Inverted"), ("Position", "Reroute.030", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (707.82, -36.25), "Frame.001", (("Geometry", "Capture Attribute", "Geometry"), ("Position", "Reroute.005", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (205.55, -55.78), "Frame.008", (("Geometry", "Realize Instances", "Geometry"), ("Position", "Evaluate at Index.003", "Value"), ("Selection", "Switch.005", "Output"), )),
            "Set Position.004": ("GeometryNodeSetPosition", (569.87, -90.38), "Frame.006", (("Geometry", "Set Position.003", "Geometry"), ("Position", "Reroute.032", "Output"), ("Selection", "Boolean Math.011", "Boolean"), )),
            "Set Position.005": ("GeometryNodeSetPosition", (2244.05, -209.45), "Frame.007", (("Geometry", "Reroute", "Output"), ("Position", "Evaluate at Index.004", "Value"), ("Selection", "Reroute.024", "Output"), )),
            "Sort Elements": ("GeometryNodeSortElements", (1590.53, -83.19), "Frame.012", (("Geometry", "Capture Attribute.001", "Geometry"), ("Sort Weight", "Math.001", "Value"), )),
            "Sort Elements.001": ("GeometryNodeSortElements", (2391.87, -112.81), "Frame.012", (("Geometry", "Capture Attribute.002", "Geometry"), ("Group ID", "Capture Attribute.001", "Index"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (192.01, -231.25), "Frame.007", (("Geometry", "Reroute.027", "Output"), ("Group ID", "Mesh Island.001", "Island Index"), )),
            "Split to Instances.001": ("GeometryNodeSplitToInstances", (32.27, -220.36), "Frame.010", (("Geometry", "Reroute.026", "Output"), ("Group ID", "Mesh Island.002", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3083.39, -1056.67), "Frame.011", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Boolean Math.002", "Boolean"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (2899.4, -912.66), "Frame.011", (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Boolean Math.004", "Boolean"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (3106.19, -160.22), "Frame.012", ()),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (3276.06, -147.45), "Frame.012", ()),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (383.85, -56.19), "Frame.009", (("Geometry", "Set Position.004", "Geometry"), ("Selection", "Switch.005", "Output"), ("Value", "Evaluate at Index.002", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (383.34, -172.34), "Frame.001", (("False", "Compare.001", "Result"), ("Switch", "Reroute.007", "Output"), ("True", "Boolean Math.001", "Boolean"), )),
            "Switch.001": ("GeometryNodeSwitch", (36.69, -86.13), "Frame.019", (("False", "Group Input", "Segment"), ("Switch", "Compare.005", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (955.28, -469.28), "Frame.007", (("Switch", "Evaluate on Domain.001", "Value"), ("True", "Index.011", "Index"), )),
            "Switch.003": ("GeometryNodeSwitch", (2013.97, -248.61), "Frame.012", (("False", "Sample Index.001", "Value"), ("Switch", "Compare.004", "Result"), )),
            "Switch.004": ("GeometryNodeSwitch", (955.27, -314.95), "Frame.007", (("Switch", "Evaluate on Domain.001", "Value"), ("True", "Index.011", "Index"), )),
            "Switch.005": ("GeometryNodeSwitch", (499.73, -35.86), "Frame.013", (("False", "Compare.010", "Result"), ("Switch", "Reroute.007", "Output"), ("True", "Boolean Math.012", "Boolean"), )),
            "Switch.006": ("GeometryNodeSwitch", (275.86, -44.91), "Frame.018", (("False", "Compare.006", "Result"), ("Switch", "Reroute.011", "Output"), ("True", "Boolean Math.009", "Boolean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (561.57, -50.13), "Frame.003", (("Vector#1", "Index Switch", "Output"), )),
        }