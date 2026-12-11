from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFundamentalFormsFromDerivatives import SPFundamentalFormsFromDerivatives
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPNaturalBoundaryUVSegment import SPNaturalBoundaryUVSegment
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPHasTrimFromMeshed import SPHasTrimFromMeshed


class SPPatchNormalToSide(CustomGeometryGroup):
    _name = "SP - Patch Normal to Side"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.proto_002", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", optional_label=True)
        target_segment = tree.inputs.integer("Target Segment", 0, structure_type="SINGLE", force_non_field=True)
        offset_scale = tree.inputs.float("Offset Scale", 1.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_natural_boundary_uv_segment = SPNaturalBoundaryUVSegment(Segment=target_segment).props(width=281.13)
        with g.Frame():
            curve_to_mesh = (
                sp_natural_boundary_uv_segment
                >> g.MeshToCurve()
                >> g.ResampleCurve(count=16)
                >> g.CurveToMesh()
            )
        object_info = g.ObjectInfo(object=target, transform_space="RELATIVE")
        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry, "Keep Position Global": True, "Degree Name": "Contour Degree", "IsClamped Name": "IsClamped_trim_contour"}).props(width=277.58)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=target_segment).props(width=295.0)
        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_isolate_segment_from_flat_list.o.segment, "Segment Info": sp_isolate_segment_from_flat_list.o.segment_info}).props(width=206.24)
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=315.0)
        switch = SPHasTrimFromMeshed(**{"Meshed Geom": object_info.o.geometry}).props(width=234.75).o.has_trim.switch.geometry(curve_to_mesh, sp_evaluate_segment)
        reroute = g.Reroute(input=switch).props(width=19.0)
        sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": sp_rebuild_patch_control_geom, "U Count": sp_rebuild_patch_control_geom.o.u_count, "V Count": sp_rebuild_patch_control_geom.o.v_count, "UV Space Geometry": reroute}).props(width=224.88)
        domain_size = g.DomainSize(sp_evaluate_bezier_patch_loop)
        sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": sp_rebuild_patch_control_geom, "U Count": sp_rebuild_patch_control_geom.o.u_count, "V Count": sp_rebuild_patch_control_geom.o.v_count, "UV Mesh": reroute}).props(width=244.78)
        sp_fundamental_forms_from_derivatives = SPFundamentalFormsFromDerivatives(Su=sp_bezier_patch_derivatives.o.su, Suu=sp_bezier_patch_derivatives.o.suu, Suv=sp_bezier_patch_derivatives.o.suv, Svv=sp_bezier_patch_derivatives.o.svv, Sv=sp_bezier_patch_derivatives.o.sv, **{"Flipped Normal": sp_rebuild_patch_control_geom.o.flipped_normal}).props(width=280.0)
        extrude_mesh = g.ExtrudeMesh.vertices(sp_evaluate_bezier_patch_loop, offset=sp_fundamental_forms_from_derivatives.o.normal, offset_scale=offset_scale)
        set_position = (
            SPGridMesh(**{"U Count": domain_size.o.point_count}).props(width=224.88)
            >> g.SetPosition(position=g.SampleIndex.point.vector(extrude_mesh, g.Position(), g.Index()))
        )
        (
            SPInterpolateBezierPatchUniform(Geometry=set_position, **{"U Count": domain_size.o.point_count, "V Count": 2}).props(width=224.88)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (342.65, -29.92), "Frame", (("Curve", "Resample Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1891.46, -102.9), None, (("Geometry", "Group.009", "Geometry"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (2184.48, -374.69), None, (("Mesh", "Group.009", "Geometry"), ("Offset", "Group.017", "Normal"), ("Offset Scale", "Group Input", "Offset Scale"), )),
            "Frame": ("NodeFrame", (446.29, -108.0), None, ()),
            "Group": ("GeometryNodeGroup", (117.29, -192.87), None, (("Segment", "Group Input", "Target Segment"), )),
            "Group Input": ("NodeGroupInput", (-459.32, -241.17), None, ()),
            "Group Output": ("NodeGroupOutput", (3379.86, -269.64), None, (("Geometry", "Group.012", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (121.02, -21.76), None, (("Meshed Geom", "Object Info", "Geometry"), )),
            "Group.009": ("GeometryNodeGroup", (1503.53, -192.26), None, (("Control Grid", "SP - Rebuild Patch Control Geom", "Control Grid"), ("U Count", "SP - Rebuild Patch Control Geom", "U Count"), ("UV Space Geometry", "Reroute", "Output"), ("V Count", "SP - Rebuild Patch Control Geom", "V Count"), )),
            "Group.010": ("GeometryNodeGroup", (128.39, -758.85), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.011": ("GeometryNodeGroup", (2144.47, -94.22), None, (("U Count", "Domain Size", "Point Count"), )),
            "Group.012": ("GeometryNodeGroup", (3069.53, -234.2), None, (("Geometry", "Set Position", "Geometry"), ("U Count", "Domain Size", "Point Count"), )),
            "Group.015": ("GeometryNodeGroup", (1529.85, -650.42), None, (("Control Geom", "SP - Rebuild Patch Control Geom", "Control Grid"), ("U Count", "SP - Rebuild Patch Control Geom", "U Count"), ("UV Mesh", "Reroute", "Output"), ("V Count", "SP - Rebuild Patch Control Geom", "V Count"), )),
            "Group.017": ("GeometryNodeGroup", (1828.67, -587.14), None, (("Flipped Normal", "SP - Rebuild Patch Control Geom", "Flipped Normal"), ("Su", "Group.015", "Su"), ("Suu", "Group.015", "Suu"), ("Suv", "Group.015", "Suv"), ("Sv", "Group.015", "Sv"), ("Svv", "Group.015", "Svv"), )),
            "Index": ("GeometryNodeInputIndex", (2348.1, -587.48), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (30.27, -37.26), "Frame", (("Mesh", "Group", "Segment"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-181.22, -39.92), None, (("Object", "Group Input", "Target"), )),
            "Position": ("GeometryNodeInputPosition", (2350.45, -524.65), None, ()),
            "Reroute": ("NodeReroute", (1435.58, -602.93), None, (("Input", "Switch", "Output"), )),
            "Resample Curve": ("GeometryNodeResampleCurve", (187.67, -36.02), "Frame", (("Curve", "Mesh to Curve", "Curve"), )),
            "SP - Isolate Segment from Flat List.001": ("GeometryNodeGroup", (796.02, -728.17), None, (("Segment CP", "SP - Rebuild Contour Control Geom.002", "Segment"), ("Segment Info", "SP - Rebuild Contour Control Geom.002", "Segment Info"), )),
            "SP - Rebuild Contour Control Geom.002": ("GeometryNodeGroup", (476.64, -732.43), None, (("Segment", "Group Input", "Target Segment"), ("Wires", "Group.010", "Prepared Wires"), )),
            "SP - Rebuild Patch Control Geom": ("GeometryNodeGroup", (127.39, -338.72), None, (("Meshed Patch", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2546.9, -410.19), None, (("Geometry", "Extrude Mesh.001", "Mesh"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (2856.79, -255.36), None, (("Geometry", "Group.011", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (1195.5, -503.53), None, (("False", "Curve to Mesh", "Mesh"), ("Switch", "Group.002", "Has Trim"), ("True", "SP - Isolate Segment from Flat List.001", "Meshed"), )),
        }