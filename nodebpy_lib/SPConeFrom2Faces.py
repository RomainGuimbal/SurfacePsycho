from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.index_utils.SPSideIndexOfGridContour import SPSideIndexOfGridContour


class SPConeFrom2Faces(CustomGeometryGroup):
    _name = "SP - Cone from 2 Faces"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        boolean = tree.inputs.boolean("Boolean", False)
        cone_cv_s = tree.outputs.geometry("Cone CV's")
        trim_contour = tree.outputs.geometry("Trim Contour ")
        start_angle = tree.outputs.float("Start Angle")
        end_angle = tree.outputs.float("End Angle")

        sp_reorder_grid_index = SPReorderGridIndex(Geometry=geometry, **{"Orientation from Mesh": False}).props(width=200.0)
        reroute = g.Reroute(input=boolean).props(width=9.5)
        reroute_1 = g.Reroute(input=sp_reorder_grid_index.o.v_count).props(width=9.5)
        reroute_2 = g.Reroute(input=sp_reorder_grid_index.o.u_count).props(width=9.5)
        compare = reroute_2 < reroute_1
        sp_side_index_of_grid_contour = SPSideIndexOfGridContour(**{"Vertices U": reroute_2, "Vertices V": reroute_1}).props(width=200.0)
        compare_1 = g.Compare.integer.equal(sp_side_index_of_grid_contour, g.IntegerMath(value=compare, value_001=2))
        separate_geometry = (
            sp_reorder_grid_index
            >> g.SeparateGeometry.edge(selection=(g.EdgeAngle().o.unsigned_angle > 0.0).props(width=122.19, hide=True))
        )
        separate_geometry_1 = g.SeparateGeometry.edge(separate_geometry.o.inverted, g.Compare.integer.equal(sp_side_index_of_grid_contour, compare))
        separate_geometry_2 = g.SeparateGeometry.edge(separate_geometry.o.inverted, compare_1)
        switch = reroute.o.output.switch.geometry(separate_geometry_1.o.selection, separate_geometry_2.o.selection)
        sp_arc_info = SPArcInfo(Geometry=switch)
        separate_matrix = g.SeparateMatrix(sp_arc_info.o.scaled_basis)
        combine_xyz = g.CombineXYZ(x=separate_matrix.o.column_1_row_1, y=separate_matrix.o.column_1_row_2, z=separate_matrix.o.column_1_row_3).props(hide=True)
        switch_1 = reroute.o.output.switch.geometry(separate_geometry_2.o.selection, separate_geometry_1.o.selection)
        sp_arc_info_1 = SPArcInfo(Geometry=switch_1)
        mix = g.Mix.float(0.5, sp_arc_info.o.start_angle, sp_arc_info_1.o.start_angle).props(hide=True)
        reroute_3 = g.Reroute(input=g.Mix.float(0.5, sp_arc_info.o.end_angle, sp_arc_info_1.o.end_angle).props(hide=True).o.result_float).props(width=9.5)
        reroute_4 = g.Reroute(input=mix.o.result_float).props(width=9.5)
        separate_matrix_1 = g.SeparateMatrix(sp_arc_info_1.o.scaled_basis)
        combine_xyz_1 = g.CombineXYZ(x=separate_matrix_1.o.column_1_row_1, y=separate_matrix_1.o.column_1_row_2, z=separate_matrix_1.o.column_1_row_3).props(hide=True)
        (
            SPGridMesh(**{"Min U": reroute_4, "Max U": reroute_3, "Shade Smooth": False})
            >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)
            >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)
            >> trim_contour
        )
        index_switch = g.IndexSwitch.vector(g.Index(), (sp_arc_info.o.center, (sp_arc_info.o.center + combine_xyz).props(hide=True), (sp_arc_info_1.o.center + combine_xyz_1).props(hide=True), sp_arc_info_1.o.center))
        (
            (g.MeshLine.end_points(4, offset=(0.0, 0.0, 0.0)).props(hide=True) >> g.SetPosition(position=index_switch)).props(hide=True)
            >> cone_cv_s
        )
        _viewer = g.Viewer()

        reroute_4 >> start_angle
        reroute_3 >> end_angle

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (526.92, -52.47), None, (("X", "Separate Matrix", "Column 1 Row 1"), ("Y", "Separate Matrix", "Column 1 Row 2"), ("Z", "Separate Matrix", "Column 1 Row 3"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (543.1, 116.75), None, (("X", "Separate Matrix.001", "Column 1 Row 1"), ("Y", "Separate Matrix.001", "Column 1 Row 2"), ("Z", "Separate Matrix.001", "Column 1 Row 3"), )),
            "Compare.007": ("FunctionNodeCompare", (-1049.93, 127.8), None, (("A", "Edge Angle.001", "Unsigned Angle"), )),
            "Compare.008": ("FunctionNodeCompare", (-828.63, -138.53), None, (("A", "Group.011", "Index (Edge Attribute)"), ("B", "Compare.009", "Result"), )),
            "Compare.009": ("FunctionNodeCompare", (-1263.65, -103.38), None, (("A", "Reroute.004", "Output"), ("B", "Reroute.003", "Output"), )),
            "Compare.012": ("FunctionNodeCompare", (-828.47, -293.43), None, (("A", "Group.011", "Index (Edge Attribute)"), ("B", "Integer Math", "Value"), )),
            "Edge Angle.001": ("GeometryNodeInputMeshEdgeAngle", (-1228.39, 157.57), None, ()),
            "Group Input": ("NodeGroupInput", (-1874.0, 145.5), None, ()),
            "Group Output": ("NodeGroupOutput", (1735.14, 45.96), None, (("Cone CV's", "Set Position.001", "Geometry"), ("End Angle", "Reroute", "Output"), ("Start Angle", "Reroute.002", "Output"), ("Trim Contour ", "Store Named Attribute.003", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (-1644.27, 178.21), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group.011": ("GeometryNodeGroup", (-1280.68, 30.56), None, (("Vertices U", "Reroute.004", "Output"), ("Vertices V", "Reroute.003", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (970.74, 270.51), None, (("0", "SP - Grid Mesh.002", "Center"), ("1", "Vector Math.006", "Vector"), ("2", "Vector Math.007", "Vector"), ("3", "SP - Grid Mesh.001", "Center"), ("Index", "Index.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (769.44, 275.6), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1073.78, -326.16), None, (("Value", "Compare.009", "Result"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (979.84, 324.84), None, ()),
            "Mix.001": ("ShaderNodeMix", (176.65, -401.82), None, (("A", "SP - Grid Mesh.002", "Start Angle"), ("B", "SP - Grid Mesh.001", "Start Angle"), )),
            "Mix.002": ("ShaderNodeMix", (172.79, -453.22), None, (("A", "SP - Grid Mesh.002", "End Angle"), ("B", "SP - Grid Mesh.001", "End Angle"), )),
            "Reroute": ("NodeReroute", (616.44, -313.22), None, (("Input", "Mix.002", "Result"), )),
            "Reroute.001": ("NodeReroute", (-398.88, 91.78), None, (("Input", "Group Input", "Boolean"), )),
            "Reroute.002": ("NodeReroute", (620.53, -264.51), None, (("Input", "Mix.001", "Result"), )),
            "Reroute.003": ("NodeReroute", (-1397.17, -37.24), None, (("Input", "Group.010", "V Count"), )),
            "Reroute.004": ("NodeReroute", (-1393.65, -24.28), None, (("Input", "Group.010", "U Count"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (682.2, -178.09), None, (("Max U", "Reroute", "Output"), ("Min U", "Reroute.002", "Output"), )),
            "SP - Grid Mesh.001": ("GeometryNodeGroup", (-110.94, -48.53), None, (("Geometry", "Switch.002", "Output"), )),
            "SP - Grid Mesh.002": ("GeometryNodeGroup", (-95.71, 219.5), None, (("Geometry", "Switch.001", "Output"), )),
            "Separate Geometry.005": ("GeometryNodeSeparateGeometry", (-884.42, 258.46), None, (("Geometry", "Group.010", "Geometry"), ("Selection", "Compare.007", "Result"), )),
            "Separate Geometry.006": ("GeometryNodeSeparateGeometry", (-631.84, 48.81), None, (("Geometry", "Separate Geometry.005", "Inverted"), ("Selection", "Compare.008", "Result"), )),
            "Separate Geometry.009": ("GeometryNodeSeparateGeometry", (-634.06, -185.7), None, (("Geometry", "Separate Geometry.005", "Inverted"), ("Selection", "Compare.012", "Result"), )),
            "Separate Matrix": ("FunctionNodeSeparateMatrix", (360.23, -22.51), None, (("Matrix", "SP - Grid Mesh.001", "Scaled Basis"), )),
            "Separate Matrix.001": ("FunctionNodeSeparateMatrix", (353.46, 135.53), None, (("Matrix", "SP - Grid Mesh.002", "Scaled Basis"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1155.19, 289.89), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (874.07, -183.9), None, (("Geometry", "SP - Grid Mesh", "Mesh"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1071.64, -170.82), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (-326.14, 51.72), None, (("False", "Separate Geometry.006", "Selection"), ("Switch", "Reroute.001", "Output"), ("True", "Separate Geometry.009", "Selection"), )),
            "Switch.002": ("GeometryNodeSwitch", (-324.76, -112.61), None, (("False", "Separate Geometry.009", "Selection"), ("Switch", "Reroute.001", "Output"), ("True", "Separate Geometry.006", "Selection"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (719.93, 151.63), None, (("Vector", "SP - Grid Mesh.002", "Center"), ("Vector#1", "Combine XYZ.002", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (717.2, -14.99), None, (("Vector", "SP - Grid Mesh.001", "Center"), ("Vector#1", "Combine XYZ.001", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (-1402.0, 338.47), None, ()),
        }