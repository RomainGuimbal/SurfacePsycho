from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.utils.attribute_utils.SPSetSegmentType import SPSetSegmentType
from nodebpy_lib.utils.index_utils.SPSideIndexOfGridContour import SPSideIndexOfGridContour


class SPCircleArcExtrusionFrom2Faces(CustomGeometryGroup):
    _name = "SP - Circle Arc Extrusion from 2 Faces"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        output = tree.outputs.geometry("Output")

        with g.Frame("Circle arc extrusion from 2 faces"):
            sp_reorder_grid_index = SPReorderGridIndex(Geometry=geometry).props(width=200.0)
            compare = sp_reorder_grid_index.o.u_count < sp_reorder_grid_index.o.v_count
            sp_side_index_of_grid_contour = SPSideIndexOfGridContour(**{"Vertices U": sp_reorder_grid_index.o.u_count, "Vertices V": sp_reorder_grid_index.o.v_count}).props(width=200.0)
            separate_geometry = (
                sp_reorder_grid_index
                >> g.SeparateGeometry.edge(selection=(g.EdgeAngle().o.unsigned_angle > 0.0).props(width=122.19, hide=True))
            )
            separate_geometry_1 = g.SeparateGeometry.edge(separate_geometry.o.inverted, g.Compare.integer.equal(sp_side_index_of_grid_contour, compare))
            separate_geometry_2 = g.SeparateGeometry.edge(separate_geometry.o.inverted, g.Compare.integer.equal(sp_side_index_of_grid_contour, ~compare))
            curve_to_mesh = (
                g.JoinGeometry((separate_geometry_1.o.selection, separate_geometry_2.o.selection))
                >> g.MergeByDistance()
                >> g.MeshToCurve()
                >> g.ReverseCurve()
                >> g.CurveToMesh()
            )
            (
                SPSetSegmentType(**{"Segment CP": curve_to_mesh}, Type="Circle Arc", **{"Several segments": True}).props(width=200.0)
                >> output
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (486.71, -527.28), "Frame.003", (("Boolean", "Compare.003", "Result"), )),
            "Compare.001": ("FunctionNodeCompare", (514.75, -166.47), "Frame.003", (("A", "Edge Angle", "Unsigned Angle"), )),
            "Compare.002": ("FunctionNodeCompare", (665.91, -275.32), "Frame.003", (("A", "Group.008", "Index (Edge Attribute)"), ("B", "Compare.003", "Result"), )),
            "Compare.003": ("FunctionNodeCompare", (296.66, -415.94), "Frame.003", (("A", "Group.007", "U Count"), ("B", "Group.007", "V Count"), )),
            "Compare.004": ("FunctionNodeCompare", (667.61, -438.41), "Frame.003", (("A", "Group.008", "Index (Edge Attribute)"), ("B", "Boolean Math", "Boolean"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1889.29, -140.65), "Frame.003", (("Curve", "Reverse Curve", "Curve"), )),
            "Edge Angle": ("GeometryNodeInputMeshEdgeAngle", (350.23, -145.42), "Frame.003", ()),
            "Frame.003": ("NodeFrame", (-1041.35, 233.51), None, ()),
            "Group Input": ("NodeGroupInput", (-1241.35, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1329.94, 0.0), None, (("Output", "SP - Set Patch Instance Type.001", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (29.98, -97.99), "Frame.003", (("Geometry", "Group Input", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (374.86, -271.46), "Frame.003", (("Vertices U", "Group.007", "U Count"), ("Vertices V", "Group.007", "V Count"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1160.41, -204.01), "Frame.003", (("Geometry", "Separate Geometry.002", "Selection"), ("Geometry", "Separate Geometry.003", "Selection"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1364.06, -202.38), "Frame.003", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1551.95, -152.84), "Frame.003", (("Mesh", "Merge by Distance", "Geometry"), )),
            "Reverse Curve": ("GeometryNodeReverseCurve", (1720.61, -155.0), "Frame.003", (("Curve", "Mesh to Curve", "Curve"), )),
            "SP - Set Patch Instance Type.001": ("GeometryNodeGroup", (2081.53, -145.14), "Frame.003", (("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (680.25, -35.81), "Frame.003", (("Geometry", "Group.007", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (918.88, -139.07), "Frame.003", (("Geometry", "Separate Geometry.001", "Inverted"), ("Selection", "Compare.002", "Result"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (924.05, -326.5), "Frame.003", (("Geometry", "Separate Geometry.001", "Inverted"), ("Selection", "Compare.004", "Result"), )),
        }