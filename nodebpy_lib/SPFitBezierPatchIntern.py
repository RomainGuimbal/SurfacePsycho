from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLeastSquaresSolveList import SPLeastSquaresSolveList
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.math_utils.SPBinomialCoefficient import SPBinomialCoefficient
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPFitBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Fit Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_fit_bezier_patch_intern_", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        u_parameter = tree.inputs.float("U Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        v_parameter = tree.inputs.float("V Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        input = tree.inputs.integer("Input", 0, structure_type="SINGLE", force_non_field=True)
        input_1 = tree.inputs.integer("Input", 0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=input_1).props(label="V Count", width=19.0)
        integer_math = (reroute.o.output - 1).props(hide=True)
        reroute_1 = g.Reroute(input=input).props(label="U Count", width=19.0)
        integer_math_1 = (reroute_1.o.output - 1).props(hide=True)
        reroute_2 = g.Reroute(input=(reroute_1.o.output * reroute).props(hide=True)).props(label="CP Count", width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_2})
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="t index", width=19.0)
        reroute_6 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        with g.Frame():
            reroute_7 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_6.o.output // reroute_1).props(label="CP", width=19.0)
            sp_binomial_coefficient = SPBinomialCoefficient(n=g.Reroute(input=reroute_7.o.output).props(width=19.0), k=g.Reroute(input=reroute_8.o.output).props(width=19.0))
            reroute_9 = g.Reroute(input=v_parameter.point.at(reroute_5).props(label="u")).props(width=19.0)
            math_1 = ((1.0 - reroute_9).props(label="1-", hide=True) ** (reroute_7.o.output - reroute_8).props(hide=True)).props(hide=True)
            math_2 = (sp_binomial_coefficient.o.output * (math_1 * (reroute_9.o.output ** reroute_8).props(hide=True)).props(hide=True)).props(hide=True)
        with g.Frame():
            reroute_10 = g.Reroute(input=integer_math_1).props(width=19.0)
            reroute_11 = g.Reroute(input=g.Reroute(input=reroute_6.o.output % reroute_1).props(label="CP", width=19.0).o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=u_parameter.point.at(reroute_5).props(label="v")).props(width=19.0)
            math_3 = ((1.0 - reroute_12).props(label="1-", hide=True) ** (reroute_10.o.output - reroute_11).props(hide=True)).props(hide=True)
            math_4 = (SPBinomialCoefficient(n=reroute_10, k=reroute_11).o.output * (math_3 * (reroute_12.o.output ** reroute_11).props(hide=True)).props(hide=True)).props(hide=True)
        reroute_13 = g.Reroute(input=g.DomainSize(geometry).props(hide=True).o.point_count).props(label="t count", width=19.0)
        reroute_14 = g.Reroute(input=g.Reroute(input=reroute_13.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=g.Grid(vertices_x=reroute_3, vertices_y=reroute_14).props(hide=True).o.mesh).props(width=19.0)
        math_5 = (math_4 * math_2).props(hide=True)
        reroute_16 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=g.Reroute(input=reroute_4.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            _reroute_20 = g.Reroute().props(label="CP 1,0", width=19.0)
            _reroute_21 = g.Reroute().props(label="CP 1,1", width=19.0)
            _reroute_22 = g.Reroute().props(label="CP 1,2", width=19.0)
            _reroute_23 = g.Reroute().props(label="CP 2,0", width=19.0)
            _reroute_24 = g.Reroute().props(label="t0", width=19.0)
            _reroute_25 = g.Reroute().props(label="t1", width=19.0)
            _reroute_26 = g.Reroute().props(label="t2", width=19.0)
            _reroute_27 = g.Reroute().props(label="CP 2,1", width=19.0)
            _reroute_28 = g.Reroute().props(label="CP 2,2", width=19.0)
        field_to_list = g.FieldToList(count=reroute_19.o.output * reroute_18, items={"Matrix": g.SampleIndex.point.float(reroute_15, math_5, g.Index())})
        sp_least_squares_solve_list = SPLeastSquaresSolveList(n=reroute_19, m=reroute_18, Matrix=field_to_list).props(width=368.34)
        get_list_item = sp_least_squares_solve_list.o.matrix_m_l[g.Index()]
        with g.Frame():
            reroute_29 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
            sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": reroute_29})
            sample_index = (
                g.Reroute(input=geometry).props(width=19.0)
                >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates_1.o.index_u)
            )
            accumulate_field = (sample_index.o.value * get_list_item).props(hide=True).point.total(sp_grid_coordinates_1.o.index_v).props(hide_outputs=["Leading", "Trailing"])
            sample_index_1 = (
                g.Reroute(input=g.Reroute(input=reroute_15.o.output).props(width=19.0).o.output).props(width=19.0)
                >> g.SampleIndex.point.vector(value=accumulate_field, index=(g.Index().props(hide=True).o.index * reroute_29).props(hide=True))
            )
            (
                g.Grid(vertices_x=g.Reroute(input=input_1).props(label="V Count", width=19.0), vertices_y=g.Reroute(input=input).props(label="U Count", width=19.0))
                >> g.SetShadeSmooth.face()
                >> g.SetPosition(position=sample_index_1)
                >> geometry_1
            )
        _transform_geometry = (SPMatrixViewer(**{"m (row count)": reroute_16, "n (col count)": reroute_4}, Matrix=math_5) >> g.TransformGeometry(scale=(0.1, 0.1, 0.1))).props(width=140.0)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (739.18, -324.66), "Frame.007", (("Group ID", "Group.004", "Index V"), ("Value", "Vector Math", "Vector"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-2634.62, -217.84), None, (("Geometry", "Group Input", "Geometry"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (30.16, -84.68), "Frame.001", (("Index", "Reroute.015", "Output"), ("Value", "Group Input", "V Parameter"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (30.42, -97.48), "Frame", (("Index", "Reroute.015", "Output"), ("Value", "Group Input", "U Parameter"), )),
            "Field to List": ("GeometryNodeFieldToList", (270.92, -543.27), None, (("Count", "Integer Math", "Value"), ("Matrix", "Sample Index", "Value"), )),
            "Frame": ("NodeFrame", (-1993.76, 112.24), None, ()),
            "Frame.001": ("NodeFrame", (-2021.82, -464.29), None, ()),
            "Frame.005": ("NodeFrame", (-2737.23, -735.16), None, ()),
            "Frame.007": ("NodeFrame", (848.65, 339.88), None, ()),
            "Get List Item": ("GeometryNodeListGetItem", (919.56, -445.88), None, (("Index", "Index.001", "Index"), ("List", "Group.007", "Matrix m*l"), )),
            "Grid": ("GeometryNodeMeshGrid", (-1493.01, -307.31), None, (("Vertices X", "Reroute.006", "Output"), ("Vertices Y", "Reroute.004", "Output"), )),
            "Grid.001": ("GeometryNodeMeshGrid", (804.07, -30.03), "Frame.007", (("Vertices X", "Reroute.018", "Output"), ("Vertices Y", "Reroute.020", "Output"), )),
            "Group": ("GeometryNodeGroup", (-2311.65, -439.27), None, (("U Count", "Reroute.023", "Output"), )),
            "Group Input": ("NodeGroupInput", (-3638.97, 305.93), None, ()),
            "Group Output": ("NodeGroupOutput", (2358.7, 230.14), None, (("Geometry", "Set Position", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (695.85, -30.14), "Frame.001", (("k", "Reroute.016", "Output"), ("n", "Reroute.007", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (178.0, -411.54), "Frame.007", (("U Count", "Reroute.028", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (-517.22, -692.38), None, (("Matrix", "Math.015", "Value"), ("m (row count)", "Reroute.031", "Output"), ("n (col count)", "Reroute.010", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (723.18, -30.28), "Frame", (("k", "Reroute.025", "Output"), ("n", "Reroute.019", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (473.2, -401.96), None, (("Matrix", "Field to List", "Matrix"), ("m", "Reroute.032", "Output"), ("n", "Reroute.033", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-364.56, -563.91), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (684.65, -570.55), None, ()),
            "Index.007": ("GeometryNodeInputIndex", (558.78, -583.86), "Frame.007", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (93.43, -520.48), None, (("Value", "Reroute.033", "Output"), ("Value#1", "Reroute.032", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-2482.85, -107.53), None, (("Value", "Reroute.009", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (327.87, -187.26), "Frame", (("Value", "Reroute.019", "Output"), ("Value#1", "Reroute.025", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-2487.29, -141.9), None, (("Value", "Reroute.005", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (50.89, -269.59), "Frame.001", (("Value", "Reroute.022", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (317.03, -190.82), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.017", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (-2667.71, -371.37), None, (("Value", "Reroute.009", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (730.94, -604.53), "Frame.007", (("Value", "Index.007", "Index"), ("Value#1", "Reroute.028", "Output"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (31.14, -238.61), "Frame", (("Value", "Reroute.022", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Math.001": ("ShaderNodeMath", (322.82, -150.18), "Frame.001", (("Value#1", "Reroute.029", "Output"), )),
            "Math.002": ("ShaderNodeMath", (490.68, -180.82), "Frame.001", (("Value", "Math.001", "Value"), ("Value#1", "Integer Math.007", "Value"), )),
            "Math.004": ("ShaderNodeMath", (701.22, -234.75), "Frame.001", (("Value", "Math.002", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (488.78, -268.57), "Frame.001", (("Value", "Reroute.029", "Output"), ("Value#1", "Reroute.017", "Output"), )),
            "Math.006": ("ShaderNodeMath", (881.52, -229.32), "Frame.001", (("Value", "Group.001", "Output"), ("Value#1", "Math.004", "Value"), )),
            "Math.009": ("ShaderNodeMath", (334.17, -140.81), "Frame", (("Value#1", "Reroute.030", "Output"), )),
            "Math.010": ("ShaderNodeMath", (499.47, -149.02), "Frame", (("Value", "Math.009", "Value"), ("Value#1", "Integer Math.004", "Value"), )),
            "Math.012": ("ShaderNodeMath", (707.6, -226.09), "Frame", (("Value", "Math.010", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.013": ("ShaderNodeMath", (510.1, -264.18), "Frame", (("Value", "Reroute.030", "Output"), ("Value#1", "Reroute.025", "Output"), )),
            "Math.014": ("ShaderNodeMath", (892.87, -219.95), "Frame", (("Value", "Group.006", "Output"), ("Value#1", "Math.012", "Value"), )),
            "Math.015": ("ShaderNodeMath", (-777.23, -417.33), None, (("Value", "Math.014", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (172.27, -337.97), "Frame.007", ()),
            "Reroute": ("NodeReroute", (-2410.24, -353.18), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.001": ("NodeReroute", (268.7, -83.64), "Frame.001", (("Input", "Integer Math.005", "Value"), )),
            "Reroute.004": ("NodeReroute", (-1526.0, -357.7), None, (("Input", "Reroute", "Output"), )),
            "Reroute.005": ("NodeReroute", (-3038.68, -364.18), None, (("Input", "Group Input", "Input#1"), )),
            "Reroute.006": ("NodeReroute", (-1624.45, -379.6), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.007": ("NodeReroute", (590.58, -86.67), "Frame.001", (("Input", "Reroute.001", "Output"), )),
            "Reroute.008": ("NodeReroute", (186.8, -297.29), "Frame.007", (("Input", "Reroute.013", "Output"), )),
            "Reroute.009": ("NodeReroute", (-3033.63, -341.45), None, (("Input", "Group Input", "Input"), )),
            "Reroute.010": ("NodeReroute", (-1058.2, -384.61), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.011": ("NodeReroute", (-15.03, -345.66), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.012": ("NodeReroute", (299.08, -77.19), "Frame.007", (("Input", "Group Input", "Geometry"), )),
            "Reroute.013": ("NodeReroute", (-343.68, -292.13), None, (("Input", "Grid", "Mesh"), )),
            "Reroute.014": ("NodeReroute", (895.66, -307.6), "Frame.007", (("Input", "Reroute.008", "Output"), )),
            "Reroute.015": ("NodeReroute", (-2124.31, -476.09), None, (("Input", "Group", "Index V"), )),
            "Reroute.016": ("NodeReroute", (653.24, -308.63), "Frame.001", (("Input", "Reroute.017", "Output"), )),
            "Reroute.017": ("NodeReroute", (240.86, -295.19), "Frame.001", (("Input", "Integer Math.006", "Value"), )),
            "Reroute.018": ("NodeReroute", (711.98, -148.06), "Frame.007", (("Input", "Group Input", "Input#1"), )),
            "Reroute.019": ("NodeReroute", (231.63, -123.92), "Frame", (("Input", "Integer Math.001", "Value"), )),
            "Reroute.020": ("NodeReroute", (713.06, -124.8), "Frame.007", (("Input", "Group Input", "Input"), )),
            "Reroute.022": ("NodeReroute", (-2117.76, -525.11), None, (("Input", "Group", "Index U"), )),
            "Reroute.023": ("NodeReroute", (-2425.28, -376.21), None, (("Input", "Integer Math.008", "Value"), )),
            "Reroute.024": ("NodeReroute", (227.11, -265.33), "Frame", (("Input", "Integer Math.019", "Value"), )),
            "Reroute.025": ("NodeReroute", (327.81, -247.14), "Frame", (("Input", "Reroute.024", "Output"), )),
            "Reroute.026": ("NodeReroute", (-2444.52, -306.98), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.027": ("NodeReroute", (-51.39, -324.18), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.028": ("NodeReroute", (35.21, -628.29), "Frame.007", (("Input", "Reroute.027", "Output"), )),
            "Reroute.029": ("NodeReroute", (246.3, -210.72), "Frame.001", (("Input", "Evaluate at Index.002", "Value"), )),
            "Reroute.030": ("NodeReroute", (233.06, -177.5), "Frame", (("Input", "Evaluate at Index.003", "Value"), )),
            "Reroute.031": ("NodeReroute", (-1057.3, -362.24), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.032": ("NodeReroute", (59.12, -473.89), None, (("Input", "Reroute.027", "Output"), )),
            "Reroute.033": ("NodeReroute", (69.44, -464.01), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.034": ("NodeReroute", (60.81, -40.08), "Frame.005", ()),
            "Reroute.036": ("NodeReroute", (105.16, -37.87), "Frame.005", ()),
            "Reroute.037": ("NodeReroute", (148.11, -37.49), "Frame.005", ()),
            "Reroute.038": ("NodeReroute", (211.57, -36.35), "Frame.005", ()),
            "Reroute.040": ("NodeReroute", (35.21, -75.53), "Frame.005", ()),
            "Reroute.041": ("NodeReroute", (36.65, -103.87), "Frame.005", ()),
            "Reroute.042": ("NodeReroute", (36.27, -136.05), "Frame.005", ()),
            "Reroute.043": ("NodeReroute", (252.99, -35.21), "Frame.005", ()),
            "Reroute.044": ("NodeReroute", (297.07, -35.59), "Frame.005", ()),
            "Sample Index": ("GeometryNodeSampleIndex", (-169.0, -406.02), None, (("Geometry", "Reroute.013", "Output"), ("Index", "Index", "Index"), ("Value", "Math.015", "Value"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (375.95, -227.01), "Frame.007", (("Geometry", "Reroute.012", "Output"), ("Index", "Group.004", "Index U"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (969.75, -233.88), "Frame.007", (("Geometry", "Reroute.014", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Accumulate Field", "Total"), )),
            "Set Position": ("GeometryNodeSetPosition", (1273.47, -160.55), "Frame.007", (("Geometry", "Set Shade Smooth", "Mesh"), ("Position", "Sample Index.002", "Value"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (974.44, -49.74), "Frame.007", (("Mesh", "Grid.001", "Mesh"), )),
            "Transform Geometry": ("GeometryNodeTransform", (-340.28, -702.4), None, (("Geometry", "Group.005", "Dual Mesh"), )),
            "Vector Math": ("ShaderNodeVectorMath", (566.67, -389.02), "Frame.007", (("Scale", "Get List Item", "Value"), ("Vector", "Sample Index.001", "Value"), )),
        }