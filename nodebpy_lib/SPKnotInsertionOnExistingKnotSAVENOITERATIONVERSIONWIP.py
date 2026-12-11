from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotPositionFromUnique import SPKnotPositionFromUnique
from nodebpy_lib.utils.knot_and_param.SPMultiplicityLength import SPMultiplicityLength


class SPKnotInsertionOnExistingKnotSAVENOITERATIONVERSIONWIP(CustomGeometryGroup):
    _name = "SP - Knot Insertion on Existing Knot SAVE NO ITERATION VERSION WIP"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 380, "node_tool_idname": "geometry.sp_knot_insertion_on_existing_knot_save_no_iteration_version", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        degree = tree.inputs.integer("Degree", 1, structure_type="SINGLE", force_non_field=True)
        knot_support = tree.inputs.geometry("Knot support")
        knot = tree.inputs.float("Knot", 0.0)
        unique_knot = tree.inputs.float("Unique Knot", 0.0, hide_value=True)
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        added_unique_knot_index = tree.inputs.integer("Added Unique Knot Index", 0, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")
        multiplicity_1 = tree.outputs.integer("Multiplicity")

        sp_multiplicity_length = SPMultiplicityLength(Geometry=knot_support, Multiplicity=multiplicity).props(width=211.07)
        sp_knot_position_from_unique = SPKnotPositionFromUnique(Geometry=knot_support, Multiplicity=multiplicity, **{"Multiplicity Length": sp_multiplicity_length, "Unique Knot position": added_unique_knot_index}).props(width=255.89)
        with g.Frame():
            reroute = g.Reroute(input=g.Index().o.index).props(label="i", width=19.0)
            integer_math = g.Reroute(input=(reroute.o.output - 1).props(hide=True)).props(label="i-1", width=19.0).o.output.max(0).props(hide=True, mute=True)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=knot_support).props(width=19.0)
        reroute_3 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_4 = g.Reroute(input=sp_knot_position_from_unique.o.knot_position).props(label="Knot position", width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=degree).props(label="Degree", width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=g.Reroute(input=multiplicity).props(label="Mult", width=19.0).o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=g.Reroute(input=unique_knot).props(label="Unique", width=19.0).o.output).props(width=19.0)
        _reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        with g.Frame("Index Offset"):
            index = g.Index()
            integer_math_1 = g.IntegerMath.subtract(index, index >= reroute_13).props(hide=True)
        reroute_14 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        with g.Frame("Affected CP"):
            index_1 = g.Index()
            reroute_15 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            integer_math_2 = (reroute_15.o.output - g.Reroute(input=reroute_14.o.output).props(width=19.0)).props(hide=True)
            boolean_math = (index_1 >= integer_math_2) & (index_1 < reroute_15)
        reroute_16 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=g.Reroute(input=added_unique_knot_index).props(width=19.0).o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        with g.Frame("Mult"):
            integer_math_3 = g.IntegerMath(value=reroute_9, value_001=g.Compare.integer.equal(g.Index(), reroute_18).props(hide=True)).props(label="+1 on existing knot", hide=True)
            with g.Frame("Clamp mult"):
                (
                    integer_math_3.o.value.min((reroute_20.o.output + 1).props(hide=True)).props(hide=True)
                    >> multiplicity_1
                )
        sample_index = g.SampleIndex.point.float(knot_support, unique_knot, added_unique_knot_index).props(label="u", hide=True)
        reroute_21 = g.Reroute(input=sample_index.o.value).props(label="New Knot", width=19.0)
        with g.Frame("Alpha"):
            reroute_22 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_23 = g.Reroute(input=knot).props(width=19.0)
            reroute_24 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            integer_math_4 = (reroute_24.o.output + g.Reroute(input=reroute_6.o.output).props(width=19.0)).props(width=100.0, hide=True)
            reroute_25 = g.Reroute(input=g.SampleIndex.point.float(reroute_22, reroute_23, reroute_24).o.value).props(label="U_i", width=19.0)
            reroute_26 = g.Reroute(input=g.SampleIndex.point.float(reroute_22, reroute_23, integer_math_4).o.value).props(label="U_i+p", width=19.0)
            math_1 = g.Math.divide(g.Reroute(input=reroute_21.o.output).props(width=19.0).o.output - reroute_25, reroute_26.o.output - reroute_25, use_clamp=True)
        with g.Frame("Weight"):
            named_attribute = g.NamedAttribute.float("Weight")
            reroute_27 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_28 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_29 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_30 = g.Reroute(input=integer_math_1.o.value).props(width=19.0)
            reroute_31 = g.Reroute(input=boolean_math).props(width=19.0)
            reroute_32 = g.Reroute(input=math_1.o.value).props(width=19.0)
            switch = named_attribute.o.exists.switch.float(1.0, named_attribute.o.attribute)
            sample_index_1 = g.SampleIndex.point.float(reroute_27, switch, g.Index()).props(hide=True)
            with g.Frame():
                evaluate_at_index = sample_index_1.o.value.point.at(reroute_30).props(hide=True)
            mix = reroute_32.o.output.mix.float(g.SampleIndex.point.float(reroute_27, switch, reroute_28).props(hide=True), g.SampleIndex.point.float(reroute_27, switch, reroute_29).props(hide=True))
            switch_1 = reroute_31.o.output.switch.float(evaluate_at_index, mix)
        with g.Frame("Position"):
            position = g.Position()
            reroute_33 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.vector(reroute_33, position, g.Index()).props(hide=True)
            with g.Frame("Offset End CP"):
                evaluate_at_index_1 = sample_index_2.o.value.point.at(reroute_30).props(hide=True)
            vector_math = (position.o.position * switch).props(hide=True)
            mix_1 = reroute_32.o.output.mix.vector(g.SampleIndex.point.vector(reroute_33, vector_math, reroute_28).props(hide=True), g.SampleIndex.point.vector(reroute_33, vector_math, reroute_29).props(hide=True))
            switch_2 = reroute_31.o.output.switch.vector(evaluate_at_index_1, g.Reroute(input=mix_1 * (1.0 / mix).props(hide=True)).props(label="New CPs", width=19.0))
        with g.Frame("Needs +1 point"):
            sample_index_3 = g.SampleIndex.point.integer(reroute_7, reroute_8, reroute_17)
            boolean_math_1 = (~(sample_index_3 > reroute_19)).props(hide=True)
        with g.Frame("Set position"):
            reroute_34 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            domain_size = g.DomainSize(reroute_34).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = g.Compare.integer.equal((domain_size.o.point_count - 1).props(hide=True), g.Index()).props(hide=True)
            set_position = (
                g.Reroute(input=boolean_math_1).props(width=19.0).o.output.switch.geometry(reroute_34, g.ExtrudeMesh.vertices(reroute_34, compare, offset_scale=0.0))
                >> g.SetPosition(position=switch_2)
            )
        with g.Frame("Store Weight"):
            sample_index_4 = (reroute_16 >> g.SampleIndex.point.boolean(value=g.NamedAttribute.float("Weight").o.exists)).props(hide=True)
            reroute_35 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.float(reroute_35, name="Weight", value=switch_1).props(width=140.0)
            switch_3 = sample_index_4.o.value.switch.geometry(reroute_35, store_named_attribute).props(hide=True)
        reroute_36 = g.Reroute(input=g.Reroute(input=sample_index_3.o.value).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Skip"):
            boolean_math_2 = (g.Compare.integer.equal(reroute_10, 0).props(hide=True).o.result | (reroute_36 >= (reroute_20.o.output + 1).props(hide=True)).props(hide=True)).props(hide=True)
        boolean_math_2.switch.geometry(switch_3, control_geom) >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.006": ("FunctionNodeBooleanMath", (648.78, -136.57), "Frame.028", (("Boolean", "Compare.014", "Result"), ("Boolean#1", "Compare.018", "Result"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (383.96, -90.73), "Frame.034", (("Boolean", "Compare.024", "Result"), )),
            "Boolean Math.012": ("FunctionNodeBooleanMath", (360.57, -61.84), "Frame.038", (("Boolean", "Compare.027", "Result"), ("Boolean#1", "Compare.030", "Result"), )),
            "Compare": ("FunctionNodeCompare", (32.02, -128.26), "Frame.031", (("A", "Index", "Index"), ("B", "Reroute.004", "Output"), )),
            "Compare.014": ("FunctionNodeCompare", (441.39, -44.51), "Frame.028", (("A", "Index.008", "Index"), ("B", "Integer Math.021", "Value"), )),
            "Compare.017": ("FunctionNodeCompare", (192.35, -84.64), "Frame.027", (("A", "Index.012", "Index"), ("B", "Reroute.124", "Output"), )),
            "Compare.018": ("FunctionNodeCompare", (439.97, -224.82), "Frame.028", (("A", "Index.008", "Index"), ("B", "Reroute.125", "Output"), )),
            "Compare.023": ("FunctionNodeCompare", (98.62, -374.78), "Frame.030", (("A", "Integer Math.015", "Value"), ("B", "Index.015", "Index"), )),
            "Compare.024": ("FunctionNodeCompare", (201.08, -51.19), "Frame.034", (("A", "Sample Index.019", "Value"), ("B", "Reroute.161", "Output"), )),
            "Compare.027": ("FunctionNodeCompare", (188.53, -83.29), "Frame.038", (("A", "Reroute.001", "Output"), )),
            "Compare.030": ("FunctionNodeCompare", (191.72, -40.23), "Frame.038", (("A", "Reroute", "Output"), ("B", "Integer Math.024", "Value"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (98.62, -520.54), "Frame.030", (("Geometry", "Reroute.145", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (30.42, -39.85), "Frame.023", (("Index", "Reroute.102", "Output"), ("Value", "Sample Index.011", "Value"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (29.99, -34.2), "Frame.025", (("Index", "Reroute.102", "Output"), ("Value", "Sample Index.012", "Value"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (99.26, -147.56), "Frame.030", (("Mesh", "Reroute.145", "Output"), ("Selection", "Compare.023", "Result"), )),
            "Frame.017": ("NodeFrame", (423.95, -1717.91), None, ()),
            "Frame.022": ("NodeFrame", (1023.35, -565.02), None, ()),
            "Frame.023": ("NodeFrame", (1043.47, -36.04), "Frame.022", ()),
            "Frame.024": ("NodeFrame", (918.53, -1120.15), None, ()),
            "Frame.025": ("NodeFrame", (1174.24, -61.18), "Frame.024", ()),
            "Frame.026": ("NodeFrame", (5.82, -1197.21), None, ()),
            "Frame.027": ("NodeFrame", (1492.41, -1734.32), None, ()),
            "Frame.028": ("NodeFrame", (1431.53, -2016.63), None, ()),
            "Frame.029": ("NodeFrame", (3997.59, -834.79), None, ()),
            "Frame.030": ("NodeFrame", (3241.63, -413.96), None, ()),
            "Frame.031": ("NodeFrame", (4137.35, -1301.44), None, ()),
            "Frame.034": ("NodeFrame", (2990.65, -1245.67), None, ()),
            "Frame.035": ("NodeFrame", (358.41, -36.04), "Frame.031", ()),
            "Frame.038": ("NodeFrame", (4177.06, -1559.82), None, ()),
            "Group Input.003": ("NodeGroupInput", (-1136.06, -1440.11), None, ()),
            "Group Output.001": ("NodeGroupOutput", (5193.15, -1496.7), None, (("Geometry", "Switch.019", "Output"), ("Multiplicity", "Integer Math.017", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (-441.46, -1704.48), None, (("Geometry", "Group Input.003", "Knot support"), ("Multiplicity", "Group Input.003", "Multiplicity"), ("Multiplicity Length", "Group.002", "Length"), ("Unique Knot position", "Group Input.003", "Added Unique Knot Index"), )),
            "Group.002": ("GeometryNodeGroup", (-719.38, -1759.38), None, (("Geometry", "Group Input.003", "Knot support"), ("Multiplicity", "Group Input.003", "Multiplicity"), )),
            "Index": ("GeometryNodeInputIndex", (30.25, -59.61), "Frame.031", ()),
            "Index.007": ("GeometryNodeInputIndex", (30.31, -56.38), "Frame.026", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.04, -260.67), "Frame.028", ()),
            "Index.009": ("GeometryNodeInputIndex", (175.36, -107.61), "Frame.024", ()),
            "Index.012": ("GeometryNodeInputIndex", (30.42, -36.28), "Frame.027", ()),
            "Index.013": ("GeometryNodeInputIndex", (302.72, -275.68), "Frame.022", ()),
            "Index.015": ("GeometryNodeInputIndex", (94.66, -413.53), "Frame.030", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (348.02, -70.76), "Frame.027", (("Value", "Index.012", "Index"), ("Value#1", "Compare.017", "Result"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (211.2, -82.4), "Frame.031", (("Value", "Reroute.002", "Output"), ("Value#1", "Compare", "Result"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (105.17, -414.43), "Frame.017", (("Value", "Reroute.091", "Output"), ("Value#1", "Reroute.144", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (243.76, -53.0), "Frame.026", (("Value", "Reroute.071", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (98.62, -481.22), "Frame.030", (("Value", "Domain Size.002", "Point Count"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (31.0, -40.07), "Frame.035", (("Value", "Integer Math.004", "Value"), ("Value#1", "Integer Math.018", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (30.09, -79.09), "Frame.035", (("Value", "Reroute.175", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (230.08, -133.43), "Frame.028", (("Value", "Reroute.125", "Output"), ("Value#1", "Reroute.119", "Output"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (456.02, -34.23), "Frame.026", (("Value", "Reroute.107", "Output"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (30.14, -44.34), "Frame.038", (("Value", "Reroute.175", "Output"), )),
            "Math.004": ("ShaderNodeMath", (484.04, -36.21), "Frame.017", (("Value", "Reroute.109", "Output"), ("Value#1", "Reroute.087", "Output"), )),
            "Math.005": ("ShaderNodeMath", (665.15, -100.45), "Frame.017", (("Value", "Math.004", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (477.63, -201.2), "Frame.017", (("Value", "Reroute.088", "Output"), ("Value#1", "Reroute.087", "Output"), )),
            "Math.007": ("ShaderNodeMath", (870.02, -370.81), "Frame.022", (("Value#1", "Mix.003", "Result"), )),
            "Mix.002": ("ShaderNodeMix", (837.7, -150.42), "Frame.022", (("A#1", "Sample Index.016", "Value"), ("B#1", "Sample Index.014", "Value"), ("Factor", "Reroute.104", "Output"), )),
            "Mix.003": ("ShaderNodeMix", (790.93, -165.77), "Frame.024", (("A", "Sample Index.017", "Value"), ("B", "Sample Index.015", "Value"), ("Factor", "Reroute.104", "Output"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (30.03, -190.8), "Frame.024", ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (30.33, -192.08), "Frame.029", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.24, -203.34), "Frame.022", ()),
            "Reroute": ("NodeReroute", (4124.71, -1525.93), None, (("Input", "Reroute.173", "Output"), )),
            "Reroute.001": ("NodeReroute", (4047.97, -1627.13), None, (("Input", "Reroute.117", "Output"), )),
            "Reroute.002": ("NodeReroute", (4067.16, -1601.83), None, (("Input", "Reroute.114", "Output"), )),
            "Reroute.003": ("NodeReroute", (4086.34, -1576.53), None, (("Input", "Reroute.120", "Output"), )),
            "Reroute.004": ("NodeReroute", (3951.97, -1659.51), None, (("Input", "Reroute.146", "Output"), )),
            "Reroute.071": ("NodeReroute", (194.76, -90.75), "Frame.026", (("Input", "Index.007", "Index"), )),
            "Reroute.078": ("NodeReroute", (29.85, -1505.39), None, (("Input", "Group Input.003", "Knot support"), )),
            "Reroute.087": ("NodeReroute", (428.34, -195.67), "Frame.017", (("Input", "Sample Index.010", "Value"), )),
            "Reroute.088": ("NodeReroute", (422.24, -288.02), "Frame.017", (("Input", "Sample Index.013", "Value"), )),
            "Reroute.089": ("NodeReroute", (35.21, -240.39), "Frame.017", (("Input", "Reroute.078", "Output"), )),
            "Reroute.090": ("NodeReroute", (38.66, -261.94), "Frame.017", (("Input", "Group Input.003", "Knot"), )),
            "Reroute.091": ("NodeReroute", (74.58, -137.6), "Frame.017", (("Input", "Reroute.108", "Output"), )),
            "Reroute.092": ("NodeReroute", (761.77, -1051.38), None, (("Input", "Group Input.003", "Control Geom"), )),
            "Reroute.093": ("NodeReroute", (34.4, -1599.46), None, (("Input", "Group.001", "Knot position"), )),
            "Reroute.094": ("NodeReroute", (1477.04, -98.4), "Frame.024", (("Input", "Boolean Math.006", "Boolean"), )),
            "Reroute.096": ("NodeReroute", (1324.97, -1617.13), None, (("Input", "Reroute.093", "Output"), )),
            "Reroute.097": ("NodeReroute", (407.21, -45.86), "Frame.024", (("Input", "Reroute.092", "Output"), )),
            "Reroute.098": ("NodeReroute", (399.48, -160.22), "Frame.022", (("Input", "Reroute.092", "Output"), )),
            "Reroute.099": ("NodeReroute", (28.38, -1483.44), None, (("Input", "Group Input.003", "Degree"), )),
            "Reroute.100": ("NodeReroute", (82.98, -1531.91), None, (("Input", "Reroute.099", "Output"), )),
            "Reroute.101": ("NodeReroute", (2962.23, -1066.62), None, (("Input", "Reroute.092", "Output"), )),
            "Reroute.102": ("NodeReroute", (1096.36, -101.61), "Frame.024", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.103": ("NodeReroute", (1349.37, -228.33), "Frame.022", (("Input", "Vector Math.002", "Vector"), )),
            "Reroute.104": ("NodeReroute", (670.96, -300.86), "Frame.024", (("Input", "Math.005", "Value"), )),
            "Reroute.105": ("NodeReroute", (179.86, -52.28), "Frame.024", (("Input", "Integer Math.023", "Value"), )),
            "Reroute.106": ("NodeReroute", (203.52, -76.07), "Frame.024", (("Input", "Reroute.108", "Output"), )),
            "Reroute.107": ("NodeReroute", (410.54, -58.15), "Frame.026", (("Input", "Integer Math.014", "Value"), )),
            "Reroute.108": ("NodeReroute", (409.18, -99.08), "Frame.026", (("Input", "Reroute.071", "Output"), )),
            "Reroute.109": ("NodeReroute", (38.17, -293.68), "Frame.017", (("Input", "Reroute.122", "Output"), )),
            "Reroute.113": ("NodeReroute", (34.26, -1571.25), None, (("Input", "Group Input.003", "Multiplicity"), )),
            "Reroute.114": ("NodeReroute", (2896.56, -1618.16), None, (("Input", "Reroute.113", "Output"), )),
            "Reroute.116": ("NodeReroute", (119.91, -53.24), "Frame.029", (("Input", "Set Position.001", "Geometry"), )),
            "Reroute.117": ("NodeReroute", (2894.03, -1644.8), None, (("Input", "Reroute.096", "Output"), )),
            "Reroute.119": ("NodeReroute", (107.5, -41.06), "Frame.028", (("Input", "Reroute.129", "Output"), )),
            "Reroute.120": ("NodeReroute", (2902.15, -1590.8), None, (("Input", "Reroute.123", "Output"), )),
            "Reroute.122": ("NodeReroute", (51.46, -1666.54), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.123": ("NodeReroute", (32.79, -1549.29), None, (("Input", "Group Input.003", "Unique Knot"), )),
            "Reroute.124": ("NodeReroute", (1396.69, -1949.95), None, (("Input", "Reroute.096", "Output"), )),
            "Reroute.125": ("NodeReroute", (65.91, -192.59), "Frame.028", (("Input", "Reroute.124", "Output"), )),
            "Reroute.129": ("NodeReroute", (1410.25, -1547.69), None, (("Input", "Reroute.100", "Output"), )),
            "Reroute.130": ("NodeReroute", (3951.3, -1064.48), None, (("Input", "Reroute.101", "Output"), )),
            "Reroute.144": ("NodeReroute", (43.15, -215.41), "Frame.017", (("Input", "Reroute.100", "Output"), )),
            "Reroute.145": ("NodeReroute", (35.21, -149.73), "Frame.030", (("Input", "Reroute.101", "Output"), )),
            "Reroute.146": ("NodeReroute", (2890.31, -1677.08), None, (("Input", "Reroute.147", "Output"), )),
            "Reroute.147": ("NodeReroute", (256.98, -1634.61), None, (("Input", "Group Input.003", "Added Unique Knot Index"), )),
            "Reroute.160": ("NodeReroute", (269.98, -341.95), "Frame.030", (("Input", "Boolean Math.010", "Boolean"), )),
            "Reroute.161": ("NodeReroute", (2906.39, -1562.41), None, (("Input", "Reroute.129", "Output"), )),
            "Reroute.173": ("NodeReroute", (3194.12, -1538.82), None, (("Input", "Sample Index.019", "Value"), )),
            "Reroute.175": ("NodeReroute", (4105.53, -1551.23), None, (("Input", "Reroute.161", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-676.8, -1647.96), None, (("Geometry", "Group Input.003", "Knot support"), ("Index", "Group Input.003", "Added Unique Knot Index"), ("Value", "Group Input.003", "Unique Knot"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (239.39, -47.12), "Frame.017", (("Geometry", "Reroute.089", "Output"), ("Index", "Reroute.091", "Output"), ("Value", "Reroute.090", "Output"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (484.26, -231.66), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Index.013", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (471.91, -122.58), "Frame.024", (("Geometry", "Reroute.097", "Output"), ("Index", "Index.009", "Index"), ("Value", "Switch.012", "Output"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (233.7, -263.34), "Frame.017", (("Geometry", "Reroute.089", "Output"), ("Index", "Integer Math.013", "Value"), ("Value", "Reroute.090", "Output"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (484.26, -193.05), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Reroute.106", "Output"), ("Value", "Vector Math.003", "Vector"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (471.91, -83.96), "Frame.024", (("Geometry", "Reroute.097", "Output"), ("Index", "Reroute.106", "Output"), ("Value", "Switch.012", "Output"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (484.26, -154.44), "Frame.022", (("Geometry", "Reroute.098", "Output"), ("Index", "Reroute.105", "Output"), ("Value", "Vector Math.003", "Vector"), )),
            "Sample Index.017": ("GeometryNodeSampleIndex", (471.91, -45.34), "Frame.024", (("Geometry", "Reroute.097", "Output"), ("Index", "Reroute.105", "Output"), ("Value", "Switch.012", "Output"), )),
            "Sample Index.018": ("GeometryNodeSampleIndex", (199.97, -103.18), "Frame.029", (("Geometry", "Reroute.130", "Output"), ("Value", "Named Attribute.003", "Exists"), )),
            "Sample Index.019": ("GeometryNodeSampleIndex", (30.11, -35.93), "Frame.034", (("Geometry", "Reroute.101", "Output"), ("Index", "Reroute.146", "Output"), ("Value", "Reroute.114", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (506.76, -143.65), "Frame.030", (("Geometry", "Switch.014", "Output"), ("Position", "Switch.005", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (203.27, -151.54), "Frame.029", (("Geometry", "Reroute.116", "Output"), ("Value", "Switch.011", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (1440.05, -86.08), "Frame.022", (("False", "Evaluate at Index.004", "Value"), ("Switch", "Reroute.094", "Output"), ("True", "Reroute.103", "Output"), )),
            "Switch.011": ("GeometryNodeSwitch", (1534.45, -105.51), "Frame.024", (("False", "Evaluate at Index.005", "Value"), ("Switch", "Reroute.094", "Output"), ("True", "Mix.003", "Result"), )),
            "Switch.012": ("GeometryNodeSwitch", (206.81, -176.73), "Frame.024", (("Switch", "Named Attribute.002", "Exists"), ("True", "Named Attribute.002", "Attribute"), )),
            "Switch.013": ("GeometryNodeSwitch", (391.55, -45.12), "Frame.029", (("False", "Reroute.116", "Output"), ("Switch", "Sample Index.018", "Value"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.014": ("GeometryNodeSwitch", (307.7, -36.25), "Frame.030", (("False", "Reroute.145", "Output"), ("Switch", "Reroute.160", "Output"), ("True", "Extrude Mesh.001", "Mesh"), )),
            "Switch.019": ("GeometryNodeSwitch", (4944.31, -1562.28), None, (("False", "Switch.013", "Output"), ("Switch", "Boolean Math.012", "Boolean"), ("True", "Group Input.004", "Control Geom"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1136.2, -197.78), "Frame.022", (("Scale", "Math.007", "Value"), ("Vector", "Mix.002", "Result#1"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (259.0, -199.11), "Frame.022", (("Scale", "Switch.012", "Output"), ("Vector", "Position.001", "Position"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.004",
                "location": (4741.44, -1671.18),
                "parent": None,
                "links": [
                    ("Control Geom", "Switch.019", "True"),
                ],
            },
        ]