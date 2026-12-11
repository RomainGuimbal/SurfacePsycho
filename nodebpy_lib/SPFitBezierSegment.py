from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierBasisMatrix import SPBezierBasisMatrix
from nodebpy_lib.SPLeastSquaresSolveList import SPLeastSquaresSolveList
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPFitBezierSegment(CustomGeometryGroup):
    _name = "SP - Fit Bezier Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_fit_bezier_segment", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        use_custom_parameter = tree.inputs.boolean("Use Custom Parameter", False)
        parameter = tree.inputs.float("Parameter", 0.0)
        control_point_count = tree.inputs.integer("Control Point Count", 3, min_value=2, max_value=1000)
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        index = g.Index()
        reroute = g.Reroute(input=control_point_count).props(label="cp count", width=19.0)
        reroute_1 = g.Reroute(input=domain_size.o.point_count).props(label="t count", width=19.0)
        sp_bezier_basis_matrix = SPBezierBasisMatrix(**{"t Count": reroute_1, "CP Count": reroute, "Use Custom Parameter": use_custom_parameter}, Parameter=parameter).props(width=377.83)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_2, "n (col count)": reroute_3}, Matrix=sp_bezier_basis_matrix)
        field_to_list = g.FieldToList(count=(reroute_3.o.output * reroute_2).props(hide=True), items={"Output": sp_bezier_basis_matrix})
        sp_least_squares_solve_list = SPLeastSquaresSolveList(n=reroute_3, m=reroute_2, Matrix=field_to_list).props(width=288.92)
        reroute_4 = g.Reroute(input=g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_6}, Index=index)
        grid = g.Grid(vertices_x=reroute_4, vertices_y=g.Reroute(input=reroute_5.o.output).props(width=19.0)).props(hide=True)
        vector_math = g.SampleIndex.point.vector(geometry, g.Position(), sp_grid_coordinates.o.index_u).o.value * sp_least_squares_solve_list.o.matrix_m_l[g.Index()]
        accumulate_field = vector_math.point.total(g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)).props(hide_outputs=["Leading", "Trailing"])
        sample_index = g.SampleIndex.point.vector(grid, accumulate_field, g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output * index)
        (
            g.MeshLine(g.Reroute(input=control_point_count).props(width=19.0)).props(hide=True)
            >> g.SetPosition(position=sample_index)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (2213.97, 74.64), None, (("Group ID", "Reroute.020", "Output"), ("Value", "Vector Math", "Vector"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-341.71, -171.35), None, (("Geometry", "Group Input", "Geometry"), )),
            "Field to List": ("GeometryNodeFieldToList", (589.41, -324.65), None, (("Count", "Integer Math", "Value"), ("Output", "Group.005", "Value"), )),
            "Get List Item": ("GeometryNodeListGetItem", (1113.8, -263.79), None, (("Index", "Index", "Index"), ("List", "Group.001", "Matrix m*l"), )),
            "Grid.002": ("GeometryNodeMeshGrid", (2187.28, 264.18), None, (("Vertices X", "Reroute.002", "Output"), ("Vertices Y", "Reroute.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-865.43, 70.56), None, ()),
            "Group Output": ("NodeGroupOutput", (3197.91, 106.51), None, (("Geometry", "Set Position", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (787.85, -283.05), None, (("Matrix", "Field to List", "Output"), ("m", "Reroute.008", "Output"), ("n", "Reroute.010", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (699.86, 48.89), None, (("Matrix", "Group.005", "Value"), ("m (row count)", "Reroute.008", "Output"), ("n (col count)", "Reroute.010", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (-33.35, -281.42), None, (("CP Count", "Reroute.003", "Output"), ("Parameter", "Group Input", "Parameter"), ("Use Custom Parameter", "Group Input", "Use Custom Parameter"), ("t Count", "Reroute.009", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1665.42, 40.68), None, (("Index", "Index.006", "Index"), ("U Count", "Reroute", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1107.16, -396.33), None, ()),
            "Index.006": ("GeometryNodeInputIndex", (1390.36, -177.23), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (563.22, -288.19), None, (("Value", "Reroute.010", "Output"), ("Value#1", "Reroute.008", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (2210.27, -87.63), None, (("Value", "Reroute.018", "Output"), ("Value#1", "Index.006", "Index"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (2427.9, 298.01), None, (("Count", "Reroute.024", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (1665.57, 108.97), None, ()),
            "Reroute": ("NodeReroute", (1520.09, -128.3), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.001": ("NodeReroute", (1695.32, 231.9), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.002": ("NodeReroute", (1695.32, 242.45), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.003": ("NodeReroute", (-199.8, -145.32), None, (("Input", "Group Input", "Control Point Count"), )),
            "Reroute.008": ("NodeReroute", (471.44, -181.43), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.009": ("NodeReroute", (-156.69, -164.2), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.010": ("NodeReroute", (539.92, -161.0), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.012": ("NodeReroute", (1127.96, -103.16), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.018": ("NodeReroute", (1614.24, -192.82), None, (("Input", "Reroute", "Output"), )),
            "Reroute.020": ("NodeReroute", (1890.49, -57.0), None, (("Input", "Group.006", "Index V"), )),
            "Reroute.022": ("NodeReroute", (1136.83, -123.22), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.024": ("NodeReroute", (1277.88, 309.26), None, (("Input", "Group Input", "Control Point Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1848.89, 208.67), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Group.006", "Index U"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (2442.7, 225.35), None, (("Geometry", "Grid.002", "Mesh"), ("Index", "Integer Math.002", "Value"), ("Value", "Accumulate Field", "Total"), )),
            "Set Position": ("GeometryNodeSetPosition", (2638.85, 298.69), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Sample Index.002", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (2046.06, 76.67), None, (("Scale", "Get List Item", "Value"), ("Vector", "Sample Index.001", "Value"), )),
        }