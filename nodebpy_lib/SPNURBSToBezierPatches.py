from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPTransferKnot import SPTransferKnot
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPNURBSToBezierPatches(CustomGeometryGroup):
    _name = "SP - NURBS to Bezier Patches"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_nurbs_to_bezier_patches", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        nurbs_patch = tree.inputs.object("NURBS Patch", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=nurbs_patch, transform_space="RELATIVE").props(hide=True)
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=220.0)
        reroute = g.Reroute(input=sp_rebuild_patch_control_geom.o.v_count).props(width=19.0)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(count=reroute, radius=0.0).props(hide=True))
        segment_count = for_each.main_items.integer(name="Segment Count")
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": g.Reroute(input=sp_rebuild_patch_control_geom.o.u_count).props(width=19.0)}, Index=g.Index())
        separate_bundle = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
        grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        degree_v = separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        separate_bundle.items.integer("U Count", structure_type="SINGLE")
        separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        clamped_v = separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        cyclic_v = separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        separate_bundle_1 = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
        grid_1 = separate_bundle_1.items.geometry("Grid", structure_type="SINGLE")
        degree_u = separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
        separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
        separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
        clamped_u = separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
        cyclic_u = separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
        separate_geometry = (
            g.Reroute(input=g.Reroute(input=sp_rebuild_patch_control_geom.o.control_grid).props(width=19.0).o.output).props(width=19.0)
            >> g.SeparateGeometry.point(selection=g.Compare.integer.equal(for_each.index, sp_grid_coordinates.o.index_v))
        )
        store_named_attribute = (SPTransferKnot(Geometry=separate_geometry.o.selection, From=grid_1.output).props(width=214.85) >> g.StoreNamedAttribute.point.integer(name="Degree", value=degree_u.output)).props(width=140.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": store_named_attribute}, Clamped=clamped_u.output, **{"On Closed Wire": cyclic_u.output}).props(width=210.0)
        sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": store_named_attribute, "Segment Info": sp_segment_info}).props(width=331.2)
        domain_size = g.DomainSize(sp_nurbs_segment_to_bezier_segments_intern.o.bezier_chain).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        domain_size >> segment_count.input
        sp_nurbs_segment_to_bezier_segments_intern.o.bezier_chain >> geometry_2.input
        sample_index = (
            for_each.output
            >> g.SampleIndex.point.integer(value=segment_count.output)
        )
        with g.Frame():
            reroute_2 = g.Reroute(input=geometry_2.output).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.boolean(reroute_2, g.NamedAttribute.boolean("Endpoints").o.attribute, g.Index())
            store_named_attribute_1 = ((SPGridMesh(**{"U Count": sample_index, "V Count": reroute_1}).props(width=194.29, hide=True) >> g.SetPosition(position=g.SampleIndex.point.vector(reroute_2, g.Position(), g.Index())) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=sample_index_1)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="Boundaries U", value=g.NamedAttribute.float("Endpoints").o.attribute)).props(width=140.0)
        for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(count=sample_index, radius=0.0).props(hide=True))
        segment_index = for_each_1.main_items.integer(name="Segment Index")
        geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
        compare = g.Compare.integer.equal(for_each_1.index, SPGridCoordinates(**{"U Count": sample_index}, Index=g.Index()).o.index_u)
        store_named_attribute_2 = (SPTransferKnot(Geometry=(store_named_attribute_1 >> g.SeparateGeometry.point(selection=compare)).o.selection, From=grid.output, _named_links=[("Name", "Knot V"), ("Name", "Multiplicity V")]).props(width=214.85) >> g.StoreNamedAttribute.point.integer(name="Degree", value=degree_v.output)).props(width=140.0)
        sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": store_named_attribute_2}, Clamped=clamped_v.output, **{"On Closed Wire": cyclic_v.output}).props(width=210.0)
        sp_nurbs_segment_to_bezier_segments_intern_1 = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": store_named_attribute_2, "Segment Info": sp_segment_info_1}).props(width=331.2)
        domain_size_1 = g.DomainSize(sp_nurbs_segment_to_bezier_segments_intern_1.o.bezier_chain).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        domain_size_1 >> segment_index.input
        sp_nurbs_segment_to_bezier_segments_intern_1.o.bezier_chain >> geometry_3.input
        sample_index_2 = (for_each_1.output >> g.SampleIndex.point.integer(value=segment_index.output)).props(hide=True)
        set_position = (
            g.Grid(vertices_x=sample_index, vertices_y=sample_index_2)
            >> g.SetPosition(position=g.SampleIndex.point.vector(geometry_3.output, g.Position(), g.Index()))
        )
        with g.Frame("Split patches"):
            reroute_3 = g.Reroute(input=geometry_3.output).props(width=19.0)
            with g.Frame():
                sample_index_3 = g.SampleIndex.point.boolean(reroute_3, g.NamedAttribute.boolean("Endpoints").o.attribute, g.Index())
                evaluate_on_domain = sample_index_3.o.value.point.evaluate().edge.evaluate()
            with g.Frame():
                sample_index_4 = g.SampleIndex.point.float(reroute_3, g.NamedAttribute.float("Boundaries U").o.attribute, g.Index())
                evaluate_on_domain_1 = g.EvaluateOnDomain.point.boolean(sample_index_4).o.value.edge.evaluate()
            split_to_instances = (
                set_position
                >> g.SplitEdges(selection=evaluate_on_domain | evaluate_on_domain_1)
                >> g.SetShadeSmooth.face()
                >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
            )
            sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=split_to_instances, Menu="Bezier Surface").props(width=331.2)
        join_geometry = g.JoinGeometry((g.SeparateComponents(geometry).props(width=140.0).o.instances, sp_set_patch_instance_type))
        viewer = g.Viewer()
        viewer.items.integer(degree_v.output, "Degree V")

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1016.9, -120.4), "Frame.003", (("Boolean", "Evaluate on Domain.001", "Value"), ("Boolean#1", "Evaluate on Domain.003", "Value"), )),
            "Compare": ("FunctionNodeCompare", (125.48, 243.73), None, (("A", "For Each Geometry Element Input", "Index"), ("B", "Group.001", "Index V"), )),
            "Compare.001": ("FunctionNodeCompare", (3879.95, -489.84), None, (("A", "For Each Geometry Element Input.001", "Index"), ("B", "Group.004", "Index U"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1857.33, 323.4), None, (("Geometry", "Group.008", "Bezier Chain"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (5720.0, -486.39), None, (("Geometry", "Group.009", "Bezier Chain"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (387.33, -60.4), "Frame.002", (("Value", "Sample Index.011", "Value"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (535.12, -61.07), "Frame.002", (("Value", "Evaluate on Domain", "Value"), )),
            "Evaluate on Domain.002": ("GeometryNodeFieldOnDomain", (405.05, -58.02), "Frame.001", (("Value", "Sample Index.013", "Value"), )),
            "Evaluate on Domain.003": ("GeometryNodeFieldOnDomain", (552.85, -58.7), "Frame.001", (("Value", "Evaluate on Domain.002", "Value"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-67.24, 248.8), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (3659.13, -509.85), None, (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2029.88, 339.23), None, (("Geometry", "Group.008", "Bezier Chain"), ("Segment Count", "Domain Size.001", "Point Count"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (5910.86, -496.85), None, (("Geometry", "Group.009", "Bezier Chain"), ("Segment Index", "Domain Size.002", "Point Count"), )),
            "Frame.001": ("NodeFrame", (208.1, -319.27), "Frame.003", ()),
            "Frame.002": ("NodeFrame", (230.34, -36.04), "Frame.003", ()),
            "Frame.003": ("NodeFrame", (6726.66, -639.08), None, ()),
            "Frame.004": ("NodeFrame", (2684.65, 621.46), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (6679.87, -218.06), None, (("Vertices X", "Sample Index.005", "Value"), ("Vertices Y", "Sample Index.006", "Value"), )),
            "Group": ("GeometryNodeGroup", (545.13, 251.79), None, (("From", "Separate Bundle.003", "Grid"), ("Geometry", "Separate Geometry", "Selection"), )),
            "Group Input": ("NodeGroupInput", (-1123.97, -582.56), None, ()),
            "Group Output": ("NodeGroupOutput", (9096.87, -471.07), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-108.58, 8.43), None, (("Index", "Index", "Index"), ("U Count", "Reroute.014", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (4410.18, -521.61), None, (("From", "Separate Bundle.001", "Grid"), ("Geometry", "Separate Geometry.001", "Selection"), )),
            "Group.004": ("GeometryNodeGroup", (3502.96, -731.27), None, (("Index", "Index.005", "Index"), ("U Count", "Sample Index.005", "Value"), )),
            "Group.008": ("GeometryNodeGroup", (1464.34, 353.34), None, (("NURBS Segment", "Store Named Attribute", "Geometry"), ("Segment Info", "SP - Segment Info.002", "Segment Info"), )),
            "Group.009": ("GeometryNodeGroup", (5324.47, -468.63), None, (("NURBS Segment", "Store Named Attribute.001", "Geometry"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Group.011": ("GeometryNodeGroup", (1573.63, -204.67), "Frame.003", (("Geometry", "Split to Instances", "Instances"), )),
            "Group.013": ("GeometryNodeGroup", (-734.59, -472.07), None, (("Meshed Patch", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), )),
            "Group.014": ("GeometryNodeGroup", (30.28, -79.42), "Frame.004", (("U Count", "Sample Index.005", "Value"), ("V Count", "Reroute", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-110.75, -240.98), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (6481.91, -658.58), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (39.95, -306.29), "Frame.004", ()),
            "Index.005": ("GeometryNodeInputIndex", (3289.06, -923.43), None, ()),
            "Index.006": ("GeometryNodeInputIndex", (32.78, -176.63), "Frame.002", ()),
            "Index.007": ("GeometryNodeInputIndex", (33.12, -186.63), "Frame.001", ()),
            "Index.008": ("GeometryNodeInputIndex", (55.98, -585.53), "Frame.004", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (8709.92, -556.18), None, (("Geometry", "Group.011", "Geometry"), ("Geometry", "Separate Components", "Instances"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (1240.65, -370.75), "Frame.003", ()),
            "Named Attribute.005": ("GeometryNodeInputNamedAttribute", (30.21, -41.57), "Frame.002", ()),
            "Named Attribute.006": ("GeometryNodeInputNamedAttribute", (42.59, -453.89), "Frame.004", ()),
            "Named Attribute.008": ("GeometryNodeInputNamedAttribute", (673.41, -495.95), "Frame.004", ()),
            "Named Attribute.009": ("GeometryNodeInputNamedAttribute", (30.14, -41.73), "Frame.001", ()),
            "Object Info": ("GeometryNodeObjectInfo", (-921.6, -661.24), None, (("Object", "Group Input", "NURBS Patch"), )),
            "Points": ("GeometryNodePoints", (-240.45, 106.55), None, (("Count", "Reroute.008", "Output"), )),
            "Points.001": ("GeometryNodePoints", (3482.78, -608.82), None, (("Count", "Sample Index.005", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (6476.55, -581.69), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (34.59, -229.41), "Frame.004", ()),
            "Reroute": ("NodeReroute", (2184.9, -250.57), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.001": ("NodeReroute", (-86.44, 266.77), None, (("Input", "Group.013", "Control Grid"), )),
            "Reroute.008": ("NodeReroute", (-274.99, -529.04), None, (("Input", "Group.013", "V Count"), )),
            "Reroute.013": ("NodeReroute", (35.21, -318.75), "Frame.003", (("Input", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "Reroute.014": ("NodeReroute", (-277.86, -513.14), None, (("Input", "Group.013", "U Count"), )),
            "Reroute.015": ("NodeReroute", (172.45, -396.47), "Frame.004", (("Input", "For Each Geometry Element Output", "Geometry#1"), )),
            "Reroute.016": ("NodeReroute", (320.03, 256.9), None, (("Input", "Reroute.001", "Output"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (5004.67, -628.77), None, (("Clamped", "Separate Bundle.001", "Clamped V"), ("On Closed Wire", "Separate Bundle.001", "Cyclic V"), ("Segment CP", "Store Named Attribute.001", "Geometry"), )),
            "SP - Segment Info.002": ("GeometryNodeGroup", (1141.55, 174.09), None, (("Clamped", "Separate Bundle.003", "Clamped U"), ("On Closed Wire", "Separate Bundle.003", "Cyclic U"), ("Segment CP", "Store Named Attribute", "Geometry"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (6666.56, -421.77), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Index", "Index.003", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (2233.7, 432.69), None, (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Value", "For Each Geometry Element Output", "Segment Count"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (6127.73, -516.34), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry"), ("Value", "For Each Geometry Element Output.001", "Segment Index"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (286.92, -168.05), "Frame.004", (("Geometry", "Reroute.015", "Output"), ("Index", "Index.004", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (282.43, -373.18), "Frame.004", (("Geometry", "Reroute.015", "Output"), ("Index", "Index.008", "Index"), ("Value", "Named Attribute.006", "Attribute"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (208.29, -50.27), "Frame.002", (("Geometry", "Reroute.013", "Output"), ("Index", "Index.006", "Index"), ("Value", "Named Attribute.005", "Attribute"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (217.86, -49.93), "Frame.001", (("Geometry", "Reroute.013", "Output"), ("Index", "Index.007", "Index"), ("Value", "Named Attribute.009", "Attribute"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (4002.97, -1033.89), None, (("Bundle", "Group.013", "Geom Info"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (257.2, -23.2), None, (("Bundle", "Group.013", "Geom Info"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (8304.79, -418.9), None, (("Geometry", "Group Input", "Geometry"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (357.61, 301.82), None, (("Geometry", "Reroute.016", "Output"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (4104.6, -546.78), None, (("Geometry", "Store Named Attribute.005", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (6858.3, -405.91), None, (("Geometry", "Grid", "Mesh"), ("Position", "Sample Index.004", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (485.26, -61.77), "Frame.004", (("Geometry", "Group.014", "Mesh"), ("Position", "Sample Index.007", "Value"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (1225.6, -205.27), "Frame.003", (("Mesh", "Split Edges", "Mesh"), )),
            "Split Edges": ("GeometryNodeSplitEdges", (1217.54, -89.78), "Frame.003", (("Mesh", "Set Position", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (1405.46, -183.86), "Frame.003", (("Geometry", "Set Shade Smooth", "Mesh"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (855.68, 276.31), None, (("Geometry", "Group", "Geometry"), ("Value", "Separate Bundle.003", "Degree U"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (4740.44, -510.41), None, (("Geometry", "Group.002", "Geometry"), ("Value", "Separate Bundle.001", "Degree V"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (677.78, -182.49), "Frame.004", (("Geometry", "Set Position.001", "Geometry"), ("Value", "Sample Index.010", "Value"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (885.21, -272.47), "Frame.004", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Named Attribute.008", "Attribute"), )),
            "Viewer": ("GeometryNodeViewer", (4300.35, -953.12), None, (("Degree V", "Separate Bundle.001", "Degree V"), )),
        }