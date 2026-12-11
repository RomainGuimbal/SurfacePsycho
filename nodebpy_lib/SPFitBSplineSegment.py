from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPLeastSquaresSolveList import SPLeastSquaresSolveList
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPFitBSplineSegment(CustomGeometryGroup):
    _name = "SP - Fit B-spline Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_fit_bspline_segment", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_samples = tree.inputs.geometry("Segment Samples")
        t_k = tree.inputs.float("t_k", 0.0)
        segment_info = tree.inputs.bundle("Segment Info")
        geometry = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=segment_samples).props(width=19.0)
        domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_1 = g.Reroute(input=domain_size.o.point_count).props(label=" t count", width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": g.Reroute(input=reroute_1.o.output).props(width=19.0)}, Index=g.Index()).props(width=183.18)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type")
        separate_bundle.items.integer("Segment Type")
        separate_bundle.items.integer("Point Count")
        degree = separate_bundle.items.integer("Degree")
        resolution = separate_bundle.items.integer("Resolution")
        separate_bundle.items.geometry("Knot Support")
        knot = separate_bundle.items.float("Knot")
        separate_bundle.items.float("Unique Knot")
        separate_bundle.items.integer("Multiplicity")
        separate_bundle.items.integer("Compact Knot Length")
        separate_bundle.items.matrix("Scaled Basis")
        separate_bundle.items.float("Min Parameter")
        max_parameter = separate_bundle.items.float("Max Parameter")
        separate_bundle.items.boolean("Rational")
        separate_bundle.items.boolean("Clamped")
        separate_bundle.items.boolean("Cyclic")
        reroute_5 = g.Reroute(input=knot.output).props(width=19.0)
        reroute_6 = g.Reroute(input=(resolution.output + 1).props(hide=True)).props(label="cp count", width=19.0)
        reroute_7 = g.Reroute(input=degree.output).props(width=19.0)
        with g.Frame():
            store_named_attribute = g.StoreNamedAttribute.point.integer(g.MeshLine(reroute_6).props(hide=True), name="Degree", value=reroute_7).props(width=140.0, hide=True)
        sp_b_spline_basis = SPBSplineBasis(Degree=reroute_7, **{"CP Count": reroute_6, "t Count": reroute_1}, t=t_k, Knot=reroute_5, **{"Max Parameter": max_parameter.output}).props(width=223.94)
        reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        with g.Frame():
            reroute_10 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            integer_math = (reroute_10.o.output * g.Reroute(input=reroute_9.o.output).props(width=19.0)).props(hide=True)
            points = g.Points(integer_math).props(hide=True)
        reroute_11 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        field_to_list = g.FieldToList(count=(reroute_11.o.output * reroute_4).props(width=100.0, hide=True), items={"Output": sp_b_spline_basis})
        sp_least_squares_solve_list = SPLeastSquaresSolveList(n=reroute_11, m=reroute_4, Matrix=field_to_list).props(width=288.92)
        _reroute_12 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_8, "n (col count)": reroute_2}, Matrix=reroute_5)
        (
            SPEvaluateNURBS(**{"Control Geom": reroute, "CP Count": reroute_10, "CP Index": g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="t index", width=19.0), "t Index": g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="CP index", width=19.0), "Parametric Space Geom": store_named_attribute, "Basis support": points}, Basis=sp_least_squares_solve_list.o.matrix_m_l[g.Index()]).props(width=300.27)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1186.86, 198.11), None, (("Geometry", "Reroute.010", "Output"), )),
            "Field to List": ("GeometryNodeFieldToList", (2530.41, -155.53), None, (("Count", "Integer Math.001", "Value"), ("Output", "Group.022", "Matrix (t_count*CP_count)"), )),
            "Frame": ("NodeFrame", (2536.08, 193.55), None, ()),
            "Frame.001": ("NodeFrame", (1650.18, 264.76), None, ()),
            "Get List Item": ("GeometryNodeListGetItem", (3037.53, -20.42), None, (("Index", "Index", "Index"), ("List", "Group.002", "Matrix m*l"), )),
            "Group Input": ("NodeGroupInput", (800.68, 215.66), None, ()),
            "Group Output": ("NodeGroupOutput", (3635.03, 351.26), None, (("Geometry", "Group.010", "Evaluated Geom"), )),
            "Group.002": ("GeometryNodeGroup", (2711.58, -39.68), None, (("Matrix", "Field to List", "Output"), ("m", "Reroute.009", "Output"), ("n", "Reroute.006", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (1639.4, 530.45), None, (("Index", "Index.005", "Index"), ("U Count", "Reroute.012", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (3285.21, 379.92), None, (("Basis", "Get List Item", "Value"), ("Basis support", "Points", "Points"), ("CP Count", "Reroute.001", "Output"), ("CP Index", "Reroute.024", "Output"), ("Control Geom", "Reroute.010", "Output"), ("Parametric Space Geom", "Store Named Attribute", "Geometry"), ("t Index", "Reroute.023", "Output"), )),
            "Group.022": ("GeometryNodeGroup", (2210.03, -89.89), None, (("CP Count", "Reroute.005", "Output"), ("Degree", "Reroute.007", "Output"), ("Knot", "Reroute.003", "Output"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("t", "Group Input", "t_k"), ("t Count", "Reroute.021", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (3030.89, -152.96), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (1414.07, 398.94), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1237.61, 10.72), None, (("Value", "Separate Bundle", "Resolution"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (2509.32, -119.07), None, (("Value", "Reroute.006", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (75.49, -33.98), "Frame", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (30.19, -39.28), "Frame.001", (("Count", "Reroute.005", "Output"), )),
            "Points": ("GeometryNodePoints", (79.71, -83.0), "Frame", (("Count", "Integer Math.003", "Value"), )),
            "Reroute": ("NodeReroute", (36.05, -60.35), "Frame", (("Input", "Reroute.004", "Output"), )),
            "Reroute.001": ("NodeReroute", (35.21, -37.84), "Frame", (("Input", "Reroute.002", "Output"), )),
            "Reroute.002": ("NodeReroute", (2093.82, 136.52), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.003": ("NodeReroute", (1893.42, -223.28), None, (("Input", "Separate Bundle", "Knot"), )),
            "Reroute.004": ("NodeReroute", (2098.07, 112.43), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.005": ("NodeReroute", (1427.88, 49.41), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.006": ("NodeReroute", (2473.96, -0.64), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.007": ("NodeReroute", (1426.92, -103.38), None, (("Input", "Separate Bundle", "Degree"), )),
            "Reroute.008": ("NodeReroute", (1923.68, 71.73), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.009": ("NodeReroute", (2464.32, -24.77), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.010": ("NodeReroute", (1161.65, 215.94), None, (("Input", "Group Input", "Segment Samples"), )),
            "Reroute.011": ("NodeReroute", (1937.01, 47.71), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.012": ("NodeReroute", (1584.86, 297.71), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.013": ("NodeReroute", (1599.78, 291.44), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.021": ("NodeReroute", (1427.99, 73.49), None, (("Input", "Domain Size.001", "Point Count"), )),
            "Reroute.023": ("NodeReroute", (1892.88, 454.43), None, (("Input", "Group.009", "Index V"), )),
            "Reroute.024": ("NodeReroute", (1895.81, 478.72), None, (("Input", "Group.009", "Index U"), )),
            "SP - Matrix viewer": ("GeometryNodeGroup", (2181.26, -357.05), None, (("Matrix", "Reroute.003", "Output"), ("m (row count)", "Reroute.011", "Output"), ("n (col count)", "Reroute.008", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1023.21, 69.53), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (214.77, -51.45), "Frame.001", (("Geometry", "Mesh Line", "Mesh"), ("Value", "Reroute.007", "Output"), )),
        }