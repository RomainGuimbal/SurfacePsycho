from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPInterpolateContour import SPInterpolateContour
from nodebpy_lib.SPMeshContour import SPMeshContour
from nodebpy_lib.SPUVSpaceViewer import SPUVSpaceViewer
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom


class SPUVCurveOnSurface(CustomGeometryGroup):
    _name = "SP - UV Curve on Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_curve_on_surface_from_uv", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_surface = tree.inputs.object("Target Surface")
        resolution = tree.inputs.integer("Resolution", 32, min_value=3)
        degree = tree.inputs.integer("Degree", 3, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=target_surface, transform_space="RELATIVE")
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=254.29)
        merge_by_distance = (
            (SPMeshContour(**{"Contour Control Points": g.Reroute(input=geometry).props(width=19.0)}, Resolution=resolution).props(width=302.86) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1))).props(width=140.0)
            >> g.MergeByDistance(distance=0.000001)
        )
        store_named_attribute = (SPEvaluateBezierPatch(**{"Control Grid": sp_rebuild_patch_control_geom, "U Count": sp_rebuild_patch_control_geom.o.u_count, "V Count": sp_rebuild_patch_control_geom.o.v_count, "UV Mesh": merge_by_distance}).props(width=296.45) >> g.StoreNamedAttribute.point.integer(name="Degree", value=degree)).props(width=140.0)
        sp_interpolate_contour = SPInterpolateContour(**{"Contour Control Points": store_named_attribute}, Parametrization="Chord-length").props(width=261.18)
        join_geometry = g.JoinGeometry((sp_interpolate_contour, g.GeometryToInstance(SPUVSpaceViewer(Enable=True).props(width=160.0))))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (1031.82, -405.93), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1967.9, -245.56), None, (("Geometry", "Group.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2480.62, -142.92), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1167.87, 68.31), None, (("Control Grid", "Group.007", "Control Grid"), ("U Count", "Group.007", "U Count"), ("UV Mesh", "Merge by Distance.001", "Geometry"), ("V Count", "Group.007", "V Count"), )),
            "Group.004": ("GeometryNodeGroup", (1792.84, -252.9), None, ()),
            "Group.007": ("GeometryNodeGroup", (61.77, -83.74), None, (("Meshed Patch", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), )),
            "Group.008": ("GeometryNodeGroup", (1840.4, -2.09), None, (("Contour Control Points", "Store Named Attribute.001", "Geometry"), )),
            "Group.013": ("GeometryNodeGroup", (531.62, -158.75), None, (("Contour Control Points", "Reroute", "Output"), ("Resolution", "Group Input", "Resolution"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2283.95, -1.11), None, (("Geometry", "Geometry to Instance", "Instances"), ("Geometry", "Group.008", "Sampled Contour"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (1028.84, -144.37), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-149.67, -79.68), None, (("Object", "Group Input", "Target Surface"), )),
            "Reroute": ("NodeReroute", (470.7, -41.5), None, (("Input", "Group Input", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1578.66, 38.92), None, (("Geometry", "Group.001", "3D Mesh"), ("Value", "Group Input", "Degree"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (869.69, -160.51), None, (("Geometry", "Group.013", "Meshed 2D Contour"), ("Value", "Compare.001", "Result"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (872.65, -439.02), None, ()),
        }