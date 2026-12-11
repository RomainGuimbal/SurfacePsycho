from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFitBezierPatchIntern import SPFitBezierPatchIntern
from nodebpy_lib.SPFitNURBSPatchIntern import SPFitNURBSPatchIntern
from nodebpy_lib.SPFitWire import SPFitWire
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator


class SPFill3DContour(CustomGeometryGroup):
    _name = "SP - Fill 3D Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_fill_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        surface_type = tree.inputs.menu("Surface Type", "Bezier", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        cp_count_u = tree.inputs.integer("CP Count U", 4, min_value=2, max_value=200)
        cp_count_v = tree.inputs.integer("CP Count V", 4, min_value=2, max_value=200)
        segment_samples = tree.inputs.integer("Segment Samples", 16, min_value=1)
        degree_u = tree.inputs.integer("Degree U", 3)
        degree_v = tree.inputs.integer("Degree V", 3)
        geometry_1 = tree.outputs.geometry("Geometry")

        closure_zone = g.ClosureZone()
        closure_zone.inputs.integer("Index")
        segment = closure_zone.inputs.geometry("Segment")
        segment_info = closure_zone.inputs.bundle("Segment Info")
        closure_zone.inputs.integer("Segment Count")
        geometry_2 = closure_zone.outputs.geometry("Geometry")
        index = g.Index()
        reroute = g.Reroute(input=cp_count_u).props(width=19.0)
        reroute_1 = g.Reroute(input=cp_count_v).props(width=19.0)
        (
            SPEvaluateSegment(**{"Segment CP": segment.output, "Segment Info": segment_info.output})
            >> geometry_2.input
        )
        for_each = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.point(geometry, group_id=g.MeshIsland().o.island_index).o.instances)
        geometry_3 = for_each.generated_items.geometry(name="Geometry")
        sp_prepare_wire = SPPrepareWire(Wire=g.RealizeInstances(for_each.input.o.element))
        sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": sp_prepare_wire}, Closure=closure_zone.closure, **{"Fallback Resolution": segment_samples}, Clamped=sp_prepare_wire.o.clamped)
        sp_segment_iterator >> geometry_3.input
        capture = g.CaptureAttribute.point(geometry=geometry_3.output)
        result = capture.items.boolean(g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), "Result")
        capture_1 = g.CaptureAttribute.point(geometry=capture.o.geometry >> g.MergeByDistance(selection=result.output))
        result_1 = capture_1.items.boolean(result.output, "Result")
        mesh_to_curve = capture_1.o.geometry >> g.MeshToCurve()
        separate_geometry = (
            g.FillCurve(curve=mesh_to_curve, mode="N-gons")
            >> g.SetPosition(position=g.SampleIndex.point.vector(mesh_to_curve, g.Position(), index))
            >> g.SeparateGeometry.point(selection=g.NamedAttribute.boolean("Trim Contour").o.attribute)
        )
        with g.Frame("Parametrization"):
            uv_unwrap = g.UVUnwrap(margin=0.0, fill_holes=False)
            reroute_2 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
            attribute_statistic = g.AttributeStatistic.point.vector(reroute_2, attribute=uv_unwrap)
            map_range = uv_unwrap.o.uv.map_range(attribute_statistic.o.min, attribute_statistic.o.max, clamp=False)
            sample_index = g.SampleIndex.point.vector(reroute_2, map_range, g.Index())
        reroute_3 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        sp_fit_bezier_patch_intern = SPFitBezierPatchIntern(Geometry=reroute_3, **{"U Parameter": sample_index.o.value.x, "V Parameter": sample_index.o.value.y}, _named_links=[("Input", reroute), ("Input", reroute_1)]).props(width=270.94)
        sp_fit_nurbs_patch_intern = SPFitNURBSPatchIntern(Samples=reroute_3, **{"U Parameter": sample_index.o.value.x, "V Parameter": sample_index.o.value.y, "Degree U": degree_u, "Degree V": degree_v, "U Count": reroute, "V Count": reroute_1}).props(width=270.94)
        menu_switch = g.MenuSwitch.geometry(surface_type, {"Bezier": sp_fit_bezier_patch_intern, "NURBS": sp_fit_nurbs_patch_intern})
        split_to_instances = (
            (g.CurveToMesh(mesh_to_curve).props(hide=True) >> g.SetPosition(position=sample_index) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.SampleIndex.point.boolean(mesh_to_curve, result_1.output, index))).props(width=140.0)
            >> g.StoreNamedAttribute.point.integer(name="Degree", value=3)
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        for_each_1 = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
        geometry_4 = for_each_1.generated_items.geometry(name="Geometry")
        sp_fit_wire = SPFitWire(**{"Sampled Wire": g.RealizeInstances(for_each_1.input.o.element), "Control Point Count": 16}).props(width=240.0)
        sp_fit_wire >> geometry_4.input
        store_named_attribute = g.StoreNamedAttribute.point.boolean(geometry_4.output, name="Trim Contour", value=True).props(width=140.0)
        (
            SPPassTrough(Geom=g.JoinGeometry((menu_switch, store_named_attribute)), All=geometry).props(width=160.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (275.42, -55.79), "Frame", (("Attribute", "UV Unwrap", "UV"), ("Geometry", "Reroute.004", "Output"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (799.63, -81.82), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Result", "Compare", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1155.91, -71.13), None, (("Geometry", "Merge by Distance", "Geometry"), ("Result", "Capture Attribute", "Result"), )),
            "Closure Input": ("NodeClosureInput", (-373.33, -121.52), None, ()),
            "Closure Output": ("NodeClosureOutput", (0.85, -106.12), None, (("Geometry", "SP - Evaluate Segment.008", "Meshed"), )),
            "Compare": ("FunctionNodeCompare", (633.94, -173.61), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (3055.12, -553.98), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Fill Curve": ("GeometryNodeFillCurve", (1570.37, -182.23), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-348.73, 218.23), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (4298.62, -597.86), None, (("Geometry", "Split to Instances.001", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (411.18, 173.89), None, (("Geometry", "SP - Evaluate Segment.011", "Geometry"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (5001.28, -665.11), None, (("Geometry", "SP - Interpolate Wire.001", "Wire"), )),
            "Frame": ("NodeFrame", (1956.71, -894.26), None, ()),
            "Group Input": ("NodeGroupInput", (-1143.43, -537.85), None, ()),
            "Group Output": ("NodeGroupOutput", (5873.89, -1249.21), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.029": ("GeometryNodeGroup", (3359.59, -1214.09), None, (("Geometry", "Reroute.003", "Output"), ("Input", "Reroute.001", "Output"), ("Input#1", "Reroute.002", "Output"), ("U Parameter", "Separate XYZ", "X"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Group.030": ("GeometryNodeGroup", (3360.68, -1426.55), None, (("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("Samples", "Reroute.003", "Output"), ("U Count", "Reroute.001", "Output"), ("U Parameter", "Separate XYZ", "X"), ("V Count", "Reroute.002", "Output"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Index": ("GeometryNodeInputIndex", (1259.73, -539.79), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (640.68, -307.62), "Frame", ()),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (5407.58, -1231.39), None, (("Geometry", "Menu Switch", "Output"), ("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Map Range": ("ShaderNodeMapRange", (468.67, -59.39), "Frame", (("From Max#1", "Attribute Statistic", "Max"), ("From Min#1", "Attribute Statistic", "Min"), ("Vector", "UV Unwrap", "UV"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (3760.6, -862.93), None, (("Bezier", "Group.029", "Geometry"), ("Menu", "Group Input", "Surface Type"), ("NURBS", "Group.030", "Grid"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (979.21, -65.03), None, (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Capture Attribute", "Result"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-768.51, 86.99), None, ()),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (3878.84, -729.1), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1321.27, -50.83), None, (("Mesh", "Capture Attribute.001", "Geometry"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (1758.19, -552.45), None, ()),
            "Position": ("GeometryNodeInputPosition", (1258.33, -480.85), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (-174.56, 208.07), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (4472.78, -608.02), None, (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute.001": ("NodeReroute", (3052.55, -1447.75), None, (("Input", "Group Input", "CP Count U"), )),
            "Reroute.002": ("NodeReroute", (3045.82, -1468.31), None, (("Input", "Group Input", "CP Count V"), )),
            "Reroute.003": ("NodeReroute", (3270.84, -1109.61), None, (("Input", "Separate Geometry.001", "Inverted"), )),
            "Reroute.004": ("NodeReroute", (227.0, -85.82), "Frame", (("Input", "Separate Geometry.001", "Inverted"), )),
            "SP - Evaluate Segment.008": ("GeometryNodeGroup", (-176.77, -117.84), None, (("Segment CP", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "SP - Evaluate Segment.011": ("GeometryNodeGroup", (225.32, 143.52), None, (("Clamped", "SP - Evaluate Segment.012", "Clamped"), ("Closure", "Closure Output", "Closure"), ("Fallback Resolution", "Group Input", "Segment Samples"), ("Wire Control Geom", "SP - Evaluate Segment.012", "Wire"), )),
            "SP - Evaluate Segment.012": ("GeometryNodeGroup", (-13.62, 250.46), None, (("Wire", "Realize Instances", "Geometry"), )),
            "SP - Interpolate Wire.001": ("GeometryNodeGroup", (4669.77, -661.85), None, (("Sampled Wire", "Realize Instances.001", "Geometry"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (5661.38, -1241.3), None, (("All", "Group Input", "Geometry"), ("Geom", "Join Geometry.001", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1562.79, -348.6), None, (("Geometry", "Mesh to Curve", "Curve"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (657.85, -94.84), "Frame", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.002", "Index"), ("Value", "Map Range", "Vector"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1556.92, -576.24), None, (("Geometry", "Mesh to Curve", "Curve"), ("Index", "Index", "Index"), ("Value", "Capture Attribute.001", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1967.31, -432.68), None, (("Geometry", "Set Position", "Geometry"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (851.09, -302.3), "Frame", (("Vector", "Sample Index.001", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (1741.84, -362.11), None, (("Geometry", "Fill Curve", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (3250.31, -529.83), None, (("Geometry", "Curve to Mesh.001", "Mesh"), ("Position", "Sample Index.001", "Value"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-515.78, 180.83), None, (("Geometry", "Group Input", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Split to Instances.001": ("GeometryNodeSplitToInstances", (4131.57, -635.26), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Group ID", "Mesh Island.001", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3697.72, -596.54), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (3504.03, -596.74), None, (("Geometry", "Set Position.001", "Geometry"), ("Value", "Sample Index.002", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (5202.61, -666.62), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "UV Unwrap": ("GeometryNodeUVUnwrap", (30.23, -204.94), "Frame", ()),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (458.14, -246.52), None, ()),
        }