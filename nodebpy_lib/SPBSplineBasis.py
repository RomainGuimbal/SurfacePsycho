from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPInitBasis import SPInitBasis
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPBSplineBasis(CustomGeometryGroup):
    _name = "SP - B-Spline Basis"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_b_spline_basis", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        degree = tree.inputs.integer("Degree", 0)
        cp_count = tree.inputs.integer("CP Count", 1, min_value=0)
        t_count = tree.inputs.integer("t Count", 0)
        t = tree.inputs.float("t", 1.0)
        knot = tree.inputs.float("Knot", 1.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0)
        matrix_t_count_cp_count = tree.outputs.float("Matrix (t_count*CP_count)", 1.0)

        with g.Frame():
            reroute = g.Reroute(input=cp_count).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute}, Index=g.Index())
            reroute_1 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="CP i", width=19.0)
            reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_3 = g.Reroute(input=t_count).props(width=19.0)
            points = g.Points((reroute.o.output * reroute_3).props(width=100.0, hide=True)).props(hide=True)
            reroute_4 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="t index", width=19.0)
        with g.Frame("structure"):
            _reroute_5 = g.Reroute().props(label="t1", width=19.0)
            _reroute_6 = g.Reroute().props(label="t2", width=19.0)
            _reroute_7 = g.Reroute().props(label="t3", width=19.0)
            _reroute_8 = g.Reroute().props(label="k0", width=19.0)
            _reroute_9 = g.Reroute().props(label="k2", width=19.0)
            _reroute_10 = g.Reroute().props(label="t0", width=19.0)
            _reroute_11 = g.Reroute().props(label="Cp3 U", width=19.0)
            _reroute_12 = g.Reroute().props(width=19.0)
            _reroute_13 = g.Reroute().props(label="ki = CP or knot in this case", width=19.0)
        reroute_14 = g.Reroute(input=knot).props(label="Knot", width=19.0)
        evaluate_at_index = g.Reroute(input=t).props(width=19.0).o.output.point.at(reroute_4).props(label="t", hide=True)
        reroute_15 = g.Reroute(input=evaluate_at_index).props(label="t", width=19.0)
        sp_init_basis = SPInitBasis(knot=reroute_14, t=reroute_15, **{"CP Count": reroute_2, "CP i": reroute_1, "Max Parameter": max_parameter}).props(width=180.38)
        capture = g.CaptureAttribute.point(geometry=points)
        basis = capture.items.float(sp_init_basis, "Basis")
        t_1 = capture.items.float(reroute_15, "t")
        cp_i = capture.items.integer(reroute_1, "CP i")
        knot_1 = capture.items.float(reroute_14, "Knot")
        with g.Frame():
            repeat_zone = g.RepeatZone(degree)
            geometry = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
            n_i_n = repeat_zone.items.float(basis.output, "N_(i,n)")
            integer_math = (repeat_zone.iteration + 1).props(label="Degree (n)", hide=True)
            reroute_16 = g.Reroute(input=cp_i.output).props(width=19.0)
            reroute_17 = g.Reroute(input=knot_1.output).props(width=19.0)
            reroute_18 = g.Reroute(input=t_1.output).props(width=19.0)
            with g.Frame("g_(i+1,n) (t)"):
                integer_math_1 = (reroute_16.o.output + 1).props(label="i+1", width=100.0, hide=True)
                reroute_19 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
                evaluate_at_index_1 = reroute_19.o.output.point.at((integer_math_1 + integer_math).props(width=100.0, hide=True)).props(label="k_(i+n)", width=100.0, hide=True)
                math_1 = (evaluate_at_index_1 - reroute_19.o.output.point.at(integer_math_1).props(label="k_i", width=100.0, hide=True)).props(width=100.0, hide=True)
                math_2 = ((evaluate_at_index_1 - reroute_18).props(width=100.0, hide=True) / math_1).props(width=100.0, hide=True)
            with g.Frame("f_(i,n) (t)"):
                reroute_20 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
                reroute_21 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
                evaluate_at_index_2 = reroute_21.o.output.point.at(reroute_20).props(label="k_i", width=100.0, hide=True)
                evaluate_at_index_3 = reroute_21.o.output.point.at((reroute_20.o.output + integer_math).props(width=100.0, hide=True)).props(label="k_(i+n)", width=100.0, hide=True)
                math_3 = ((reroute_18.o.output - evaluate_at_index_2).props(width=100.0, hide=True) / (evaluate_at_index_3 - evaluate_at_index_2).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            reroute_22 = g.Reroute(input=n_i_n.current).props(width=19.0)
            evaluate_at_index_4 = reroute_22.o.output.point.at((g.Index().o.index + 1).props(width=100.0, hide=True)).props(hide=True)
            math_4 = ((math_3 * reroute_22).props(hide=True) + (math_2 * evaluate_at_index_4).props(hide=True)).props(width=100.0, hide=True)
            capture_1 = g.CaptureAttribute.point(geometry=geometry.current)
            n_i_n_1 = capture_1.items.float(math_4, "N_(i,n)")
            capture_1.o.geometry >> geometry.next
            n_i_n_1.output >> n_i_n.next
            sample_index = (geometry.result >> g.SampleIndex.point.float(value=n_i_n.result, index=g.Index())).props(label="N(i,t)")
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_3, "n (col count)": reroute_2}, Matrix=sample_index)
        sample_index_1 = g.SampleIndex.point.float(capture.o.geometry, basis.output, g.Index()).props(label="N0(i,t)")
        _sp_matrix_viewer_1 = SPMatrixViewer(**{"m (row count)": reroute_3, "n (col count)": reroute}, Matrix=sample_index_1)
        _viewer = g.Viewer(1)
        _viewer_1 = g.Viewer(2)

        sample_index >> matrix_t_count_cp_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1729.63, -44.21), "Frame.008", (("Geometry", "Repeat Input", "Geometry"), ("N_(i,n)", "Math.019", "Value"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (432.63, -126.19), None, (("Basis", "Group", "Zero Basis"), ("CP i", "Reroute.001", "Output"), ("Geometry", "Points", "Points"), ("Knot", "Reroute.025", "Output"), ("t", "Reroute.010", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1213.93, -434.95), "Frame.008", (("Index", "Integer Math.004", "Value"), ("Value", "Reroute.047", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (-365.37, 140.63), None, (("Index", "Reroute.032", "Output"), ("Value", "Reroute.003", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (229.16, -64.05), "Frame.006", (("Index", "Reroute.018", "Output"), ("Value", "Reroute.029", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (320.52, -65.98), "Frame.007", (("Index", "Integer Math.001", "Value"), ("Value", "Reroute.030", "Output"), )),
            "Evaluate at Index.010": ("GeometryNodeFieldAtIndex", (217.49, -103.29), "Frame.006", (("Index", "Integer Math.005", "Value"), ("Value", "Reroute.029", "Output"), )),
            "Evaluate at Index.015": ("GeometryNodeFieldAtIndex", (308.85, -105.21), "Frame.007", (("Index", "Integer Math.006", "Value"), ("Value", "Reroute.030", "Output"), )),
            "Frame.001": ("NodeFrame", (452.67, -472.95), None, ()),
            "Frame.002": ("NodeFrame", (-973.06, 334.91), None, ()),
            "Frame.006": ("NodeFrame", (500.14, -247.32), "Frame.008", ()),
            "Frame.007": ("NodeFrame", (406.59, -427.41), "Frame.008", ()),
            "Frame.008": ("NodeFrame", (717.88, -19.59), None, ()),
            "Group": ("GeometryNodeGroup", (59.39, -244.27), None, (("CP Count", "Reroute.014", "Output"), ("CP i", "Reroute.001", "Output"), ("Max Parameter", "Group Input", "Max Parameter"), ("knot", "Reroute.025", "Output"), ("t", "Reroute.010", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1345.51, -16.98), None, ()),
            "Group Output": ("NodeGroupOutput", (3369.37, -122.04), None, (("Matrix (t_count*CP_count)", "Sample Index", "Value"), )),
            "Group.005": ("GeometryNodeGroup", (196.02, -108.58), "Frame.002", (("Index", "Index.003", "Index"), ("U Count", "Reroute.015", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (3124.68, 341.28), None, (("Matrix", "Sample Index", "Value"), ("m (row count)", "Reroute.016", "Output"), ("n (col count)", "Reroute.014", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (1063.62, 651.55), None, (("Matrix", "Sample Index.002", "Value"), ("m (row count)", "Reroute.016", "Output"), ("n (col count)", "Reroute.015", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1912.29, -204.08), "Frame.008", ()),
            "Index.002": ("GeometryNodeInputIndex", (1129.91, -514.42), "Frame.008", ()),
            "Index.003": ("GeometryNodeInputIndex", (30.06, -285.76), "Frame.002", ()),
            "Index.007": ("GeometryNodeInputIndex", (647.42, 376.27), None, ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.26, -40.29), "Frame.007", (("Value", "Reroute", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (272.73, -171.99), "Frame.008", (("Value", "Repeat Input", "Iteration"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1170.77, -477.59), "Frame.008", (("Value", "Index.002", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (57.71, -82.18), "Frame.006", (("Value", "Reroute.018", "Output"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (166.01, -77.73), "Frame.007", (("Value", "Integer Math.001", "Value"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (88.04, -34.08), "Frame.002", (("Value", "Reroute.015", "Output"), ("Value#1", "Reroute.016", "Output"), )),
            "Math.012": ("ShaderNodeMath", (371.75, -54.72), "Frame.006", (("Value", "Reroute.028", "Output"), ("Value#1", "Evaluate at Index.003", "Value"), )),
            "Math.013": ("ShaderNodeMath", (498.23, -72.55), "Frame.006", (("Value", "Math.012", "Value"), ("Value#1", "Math.014", "Value"), )),
            "Math.014": ("ShaderNodeMath", (372.4, -90.42), "Frame.006", (("Value", "Evaluate at Index.010", "Value"), ("Value#1", "Evaluate at Index.003", "Value"), )),
            "Math.015": ("ShaderNodeMath", (469.63, -49.71), "Frame.007", (("Value", "Evaluate at Index.015", "Value"), ("Value#1", "Reroute.028", "Output"), )),
            "Math.016": ("ShaderNodeMath", (589.59, -74.47), "Frame.007", (("Value", "Math.015", "Value"), ("Value#1", "Math.017", "Value"), )),
            "Math.017": ("ShaderNodeMath", (463.76, -92.34), "Frame.007", (("Value", "Evaluate at Index.015", "Value"), ("Value#1", "Evaluate at Index.004", "Value"), )),
            "Math.018": ("ShaderNodeMath", (1411.44, -154.48), "Frame.008", (("Value", "Math.013", "Value"), ("Value#1", "Reroute.047", "Output"), )),
            "Math.019": ("ShaderNodeMath", (1586.82, -167.77), "Frame.008", (("Value", "Math.018", "Value"), ("Value#1", "Math.020", "Value"), )),
            "Math.020": ("ShaderNodeMath", (1411.04, -193.44), "Frame.008", (("Value", "Math.016", "Value"), ("Value#1", "Evaluate at Index", "Value"), )),
            "Points": ("GeometryNodePoints", (206.02, -43.52), "Frame.002", (("Count", "Integer Math.009", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (30.3, -50.35), "Frame.008", (("Geometry", "Capture Attribute.001", "Geometry"), ("Iterations", "Group Input", "Degree"), ("N_(i,n)", "Capture Attribute.001", "Basis"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1909.55, -71.2), "Frame.008", (("Geometry", "Capture Attribute", "Geometry"), ("N_(i,n)", "Capture Attribute", "N_(i,n)"), )),
            "Reroute": ("NodeReroute", (321.67, -299.13), "Frame.008", (("Input", "Capture Attribute.001", "CP i"), )),
            "Reroute.001": ("NodeReroute", (367.23, -145.52), "Frame.002", (("Input", "Group.005", "Index U"), )),
            "Reroute.003": ("NodeReroute", (-511.27, -114.35), None, (("Input", "Group Input", "t"), )),
            "Reroute.004": ("NodeReroute", (36.15, -134.96), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (35.68, -175.35), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (36.15, -216.68), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (69.04, -62.32), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (110.08, -61.01), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (35.21, -93.64), "Frame.001", ()),
            "Reroute.010": ("NodeReroute", (-185.26, 129.05), None, (("Input", "Evaluate at Index.002", "Value"), )),
            "Reroute.011": ("NodeReroute", (152.12, -59.37), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (322.31, -482.45), "Frame.008", (("Input", "Capture Attribute.001", "Knot"), )),
            "Reroute.013": ("NodeReroute", (37.03, -41.06), "Frame.001", ()),
            "Reroute.014": ("NodeReroute", (366.73, -116.13), "Frame.002", (("Input", "Reroute.015", "Output"), )),
            "Reroute.015": ("NodeReroute", (41.53, -101.29), "Frame.002", (("Input", "Group Input", "CP Count"), )),
            "Reroute.016": ("NodeReroute", (69.77, -83.38), "Frame.002", (("Input", "Group Input", "t Count"), )),
            "Reroute.018": ("NodeReroute", (35.21, -41.06), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.022": ("NodeReroute", (98.2, -270.67), "Frame.001", ()),
            "Reroute.025": ("NodeReroute", (-129.69, -141.85), None, (("Input", "Group Input", "Knot"), )),
            "Reroute.028": ("NodeReroute", (811.52, -216.58), "Frame.008", (("Input", "Capture Attribute.001", "t"), )),
            "Reroute.029": ("NodeReroute", (194.6, -124.47), "Frame.006", (("Input", "Reroute.012", "Output"), )),
            "Reroute.030": ("NodeReroute", (279.12, -126.02), "Frame.007", (("Input", "Reroute.012", "Output"), )),
            "Reroute.032": ("NodeReroute", (370.66, -187.13), "Frame.002", (("Input", "Group.005", "Index V"), )),
            "Reroute.047": ("NodeReroute", (1128.13, -134.42), "Frame.008", (("Input", "Repeat Input", "N_(i,n)"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2099.55, -60.96), "Frame.008", (("Geometry", "Repeat Output", "Geometry"), ("Index", "Index", "Index"), ("Value", "Repeat Output", "N_(i,n)"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (824.04, 504.02), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Index", "Index.007", "Index"), ("Value", "Capture Attribute.001", "Basis"), )),
            "Viewer": ("GeometryNodeViewer", (1244.6, 453.62), None, ()),
            "Viewer.001": ("GeometryNodeViewer", (3293.04, 332.33), None, ()),
        }