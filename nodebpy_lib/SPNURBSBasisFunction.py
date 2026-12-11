from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFractalIndex import SPFractalIndex
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class SPNURBSBasisFunction(CustomGeometryGroup):
    _name = "SP - NURBS basis function"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_nurbs_basis_function", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        t = tree.inputs.float("t", 1.0)
        t_count = tree.inputs.integer("t Count", 0)
        cp_count = tree.inputs.integer("CP Count", 1, min_value=0)
        degree = tree.inputs.integer("Degree", 0)
        knot = tree.inputs.float("Knot", 1.0)
        basis_k_j_matrix = tree.outputs.float("Basis (k*j matrix)", 1.0)

        _sp_matrix_viewer = SPMatrixViewer()
        _sp_matrix_viewer_1 = SPMatrixViewer()
        _sp_matrix_viewer_2 = SPMatrixViewer()
        _sp_matrix_viewer_3 = SPMatrixViewer()
        index = g.Index()
        with g.Frame():
            integer_math = (degree + 1).props(width=100.0, hide=True)
            sp_fractal_index = SPFractalIndex(**{"Level 1 Length": t_count, "Level 2 Length": cp_count, "Level 3 Length": integer_math}, Index=g.Index()).props(width=183.18)
            integer_math_1 = ((t_count * cp_count).props(width=100.0, hide=True) * integer_math).props(width=100.0, hide=True)
            points = g.Points(integer_math_1)
            reroute = g.Reroute(input=sp_fractal_index.o.level_2_index).props(label="i", width=19.0)
            reroute_1 = g.Reroute(input=sp_fractal_index.o.level_3_index).props(label="j", width=19.0)
            reroute_2 = g.Reroute(input=sp_fractal_index.o.level_1_index).props(label="t index", width=19.0)
        with g.Frame("structure"):
            _reroute_3 = g.Reroute().props(label="U1", width=19.0)
            _reroute_4 = g.Reroute().props(label="U1", width=19.0)
            _reroute_5 = g.Reroute().props(label="Cp1 U", width=19.0)
            _reroute_6 = g.Reroute().props(label="Cp2 U", width=19.0)
            _reroute_7 = g.Reroute().props(label="Cp1 U", width=19.0)
            _reroute_8 = g.Reroute().props(label="Cp2 U", width=19.0)
            _reroute_9 = g.Reroute().props(label="Cp3 U", width=19.0)
            _reroute_10 = g.Reroute().props(label="Cp3 U", width=19.0)
            _reroute_11 = g.Reroute().props(width=19.0)
            _reroute_12 = g.Reroute().props(label="N_0", width=19.0)
            _reroute_13 = g.Reroute().props(label="N_0", width=19.0)
            _reroute_14 = g.Reroute().props(label="N_0", width=19.0)
            _reroute_15 = g.Reroute().props(label="N_1", width=19.0)
            _reroute_16 = g.Reroute().props(label="N_2", width=19.0)
            _reroute_17 = g.Reroute().props(label="N_1", width=19.0)
            _reroute_18 = g.Reroute().props(label="N_2", width=19.0)
            _reroute_19 = g.Reroute().props(label="N_1", width=19.0)
            _reroute_20 = g.Reroute().props(label="N_2", width=19.0)
            _reroute_21 = g.Reroute().props(label="N_0", width=19.0)
            _reroute_22 = g.Reroute().props(label="N_1", width=19.0)
            _reroute_23 = g.Reroute().props(label="N_2", width=19.0)
            _reroute_24 = g.Reroute().props(label="N_0", width=19.0)
            _reroute_25 = g.Reroute().props(label="N_1", width=19.0)
            _reroute_26 = g.Reroute().props(label="N_2", width=19.0)
            _reroute_27 = g.Reroute().props(label="N_0", width=19.0)
            _reroute_28 = g.Reroute().props(label="N_1", width=19.0)
            _reroute_29 = g.Reroute().props(label="N_2", width=19.0)
        evaluate_at_index = t.point.at(reroute_2).props(label="t")
        with g.Frame("Initialize base"):
            integer_math_2 = (reroute.o.output + reroute_1).props(hide=True)
            reroute_30 = g.Reroute(input=knot).props(width=19.0)
            evaluate_at_index_1 = reroute_30.o.output.point.at((integer_math_2 + 1).props(hide=True)).props(label="k_i+j+1")
            reroute_31 = g.Reroute(input=evaluate_at_index).props(width=19.0)
            boolean_math = (reroute_31 >= reroute_30.o.output.point.at(integer_math_2).props(label="k_i+j")) & (reroute_31 <= evaluate_at_index_1)
        capture = g.CaptureAttribute.point(geometry=points)
        output = capture.items.float(boolean_math, "Output")
        reroute_32 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        integer_math_3 = (g.Reroute(input=reroute.o.output).props(width=19.0).o.output + reroute_32).props(width=100.0, hide=True)
        integer_math_4 = (integer_math_3 + 1).props(width=100.0, hide=True)
        reroute_33 = g.Reroute(input=reroute_30.o.output).props(width=19.0)
        evaluate_at_index_2 = reroute_33.o.output.point.at(integer_math_3).props(label="i+j", hide=True)
        reroute_34 = g.Reroute(input=degree).props(label="Degree", width=19.0)
        repeat_zone = g.RepeatZone(reroute_34)
        repeat_zone.output.node.inspection_index = 2
        geometry = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
        output_1 = repeat_zone.items.float(output.output, "Output")
        d = repeat_zone.items.integer(1, "d")
        reroute_35 = g.Reroute(input=d.current).props(width=19.0)
        evaluate_at_index_3 = reroute_33.o.output.point.at((integer_math_3 + reroute_35).props(width=100.0, hide=True)).props(label="i+j+d", hide=True)
        evaluate_at_index_4 = reroute_33.o.output.point.at((reroute_35.o.output + integer_math_4).props(width=100.0, hide=True)).props(label="i+j+d+1", hide=True)
        math_1 = (evaluate_at_index_4 - reroute_33.o.output.point.at(integer_math_4).props(label="i+j+1", hide=True)).props(hide=True)
        integer_math_5 = (g.Reroute(input=reroute_34.o.output).props(width=19.0).o.output - d.current).props(label="degree -d")
        integer_math_6 = (g.Reroute(input=integer_math).props(width=19.0).o.output * g.Index()).props(hide=True)
        reroute_36 = g.Reroute(input=g.Reroute(input=evaluate_at_index).props(width=19.0).o.output).props(label="t", width=19.0)
        math_2 = ((reroute_36.o.output - evaluate_at_index_2).props(hide=True) / (evaluate_at_index_3 - evaluate_at_index_2).props(hide=True)).props(hide=True)
        reroute_37 = g.Reroute(input=output_1.current).props(width=19.0)
        evaluate_at_index_5 = reroute_37.o.output.point.at((index.o.index + 1).props(width=100.0, hide=True)).props(hide=True)
        math_3 = (((evaluate_at_index_4 - reroute_36).props(hide=True) / math_1).props(hide=True) * evaluate_at_index_5).props(hide=True)
        math_4 = ((math_2 * reroute_37.o.output.point.at(index).props(hide=True)).props(hide=True) + math_3).props(hide=True)
        _sample_index = g.SampleIndex.point.float(capture.o.geometry, output.output, g.Index())
        switch = (g.Reroute(input=reroute_32.o.output).props(width=19.0) <= integer_math_5).switch.float(reroute_37, math_4)
        capture_1 = g.CaptureAttribute.point(geometry=geometry.current)
        output_2 = capture_1.items.float(switch, "Output")
        capture_1.o.geometry >> geometry.next
        output_2.output >> output_1.next
        (d.current + 1).props(hide=True) >> d.next
        (
            (geometry.result >> g.SampleIndex.point.float(value=output_1.result, index=integer_math_6)).props(label="N0(i,t)")
            >> basis_k_j_matrix
        )
        _sample_index_1 = g.SampleIndex.point.float(capture_1.o.geometry, output_2.output, integer_math_6).props(label="N0(i,t)")
        viewer = g.Viewer()
        viewer.items.geometry(name="Geometry")
        viewer.items.float(name="Value")
        viewer_1 = g.Viewer(domain="FACE")
        viewer_1.items.geometry(name="Geometry")
        viewer_1.items.float(name="Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (609.53, -106.95), "Frame", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (2809.91, -58.42), None, (("Geometry", "Repeat Input", "Geometry"), ("Output", "Switch", "Output"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (598.1, -125.36), None, (("Geometry", "Points", "Points"), ("Output", "Boolean Math", "Boolean"), )),
            "Compare.001": ("FunctionNodeCompare", (409.29, -50.24), "Frame", (("A", "Reroute", "Output"), ("B", "Evaluate at Index", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (406.93, -212.97), "Frame", (("A", "Reroute", "Output"), ("B", "Evaluate at Index.001", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (1522.14, 170.11), None, (("A", "Reroute.043", "Output"), ("B", "Integer Math.003", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (202.8, -36.02), "Frame", (("Index", "Integer Math", "Value"), ("Value", "Reroute.003", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (202.8, -186.98), "Frame", (("Index", "Integer Math.001", "Value"), ("Value", "Reroute.003", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (-150.75, 97.6), None, (("Index", "Reroute.032", "Output"), ("Value", "Group Input", "t"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (1584.47, -321.9), None, (("Index", "Integer Math.005", "Value"), ("Value", "Reroute.040", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (1584.47, -370.72), None, (("Index", "Integer Math.007", "Value"), ("Value", "Reroute.040", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (1584.47, -419.54), None, (("Index", "Integer Math.008", "Value"), ("Value", "Reroute.040", "Output"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (1584.47, -468.37), None, (("Index", "Integer Math.006", "Value"), ("Value", "Reroute.040", "Output"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (1990.7, -217.77), None, (("Index", "Index.002", "Index"), ("Value", "Reroute.047", "Output"), )),
            "Evaluate at Index.008": ("GeometryNodeFieldAtIndex", (1993.41, -252.99), None, (("Index", "Integer Math.004", "Value"), ("Value", "Reroute.047", "Output"), )),
            "Frame": ("NodeFrame", (-289.59, -114.32), None, ()),
            "Frame.001": ("NodeFrame", (659.68, -593.04), None, ()),
            "Frame.002": ("NodeFrame", (-957.71, 600.88), None, ()),
            "Group": ("GeometryNodeGroup", (3708.29, 58.98), None, ()),
            "Group Input": ("NodeGroupInput", (-1445.09, -9.86), None, ()),
            "Group Output": ("NodeGroupOutput", (4082.23, 339.01), None, (("Basis (k*j matrix)", "Sample Index", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (237.48, -251.25), "Frame.002", (("Index", "Index.003", "Index"), ("Level 1 Length", "Group Input", "t Count"), ("Level 2 Length", "Group Input", "CP Count"), ("Level 3 Length", "Integer Math.010", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (872.01, 759.07), None, ()),
            "Group.003": ("GeometryNodeGroup", (2996.08, -301.36), None, ()),
            "Group.004": ("GeometryNodeGroup", (72.7, 388.62), None, ()),
            "Index": ("GeometryNodeInputIndex", (3023.1, 190.41), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (422.76, 463.56), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (1724.78, -8.37), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (32.2, -368.42), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (33.01, -101.4), "Frame", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.0, -138.46), "Frame", (("Value", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (2814.58, -207.24), None, (("Value", "Repeat Input", "d"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1227.51, 53.94), None, (("Value", "Reroute.042", "Output"), ("Value#1", "Repeat Input", "d"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1765.16, -71.48), None, (("Value", "Index.002", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (1207.47, -345.23), None, (("Value", "Reroute.033", "Output"), ("Value#1", "Reroute.034", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (1208.31, -386.93), None, (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (1407.25, -352.63), None, (("Value", "Integer Math.005", "Value"), ("Value#1", "Reroute.035", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1405.65, -394.14), None, (("Value", "Reroute.035", "Output"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (30.42, -151.87), "Frame.002", (("Value", "Group Input", "t Count"), ("Value#1", "Group Input", "CP Count"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (30.66, -209.7), "Frame.002", (("Value", "Group Input", "Degree"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (157.78, -169.37), "Frame.002", (("Value", "Integer Math.009", "Value"), ("Value#1", "Integer Math.010", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (3193.93, 172.6), None, (("Value", "Reroute.044", "Output"), ("Value#1", "Index", "Index"), )),
            "Math.012": ("ShaderNodeMath", (1793.97, -308.19), None, (("Value", "Reroute.039", "Output"), ("Value#1", "Evaluate at Index.003", "Value"), )),
            "Math.013": ("ShaderNodeMath", (1987.6, -365.89), None, (("Value", "Math.012", "Value"), ("Value#1", "Math.014", "Value"), )),
            "Math.014": ("ShaderNodeMath", (1793.97, -361.77), None, (("Value", "Evaluate at Index.004", "Value"), ("Value#1", "Evaluate at Index.003", "Value"), )),
            "Math.015": ("ShaderNodeMath", (1793.97, -415.36), None, (("Value", "Evaluate at Index.005", "Value"), ("Value#1", "Reroute.039", "Output"), )),
            "Math.016": ("ShaderNodeMath", (1985.99, -410.79), None, (("Value", "Math.015", "Value"), ("Value#1", "Math.017", "Value"), )),
            "Math.017": ("ShaderNodeMath", (1793.97, -468.94), None, (("Value", "Evaluate at Index.005", "Value"), ("Value#1", "Evaluate at Index.006", "Value"), )),
            "Math.018": ("ShaderNodeMath", (2242.56, -271.64), None, (("Value", "Math.013", "Value"), ("Value#1", "Evaluate at Index.007", "Value"), )),
            "Math.019": ("ShaderNodeMath", (2405.43, -294.76), None, (("Value", "Math.018", "Value"), ("Value#1", "Math.020", "Value"), )),
            "Math.020": ("ShaderNodeMath", (2241.56, -307.84), None, (("Value", "Math.016", "Value"), ("Value#1", "Evaluate at Index.008", "Value"), )),
            "Points": ("GeometryNodePoints", (295.12, -29.93), "Frame.002", (("Count", "Integer Math.011", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (970.88, -46.95), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Iterations", "Reroute.041", "Output"), ("Output", "Capture Attribute.001", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (3164.14, -90.02), None, (("Geometry", "Capture Attribute", "Geometry"), ("Output", "Capture Attribute", "Output"), ("d", "Integer Math.002", "Value"), )),
            "Reroute": ("NodeReroute", (377.62, -244.99), "Frame", (("Input", "Evaluate at Index.002", "Value"), )),
            "Reroute.001": ("NodeReroute", (457.08, -361.34), "Frame.002", (("Input", "Group.001", "Level 2 Index"), )),
            "Reroute.002": ("NodeReroute", (457.08, -392.34), "Frame.002", (("Input", "Group.001", "Level 3 Index"), )),
            "Reroute.003": ("NodeReroute", (36.49, -370.09), "Frame", (("Input", "Group Input", "Knot"), )),
            "Reroute.004": ("NodeReroute", (35.21, -80.57), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (35.21, -276.18), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (64.09, -100.47), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (64.09, -156.8), "Frame.001", ()),
            "Reroute.009": ("NodeReroute", (64.09, -296.09), "Frame.001", ()),
            "Reroute.010": ("NodeReroute", (64.09, -352.41), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (64.09, -213.13), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (64.09, -408.74), "Frame.001", ()),
            "Reroute.013": ("NodeReroute", (104.17, -41.06), "Frame.001", ()),
            "Reroute.014": ("NodeReroute", (100.86, -120.96), "Frame.001", ()),
            "Reroute.015": ("NodeReroute", (100.86, -174.03), "Frame.001", ()),
            "Reroute.016": ("NodeReroute", (100.86, -230.38), "Frame.001", ()),
            "Reroute.017": ("NodeReroute", (138.4, -120.96), "Frame.001", ()),
            "Reroute.018": ("NodeReroute", (175.95, -120.96), "Frame.001", ()),
            "Reroute.019": ("NodeReroute", (138.4, -174.03), "Frame.001", ()),
            "Reroute.020": ("NodeReroute", (175.95, -174.03), "Frame.001", ()),
            "Reroute.021": ("NodeReroute", (138.4, -230.38), "Frame.001", ()),
            "Reroute.022": ("NodeReroute", (175.95, -230.38), "Frame.001", ()),
            "Reroute.023": ("NodeReroute", (100.86, -318.61), "Frame.001", ()),
            "Reroute.024": ("NodeReroute", (138.4, -318.61), "Frame.001", ()),
            "Reroute.025": ("NodeReroute", (175.95, -318.61), "Frame.001", ()),
            "Reroute.026": ("NodeReroute", (100.86, -371.68), "Frame.001", ()),
            "Reroute.027": ("NodeReroute", (138.4, -371.68), "Frame.001", ()),
            "Reroute.028": ("NodeReroute", (175.95, -371.68), "Frame.001", ()),
            "Reroute.029": ("NodeReroute", (100.86, -428.03), "Frame.001", ()),
            "Reroute.030": ("NodeReroute", (138.4, -428.03), "Frame.001", ()),
            "Reroute.031": ("NodeReroute", (175.95, -428.03), "Frame.001", ()),
            "Reroute.032": ("NodeReroute", (457.08, -330.34), "Frame.002", (("Input", "Group.001", "Level 1 Index"), )),
            "Reroute.033": ("NodeReroute", (754.57, 247.3), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.034": ("NodeReroute", (736.12, 215.45), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.035": ("NodeReroute", (1358.29, -374.02), None, (("Input", "Repeat Input", "d"), )),
            "Reroute.039": ("NodeReroute", (1708.88, -260.97), None, (("Input", "Reroute.045", "Output"), )),
            "Reroute.040": ("NodeReroute", (1477.01, -487.24), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.041": ("NodeReroute", (918.48, -84.72), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.042": ("NodeReroute", (977.91, -27.31), None, (("Input", "Reroute.041", "Output"), )),
            "Reroute.043": ("NodeReroute", (1429.71, 215.45), None, (("Input", "Reroute.034", "Output"), )),
            "Reroute.044": ("NodeReroute", (3060.51, 394.68), None, (("Input", "Integer Math.010", "Value"), )),
            "Reroute.045": ("NodeReroute", (1453.67, 93.09), None, (("Input", "Evaluate at Index.002", "Value"), )),
            "Reroute.047": ("NodeReroute", (1821.6, -147.83), None, (("Input", "Repeat Input", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (3503.3, 338.96), None, (("Geometry", "Repeat Output", "Geometry"), ("Index", "Integer Math.012", "Value"), ("Value", "Repeat Output", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (660.39, 603.86), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Index", "Index.001", "Index"), ("Value", "Capture Attribute.001", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (2837.83, -301.51), None, (("Geometry", "Capture Attribute", "Geometry"), ("Index", "Integer Math.012", "Value"), ("Value", "Capture Attribute", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (2625.55, -55.65), None, (("False", "Reroute.047", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Math.019", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (234.88, 491.16), None, ()),
            "Viewer.001": ("GeometryNodeViewer", (1130.56, 804.31), None, ()),
        }