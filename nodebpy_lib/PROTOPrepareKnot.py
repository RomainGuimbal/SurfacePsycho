from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNURBSTBounds import SPNURBSTBounds
from nodebpy_lib.utils.knot_and_param.SPDemultiplyKnot import SPDemultiplyKnot


class PROTOPrepareKnot(CustomGeometryGroup):
    _name = "PROTO Prepare Knot"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_prepare_knot_nnnn", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry")
        count = tree.inputs.integer("Count", 0, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        knot_name = tree.inputs.string("Knot Name", "Knot")
        multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity")
        auto_knot_method = tree.inputs.menu("Auto Knot Method", "Even", description="Fallback when no custom knot", optional_label=True, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True, structure_type="SINGLE", force_non_field=True)
        periodic = tree.inputs.boolean("Periodic", False, structure_type="SINGLE", force_non_field=True)
        knot_support = tree.outputs.geometry("Knot Support")
        knot = tree.outputs.float("Knot")
        unique_knot = tree.outputs.float("Unique Knot")
        multiplicity = tree.outputs.integer("Multiplicity")
        min_t = tree.outputs.float("Min t")
        max_t = tree.outputs.float("Max t")

        boolean_math = ((~clamped).props(hide=True) & periodic).props(hide=True)
        with g.Frame("Auto mult"):
            index = g.Index()
            reroute = g.Reroute(input=degree).props(width=19.0)
            integer_math = (count - reroute).props(hide=True)
            boolean_math_1 = (g.Compare.integer.equal(index, 0).o.result | g.Compare.integer.equal(index, integer_math).props(hide=True)).props(width=100.0, hide=True)
            switch = (index <= integer_math).props(hide=True).switch.integer(true=boolean_math_1.switch.integer(1, (reroute.o.output + 1).props(hide=True))).props(label="clear tail")
            switch_1 = g.Reroute(input=g.Reroute(input=clamped).props(width=19.0).o.output).props(width=19.0).o.output.switch.integer(1, switch).props(label="unclamped")
        index_1 = g.Index()
        with g.Frame("CP Distance"):
            menu_switch = g.MenuSwitch.boolean(auto_knot_method, {"Even": False, "CP Distance": True})
            reroute_1 = g.Reroute().props(label="TODO", width=19.0)
            reroute_2 = g.Reroute().props(label="TODO", width=19.0)
        with g.Frame("Custom Mult"):
            named_attribute = g.NamedAttribute.float(multiplicity_name).props(width=108.65)
            float_to_integer = g.FloatToInteger(float=g.Math.snap(named_attribute.o.attribute, 0.1).o.value * 10.0, rounding_mode="FLOOR")
            sample_index = g.SampleIndex.point.boolean(control_geometry, named_attribute.o.exists).props(hide=True)
        reroute_3 = g.Reroute(input=count).props(width=19.0)
        reroute_4 = g.Reroute(input=menu_switch.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=degree).props(width=19.0)
        with g.Frame("Clamped"):
            map_range = g.MapRange.float(g.Index(), reroute_5, reroute_3)
        with g.Frame("Unclamped / Cyclic"):
            map_range_1 = g.MapRange.float(g.Index(), from_max=reroute_3.o.output + reroute_5 - 1)
        with g.Frame("Cyclic unclamped"):
            map_range_2 = g.MapRange.float(g.Index(), from_max=(reroute_5.o.output * 2 + reroute_3).props(hide=True) - 1)
        reroute_6 = g.Reroute(input=control_geometry).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=clamped).props(width=19.0)
        with g.Frame("Auto unique knot"):
            integer_math_1 = (count - degree).props(hide=True)
            integer_math_2 = (integer_math_1 + 1).props(hide=True)
            reroute_9 = g.Reroute(input=boolean_math).props(width=19.0)
            switch_2 = reroute_8.o.output.switch.float(reroute_9.o.output.switch.float(map_range_1.o.result, map_range_2.o.result), g.MapRange.float(g.Index(), from_max=integer_math_1).o.result)
        reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        with g.Frame():
            named_attribute_1 = g.NamedAttribute.float(knot_name)
            reroute_11 = g.Reroute(input=named_attribute_1.o.attribute).props(label="Custom Knot", width=19.0)
            sample_index_1 = (reroute_10 >> g.SampleIndex.point.boolean(value=named_attribute_1.o.exists)).props(hide=True)
        switch_3 = reroute_9.o.output.switch.float(clamped.switch.float(map_range_1.o.result, map_range.o.result), map_range_2.o.result)
        switch_4 = reroute_4.o.output.switch.float(switch_3, reroute_1).props(label="Knot")
        switch_5 = (sample_index_1.o.value & sample_index).props(hide=True).switch.integer(switch_1, float_to_integer).props(label="Auto mult if no mult", width=137.0)
        with g.Frame("knot support"):
            reroute_12 = g.Reroute(input=g.Reroute(input=reroute_7.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            integer_math_3 = (g.IntegerMath.multiply(degree, (~reroute_8.o.output).props(hide=True)).props(hide=True).o.value * g.IntegerMath(value=boolean_math, value_001=1)).props(hide=True)
            sample_index_2 = g.SampleIndex.point.integer(reroute_12, switch_5.point.total() + integer_math_3 - count).props(hide=True)
            join_geometry = g.JoinGeometry((reroute_12, g.MeshLine(sample_index_2).props(hide=True)))
        attribute_statistic = g.AttributeStatistic.point.float(reroute_7, attribute=switch_5 > 0).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        reroute_14 = g.Reroute(input=switch_5).props(width=19.0)
        with g.Frame("Demultiply knots From Mult"):
            sp_demultiply_knot = SPDemultiplyKnot(**{"Unique Knot": reroute_13}, Multiplicity=reroute_14, **{"Multiplicity Length": attribute_statistic.o.sum}).props(width=219.53)
        reroute_15 = g.Reroute(input=g.Reroute(input=join_geometry.o.geometry).props(width=19.0).o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        sample_index_3 = g.SampleIndex.point.integer(reroute_15, reroute_14, index_1)
        switch_6 = reroute_4.o.output.switch.float(switch_2, reroute_2).props(label="Unique Knot")
        with g.Frame("Switch If Custom"):
            reroute_17 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            switch_7 = reroute_17.o.output.switch.float(switch_4, sp_demultiply_knot).props(label="Knot")
            switch_8 = reroute_17.o.output.switch.float(switch_6, reroute_13).props(label="Unique")
        sample_index_4 = g.SampleIndex.point.float(reroute_15, switch_7, index_1)
        switch_9 = reroute_17.o.output.switch.integer(integer_math_2, attribute_statistic.o.sum).props(label="Unique")
        sample_index_5 = g.SampleIndex.point.float(reroute_15, switch_8, index_1)
        sp_nurbs_t_bounds = SPNURBSTBounds(Degree=degree, **{"Unique knot": sample_index_5}, Multiplicity=sample_index_3, **{"Multiplicity Length": switch_9}).props(width=230.59)
        sample_index_6 = g.SampleIndex.point.float(reroute_16, sp_nurbs_t_bounds.o.min_t)
        sample_index_7 = g.SampleIndex.point.float(reroute_16, sp_nurbs_t_bounds.o.max_t)

        reroute_15 >> knot_support
        sample_index_4 >> knot
        sample_index_5 >> unique_knot
        sample_index_3 >> multiplicity
        sample_index_6 >> min_t
        sample_index_7 >> max_t

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (229.1, -107.02), "Frame.009", (("Value", "Switch.013", "Output"), )),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1629.82, -496.43), None, (("Attribute", "Compare.004", "Result"), ("Geometry", "Reroute.009", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (409.36, -109.51), "Frame.001", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (272.35, -624.54), None, (("Boolean", "Sample Index.017", "Value"), ("Boolean#1", "Sample Index.015", "Value"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (35.35, -353.73), "Frame.009", (("Boolean", "Reroute.021", "Output"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (-1152.1, -290.7), None, (("Boolean", "Group Input", "Clamped"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (-1142.11, -331.87), None, (("Boolean", "Boolean Math.010", "Boolean"), ("Boolean#1", "Group Input", "Periodic"), )),
            "Compare.001": ("FunctionNodeCompare", (234.39, -45.55), "Frame.001", (("A", "Index", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (236.73, -205.01), "Frame.001", (("A", "Index", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (534.47, -270.57), "Frame.001", (("A", "Index", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (1454.33, -600.91), None, (("A", "Switch.013", "Output"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (504.37, -118.88), "Frame.010", (("Float", "Math.002", "Value"), )),
            "Frame": ("NodeFrame", (412.55, -382.27), "Frame.006", ()),
            "Frame.001": ("NodeFrame", (-631.53, -888.4), None, ()),
            "Frame.002": ("NodeFrame", (37.65, 686.68), None, ()),
            "Frame.003": ("NodeFrame", (205.02, -36.04), "Frame.006", ()),
            "Frame.004": ("NodeFrame", (2445.72, 230.33), None, ()),
            "Frame.005": ("NodeFrame", (-150.88, 2234.88), None, ()),
            "Frame.006": ("NodeFrame", (-381.85, 1794.78), None, ()),
            "Frame.007": ("NodeFrame", (191.79, -716.86), "Frame.006", ()),
            "Frame.008": ("NodeFrame", (1986.88, 252.04), None, ()),
            "Frame.009": ("NodeFrame", (675.0, 363.21), None, ()),
            "Frame.010": ("NodeFrame", (-517.24, -570.14), None, ()),
            "Frame.012": ("NodeFrame", (-425.65, -312.35), None, ()),
            "Group": ("GeometryNodeGroup", (3032.97, -364.62), None, (("Degree", "Group Input", "Degree"), ("Multiplicity", "Sample Index.016", "Value"), ("Multiplicity Length", "Switch.006", "Output"), ("Unique knot", "Sample Index.014", "Value"), )),
            "Group Input": ("NodeGroupInput", (-1397.02, -106.97), None, ()),
            "Group Output": ("NodeGroupOutput", (3612.12, -35.57), None, (("Knot", "Sample Index.013", "Value"), ("Knot Support", "Reroute.004", "Output"), ("Max t", "Sample Index.019", "Value"), ("Min t", "Sample Index.018", "Value"), ("Multiplicity", "Sample Index.016", "Value"), ("Unique Knot", "Sample Index.014", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (30.14, -36.07), "Frame.008", (("Multiplicity", "Reroute.016", "Output"), ("Multiplicity Length", "Attribute Statistic", "Sum"), ("Unique Knot", "Reroute.015", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (44.95, -143.13), "Frame.001", ()),
            "Index.007": ("GeometryNodeInputIndex", (30.42, -119.25), "Frame", ()),
            "Index.008": ("GeometryNodeInputIndex", (180.92, -36.24), "Frame.003", ()),
            "Index.009": ("GeometryNodeInputIndex", (34.74, -160.08), "Frame.002", ()),
            "Index.010": ("GeometryNodeInputIndex", (2540.72, -190.14), None, ()),
            "Index.011": ("GeometryNodeInputIndex", (208.84, -96.27), "Frame.007", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (66.45, -276.5), "Frame.001", (("Value", "Group Input", "Count"), ("Value#1", "Reroute.010", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (47.68, -249.86), "Frame.002", (("Value", "Group Input", "Count"), ("Value#1", "Group Input", "Degree"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (244.58, -255.87), "Frame.001", (("Value", "Reroute.010", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (30.31, -152.52), "Frame.003", (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (577.07, -138.6), "Frame.009", (("Value", "Integer Math.009", "Value"), ("Value#1", "Group Input", "Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (205.94, -153.13), "Frame.003", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (40.37, -36.19), "Frame.007", (("Value", "Reroute.007", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (29.96, -194.92), "Frame.007", (("Value", "Integer Math.006", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (208.45, -164.06), "Frame.007", (("Value", "Integer Math.007", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (401.05, -143.04), "Frame.009", (("Value", "Accumulate Field", "Total"), ("Value#1", "Integer Math.013", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (30.36, -316.65), "Frame.009", (("Value", "Group Input", "Degree"), ("Value#1", "Boolean Math.009", "Boolean"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (50.79, -299.97), "Frame.002", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (221.79, -320.2), "Frame.009", (("Value", "Integer Math.010", "Value"), ("Value#1", "Integer Math.014", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (35.09, -404.68), "Frame.009", (("Value", "Boolean Math.011", "Boolean"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (930.14, -35.82), "Frame.009", (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Reroute", "Output"), )),
            "Map Range.002": ("ShaderNodeMapRange", (201.74, -36.26), "Frame", (("From Max", "Reroute.005", "Output"), ("From Min", "Reroute.007", "Output"), ("Value", "Index.007", "Index"), )),
            "Map Range.003": ("ShaderNodeMapRange", (400.85, -43.98), "Frame.003", (("From Max", "Integer Math.005", "Value"), ("Value", "Index.008", "Index"), )),
            "Map Range.004": ("ShaderNodeMapRange", (238.17, -36.14), "Frame.002", (("From Max", "Integer Math.001", "Value"), ("Value", "Index.009", "Index"), )),
            "Map Range.005": ("ShaderNodeMapRange", (429.06, -42.41), "Frame.007", (("From Max", "Integer Math.008", "Value"), ("Value", "Index.011", "Index"), )),
            "Math.001": ("ShaderNodeMath", (185.58, -110.28), "Frame.010", (("Value", "Named Attribute.007", "Attribute"), )),
            "Math.002": ("ShaderNodeMath", (346.86, -108.05), "Frame.010", (("Value", "Math.001", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (30.17, -93.52), "Frame.005", (("Menu", "Group Input", "Auto Knot Method"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (746.15, -178.8), "Frame.009", (("Count", "Sample Index", "Value"), )),
            "Named Attribute.005": ("GeometryNodeInputNamedAttribute", (30.38, -29.93), "Frame.012", (("Name", "Group Input", "Knot Name"), )),
            "Named Attribute.007": ("GeometryNodeInputNamedAttribute", (29.95, -36.23), "Frame.010", (("Name", "Group Input", "Multiplicity Name"), )),
            "Reroute": ("NodeReroute", (678.08, -91.06), "Frame.009", (("Input", "Reroute.014", "Output"), )),
            "Reroute.001": ("NodeReroute", (1952.81, 292.1), None, (("Input", "Join Geometry.001", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (838.26, -41.06), "Frame.005", ()),
            "Reroute.003": ("NodeReroute", (836.74, -101.08), "Frame.005", ()),
            "Reroute.004": ("NodeReroute", (2705.9, 284.77), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -575.15), "Frame.006", (("Input", "Group Input", "Count"), )),
            "Reroute.006": ("NodeReroute", (1526.94, 1143.02), None, (("Input", "Menu Switch", "Output"), )),
            "Reroute.007": ("NodeReroute", (71.05, -560.66), "Frame.006", (("Input", "Group Input", "Degree"), )),
            "Reroute.008": ("NodeReroute", (382.5, -41.82), "Frame.012", (("Input", "Named Attribute.005", "Attribute"), )),
            "Reroute.009": ("NodeReroute", (465.99, 168.34), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.010": ("NodeReroute", (37.12, -262.64), "Frame.001", (("Input", "Group Input", "Degree"), )),
            "Reroute.011": ("NodeReroute", (35.21, -137.9), "Frame.002", (("Input", "Boolean Math.011", "Boolean"), )),
            "Reroute.012": ("NodeReroute", (35.21, -233.29), "Frame.004", (("Input", "Sample Index.017", "Value"), )),
            "Reroute.013": ("NodeReroute", (-449.19, -58.76), None, (("Input", "Group Input", "Control Geometry"), )),
            "Reroute.014": ("NodeReroute", (192.68, -95.19), "Frame.009", (("Input", "Reroute.009", "Output"), )),
            "Reroute.015": ("NodeReroute", (1006.64, -457.62), "Frame.009", (("Input", "Reroute.008", "Output"), )),
            "Reroute.016": ("NodeReroute", (1701.84, -411.24), None, (("Input", "Switch.013", "Output"), )),
            "Reroute.017": ("NodeReroute", (3258.49, -313.9), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.021": ("NodeReroute", (97.67, -178.32), None, (("Input", "Group Input", "Clamped"), )),
            "Reroute.023": ("NodeReroute", (-288.32, -278.94), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.025": ("NodeReroute", (35.21, -41.06), "Frame.001", (("Input", "Group Input", "Clamped"), )),
            "Reroute.026": ("NodeReroute", (832.21, -47.49), "Frame.001", (("Input", "Reroute.025", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (744.97, -123.34), "Frame.009", (("Geometry", "Reroute", "Output"), ("Value", "Integer Math.004", "Value"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (2790.95, 302.79), None, (("Geometry", "Reroute.004", "Output"), ("Index", "Index.010", "Index"), ("Value", "Switch.005", "Output"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (2793.68, 82.13), None, (("Geometry", "Reroute.004", "Output"), ("Index", "Index.010", "Index"), ("Value", "Switch.003", "Output"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (498.91, -72.17), "Frame.010", (("Geometry", "Group Input", "Control Geometry"), ("Value", "Named Attribute.007", "Exists"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (2790.42, -132.76), None, (("Geometry", "Reroute.004", "Output"), ("Index", "Index.010", "Index"), ("Value", "Reroute.016", "Output"), )),
            "Sample Index.017": ("GeometryNodeSampleIndex", (235.3, -107.27), "Frame.012", (("Geometry", "Reroute.023", "Output"), ("Value", "Named Attribute.005", "Exists"), )),
            "Sample Index.018": ("GeometryNodeSampleIndex", (3374.01, -165.69), None, (("Geometry", "Reroute.017", "Output"), ("Value", "Group", "Min t"), )),
            "Sample Index.019": ("GeometryNodeSampleIndex", (3368.03, -376.81), None, (("Geometry", "Reroute.017", "Output"), ("Value", "Group", "Max t"), )),
            "Switch": ("GeometryNodeSwitch", (1557.26, 1146.36), None, (("False", "Switch.012", "Output"), ("Switch", "Reroute.006", "Output"), ("True", "Reroute.002", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (1043.26, -372.95), "Frame.006", (("False", "Map Range.003", "Result"), ("Switch", "Group Input", "Clamped"), ("True", "Map Range.002", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (56.84, -197.01), "Frame.004", (("False", "Switch.010", "Output"), ("Switch", "Reroute.012", "Output"), ("True", "Reroute.015", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (541.35, -97.74), "Frame.001", (("Switch", "Boolean Math", "Boolean"), ("True", "Integer Math.002", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (58.18, -35.81), "Frame.004", (("False", "Switch", "Output"), ("Switch", "Reroute.012", "Output"), ("True", "Group.006", "Knot"), )),
            "Switch.006": ("GeometryNodeSwitch", (2521.26, -454.29), None, (("False", "Integer Math.012", "Value"), ("Switch", "Reroute.012", "Output"), ("True", "Attribute Statistic", "Sum"), )),
            "Switch.007": ("GeometryNodeSwitch", (711.82, -101.19), "Frame.001", (("Switch", "Compare.003", "Result"), ("True", "Switch.004", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (894.45, -83.39), "Frame.001", (("Switch", "Reroute.026", "Output"), ("True", "Switch.007", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (1554.39, 977.75), None, (("False", "Switch.011", "Output"), ("Switch", "Reroute.006", "Output"), ("True", "Reroute.003", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (625.63, -72.29), "Frame.002", (("False", "Switch.014", "Output"), ("Switch", "Reroute.021", "Output"), ("True", "Map Range.004", "Result"), )),
            "Switch.012": ("GeometryNodeSwitch", (1014.13, -625.7), "Frame.006", (("False", "Switch.002", "Output"), ("Switch", "Reroute.011", "Output"), ("True", "Map Range.005", "Result"), )),
            "Switch.013": ("GeometryNodeSwitch", (539.63, -710.05), None, (("False", "Switch.009", "Output"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Float to Integer", "Integer"), )),
            "Switch.014": ("GeometryNodeSwitch", (459.58, -79.87), "Frame.002", (("False", "Map Range.003", "Result"), ("Switch", "Reroute.011", "Output"), ("True", "Map Range.005", "Result"), )),
        }