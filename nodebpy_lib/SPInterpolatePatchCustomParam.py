from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInvertMatrixLUGaussianEliminationList import SPInvertMatrixLUGaussianEliminationList
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.math_utils.SPBinomialCoefficient import SPBinomialCoefficient
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPInterpolatePatchCustomParam(CustomGeometryGroup):
    _name = "SP - Interpolate Patch Custom Param"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_interpolate_patch_custom_param", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        u_count = tree.inputs.integer("U Count", 0, min_value=0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, min_value=0, structure_type="SINGLE", force_non_field=True)
        u_parameter = tree.inputs.float("U Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        v_parameter = tree.inputs.float("V Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=v_count).props(width=19.0)
        reroute_1 = g.Reroute(input=geometry).props(width=19.0)
        with g.Frame("Skip cond"):
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sample_index = g.SampleIndex.point.boolean(reroute_2, g.NamedAttribute.integer("CP_count").o.exists)
        reroute_3 = g.Reroute(input=g.Reroute(input=u_parameter).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=v_parameter).props(width=19.0)
        reroute_5 = g.Reroute(input=(u_count * v_count).props(hide=True)).props(label="CP Count", width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_5}, Index=g.Index())
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        points = g.Points(count=(reroute_6.o.output * reroute_6).props(hide=True), radius=0.0).props(hide=True)
        reroute_7 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="t index", width=19.0)
        reroute_8 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        with g.Frame():
            _reroute_9 = g.Reroute().props(label="CP 1,0", width=19.0)
            _reroute_10 = g.Reroute().props(label="CP 1,1", width=19.0)
            _reroute_11 = g.Reroute().props(label="CP 1,2", width=19.0)
            _reroute_12 = g.Reroute().props(label="CP 2,0", width=19.0)
            _reroute_13 = g.Reroute().props(label="t0", width=19.0)
            _reroute_14 = g.Reroute().props(label="t1", width=19.0)
            _reroute_15 = g.Reroute().props(label="t2", width=19.0)
            _reroute_16 = g.Reroute().props(label="CP 2,1", width=19.0)
            _reroute_17 = g.Reroute().props(label="CP 2,2", width=19.0)
        reroute_18 = g.Reroute(input=u_count).props(width=19.0)
        with g.Frame():
            reroute_19 = g.Reroute(input=(reroute.o.output - 1).props(hide=True)).props(width=19.0)
            reroute_20 = g.Reroute(input=reroute_4.o.output.point.at(reroute_7).props(label="u")).props(width=19.0)
            reroute_21 = g.Reroute(input=reroute_8.o.output // reroute_18).props(label="CP", width=19.0)
            math_1 = ((1.0 - reroute_20).props(label="1-", hide=True) ** (reroute_19.o.output - reroute_21).props(hide=True)).props(hide=True)
            sp_binomial_coefficient = SPBinomialCoefficient(n=reroute_19, k=g.Reroute(input=reroute_21.o.output).props(width=19.0))
            math_2 = (sp_binomial_coefficient.o.output * (math_1 * (reroute_20.o.output ** reroute_21).props(hide=True)).props(hide=True)).props(hide=True)
        with g.Frame():
            reroute_22 = g.Reroute(input=reroute_3.o.output.point.at(reroute_7).props(label="v")).props(width=19.0)
            reroute_23 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
            reroute_24 = g.Reroute(input=(reroute_23.o.output - 1).props(hide=True)).props(width=19.0)
            reroute_25 = g.Reroute(input=g.Reroute(input=reroute_8.o.output % reroute_23).props(label="CP", width=19.0).o.output).props(width=19.0)
            math_3 = ((1.0 - reroute_22).props(label="1-", hide=True) ** (reroute_24.o.output - reroute_25).props(hide=True)).props(hide=True)
            math_4 = (SPBinomialCoefficient(n=reroute_24, k=reroute_25).o.output * (math_3 * (reroute_22.o.output ** reroute_25).props(hide=True)).props(hide=True)).props(hide=True)
        with g.Frame():
            math_5 = (g.SampleIndex.point.float(points, math_4, g.Index()).o.value * math_2).props(hide=True)
        with g.Frame():
            reroute_26 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_27 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_28 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
            reroute_29 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
            reroute_30 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
            sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": g.Reroute(input=reroute_28.o.output).props(width=19.0)}, Index=g.Index())
            field_to_list = g.FieldToList(count=(reroute_30.o.output * reroute_30).props(hide=True), items={"Value": g.SampleIndex.point.float(points, math_5, g.Index())})
            sp_invert_matrix_lu_gaussian_elimination_list = SPInvertMatrixLUGaussianEliminationList(Size=reroute_30, Matrix=field_to_list).props(width=313.13, warning_propagation="NONE")
            get_list_item = sp_invert_matrix_lu_gaussian_elimination_list.o.inverted_matrix[g.Index()]
            vector_math = g.SampleIndex.point.vector(reroute_26, g.Position(), sp_grid_coordinates_1.o.index_u).o.value * get_list_item
            accumulate_field = vector_math.point.total(g.Reroute(input=sp_grid_coordinates_1.o.index_v).props(width=19.0)).props(hide_outputs=["Leading", "Trailing"])
            sample_index_1 = (
                g.Reroute(input=g.Grid(vertices_x=reroute_29, vertices_y=reroute_29).o.mesh).props(width=19.0)
                >> g.SampleIndex.point.vector(value=accumulate_field, index=reroute_28.o.output * g.Index())
            )
            set_position = g.SetPosition(geometry=reroute_26, position=sample_index_1)
        reroute_31 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_31, "n (col count)": reroute_31}, Matrix=get_list_item)
        sample_index.o.value.switch.geometry(set_position, reroute_2) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1323.63, -254.36), "Frame.007", (("Group ID", "Reroute.013", "Output"), ("Value", "Vector Math", "Vector"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (30.44, -84.52), "Frame.001", (("Index", "Reroute.015", "Output"), ("Value", "Reroute.020", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (94.39, -143.54), "Frame", (("Index", "Reroute.015", "Output"), ("Value", "Reroute.009", "Output"), )),
            "Field to List.001": ("GeometryNodeFieldToList", (463.74, -815.89), "Frame.007", (("Count", "Integer Math.002", "Value"), ("Value", "Sample Index", "Value"), )),
            "Frame": ("NodeFrame", (-1533.88, 181.59), None, ()),
            "Frame.001": ("NodeFrame", (-1434.18, -544.76), None, ()),
            "Frame.002": ("NodeFrame", (1841.82, 631.09), None, ()),
            "Frame.005": ("NodeFrame", (77.62, -917.1), None, ()),
            "Frame.006": ("NodeFrame", (-191.65, 0.53), None, ()),
            "Frame.007": ("NodeFrame", (292.24, 209.65), None, ()),
            "Get List Item.001": ("GeometryNodeListGetItem", (982.51, -718.13), "Frame.007", (("Index", "Index.002", "Index"), ("List", "Group.023", "Inverted Matrix"), )),
            "Grid.002": ("GeometryNodeMeshGrid", (565.49, -150.46), "Frame.007", (("Vertices X", "Reroute.003", "Output"), ("Vertices Y", "Reroute.003", "Output"), )),
            "Group": ("GeometryNodeGroup", (-1900.13, -439.27), None, (("Index", "Index.008", "Index"), ("U Count", "Reroute.023", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2879.19, 195.51), None, ()),
            "Group Output": ("NodeGroupOutput", (2693.65, 243.95), None, (("Geometry", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (696.13, -29.98), "Frame.001", (("k", "Reroute.016", "Output"), ("n", "Reroute.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1483.43, -831.26), None, (("Matrix", "Get List Item.001", "Value"), ("m (row count)", "Reroute.032", "Output"), ("n (col count)", "Reroute.032", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (754.07, -280.84), "Frame.007", (("Index", "Index.006", "Index"), ("U Count", "Reroute.028", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (775.2, -30.35), "Frame", (("k", "Reroute.025", "Output"), ("n", "Reroute.019", "Output"), )),
            "Group.023": ("GeometryNodeGroup", (634.75, -707.15), "Frame.007", (("Matrix", "Field to List.001", "Value"), ("Size", "Reroute.021", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (30.02, -777.53), "Frame.007", ()),
            "Index.001": ("GeometryNodeInputIndex", (30.0, -239.57), "Frame.006", ()),
            "Index.002": ("GeometryNodeInputIndex", (811.68, -875.02), "Frame.007", ()),
            "Index.006": ("GeometryNodeInputIndex", (565.68, -418.14), "Frame.007", ()),
            "Index.007": ("GeometryNodeInputIndex", (1125.24, -547.17), "Frame.007", ()),
            "Index.008": ("GeometryNodeInputIndex", (-2381.99, -553.39), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-566.42, -358.18), None, (("Value", "Reroute.006", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (98.78, -70.29), "Frame", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (461.07, -779.4), "Frame.007", (("Value", "Reroute.021", "Output"), ("Value#1", "Reroute.021", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (389.18, -212.11), "Frame", (("Value", "Reroute.019", "Output"), ("Value#1", "Reroute.025", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (45.02, -35.66), "Frame.001", (("Value", "Reroute.008", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (51.17, -269.43), "Frame.001", (("Value", "Reroute.022", "Output"), ("Value#1", "Reroute.039", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (317.31, -190.66), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.017", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (-2378.55, -409.17), None, (("Value", "Group Input", "U Count"), ("Value#1", "Group Input", "V Count"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (1315.2, -452.56), "Frame.007", (("Value", "Reroute.002", "Output"), ("Value#1", "Index.007", "Index"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (69.49, -327.97), "Frame", (("Value", "Reroute.022", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Math.001": ("ShaderNodeMath", (323.09, -150.02), "Frame.001", (("Value#1", "Reroute.029", "Output"), )),
            "Math.002": ("ShaderNodeMath", (490.95, -180.65), "Frame.001", (("Value", "Math.001", "Value"), ("Value#1", "Integer Math.007", "Value"), )),
            "Math.004": ("ShaderNodeMath", (701.5, -234.59), "Frame.001", (("Value", "Math.002", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (489.05, -268.4), "Frame.001", (("Value", "Reroute.029", "Output"), ("Value#1", "Reroute.017", "Output"), )),
            "Math.006": ("ShaderNodeMath", (881.79, -229.16), "Frame.001", (("Value", "Group.001", "Output"), ("Value#1", "Math.004", "Value"), )),
            "Math.009": ("ShaderNodeMath", (395.49, -165.67), "Frame", (("Value#1", "Reroute.030", "Output"), )),
            "Math.010": ("ShaderNodeMath", (560.79, -173.87), "Frame", (("Value", "Math.009", "Value"), ("Value#1", "Integer Math.004", "Value"), )),
            "Math.012": ("ShaderNodeMath", (768.92, -250.94), "Frame", (("Value", "Math.010", "Value"), ("Value#1", "Math.013", "Value"), )),
            "Math.013": ("ShaderNodeMath", (571.42, -289.04), "Frame", (("Value", "Reroute.030", "Output"), ("Value#1", "Reroute.025", "Output"), )),
            "Math.014": ("ShaderNodeMath", (954.19, -244.8), "Frame", (("Value", "Group.006", "Output"), ("Value#1", "Math.012", "Value"), )),
            "Math.015": ("ShaderNodeMath", (293.29, -290.1), "Frame.006", (("Value", "Sample Index.003", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.06, -36.03), "Frame.002", ()),
            "Points": ("GeometryNodePoints", (-565.92, -402.94), None, (("Count", "Integer Math", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (754.88, -207.74), "Frame.007", ()),
            "Reroute": ("NodeReroute", (230.54, -257.63), "Frame.002", (("Input", "Reroute.010", "Output"), )),
            "Reroute.001": ("NodeReroute", (268.97, -83.48), "Frame.001", (("Input", "Integer Math.005", "Value"), )),
            "Reroute.002": ("NodeReroute", (671.13, -527.75), "Frame.007", (("Input", "Reroute.011", "Output"), )),
            "Reroute.003": ("NodeReroute", (534.08, -308.55), "Frame.007", (("Input", "Reroute.011", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -72.41), "Frame", (("Input", "Reroute.039", "Output"), )),
            "Reroute.006": ("NodeReroute", (-619.21, -444.66), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.008": ("NodeReroute", (-1787.23, 71.71), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.009": ("NodeReroute", (-1587.24, 44.15), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.010": ("NodeReroute", (556.07, 373.21), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.011": ("NodeReroute", (416.3, -531.09), "Frame.007", (("Input", "Reroute.006", "Output"), )),
            "Reroute.012": ("NodeReroute", (900.84, -89.05), "Frame.007", (("Input", "Reroute.010", "Output"), )),
            "Reroute.013": ("NodeReroute", (940.38, -391.77), "Frame.007", (("Input", "Group.004", "Index V"), )),
            "Reroute.014": ("NodeReroute", (1478.27, -177.36), "Frame.007", (("Input", "Grid.002", "Mesh"), )),
            "Reroute.015": ("NodeReroute", (-1691.53, -463.14), None, (("Input", "Group", "Index V"), )),
            "Reroute.016": ("NodeReroute", (653.52, -308.47), "Frame.001", (("Input", "Reroute.017", "Output"), )),
            "Reroute.017": ("NodeReroute", (241.13, -295.03), "Frame.001", (("Input", "Integer Math.006", "Value"), )),
            "Reroute.018": ("NodeReroute", (-2000.54, 22.37), None, (("Input", "Group Input", "U Parameter"), )),
            "Reroute.019": ("NodeReroute", (338.39, -141.78), "Frame", (("Input", "Integer Math.001", "Value"), )),
            "Reroute.020": ("NodeReroute", (-1994.56, 2.57), None, (("Input", "Group Input", "V Parameter"), )),
            "Reroute.021": ("NodeReroute", (439.87, -751.9), "Frame.007", (("Input", "Reroute.011", "Output"), )),
            "Reroute.022": ("NodeReroute", (-1687.25, -529.07), None, (("Input", "Group", "Index U"), )),
            "Reroute.023": ("NodeReroute", (-2106.26, -418.87), None, (("Input", "Integer Math.008", "Value"), )),
            "Reroute.024": ("NodeReroute", (228.4, -353.29), "Frame", (("Input", "Integer Math.019", "Value"), )),
            "Reroute.025": ("NodeReroute", (389.12, -271.99), "Frame", (("Input", "Reroute.024", "Output"), )),
            "Reroute.028": ("NodeReroute", (716.69, -487.67), "Frame.007", (("Input", "Reroute.002", "Output"), )),
            "Reroute.029": ("NodeReroute", (246.57, -210.56), "Frame.001", (("Input", "Evaluate at Index.002", "Value"), )),
            "Reroute.030": ("NodeReroute", (339.82, -195.36), "Frame", (("Input", "Evaluate at Index.003", "Value"), )),
            "Reroute.032": ("NodeReroute", (1424.51, -912.75), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.034": ("NodeReroute", (60.81, -40.08), "Frame.005", ()),
            "Reroute.036": ("NodeReroute", (105.16, -37.87), "Frame.005", ()),
            "Reroute.037": ("NodeReroute", (148.11, -37.49), "Frame.005", ()),
            "Reroute.038": ("NodeReroute", (211.57, -36.35), "Frame.005", ()),
            "Reroute.039": ("NodeReroute", (-1701.72, 102.45), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.040": ("NodeReroute", (35.21, -75.53), "Frame.005", ()),
            "Reroute.041": ("NodeReroute", (36.65, -103.87), "Frame.005", ()),
            "Reroute.042": ("NodeReroute", (36.27, -136.05), "Frame.005", ()),
            "Reroute.043": ("NodeReroute", (252.99, -35.21), "Frame.005", ()),
            "Reroute.044": ("NodeReroute", (297.07, -35.59), "Frame.005", ()),
            "Sample Index": ("GeometryNodeSampleIndex", (225.58, -619.63), "Frame.007", (("Geometry", "Points", "Points"), ("Index", "Index", "Index"), ("Value", "Math.015", "Value"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (958.56, -96.77), "Frame.007", (("Geometry", "Reroute.012", "Output"), ("Index", "Group.004", "Index U"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1552.36, -103.65), "Frame.007", (("Geometry", "Reroute.014", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Accumulate Field", "Total"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (37.25, -30.13), "Frame.006", (("Geometry", "Points", "Points"), ("Index", "Index.001", "Index"), ("Value", "Math.014", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (293.58, -57.8), "Frame.002", (("Geometry", "Reroute", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Set Position": ("GeometryNodeSetPosition", (1748.51, -30.31), "Frame.007", (("Geometry", "Reroute.012", "Output"), ("Position", "Sample Index.002", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (2395.2, 275.53), None, (("False", "Set Position", "Geometry"), ("Switch", "Sample Index.004", "Value"), ("True", "Reroute", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1155.73, -252.33), "Frame.007", (("Scale", "Get List Item.001", "Value"), ("Vector", "Sample Index.001", "Value"), )),
        }