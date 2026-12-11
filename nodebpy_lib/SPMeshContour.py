from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPMeshWire import SPMeshWire
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentIdOnMeshed import SPSegmentIdOnMeshed
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight
from nodebpy_lib.utils.attribute_utils.SPSetWireIndex import SPSetWireIndex


class SPMeshContour(CustomGeometryGroup):
    _name = "SP - Mesh Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_mesh_contour", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        contour_control_points = tree.inputs.geometry("Contour Control Points")
        resolution = tree.inputs.integer("Resolution", 32, min_value=3)
        auto_close = tree.inputs.boolean("Auto Close", False)
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, structure_type="SINGLE", force_non_field=True)
        lines_as_2_points = tree.inputs.boolean("Lines as 2 points", False)
        combs_parameters = tree.inputs.bundle("Combs Parameters")
        meshed_2d_contour = tree.outputs.geometry("Meshed 2D Contour")
        combs = tree.outputs.geometry("Combs")
        visual_segment_midpoints = tree.outputs.geometry("Visual Segment Midpoints", description="Result of joining generated geometries from each iteration")
        attributes = tree.outputs.bundle("Attributes")

        mesh_island = g.MeshIsland()
        sample_index = g.SampleIndex.point.integer(contour_control_points, mesh_island.o.island_count).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(count=sample_index, radius=0.0).props(hide=True))
        index_of_first_point = for_each.main_items.integer(name="Index of first point")
        point_count = for_each.main_items.integer(name="Point Count")
        segment_count = for_each.main_items.integer(name="Segment Count")
        is_closed = for_each.main_items.boolean(name="Is Closed")
        prepared_wires = for_each.generated_items.geometry(name="Prepared Wires")
        mesh = for_each.generated_items.geometry(name="Mesh")
        combs_1 = for_each.generated_items.geometry(name="Combs")
        knot_support = for_each.generated_items.geometry(name="Knot Support")
        seg_attr_support = for_each.generated_items.geometry(name="Seg Attr support")
        type = for_each.generated_items.integer(name="Type")
        point_count_1 = for_each.generated_items.integer(name="Point Count")
        degree = for_each.generated_items.integer(name="Degree")
        clamped = for_each.generated_items.boolean(name="Clamped")
        cyclic = for_each.generated_items.boolean(name="Cyclic")
        points = for_each.generated_items.geometry(name="Points")
        with g.Frame("Isolate wire"):
            separate_geometry = g.SeparateGeometry.point(contour_control_points, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index).props(hide=True))
        reroute = g.Reroute(input=for_each.index).props(width=19.0)
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection, **{"Auto Close": auto_close}).props(width=259.48)
        domain_size = g.DomainSize(sp_prepare_wire).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_mesh_wire = SPMeshWire(**{"Control Geom": sp_prepare_wire, "Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count}, Resolution=resolution, Clamped=sp_prepare_wire.o.clamped, **{"Closed Wire": sp_prepare_wire.o.is_closed, "Auto Knot Method": auto_knot_method, "Lines as 2 points": lines_as_2_points, "Combs Parameters": combs_parameters}).props(width=259.48)
        separate_bundle = g.SeparateBundle(sp_mesh_wire.o.attributes)
        segment_attributes_support = separate_bundle.items.geometry("Segment Attributes Support", structure_type="SINGLE")
        type_1 = separate_bundle.items.integer("Type", structure_type="FIELD")
        point_count_2 = separate_bundle.items.integer("Point Count", structure_type="FIELD")
        degree_1 = separate_bundle.items.integer("Degree", structure_type="FIELD")
        cyclic_1 = separate_bundle.items.boolean("Cyclic", structure_type="FIELD")
        visual_midpoints = separate_bundle.items.vector("Visual Midpoints", structure_type="FIELD")
        set_position = g.SetPosition(geometry=segment_attributes_support.output, position=visual_midpoints.output).props(hide=True)
        with g.Frame():
            store_named_attribute = (sp_mesh_wire >> g.StoreNamedAttribute.edge.integer(name="wire_id", value=reroute)).props(width=140.0)
            store_named_attribute_1 = g.StoreNamedAttribute.point.integer(sp_mesh_wire.o.knot_support, name="wire_id", value=reroute).props(width=140.0)
        sp_prepare_wire.o.index_of_first_point >> index_of_first_point.input
        domain_size >> point_count.input
        sp_prepare_wire.o.segment_count >> segment_count.input
        sp_prepare_wire.o.is_closed >> is_closed.input
        sp_prepare_wire >> prepared_wires.input
        store_named_attribute >> mesh.input
        sp_mesh_wire.o.wire_combs >> combs_1.input
        store_named_attribute_1 >> knot_support.input
        segment_attributes_support.output >> seg_attr_support.input
        type_1.output >> type.input
        point_count_2.output >> point_count_1.input
        degree_1.output >> degree.input
        sp_prepare_wire.o.clamped >> clamped.input
        cyclic_1.output >> cyclic.input
        set_position >> points.input
        with g.Frame("Segment aligned"):
            index = g.Index().props(width=100.0, hide=True)
            reroute_1 = g.Reroute(input=seg_attr_support.output).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.integer(reroute_1, point_count_1.output, index).props(hide=True)
            sample_index_2 = g.SampleIndex.point.integer(reroute_1, degree.output, index).props(hide=True)
            sample_index_3 = g.SampleIndex.point.integer(reroute_1, type.output, index).props(hide=True)
            sample_index_4 = g.SampleIndex.point.boolean(reroute_1, clamped.output, index).props(hide=True)
            sample_index_5 = g.SampleIndex.point.boolean(reroute_1, cyclic.output, index).props(hide=True)
        with g.Frame("Wire aligned"):
            index_1 = g.Index()
            reroute_2 = g.Reroute(input=for_each.output).props(width=19.0)
            sample_index_6 = g.SampleIndex.point.integer(reroute_2, segment_count.output, index_1).props(hide=True)
            sample_index_7 = g.SampleIndex.point.boolean(reroute_2, is_closed.output, index_1).props(hide=True)
        reroute_3 = g.Reroute(input=knot_support.output).props(width=19.0)
        with g.Frame("Knot aligned"):
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            sample_index_8 = g.SampleIndex.point.integer(reroute_4, sample_index_6.o.value.point.trailing(), g.NamedAttribute.integer("wire_id").o.attribute)
            store_named_attribute_2 = g.StoreNamedAttribute.point.integer(reroute_4, name="knot_segment", value=sample_index_8.o.value + g.NamedAttribute.integer("knot_segment").o.attribute).props(width=140.0)
        reroute_5 = g.Reroute(input=prepared_wires.output).props(width=19.0)
        with g.Frame("CP Aligned"):
            reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            with g.Frame("CP exists"):
                domain_size_1 = g.DomainSize(reroute_6).props(width=100.0, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                compare = g.Index().props(width=100.0) < domain_size_1.o.point_count
            sp_set_wire_index = SPSetWireIndex(Input=reroute_6).props(width=327.13)
            with g.Frame("Fill empty weights"):
                reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                sp_get_weight = SPGetWeight(Geometry=reroute_6)
                store_named_attribute_3 = g.StoreNamedAttribute.point.float(reroute_7, name="Weight", value=sp_get_weight.o.weights)
                switch = sp_get_weight.o.exists.switch.geometry(reroute_7, store_named_attribute_3)
        sp_segment_id_on_meshed = SPSegmentIdOnMeshed(Mesh=g.Reroute(input=mesh.output).props(width=19.0), **{"Wire Attribute Support": for_each.output, "Segment Count per Wire": segment_count.output}).props(width=230.15)
        (
            g.Reroute(input=sp_segment_id_on_meshed.o.mesh).props(width=19.0)
            >> meshed_2d_contour
        )
        store_named_attribute_4 = g.StoreNamedAttribute.point.integer(points.output, name="Segment Id", value=g.Index())
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.geometry(store_named_attribute_2, "Knot Support")
        combine_bundle.items.integer(sample_index_3, "Segment Type")
        combine_bundle.items.integer(sample_index_1, "Segment Point Count")
        combine_bundle.items.integer(sample_index_2, "Segment Degree")
        combine_bundle.items.boolean(sample_index_4, "Clamped")
        combine_bundle.items.boolean(sample_index_5, "Cyclic")
        combine_bundle.items.geometry(switch, "CP")
        combine_bundle.items.boolean(compare, "CP Exists")
        combine_bundle.items.float(name="CP Weight")
        combine_bundle.items.integer(sp_set_wire_index, "CP Wire")
        combine_bundle.items.integer(sample_index_6, "Segment Count per Wire")
        combine_bundle.items.boolean(sample_index_7, "Closed Wire")

        combs_1.output >> combs
        store_named_attribute_4 >> visual_segment_midpoints
        combine_bundle.o.bundle >> attributes

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.002": ("GeometryNodeAccumulateField", (30.1, -122.38), "Frame.006", (("Value", "Sample Index.013", "Value"), )),
            "Combine Bundle": ("NodeCombineBundle", (7174.23, -801.52), None, (("CP", "Switch", "Output"), ("CP Exists", "Compare.007", "Result"), ("CP Wire", "Group", "Wire Index of CP"), ("Clamped", "Sample Index.011", "Value"), ("Closed Wire", "Sample Index.016", "Value"), ("Cyclic", "Sample Index.018", "Value"), ("Knot Support", "Store Named Attribute.002", "Geometry"), ("Segment Count per Wire", "Sample Index.013", "Value"), ("Segment Degree", "Sample Index.001", "Value"), ("Segment Point Count", "Sample Index", "Value"), ("Segment Type", "Sample Index.009", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (35.35, -39.93), "Frame.001", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island.003", "Island Index"), )),
            "Compare.007": ("FunctionNodeCompare", (180.84, -49.06), "Frame.007", (("A", "Index.008", "Index"), ("B", "Domain Size.004", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (3456.44, -497.59), None, (("Geometry", "Group.003", "Wire"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (30.24, -114.74), "Frame.007", (("Geometry", "Reroute.008", "Output"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (2668.95, -454.54), None, (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (4335.49, -442.83), None, (("Clamped", "Group.003", "Clamped"), ("Combs", "Group.002", "Wire Combs"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Index of first point", "Group.003", "Index of first point"), ("Is Closed", "Group.003", "Is Closed"), ("Knot Support", "Store Named Attribute.003", "Geometry"), ("Mesh", "Store Named Attribute", "Geometry"), ("Point Count", "Domain Size", "Point Count"), ("Point Count#1", "Separate Bundle", "Point Count"), ("Points", "Set Position", "Geometry"), ("Prepared Wires", "Group.003", "Wire"), ("Seg Attr support", "Separate Bundle", "Segment Attributes Support"), ("Segment Count", "Group.003", "Segment Count"), ("Type", "Separate Bundle", "Type"), )),
            "Frame": ("NodeFrame", (3800.65, -79.41), None, ()),
            "Frame.001": ("NodeFrame", (2841.88, -386.12), None, ()),
            "Frame.002": ("NodeFrame", (5039.47, -44.38), None, ()),
            "Frame.003": ("NodeFrame", (314.77, -298.68), "Frame.008", ()),
            "Frame.005": ("NodeFrame", (4955.29, 275.86), None, ()),
            "Frame.006": ("NodeFrame", (6117.35, 465.92), None, ()),
            "Frame.007": ("NodeFrame", (442.89, -47.21), "Frame.008", ()),
            "Frame.008": ("NodeFrame", (5181.05, -935.87), None, ()),
            "Group": ("GeometryNodeGroup", (437.3, -743.38), "Frame.008", (("Input", "Reroute.008", "Output"), )),
            "Group Input": ("NodeGroupInput", (2159.6, -639.06), None, ()),
            "Group Output": ("NodeGroupOutput", (7453.94, -669.06), None, (("Attributes", "Combine Bundle", "Bundle"), ("Combs", "For Each Geometry Element Output", "Combs"), ("Meshed 2D Contour", "Reroute.012", "Output"), ("Visual Segment Midpoints", "Store Named Attribute.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (5243.32, -475.64), None, (("Mesh", "Reroute.002", "Output"), ("Segment Count per Wire", "For Each Geometry Element Output", "Segment Count"), ("Wire Attribute Support", "For Each Geometry Element Output", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (3413.66, -675.67), None, (("Auto Knot Method", "Group Input", "Auto Knot Method"), ("Clamped", "Group.003", "Clamped"), ("Closed Wire", "Group.003", "Is Closed"), ("Combs Parameters", "Group Input", "Combs Parameters"), ("Control Geom", "Group.003", "Wire"), ("Lines as 2 points", "Group Input", "Lines as 2 points"), ("Resolution", "Group Input", "Resolution"), ("Segment Count", "Group.003", "Segment Count"), ("Segment Index", "Group.003", "Segment Index"), )),
            "Group.003": ("GeometryNodeGroup", (3063.48, -614.93), None, (("Auto Close", "Group Input", "Auto Close"), ("Wire", "Separate Geometry.003", "Selection"), )),
            "Index": ("GeometryNodeInputIndex", (30.34, -251.0), "Frame.002", ()),
            "Index.001": ("GeometryNodeInputIndex", (4545.2, -888.35), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (30.27, -36.06), "Frame.005", ()),
            "Index.008": ("GeometryNodeInputIndex", (31.47, -36.05), "Frame.007", ()),
            "Integer Math.005": ("FunctionNodeIntegerMath", (426.14, -255.6), "Frame.006", (("Value", "Sample Index.017", "Value"), ("Value#1", "Named Attribute.003", "Attribute"), )),
            "Mesh Island.003": ("GeometryNodeInputMeshIsland", (2311.17, -405.65), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (31.41, -329.58), "Frame.006", ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (228.1, -394.09), "Frame.006", ()),
            "Points.003": ("GeometryNodePoints", (2496.31, -551.4), None, (("Count", "Sample Index.003", "Value"), )),
            "Reroute": ("NodeReroute", (5726.04, -724.61), None, (("Input", "For Each Geometry Element Output", "Knot Support"), )),
            "Reroute.001": ("NodeReroute", (4977.48, -637.77), None, (("Input", "For Each Geometry Element Output", "Prepared Wires"), )),
            "Reroute.002": ("NodeReroute", (5128.64, -660.93), None, (("Input", "For Each Geometry Element Output", "Mesh"), )),
            "Reroute.003": ("NodeReroute", (159.96, -131.34), "Frame.005", (("Input", "For Each Geometry Element Output", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (3680.45, -535.81), None, (("Input", "For Each Geometry Element Input", "Index"), )),
            "Reroute.005": ("NodeReroute", (203.12, -74.25), "Frame.003", (("Input", "Reroute.008", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -41.06), "Frame.008", (("Input", "Reroute.001", "Output"), )),
            "Reroute.012": ("NodeReroute", (5613.16, -668.08), None, (("Input", "Group.001", "Mesh"), )),
            "Reroute.013": ("NodeReroute", (201.52, -112.76), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.028": ("NodeReroute", (104.34, -109.69), "Frame.002", (("Input", "For Each Geometry Element Output", "Seg Attr support"), )),
            "SP - Get Weight": ("GeometryNodeGroup", (30.19, -88.45), "Frame.003", (("Geometry", "Reroute.008", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (205.57, -92.15), "Frame.002", (("Geometry", "Reroute.028", "Output"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Point Count#1"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (205.57, -150.89), "Frame.002", (("Geometry", "Reroute.028", "Output"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Degree"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (2497.11, -500.77), None, (("Geometry", "Group Input", "Contour Control Points"), ("Value", "Mesh Island.003", "Island Count"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (207.88, -45.22), "Frame.002", (("Geometry", "Reroute.028", "Output"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Type"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (204.86, -203.02), "Frame.002", (("Geometry", "Reroute.028", "Output"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Clamped"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (255.01, -49.58), "Frame.005", (("Geometry", "Reroute.003", "Output"), ("Index", "Index.002", "Index"), ("Value", "For Each Geometry Element Output", "Segment Count"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (260.39, -111.18), "Frame.005", (("Geometry", "Reroute.003", "Output"), ("Index", "Index.002", "Index"), ("Value", "For Each Geometry Element Output", "Is Closed"), )),
            "Sample Index.017": ("GeometryNodeSampleIndex", (236.63, -177.5), "Frame.006", (("Geometry", "Reroute.013", "Output"), ("Index", "Named Attribute.002", "Attribute"), ("Value", "Accumulate Field.002", "Trailing"), )),
            "Sample Index.018": ("GeometryNodeSampleIndex", (204.86, -261.76), "Frame.002", (("Geometry", "Reroute.028", "Output"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Cyclic"), )),
            "Separate Bundle": ("NodeSeparateBundle", (3789.05, -841.58), None, (("Bundle", "Group.002", "Attributes"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (30.29, -159.69), "Frame.001", (("Geometry", "Group Input", "Contour Control Points"), ("Selection", "Compare.004", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (3965.71, -973.45), None, (("Geometry", "Separate Bundle", "Segment Attributes Support"), ("Position", "Separate Bundle", "Visual Midpoints"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (32.98, -30.17), "Frame", (("Geometry", "Group.002", "Meshed Wire"), ("Value", "Reroute.004", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (4702.03, -774.4), None, (("Geometry", "For Each Geometry Element Output", "Points"), ("Value", "Index.001", "Index"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (441.75, -35.82), "Frame.006", (("Geometry", "Reroute.013", "Output"), ("Value", "Integer Math.005", "Value"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (30.41, -216.65), "Frame", (("Geometry", "Group.002", "Knot Support"), ("Value", "Reroute.004", "Output"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (240.25, -52.14), "Frame.003", (("Geometry", "Reroute.005", "Output"), ("Value", "SP - Get Weight", "Weights"), )),
            "Switch": ("GeometryNodeSwitch", (453.2, -36.01), "Frame.003", (("False", "Reroute.005", "Output"), ("Switch", "SP - Get Weight", "Exists"), ("True", "Store Named Attribute.004", "Geometry"), )),
        }