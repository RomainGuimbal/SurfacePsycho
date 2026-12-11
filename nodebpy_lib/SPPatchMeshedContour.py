from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPEvaluateNURBSPatch import SPEvaluateNURBSPatch
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPSetSegmentResolution import SPSetSegmentResolution


class SPPatchMeshedContour(CustomGeometryGroup):
    _name = "SP - Patch Meshed Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_patch_meshed_contour", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_patch = tree.inputs.geometry("Meshed Patch")
        resolution = tree.inputs.integer("Resolution", 32, min_value=3)
        segment = tree.inputs.integer("Segment", 5, structure_type="SINGLE", force_non_field=True)
        object_transform = tree.inputs.matrix("Object Transform")
        object_type = tree.inputs.integer("Object Type", 0, min_value=0, max_value=1)
        geom_info = tree.outputs.bundle("Geom Info")
        meshed_uv_segment = tree.outputs.geometry("Meshed UV Segment")
        meshed_3d_segment = tree.outputs.geometry("Meshed 3D Segment")
        knot = tree.outputs.float("Knot", 0.5, min_value=-10_000.0, max_value=10_000.0)
        knot_1 = tree.outputs.float("Knot", 0.5, min_value=-10_000.0, max_value=10_000.0)
        flipped_normals = tree.outputs.boolean("Flipped Normals")
        max_u = tree.outputs.float("Max U")
        max_v = tree.outputs.float("Max V")

        with g.Frame("UV CP"):
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": meshed_patch, "Keep Position Global": True, "Degree Name": "Contour Degree", "IsClamped Name": "IsClamped_trim_contour"}).props(width=316.33)
            compare = g.Compare.integer.equal(g.DomainSize(geometry=sp_rebuild_contour_control_geom, component="INSTANCES").o.instance_count, 0)
            with g.Frame("Natural Boundaries"):
                split_to_instances = (
                    (SPGridMesh(**{"Shade Smooth": False}).props(width=247.33) >> g.MeshToCurve() >> g.CurveToMesh() >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
                    >> g.SplitToInstances.point()
                )
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=compare.o.result.switch.geometry(sp_rebuild_contour_control_geom, split_to_instances), Segment=segment).props(width=316.33)
        with g.Frame("UV Eval"):
            sp_set_segment_resolution = SPSetSegmentResolution(**{"Segment Info": sp_isolate_segment_from_flat_list.o.segment_info}, Resolution=resolution).props(width=180.0)
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_isolate_segment_from_flat_list.o.segment, "Segment Info": sp_set_segment_resolution}).props(width=213.2)
        with g.Frame("3D eval"):
            sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_transform, "Meshed Patch": meshed_patch}).props(width=316.33)
            sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": sp_rebuild_patch_control_geom.o.geom_info}).props(width=222.8)
            separate_bundle = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
            grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
            separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
            v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Space Geometry": sp_evaluate_segment}).props(width=224.88)
            sp_evaluate_nurbs_patch = SPEvaluateNURBSPatch(**{"Geom Info": sp_rebuild_patch_control_geom.o.geom_info, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "UV Mesh": sp_evaluate_segment, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=224.88)
            (
                g.IndexSwitch.geometry(object_type, (None, None, None, None, None, sp_evaluate_bezier_patch_loop, sp_evaluate_nurbs_patch))
                >> meshed_3d_segment
            )

        sp_rebuild_patch_control_geom.o.geom_info >> geom_info
        sp_evaluate_segment >> meshed_uv_segment
        sp_prepare_patch_knots.o.knot_u >> knot
        sp_prepare_patch_knots.o.knot_v >> knot_1
        sp_rebuild_patch_control_geom.o.flipped_normal >> flipped_normals
        sp_prepare_patch_knots.o.max_u >> max_u
        sp_prepare_patch_knots.o.max_v >> max_v

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (717.2, -93.14), "Frame.001", (("A", "Domain Size.002", "Instance Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (452.55, -56.3), "Frame", (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (549.34, -123.55), "Frame.001", (("Geometry", "Group.009", "Prepared Wires"), )),
            "Frame": ("NodeFrame", (30.18, -396.53), "Frame.001", ()),
            "Frame.001": ("NodeFrame", (-879.88, 67.15), None, ()),
            "Frame.003": ("NodeFrame", (366.35, 1093.27), None, ()),
            "Frame.004": ("NodeFrame", (900.0, 116.92), None, ()),
            "Group Input": ("NodeGroupInput", (-1220.6, 293.38), None, ()),
            "Group Output": ("NodeGroupOutput", (2622.51, 207.76), None, (("Flipped Normals", "Group.008", "Flipped Normal"), ("Geom Info", "Group.008", "Geom Info"), ("Knot", "Group.006", "Knot U"), ("Knot#1", "Group.006", "Knot V"), ("Max U", "Group.006", "Max U"), ("Max V", "Group.006", "Max V"), ("Meshed 3D Segment", "Index Switch", "Output"), ("Meshed UV Segment", "Group.011", "Meshed"), )),
            "Group.004": ("GeometryNodeGroup", (30.27, -197.49), "Frame.004", (("Resolution", "Group Input", "Resolution"), ("Segment Info", "Group.014", "Segment Info"), )),
            "Group.006": ("GeometryNodeGroup", (779.35, -325.09), "Frame.003", (("Geom Info", "Group.008", "Geom Info"), )),
            "Group.008": ("GeometryNodeGroup", (30.3, -428.75), "Frame.003", (("Meshed Patch", "Group Input", "Meshed Patch"), ("Object Transform", "Group Input", "Object Transform"), )),
            "Group.009": ("GeometryNodeGroup", (148.15, -191.97), "Frame.001", (("Target meshed Curve", "Group Input", "Meshed Patch"), )),
            "Group.010": ("GeometryNodeGroup", (1176.09, -265.89), "Frame.003", (("Control Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("UV Space Geometry", "Group.011", "Meshed"), ("V Count", "Separate Bundle", "V Count"), )),
            "Group.011": ("GeometryNodeGroup", (271.99, -56.11), "Frame.004", (("Segment CP", "Group.014", "Segment"), ("Segment Info", "Group.004", "Bundle"), )),
            "Group.013": ("GeometryNodeGroup", (30.08, -56.3), "Frame", ()),
            "Group.014": ("GeometryNodeGroup", (1269.27, -56.09), "Frame.001", (("Segment", "Group Input", "Segment"), ("Wires", "Switch", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (1174.59, -499.23), "Frame.003", (("Geom Info", "Group.008", "Geom Info"), ("Knot U", "Group.006", "Knot U"), ("Knot V", "Group.006", "Knot V"), ("Max U", "Group.006", "Max U"), ("Max V", "Group.006", "Max V"), ("UV Mesh", "Group.011", "Meshed"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1510.28, -290.2), "Frame.003", (("5", "Group.010", "Geometry"), ("6", "Group.015", "Geometry"), ("Index", "Group Input", "Object Type"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (292.8, -56.3), "Frame", (("Mesh", "Group.013", "Mesh"), )),
            "Separate Bundle": ("NodeSeparateBundle", (813.24, -36.13), "Frame.003", (("Bundle", "Group.008", "Geom Info"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (764.69, -56.3), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (610.1, -56.3), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Switch": ("GeometryNodeSwitch", (1064.48, -180.85), "Frame.001", (("False", "Group.009", "Prepared Wires"), ("Switch", "Compare.001", "Result"), ("True", "Split to Instances", "Instances"), )),
        }