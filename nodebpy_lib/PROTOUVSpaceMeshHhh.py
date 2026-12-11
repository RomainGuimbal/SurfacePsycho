from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Insetish import Insetish
from nodebpy_lib.PROTOFillContourOLDHhh import PROTOFillContourOLDHhh
from nodebpy_lib.SPMeshContour import SPMeshContour


class PROTOUVSpaceMeshHhh(CustomGeometryGroup):
    _name = "PROTO - UV space mesh hhh"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.proto_uv_space_mesh_005", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        trim_contour = tree.inputs.geometry("Trim Contour")
        res_u = tree.inputs.integer("Res U", 0)
        _fit_uv = tree.inputs.boolean("Fit / UV", False)
        _grid_or_trim = tree.inputs.boolean("Grid or Trim", False)
        uv_mesh = tree.outputs.geometry("UV Mesh")

        reroute = g.Reroute(input=res_u).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(trim_contour, g.Compare.integer.equal(g.MeshIsland().o.island_index, 0))
        curve_to_mesh = (
            SPMeshContour(**{"Contour Control Points": separate_geometry.o.selection}, Resolution=res_u, **{"Auto Close": True}).props(width=302.86)
            >> g.MergeByDistance(distance=0.00001)
            >> g.MeshToCurve()
            >> g.CurveToMesh()
        )
        insetish = Insetish(_named_links=[("Input", curve_to_mesh), ("Input", 0.03)])
        curve_to_mesh_1 = (
            SPMeshContour(**{"Contour Control Points": separate_geometry.o.inverted}, Resolution=res_u, **{"Auto Close": True}).props(width=302.86)
            >> g.MergeByDistance(distance=0.00001)
            >> g.MeshToCurve()
            >> g.CurveToMesh()
        )
        insetish_1 = Insetish(_named_links=[("Input", curve_to_mesh_1), ("Input", -0.03)])
        separate_geometry_1 = g.SeparateGeometry.edge(g.MergeByDistance(geometry=insetish, selection=insetish.o.top, distance=0.02), insetish.o.top)
        separate_geometry_2 = g.SeparateGeometry.edge(g.MergeByDistance(geometry=insetish_1, selection=insetish_1.o.top, distance=0.02), insetish_1.o.top)
        proto_fill_contour_old_hhh = PROTOFillContourOLDHhh(**{"Meshed contour": g.JoinGeometry((separate_geometry_1.o.selection, separate_geometry_2.o.selection)), "Vertices X": reroute, "Vertices Y": reroute, "Patch CP": trim_contour}).props(width=235.8)
        join_geometry = g.JoinGeometry((proto_fill_contour_old_hhh, g.JoinGeometry((insetish, insetish_1)).props(hide=True))).props(hide=True)

        join_geometry >> uv_mesh

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-792.01, -435.94), None, (("A", "Mesh Island", "Island Index"), )),
            "Curve to Mesh.004": ("GeometryNodeCurveToMesh", (506.74, 403.51), None, (("Curve", "Mesh to Curve.004", "Curve"), )),
            "Curve to Mesh.005": ("GeometryNodeCurveToMesh", (622.38, -369.98), None, (("Curve", "Mesh to Curve.005", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-971.97, -78.57), None, ()),
            "Group Output": ("NodeGroupOutput", (2356.24, 19.05), None, (("UV Mesh", "Join Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (-167.42, -232.77), None, (("Contour Control Points", "Separate Geometry.001", "Inverted"), ("Resolution", "Group Input", "Res U"), )),
            "Group.003": ("GeometryNodeGroup", (1703.59, -32.18), None, (("Meshed contour", "Join Geometry.004", "Geometry"), ("Patch CP", "Group Input", "Trim Contour"), ("Vertices X", "Reroute.001", "Output"), ("Vertices Y", "Reroute.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-211.37, 486.78), None, (("Contour Control Points", "Separate Geometry.001", "Selection"), ("Resolution", "Group Input", "Res U"), )),
            "Group.006": ("GeometryNodeGroup", (683.36, 409.47), None, (("Input", "Curve to Mesh.004", "Mesh"), )),
            "Group.007": ("GeometryNodeGroup", (799.0, -364.02), None, (("Input", "Curve to Mesh.005", "Mesh"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2125.48, 26.28), None, (("Geometry", "Group.003", "Filled Contour"), ("Geometry", "Join Geometry.003", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (1178.28, 16.42), None, (("Geometry", "Group.006", "Mesh"), ("Geometry", "Group.007", "Mesh"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (1429.06, -57.81), None, (("Geometry", "Separate Geometry.003", "Selection"), ("Geometry", "Separate Geometry.004", "Selection"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (866.05, 412.64), None, (("Geometry", "Group.006", "Mesh"), ("Selection", "Group.006", "Top"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (981.69, -360.84), None, (("Geometry", "Group.007", "Mesh"), ("Selection", "Group.007", "Top"), )),
            "Merge by Distance.003": ("GeometryNodeMergeByDistance", (167.58, 409.57), None, (("Geometry", "Group.004", "Meshed 2D Contour"), )),
            "Merge by Distance.004": ("GeometryNodeMergeByDistance", (283.22, -363.92), None, (("Geometry", "Group.002", "Meshed 2D Contour"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-972.36, -471.04), None, ()),
            "Mesh to Curve.004": ("GeometryNodeMeshToCurve", (340.7, 409.84), None, (("Mesh", "Merge by Distance.003", "Geometry"), )),
            "Mesh to Curve.005": ("GeometryNodeMeshToCurve", (456.34, -363.65), None, (("Mesh", "Merge by Distance.004", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (1661.63, -197.81), None, (("Input", "Group Input", "Res U"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-607.85, -397.67), None, (("Geometry", "Group Input", "Trim Contour"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (1044.44, 432.45), None, (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Group.006", "Top"), )),
            "Separate Geometry.004": ("GeometryNodeSeparateGeometry", (1160.08, -341.04), None, (("Geometry", "Merge by Distance.001", "Geometry"), ("Selection", "Group.007", "Top"), )),
        }