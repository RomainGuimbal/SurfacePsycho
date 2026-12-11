from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCopySegment import SPCopySegment
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFitBezierPatchIntern import SPFitBezierPatchIntern
from nodebpy_lib.SPFitNURBSPatchIntern import SPFitNURBSPatchIntern
from nodebpy_lib.SPFitWire import SPFitWire
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPFillPatch(CustomGeometryGroup):
    _name = "SP - Fill Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_fill_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        surface_type = tree.inputs.menu("Surface Type", "Bezier", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        target_1 = tree.inputs.object("Target 1", optional_label=True)
        target_segment_1 = tree.inputs.integer("Target Segment 1", 2)
        target_2 = tree.inputs.object("Target 2", optional_label=True)
        target_segment_2 = tree.inputs.integer("Target Segment 2", 2)
        target_3 = tree.inputs.object("Target 3", optional_label=True)
        target_segment_3 = tree.inputs.integer("Target Segment 3", 2)
        target_4 = tree.inputs.object("Target 4", optional_label=True)
        target_segment_4 = tree.inputs.integer("Target Segment 4", 2)
        cp_count_u = tree.inputs.integer("CP Count U", 4, min_value=2, max_value=200)
        cp_count_v = tree.inputs.integer("CP Count V", 4, min_value=2, max_value=200)
        segment_samples = tree.inputs.integer("Segment Samples", 16, min_value=1)
        degree_u = tree.inputs.integer("Degree U", 3)
        degree_v = tree.inputs.integer("Degree V", 3)
        geometry_1 = tree.outputs.geometry("Geometry")

        index = g.Index()
        with g.Frame("To replace with [Intern] version with degree and +"):
            object_info = g.ObjectInfo(object=target_4, transform_space="RELATIVE").props(hide=True)
            object_info_1 = g.ObjectInfo(object=target_3, transform_space="RELATIVE").props(hide=True)
            object_info_2 = g.ObjectInfo(object=target_2, transform_space="RELATIVE").props(hide=True)
            object_info_3 = g.ObjectInfo(object=target_1, transform_space="RELATIVE").props(hide=True)
            reroute = g.Reroute(input=segment_samples).props(width=19.0)
            sp_copy_segment = SPCopySegment(**{"Target Transform": object_info_1.o.transform, "Meshed Geom": object_info_1.o.geometry}, Auto=False, **{"Target Segment": target_segment_3}).props(width=160.0, warning_propagation="NONE")
            sp_copy_segment_1 = SPCopySegment(**{"Target Transform": object_info.o.transform, "Meshed Geom": object_info.o.geometry}, Auto=False, **{"Target Segment": target_segment_4}).props(width=160.0, warning_propagation="NONE")
            sp_copy_segment_2 = SPCopySegment(**{"Target Transform": object_info_3.o.transform, "Meshed Geom": object_info_3.o.geometry}, Auto=False, **{"Target Segment": target_segment_1}).props(width=160.0, warning_propagation="NONE")
            sp_copy_segment_3 = SPCopySegment(**{"Target Transform": object_info_2.o.transform, "Meshed Geom": object_info_2.o.geometry}, Auto=False, **{"Target Segment": target_segment_2}).props(width=160.0, warning_propagation="NONE")
            sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_copy_segment.o.segment_cp, "Fallback Resolution": reroute})
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_copy_segment.o.segment_cp, "Segment Info": sp_segment_info})
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": sp_copy_segment_3.o.segment_cp, "Fallback Resolution": reroute})
            sp_evaluate_segment_1 = SPEvaluateSegment(**{"Segment CP": sp_copy_segment_3.o.segment_cp, "Segment Info": sp_segment_info_1})
            sp_segment_info_2 = SPSegmentInfo(**{"Segment CP": sp_copy_segment_2.o.segment_cp, "Fallback Resolution": reroute})
            sp_evaluate_segment_2 = SPEvaluateSegment(**{"Segment CP": sp_copy_segment_2.o.segment_cp, "Segment Info": sp_segment_info_2})
            sp_segment_info_3 = SPSegmentInfo(**{"Segment CP": sp_copy_segment_1.o.segment_cp, "Fallback Resolution": reroute})
            sp_evaluate_segment_3 = SPEvaluateSegment(**{"Segment CP": sp_copy_segment_1.o.segment_cp, "Segment Info": sp_segment_info_3})
        reroute_1 = g.Reroute(input=cp_count_u).props(width=19.0)
        reroute_2 = g.Reroute(input=cp_count_v).props(width=19.0)
        join_geometry = g.JoinGeometry((sp_evaluate_segment_2, sp_evaluate_segment_1, sp_evaluate_segment, sp_evaluate_segment_3))
        _transform_geometry = g.TransformGeometry(geometry=object_info_2.o.geometry.bundle().get.bundle("grid_info").get.geometry("Grid"), transform=object_info_2.o.transform, mode="Matrix")
        capture = g.CaptureAttribute.point(geometry=join_geometry)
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
            reroute_3 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
            attribute_statistic = g.AttributeStatistic.point.vector(reroute_3, attribute=uv_unwrap)
            map_range = uv_unwrap.o.uv.map_range(attribute_statistic.o.min, attribute_statistic.o.max, clamp=False)
            sample_index = g.SampleIndex.point.vector(reroute_3, map_range, g.Index())
        reroute_4 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        sp_fit_bezier_patch_intern = SPFitBezierPatchIntern(Geometry=reroute_4, **{"U Parameter": sample_index.o.value.x, "V Parameter": sample_index.o.value.y}, _named_links=[("Input", reroute_1), ("Input", reroute_2)]).props(width=270.94)
        sp_fit_nurbs_patch_intern = SPFitNURBSPatchIntern(Samples=reroute_4, **{"U Parameter": sample_index.o.value.x, "V Parameter": sample_index.o.value.y, "Degree U": degree_u, "Degree V": degree_v, "U Count": reroute_1, "V Count": reroute_2}).props(width=270.94)
        menu_switch = g.MenuSwitch.geometry(surface_type, {"Bezier": sp_fit_bezier_patch_intern, "NURBS": sp_fit_nurbs_patch_intern})
        store_named_attribute = (
            (g.CurveToMesh(mesh_to_curve).props(hide=True) >> g.SetPosition(position=sample_index) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.SampleIndex.point.boolean(mesh_to_curve, result_1.output, index))).props(width=140.0)
            >> g.StoreNamedAttribute.point.integer(name="Degree", value=3)
        )
        store_named_attribute_1 = (SPFitWire(**{"Sampled Wire": store_named_attribute, "Control Point Count": 16}).props(width=240.0) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
        (
            SPPassTrough(Geom=g.JoinGeometry((menu_switch, store_named_attribute_1)), All=geometry).props(width=160.0)
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(reroute_4, "Inverted")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (275.42, -55.79), "Frame", (("Attribute", "UV Unwrap", "UV"), ("Geometry", "Reroute.004", "Output"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (799.63, -81.82), None, (("Geometry", "Join Geometry", "Geometry"), ("Result", "Compare", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1155.91, -71.13), None, (("Geometry", "Merge by Distance", "Geometry"), ("Result", "Capture Attribute", "Result"), )),
            "Compare": ("FunctionNodeCompare", (633.94, -173.61), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (3055.12, -553.98), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Fill Curve": ("GeometryNodeFillCurve", (1520.29, -169.11), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Frame": ("NodeFrame", (1956.71, -894.26), None, ()),
            "Frame.001": ("NodeFrame", (-473.29, 864.45), None, ()),
            "Get Bundle Item": ("NodeGetBundleItem", (967.11, 496.96), None, (("Bundle", "Get Bundle Item.001", "Item"), )),
            "Get Bundle Item.001": ("NodeGetBundleItem", (780.09, 513.74), None, (("Bundle", "Get Geometry Bundle", "Bundle"), )),
            "Get Geometry Bundle": ("GeometryNodeGetGeometryBundle", (578.59, 498.75), None, (("Geometry", "Object Info.002", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-930.46, -537.85), None, ()),
            "Group Output": ("NodeGroupOutput", (5099.73, -920.24), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.029": ("GeometryNodeGroup", (3359.59, -1214.09), None, (("Geometry", "Reroute.003", "Output"), ("Input", "Reroute.001", "Output"), ("Input#1", "Reroute.002", "Output"), ("U Parameter", "Separate XYZ", "X"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Group.030": ("GeometryNodeGroup", (3360.68, -1426.55), None, (("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("Samples", "Reroute.003", "Output"), ("U Count", "Reroute.001", "Output"), ("U Parameter", "Separate XYZ", "X"), ("V Count", "Reroute.002", "Output"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Index": ("GeometryNodeInputIndex", (1209.65, -526.68), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (640.68, -307.62), "Frame", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (467.96, 94.3), None, (("Geometry", "SP - Evaluate Segment", "Meshed"), ("Geometry", "SP - Evaluate Segment.001", "Meshed"), ("Geometry", "SP - Evaluate Segment.002", "Meshed"), ("Geometry", "SP - Evaluate Segment.003", "Meshed"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (4633.42, -902.42), None, (("Geometry", "Menu Switch", "Output"), ("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Map Range": ("ShaderNodeMapRange", (468.67, -59.39), "Frame", (("From Max#1", "Attribute Statistic", "Max"), ("From Min#1", "Attribute Statistic", "Min"), ("Vector", "UV Unwrap", "UV"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (3760.6, -862.93), None, (("Bezier", "Group.029", "Geometry"), ("Menu", "Group Input", "Surface Type"), ("NURBS", "Group.030", "Grid"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (979.21, -65.03), None, (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Capture Attribute", "Result"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1321.27, -50.83), None, (("Mesh", "Capture Attribute.001", "Geometry"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (1708.11, -539.34), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (30.15, -1132.58), "Frame.001", (("Object", "Group Input", "Target 4"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (49.97, -750.77), "Frame.001", (("Object", "Group Input", "Target 3"), )),
            "Object Info.002": ("GeometryNodeObjectInfo", (49.97, -464.55), "Frame.001", (("Object", "Group Input", "Target 2"), )),
            "Object Info.003": ("GeometryNodeObjectInfo", (49.97, -179.52), "Frame.001", (("Object", "Group Input", "Target 1"), )),
            "Position": ("GeometryNodeInputPosition", (1208.25, -467.73), None, ()),
            "Reroute": ("NodeReroute", (379.85, -1305.91), "Frame.001", (("Input", "Group Input", "Segment Samples"), )),
            "Reroute.001": ("NodeReroute", (3052.55, -1447.75), None, (("Input", "Group Input", "CP Count U"), )),
            "Reroute.002": ("NodeReroute", (3045.82, -1468.31), None, (("Input", "Group Input", "CP Count V"), )),
            "Reroute.003": ("NodeReroute", (3270.84, -1109.61), None, (("Input", "Separate Geometry.001", "Inverted"), )),
            "Reroute.004": ("NodeReroute", (227.0, -85.82), "Frame", (("Input", "Separate Geometry.001", "Inverted"), )),
            "SP - Copy Segment.002": ("GeometryNodeGroup", (213.97, -730.89), "Frame.001", (("Meshed Geom", "Object Info.001", "Geometry"), ("Target Segment", "Group Input", "Target Segment 3"), ("Target Transform", "Object Info.001", "Transform"), )),
            "SP - Copy Segment.003": ("GeometryNodeGroup", (213.97, -1013.89), "Frame.001", (("Meshed Geom", "Object Info", "Geometry"), ("Target Segment", "Group Input", "Target Segment 4"), ("Target Transform", "Object Info", "Transform"), )),
            "SP - Copy Segment.004": ("GeometryNodeGroup", (213.97, -164.89), "Frame.001", (("Meshed Geom", "Object Info.003", "Geometry"), ("Target Segment", "Group Input", "Target Segment 1"), ("Target Transform", "Object Info.003", "Transform"), )),
            "SP - Copy Segment.005": ("GeometryNodeGroup", (213.97, -447.89), "Frame.001", (("Meshed Geom", "Object Info.002", "Geometry"), ("Target Segment", "Group Input", "Target Segment 2"), ("Target Transform", "Object Info.002", "Transform"), )),
            "SP - Evaluate Segment": ("GeometryNodeGroup", (631.13, -55.99), "Frame.001", (("Segment CP", "SP - Copy Segment.004", "Segment CP"), ("Segment Info", "SP - Evaluate Segment.006", "Segment Info"), )),
            "SP - Evaluate Segment.001": ("GeometryNodeGroup", (631.13, -380.06), "Frame.001", (("Segment CP", "SP - Copy Segment.005", "Segment CP"), ("Segment Info", "SP - Evaluate Segment.005", "Segment Info"), )),
            "SP - Evaluate Segment.002": ("GeometryNodeGroup", (631.13, -697.01), "Frame.001", (("Segment CP", "SP - Copy Segment.002", "Segment CP"), ("Segment Info", "SP - Evaluate Segment.004", "Segment Info"), )),
            "SP - Evaluate Segment.003": ("GeometryNodeGroup", (631.13, -1013.96), "Frame.001", (("Segment CP", "SP - Copy Segment.003", "Segment CP"), ("Segment Info", "SP - Evaluate Segment.007", "Segment Info"), )),
            "SP - Evaluate Segment.004": ("GeometryNodeGroup", (446.79, -816.49), "Frame.001", (("Fallback Resolution", "Reroute", "Output"), ("Segment CP", "SP - Copy Segment.002", "Segment CP"), )),
            "SP - Evaluate Segment.005": ("GeometryNodeGroup", (446.79, -499.83), "Frame.001", (("Fallback Resolution", "Reroute", "Output"), ("Segment CP", "SP - Copy Segment.005", "Segment CP"), )),
            "SP - Evaluate Segment.006": ("GeometryNodeGroup", (446.79, -176.51), "Frame.001", (("Fallback Resolution", "Reroute", "Output"), ("Segment CP", "SP - Copy Segment.004", "Segment CP"), )),
            "SP - Evaluate Segment.007": ("GeometryNodeGroup", (446.79, -1133.15), "Frame.001", (("Fallback Resolution", "Reroute", "Output"), ("Segment CP", "SP - Copy Segment.003", "Segment CP"), )),
            "SP - Interpolate Wire.001": ("GeometryNodeGroup", (3884.98, -617.59), None, (("Sampled Wire", "Store Named Attribute", "Geometry"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (4887.22, -912.33), None, (("All", "Group Input", "Geometry"), ("Geom", "Join Geometry.001", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1512.72, -335.48), None, (("Geometry", "Mesh to Curve", "Curve"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (657.85, -94.84), "Frame", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.002", "Index"), ("Value", "Map Range", "Vector"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1506.84, -563.12), None, (("Geometry", "Mesh to Curve", "Curve"), ("Index", "Index", "Index"), ("Value", "Capture Attribute.001", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1917.23, -419.56), None, (("Geometry", "Set Position", "Geometry"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (851.09, -302.3), "Frame", (("Vector", "Sample Index.001", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (1691.76, -348.99), None, (("Geometry", "Fill Curve", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (3250.31, -529.83), None, (("Geometry", "Curve to Mesh.001", "Mesh"), ("Position", "Sample Index.001", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3697.72, -596.54), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (3504.03, -596.74), None, (("Geometry", "Set Position.001", "Geometry"), ("Value", "Sample Index.002", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (4180.62, -648.53), None, (("Geometry", "SP - Interpolate Wire.001", "Wire"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1188.57, 338.19), None, (("Geometry", "Get Bundle Item", "Item"), ("Transform", "Object Info.002", "Transform"), )),
            "UV Unwrap": ("GeometryNodeUVUnwrap", (30.23, -204.94), "Frame", ()),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (458.14, -246.52), None, ()),
            "Viewer": ("GeometryNodeViewer", (3651.77, -1108.65), None, (("Inverted", "Reroute.003", "Output"), )),
        }