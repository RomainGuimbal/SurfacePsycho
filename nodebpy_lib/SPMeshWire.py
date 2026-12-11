from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentCombs import SPSegmentCombs
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.SPSegmentVisualMidpoint import SPSegmentVisualMidpoint


class SPMeshWire(CustomGeometryGroup):
    _name = "SP - Mesh Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_mesh_wire", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        segment_index = tree.inputs.integer("Segment Index", 0)
        segment_count = tree.inputs.integer("Segment Count", 1, min_value=0)
        resolution = tree.inputs.integer("Resolution", 0)
        clamped = tree.inputs.boolean("Clamped", True)
        closed_wire = tree.inputs.boolean("Closed Wire", False, structure_type="SINGLE", force_non_field=True)
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, structure_type="SINGLE", force_non_field=True)
        lines_as_2_points = tree.inputs.boolean("Lines as 2 points", False, structure_type="SINGLE", force_non_field=True)
        unclamped_single_segment = tree.inputs.boolean("Unclamped single segment", False, structure_type="SINGLE", force_non_field=True)
        combs_parameters = tree.inputs.bundle("Combs Parameters")
        meshed_wire = tree.outputs.geometry("Meshed Wire")
        wire_combs = tree.outputs.geometry("Wire Combs")
        knot_support = tree.outputs.geometry("Knot Support")
        attributes = tree.outputs.bundle("Attributes")

        for_each = g.ForEachGeometryElementZone(geometry=g.Points(count=segment_count, radius=0.0).props(hide=True))
        type = for_each.main_items.integer(name="Type")
        point_count = for_each.main_items.integer(name="Point Count")
        degree = for_each.main_items.integer(name="Degree")
        cyclic = for_each.main_items.boolean(name="Cyclic")
        visual_midpoints = for_each.main_items.vector(name="Visual Midpoints")
        mesh = for_each.generated_items.geometry(name="Mesh")
        combs = for_each.generated_items.geometry(name="Combs")
        knot_support_1 = for_each.generated_items.geometry(name="Knot Support")
        reroute = g.Reroute(input=g.Reroute(input=unclamped_single_segment).props(width=19.0).o.output).props(width=19.0)
        sp_isolate_segment = SPIsolateSegment(Wire=control_geom, **{"Segment index": segment_index, "Segment Count": segment_count, "Closed Wire": closed_wire}, Segment=for_each.index).props(width=230.0)
        reroute_1 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute_1, "Fallback Resolution": g.Reroute(input=resolution).props(width=19.0), "Segment Count": segment_count}, Clamped=g.Reroute(input=clamped).props(width=19.0), **{"On Closed Wire": g.Reroute(input=closed_wire).props(width=19.0), "Auto Knot Method": g.Reroute(input=auto_knot_method).props(width=19.0)}).props(width=180.0)
        with g.Frame("Knot support"):
            reroute_2 = g.Reroute(input=for_each.index).props(width=19.0)
            separate_bundle = g.SeparateBundle(sp_segment_info)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            knot_support_2 = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle.items.float("Knot", structure_type="FIELD")
            unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            cyclic_1 = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            store_named_attribute = ((g.StoreNamedAttribute.point.float(knot_support_2.output, name="Knot", value=unique_knot.output).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Multiplicity", value=multiplicity.output)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="knot_segment", value=reroute_2)).props(width=140.0)
            delete_geometry = g.DeleteGeometry.point(store_named_attribute, (g.Index() >= compact_knot_length.output).props(width=149.47))
            with g.Frame("To remove ?"):
                switch = reroute.o.output.switch.geometry(delete_geometry, store_named_attribute)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": reroute_3, "Lines as 2 points": g.Reroute(input=lines_as_2_points).props(width=19.0), "Segment Info": sp_segment_info}).props(width=213.2)
        sp_segment_combs = SPSegmentCombs(**{"Meshed Geom": sp_evaluate_segment}, CP=reroute_3, **{"Segment Info": sp_segment_info, "Arcs Info": sp_evaluate_segment.o.arcs_info, "Combs Parameters": g.Reroute(input=combs_parameters).props(width=19.0)}).props(width=203.18)
        separate_bundle_1 = g.SeparateBundle(sp_segment_info)
        separate_bundle_1.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
        point_count_1 = separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        degree_1 = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle_1.items.float("Knot", structure_type="FIELD")
        separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
        store_named_attribute_1 = g.StoreNamedAttribute.edge.integer(sp_evaluate_segment, name="segment_id", value=reroute_2).props(width=140.0)
        segment_type.output >> type.input
        point_count_1.output >> point_count.input
        degree_1.output >> degree.input
        cyclic_1.output >> cyclic.input
        (
            SPSegmentVisualMidpoint(Segment=sp_evaluate_segment).props(width=236.19)
            >> visual_midpoints.input
        )
        store_named_attribute_1 >> mesh.input
        sp_segment_combs >> combs.input
        switch >> knot_support_1.input
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.geometry(for_each.output, "Segment Attributes Support")
        combine_bundle.items.integer(type.output, "Type")
        combine_bundle.items.integer(point_count.output, "Point Count")
        combine_bundle.items.integer(degree.output, "Degree")
        combine_bundle.items.boolean(cyclic.output, "Cyclic")
        combine_bundle.items.vector(visual_midpoints.output, "Visual Midpoints")

        mesh.output >> meshed_wire
        combs.output >> wire_combs
        knot_support_1.output >> knot_support
        combine_bundle.o.bundle >> attributes

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (3322.99, -231.81), None, (("Cyclic", "For Each Geometry Element Output.004", "Cyclic"), ("Degree", "For Each Geometry Element Output.004", "Degree"), ("Point Count", "For Each Geometry Element Output.004", "Point Count"), ("Segment Attributes Support", "For Each Geometry Element Output.004", "Geometry"), ("Type", "For Each Geometry Element Output.004", "Type"), ("Visual Midpoints", "For Each Geometry Element Output.004", "Visual Midpoints"), )),
            "Compare": ("FunctionNodeCompare", (492.97, -35.91), "Frame", (("A", "Index", "Index"), ("B", "Separate Bundle", "Compact Knot Length"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (752.07, -91.32), "Frame", (("Geometry", "Store Named Attribute.005", "Geometry"), ("Selection", "Compare", "Result"), )),
            "For Each Geometry Element Input.004": ("GeometryNodeForeachGeometryElementInput", (157.39, 64.4), None, (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output.004": ("GeometryNodeForeachGeometryElementOutput", (3157.07, -260.04), None, (("Combs", "Group", "Combs"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle.001", "Degree"), ("Knot Support", "Switch.002", "Output"), ("Mesh", "Store Named Attribute.002", "Geometry"), ("Point Count", "Separate Bundle.001", "Point Count"), ("Type", "Separate Bundle.001", "Segment Type"), ("Visual Midpoints", "Group.001", "Midpoint"), )),
            "Frame": ("NodeFrame", (1369.59, 401.33), None, ()),
            "Frame.001": ("NodeFrame", (902.65, -172.59), "Frame", ()),
            "Group": ("GeometryNodeGroup", (2096.92, -550.43), None, (("Arcs Info", "Group.008", "Arcs Info"), ("CP", "Reroute.004", "Output"), ("Combs Parameters", "Reroute.001", "Output"), ("Meshed Geom", "Group.008", "Meshed"), ("Segment Info", "Group.003", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-345.8, -131.74), None, ()),
            "Group Output": ("NodeGroupOutput", (3801.85, -401.3), None, (("Attributes", "Combine Bundle", "Bundle"), ("Knot Support", "For Each Geometry Element Output.004", "Knot Support"), ("Meshed Wire", "For Each Geometry Element Output.004", "Mesh"), ("Wire Combs", "For Each Geometry Element Output.004", "Combs"), )),
            "Group.001": ("GeometryNodeGroup", (2131.41, -800.17), None, (("Segment", "Group.008", "Meshed"), )),
            "Group.003": ("GeometryNodeGroup", (1106.0, -51.67), None, (("Auto Knot Method", "Reroute.007", "Output"), ("Clamped", "Reroute", "Output"), ("Fallback Resolution", "Reroute.009", "Output"), ("On Closed Wire", "Reroute.006", "Output"), ("Segment CP", "Reroute.013", "Output"), ("Segment Count", "Group Input", "Segment Count"), )),
            "Group.008": ("GeometryNodeGroup", (1549.04, -411.09), None, (("Lines as 2 points", "Reroute.002", "Output"), ("Segment CP", "Reroute.004", "Output"), ("Segment Info", "Group.003", "Segment Info"), )),
            "Index": ("GeometryNodeInputIndex", (273.04, -91.65), "Frame", ()),
            "Points.003": ("GeometryNodePoints", (-71.58, -74.79), None, (("Count", "Group Input", "Segment Count"), )),
            "Reroute": ("NodeReroute", (865.47, -599.78), None, (("Input", "Group Input", "Clamped"), )),
            "Reroute.001": ("NodeReroute", (865.47, -694.71), None, (("Input", "Group Input", "Combs Parameters"), )),
            "Reroute.002": ("NodeReroute", (865.47, -656.74), None, (("Input", "Group Input", "Lines as 2 points"), )),
            "Reroute.003": ("NodeReroute", (1811.24, -702.24), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.004": ("NodeReroute", (1471.98, -639.05), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.005": ("NodeReroute", (233.25, -412.5), "Frame", (("Input", "For Each Geometry Element Input.004", "Index"), )),
            "Reroute.006": ("NodeReroute", (865.47, -618.77), None, (("Input", "Group Input", "Closed Wire"), )),
            "Reroute.007": ("NodeReroute", (865.47, -637.75), None, (("Input", "Group Input", "Auto Knot Method"), )),
            "Reroute.008": ("NodeReroute", (865.47, -675.72), None, (("Input", "Group Input", "Unclamped single segment"), )),
            "Reroute.009": ("NodeReroute", (865.47, -580.8), None, (("Input", "Group Input", "Resolution"), )),
            "Reroute.013": ("NodeReroute", (955.2, -400.08), None, (("Input", "SP - Isolate segment", "Segment"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (544.55, -33.9), None, (("Closed Wire", "Group Input", "Closed Wire"), ("Segment", "For Each Geometry Element Input.004", "Index"), ("Segment Count", "Group Input", "Segment Count"), ("Segment index", "Group Input", "Segment Index"), ("Wire", "Group Input", "Control Geom"), )),
            "Separate Bundle": ("NodeSeparateBundle", (30.05, -314.69), "Frame", (("Bundle", "Group.003", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (2945.2, -147.1), None, (("Bundle", "Group.003", "Segment Info"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (2120.04, -359.98), None, (("Geometry", "Group.008", "Meshed"), ("Value", "Reroute.005", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (245.65, -199.68), "Frame", (("Geometry", "Separate Bundle", "Knot Support"), ("Value", "Separate Bundle", "Unique Knot"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (398.77, -220.95), "Frame", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Value", "Separate Bundle", "Multiplicity"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (552.4, -244.57), "Frame", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Reroute.005", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (29.99, -35.94), "Frame.001", (("False", "Delete Geometry.001", "Geometry"), ("Switch", "Reroute.003", "Output"), ("True", "Store Named Attribute.005", "Geometry"), )),
        }