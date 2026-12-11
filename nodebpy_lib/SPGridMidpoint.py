from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPGridMidpoint(CustomGeometryGroup):
    _name = "SP - Grid Midpoint"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_grid_midpoint", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        side_midpoint = tree.outputs.vector("Side Midpoint")

        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": geometry})
        with g.Frame():
            integer_math = (sp_retrieve_grid_size.o.u_count % 2).props(hide=True)
            integer_math_1 = (sp_retrieve_grid_size.o.v_count % 2).props(hide=True)
            boolean_math = (g.BooleanMath.l_not(integer_math).props(hide=True).o.boolean & integer_math_1).props(hide=True)
            boolean_math_1 = g.BooleanMath(boolean=integer_math, boolean_001=g.BooleanMath.l_not(integer_math_1).props(hide=True)).props(hide=True)
            integer_math_2 = g.IntegerMath(value=g.BooleanMath(boolean=integer_math, boolean_001=integer_math_1).props(hide=True), value_001=g.IntegerMath.multiply(boolean_math, 2).props(hide=True)).props(hide=True)
            integer_math_3 = (integer_math_2.o.value + g.IntegerMath.multiply(boolean_math_1, 3).props(hide=True)).props(hide=True)
        integer_math_4 = sp_retrieve_grid_size.o.u_count - 1
        integer_math_5 = integer_math_4 // 2
        integer_math_6 = sp_retrieve_grid_size.o.v_count - 1
        integer_math_7 = integer_math_6 // 2
        integer_math_8 = integer_math_4.divide_ceiling(2)
        integer_math_9 = integer_math_6.divide_ceiling(2)
        reroute = g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)
        integer_math_10 = (integer_math_5 + (reroute.o.output * integer_math_7).props(hide=True)).props(hide=True)
        integer_math_11 = (integer_math_8 + (reroute.o.output * integer_math_9).props(hide=True)).props(hide=True)
        integer_math_12 = (integer_math_8 + (reroute.o.output * integer_math_7).props(hide=True)).props(width=125.08, hide=True)
        integer_math_13 = (integer_math_5 + (reroute.o.output * integer_math_9).props(hide=True)).props(hide=True)
        with g.Frame():
            reroute_1 = g.Reroute(input=geometry).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_1, g.Position(), integer_math_10)
            sample_index_1 = g.SampleIndex.point.vector(reroute_1, g.Position(), integer_math_12)
            mix = g.Mix.vector(0.5, sample_index, sample_index_1)
            sample_index_2 = g.SampleIndex.point.vector(reroute_1, g.Position(), integer_math_11)
            mix_1 = g.Mix.vector(0.5, sample_index_1, sample_index_2)
            mix_2 = g.Mix.vector(0.5, sample_index_2, g.SampleIndex.point.vector(reroute_1, g.Position(), integer_math_13))
            mix_3 = g.Mix.vector(0.5, mix.o.result_vector, mix_2.o.result_vector)
        (
            g.IndexSwitch.vector(integer_math_3, (mix_3.o.result_vector, sample_index, mix.o.result_vector, mix_1.o.result_vector))
            >> side_midpoint
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (428.02, -34.43), "Frame.001", (("Boolean", "Integer Math.004", "Value"), ("Boolean#1", "Integer Math.007", "Value"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (435.91, -112.86), "Frame.001", (("Boolean", "Boolean Math.005", "Boolean"), ("Boolean#1", "Integer Math.007", "Value"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (257.24, -107.77), "Frame.001", (("Boolean", "Integer Math.004", "Value"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (438.44, -165.03), "Frame.001", (("Boolean", "Integer Math.004", "Value"), ("Boolean#1", "Boolean Math.007", "Boolean"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (257.24, -182.67), "Frame.001", (("Boolean", "Integer Math.007", "Value"), )),
            "Frame": ("NodeFrame", (1823.29, -407.65), None, ()),
            "Frame.001": ("NodeFrame", (1777.76, -105.56), None, ()),
            "Group Input": ("NodeGroupInput", (347.44, -479.85), None, ()),
            "Group Output": ("NodeGroupOutput", (3371.69, -512.42), None, (("Side Midpoint", "Index Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (659.08, -561.56), None, (("Mesh Grid", "Group Input", "Geometry"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (3075.12, -479.1), None, (("0", "Mix.002", "Result#1"), ("1", "Sample Index.002", "Value"), ("2", "Mix", "Result#1"), ("3", "Mix.003", "Result#1"), ("Index", "Integer Math.011", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (1633.17, -644.74), None, (("Value", "Integer Math.002", "Value"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1424.95, -654.01), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1049.52, -591.68), None, (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1044.01, -867.41), None, (("Value", "Integer Math.006", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (33.1, -59.45), "Frame.001", (("Value", "Group.001", "U Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (885.17, -570.42), None, (("Value", "Group.001", "U Count"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (853.68, -780.86), None, (("Value", "Group.001", "V Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (29.96, -193.24), "Frame.001", (("Value", "Group.001", "V Count"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (617.04, -118.4), "Frame.001", (("Value", "Boolean Math.003", "Boolean"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (775.21, -94.0), "Frame.001", (("Value", "Boolean Math", "Boolean"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (614.52, -166.37), "Frame.001", (("Value", "Boolean Math.006", "Boolean"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (932.53, -120.93), "Frame.001", (("Value", "Integer Math.009", "Value"), ("Value#1", "Integer Math.010", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (1633.17, -995.59), None, (("Value", "Integer Math.014", "Value"), ("Value#1", "Integer Math.013", "Value"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (1424.95, -1003.26), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Integer Math.015", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (1045.58, -726.78), None, (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (1043.1, -1004.62), None, (("Value", "Integer Math.006", "Value"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (1633.17, -827.04), None, (("Value", "Integer Math.014", "Value"), ("Value#1", "Integer Math.017", "Value"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (1424.95, -820.17), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (1633.17, -1177.89), None, (("Value", "Integer Math.002", "Value"), ("Value#1", "Integer Math.020", "Value"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (1424.95, -1169.42), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Integer Math.015", "Value"), )),
            "Mix": ("ShaderNodeMix", (491.48, -135.59), "Frame", (("A#1", "Sample Index.002", "Value"), ("B#1", "Sample Index.003", "Value"), )),
            "Mix.001": ("ShaderNodeMix", (486.89, -358.13), "Frame", (("A#1", "Sample Index.004", "Value"), ("B#1", "Sample Index.005", "Value"), )),
            "Mix.002": ("ShaderNodeMix", (681.7, -197.18), "Frame", (("A#1", "Mix", "Result#1"), ("B#1", "Mix.001", "Result#1"), )),
            "Mix.003": ("ShaderNodeMix", (641.49, -606.84), "Frame", (("A#1", "Sample Index.003", "Value"), ("B#1", "Sample Index.004", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (30.05, -150.59), "Frame", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.05, -359.43), "Frame", ()),
            "Position.002": ("GeometryNodeInputPosition", (30.05, -568.27), "Frame", ()),
            "Position.003": ("GeometryNodeInputPosition", (30.05, -777.11), "Frame", ()),
            "Reroute": ("NodeReroute", (186.95, -123.61), "Frame", (("Input", "Group Input", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (1320.91, -656.01), None, (("Input", "Group.001", "U Count"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (228.99, -30.39), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (228.99, -240.25), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math.016", "Value"), ("Value", "Position.001", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (228.99, -450.1), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math.012", "Value"), ("Value", "Position.002", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (228.99, -659.96), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math.019", "Value"), ("Value", "Position.003", "Position"), )),
        }