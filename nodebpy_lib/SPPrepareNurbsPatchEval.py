from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPParameterRangeFromKnot import SPParameterRangeFromKnot
from nodebpy_lib.SPParameterRangeFromKnotALT import SPParameterRangeFromKnotALT
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPPrepareNurbsPatchEval(CustomGeometryGroup):
    _name = "SP - Prepare Nurbs Patch Eval"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_prepare_nurbs_patch_eval", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        uv_mesh = tree.inputs.geometry("UV Mesh")
        cp_virtual_count = tree.outputs.integer("CP Virtual Count")
        cp_index = tree.outputs.integer("CP Index")
        t_count = tree.outputs.integer("t Count")
        t_index = tree.outputs.integer("t Index", description="Row of vertex (0,0,0,1,1,1...)")
        virtual_u_count = tree.outputs.integer("Virtual U Count")
        virtual_v_count = tree.outputs.integer("Virtual V Count")
        u = tree.outputs.float("u")
        v = tree.outputs.float("v")

        reroute = g.Reroute(input=uv_mesh).props(width=19.0)
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
        degree_u = separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        degree_v = separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        clamped_u = separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        clamped_v = separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        cyclic_u = separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        cyclic_v = separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        with g.Frame("Knot mode"):
            with g.Frame():
                with g.Frame():
                    _reroute_1 = g.Reroute().props(label="Cyclic", width=19.0)
                    _reroute_2 = g.Reroute().props(label="3", width=19.0)
                    _reroute_3 = g.Reroute().props(label="2", width=19.0)
                with g.Frame():
                    _reroute_4 = g.Reroute().props(label="Clamped", width=19.0)
                    _reroute_5 = g.Reroute().props(label="3", width=19.0)
                    _reroute_6 = g.Reroute().props(label="1", width=19.0)
                _reroute_7 = g.Reroute().props(label="0", width=19.0)
            reroute_8 = g.Reroute(input=cyclic_u.output).props(width=19.0)
            integer_math = g.IntegerMath(value=g.Reroute(input=clamped_u.output).props(width=19.0), value_001=g.IntegerMath(value=reroute_8, value_001=reroute_8).props(width=100.0, hide=True)).props(hide=True)
            reroute_9 = g.Reroute(input=cyclic_v.output).props(width=19.0)
            integer_math_1 = g.IntegerMath(value=g.Reroute(input=clamped_v.output).props(width=19.0), value_001=g.IntegerMath(value=reroute_9, value_001=reroute_9).props(width=100.0, hide=True)).props(hide=True)
        reroute_10 = g.Reroute(input=grid.output).props(width=19.0)
        reroute_11 = g.Reroute(input=clamped_u.output).props(width=19.0)
        reroute_12 = g.Reroute(input=g.Reroute(input=cyclic_v.output).props(width=19.0).o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=g.Reroute(input=cyclic_u.output).props(width=19.0).o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=degree_v.output).props(label="Degree V", width=19.0)
        reroute_15 = g.Reroute(input=g.Reroute(input=reroute_14.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=v_count.output).props(label="V Count", width=19.0)
        reroute_17 = g.Reroute(input=u_count.output).props(label="U Count", width=19.0)
        reroute_18 = g.Reroute(input=degree_u.output).props(label="Degree U", width=19.0)
        with g.Frame("Virtual CP Count"):
            reroute_19 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            index_switch = g.IndexSwitch.integer(integer_math_1, (reroute_19, reroute_19, (reroute_19.o.output + reroute_14).props(label="+p", width=100.0, hide=True), (reroute_19.o.output + 1).props(width=100.0, hide=True)))
            reroute_20 = g.Reroute(input=index_switch.o.output).props(label="Virtual V Count", width=19.0)
            reroute_21 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
            index_switch_1 = g.IndexSwitch.integer(integer_math, (reroute_21, reroute_21, (reroute_21.o.output + reroute_18).props(label="+p", width=100.0, hide=True), (reroute_21.o.output + 1).props(width=100.0, hide=True)))
            reroute_22 = g.Reroute(input=index_switch_1.o.output).props(label="Virtual U Count", width=19.0)
        with g.Frame():
            domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_23 = g.Reroute(input=domain_size.o.point_count).props(label="t count", width=19.0)
            reroute_24 = g.Reroute(input=(reroute_22.o.output * reroute_20).props(width=100.0, hide=True)).props(label="Virtual CP Count", width=19.0)
        (
            g.Reroute(input=g.Reroute(input=reroute_23.o.output).props(width=19.0).o.output).props(width=19.0)
            >> t_count
        )
        reroute_25 = g.Reroute(input=g.Reroute(input=reroute_20.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
        reroute_27 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=reroute_26.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_24})
        reroute_29 = g.Reroute(input=g.Reroute(input=reroute_22.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("t"):
            reroute_30 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            reroute_31 = g.Reroute(input=reroute_28.o.output).props(width=19.0)
            sp_parameter_range_from_knot = SPParameterRangeFromKnot(Degree=reroute_31, Support=reroute_30).props(width=254.69)
            value = g.SampleIndex.point.vector(reroute, g.Position(), g.Index()).o.value
            (
                SPParameterRangeFromKnotALT(t=value.x, **{"Knot Support": reroute_30}, Degree=reroute_31, **{"CP Count": g.Reroute(input=reroute_29.o.output).props(width=19.0), "From Min": sp_parameter_range_from_knot.o.min, "From Max": sp_parameter_range_from_knot.o.max}).props(width=240.0, mute=True)
                >> u
            )
            (
                SPParameterRangeFromKnotALT(t=value.y, **{"Knot Support": reroute_30}, Degree=g.Reroute(input=reroute_15.o.output).props(width=19.0), **{"CP Count": g.Reroute(input=reroute_25.o.output).props(width=19.0)}).props(width=240.0, mute=True)
                >> v
            )
        (
            g.Reroute(input=g.Reroute(input=reroute_24.o.output).props(width=19.0).o.output).props(width=19.0)
            >> cp_virtual_count
        )
        reroute_32 = g.Reroute(input=g.Reroute(input=reroute_17.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_33 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        reroute_34 = g.Reroute(input=reroute_33.o.output).props(width=19.0)
        with g.Frame("Index periodic U"):
            sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": g.Reroute(input=reroute_22.o.output).props(width=19.0)}, Index=sp_grid_coordinates.o.index_u)
            reroute_35 = g.Reroute(input=g.Reroute(input=reroute_32.o.output).props(width=19.0).o.output).props(width=19.0)
            integer_math_2 = g.IntegerMath.multiply((sp_grid_coordinates_1.o.index_u >= reroute_35).props(hide=True), reroute_35).props(width=100.0, hide=True)
            reroute_36 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
            integer_math_3 = (reroute_36.o.output - (reroute_33.o.output - 1).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            _reroute_37 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
            switch = reroute_11.o.output.switch.integer(g.Reroute(input=reroute_27.o.output).props(width=19.0), integer_math_3).props(hide=True)
            integer_math_4 = (g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0).o.output - (sp_grid_coordinates_1.o.index_v * switch).props(hide=True)).props(width=100.0, hide=True)
            integer_math_5 = (integer_math_4 - integer_math_2).props(width=100.0, hide=True)
        with g.Frame("Index periodic V"):
            integer_math_6 = sp_grid_coordinates.o.index_u % (reroute_32.o.output * reroute_34).props(width=100.0, hide=True)
        (
            reroute_12.o.output.switch.integer(reroute_13.o.output.switch.integer(sp_grid_coordinates.o.index_u, integer_math_5), integer_math_6)
            >> cp_index
        )

        sp_grid_coordinates.o.index_v >> t_index
        reroute_29 >> virtual_u_count
        reroute_25 >> virtual_v_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (711.3, -235.7), "Frame.008", (("A", "Group.008", "Index U"), ("B", "Reroute.036", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (30.09, -89.44), "Frame", (("Geometry", "Reroute.027", "Output"), )),
            "Frame": ("NodeFrame", (-190.06, 562.55), None, ()),
            "Frame.004": ("NodeFrame", (329.82, -236.08), None, ()),
            "Frame.005": ("NodeFrame", (-968.47, 553.27), None, ()),
            "Frame.008": ("NodeFrame", (-124.43, 1101.21), None, ()),
            "Frame.009": ("NodeFrame", (515.65, 518.86), None, ()),
            "Frame.010": ("NodeFrame", (30.18, -137.43), "Frame.012", ()),
            "Frame.011": ("NodeFrame", (175.48, -30.18), "Frame.012", ()),
            "Frame.012": ("NodeFrame", (42.84, -36.04), "Frame.013", ()),
            "Frame.013": ("NodeFrame", (-1450.1, 707.3), None, ()),
            "Group Input": ("NodeGroupInput", (-1904.57, 77.91), None, ()),
            "Group Output": ("NodeGroupOutput", (1795.76, 0.0), None, (("CP Index", "Switch.003", "Output"), ("CP Virtual Count", "Reroute.080", "Output"), ("Virtual U Count", "Reroute.034", "Output"), ("Virtual V Count", "Reroute.030", "Output"), ("t Count", "Reroute.014", "Output"), ("t Index", "Group.010", "Index V"), ("u", "Group.001", "t"), ("v", "Group.002", "t"), )),
            "Group.001": ("GeometryNodeGroup", (968.44, -35.87), "Frame.004", (("CP Count", "Reroute.116", "Output"), ("Degree", "Reroute.115", "Output"), ("From Max", "Group.005", "Max"), ("From Min", "Group.005", "Min"), ("Knot Support", "Reroute.052", "Output"), ("t", "Separate XYZ", "X"), )),
            "Group.002": ("GeometryNodeGroup", (966.79, -275.49), "Frame.004", (("CP Count", "Reroute.114", "Output"), ("Degree", "Reroute.117", "Output"), ("Knot Support", "Reroute.052", "Output"), ("t", "Separate XYZ", "Y"), )),
            "Group.005": ("GeometryNodeGroup", (608.31, -415.59), "Frame.004", (("Degree", "Reroute.115", "Output"), ("Support", "Reroute.052", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (435.05, -35.99), "Frame.008", (("Index", "Group.010", "Index U"), ("U Count", "Reroute.038", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (137.51, 639.31), None, (("U Count", "Reroute.028", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (193.1, -35.83), "Frame.005", (("0", "Reroute.002", "Output"), ("1", "Reroute.002", "Output"), ("2", "Integer Math.003", "Value"), ("3", "Integer Math.005", "Value"), ("Index", "Integer Math.012", "Value"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (193.1, -252.2), "Frame.005", (("0", "Reroute.026", "Output"), ("1", "Reroute.026", "Output"), ("2", "Integer Math.015", "Value"), ("3", "Integer Math.018", "Value"), ("Index", "Integer Math.014", "Value"), )),
            "Index.004": ("GeometryNodeInputIndex", (30.7, -368.66), "Frame.004", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (110.06, -354.47), "Frame.008", (("Value", "Reroute.065", "Output"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (93.35, -394.72), "Frame.008", (("Value", "Reroute.110", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (58.22, -165.17), "Frame.005", (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.108", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (56.88, -200.55), "Frame.005", (("Value", "Reroute.002", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (47.65, -34.4), "Frame", (("Value", "Reroute.101", "Output"), ("Value#1", "Reroute.106", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (61.82, -314.76), "Frame.013", (("Value", "Reroute.061", "Output"), ("Value#1", "Reroute.061", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (711.07, -184.23), "Frame.008", (("Value", "Group.008", "Index V"), ("Value#1", "Switch.001", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (882.26, -157.36), "Frame.008", (("Value", "Reroute.070", "Output"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (873.61, -268.48), "Frame.008", (("Value", "Compare.001", "Result"), ("Value#1", "Reroute.036", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (1004.11, -212.22), "Frame.008", (("Value", "Integer Math.009", "Value"), ("Value#1", "Integer Math.010", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (193.54, -297.32), "Frame.013", (("Value", "Reroute.060", "Output"), ("Value#1", "Integer Math.007", "Value"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (69.87, -385.95), "Frame.013", (("Value", "Reroute.089", "Output"), ("Value#1", "Reroute.089", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (192.42, -368.51), "Frame.013", (("Value", "Reroute.088", "Output"), ("Value#1", "Integer Math.013", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (58.22, -381.53), "Frame.005", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute.103", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (30.02, -129.86), "Frame.009", (("Value", "Reroute.045", "Output"), ("Value#1", "Reroute.044", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (146.6, -35.97), "Frame.009", (("Value", "Group.010", "Index U"), ("Value#1", "Integer Math.016", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (56.88, -416.91), "Frame.005", (("Value", "Reroute.026", "Output"), )),
            "Position.001": ("GeometryNodeInputPosition", (30.23, -314.23), "Frame.004", ()),
            "Reroute.002": ("NodeReroute", (35.21, -155.26), "Frame.005", (("Input", "Reroute.107", "Output"), )),
            "Reroute.014": ("NodeReroute", (956.64, 11.89), None, (("Input", "Reroute.079", "Output"), )),
            "Reroute.017": ("NodeReroute", (199.24, -101.08), "Frame", (("Input", "Domain Size.001", "Point Count"), )),
            "Reroute.023": ("NodeReroute", (-573.0, -76.8), None, (("Input", "Reroute.103", "Output"), )),
            "Reroute.024": ("NodeReroute", (-310.76, 391.51), None, (("Input", "Reroute.064", "Output"), )),
            "Reroute.026": ("NodeReroute", (35.21, -371.63), "Frame.005", (("Input", "Reroute.104", "Output"), )),
            "Reroute.027": ("NodeReroute", (-416.86, -2.32), None, (("Input", "Group Input", "UV Mesh"), )),
            "Reroute.028": ("NodeReroute", (181.82, -46.12), "Frame", (("Input", "Integer Math.006", "Value"), )),
            "Reroute.030": ("NodeReroute", (822.81, -115.5), None, (("Input", "Reroute.046", "Output"), )),
            "Reroute.034": ("NodeReroute", (834.17, -96.93), None, (("Input", "Reroute.041", "Output"), )),
            "Reroute.036": ("NodeReroute", (679.47, -282.0), "Frame.008", (("Input", "Reroute.050", "Output"), )),
            "Reroute.037": ("NodeReroute", (881.34, -33.32), None, (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.038": ("NodeReroute", (86.55, -216.67), "Frame.008", (("Input", "Reroute.101", "Output"), )),
            "Reroute.039": ("NodeReroute", (35.21, -35.72), "Frame.010", ()),
            "Reroute.041": ("NodeReroute", (-154.02, -94.15), None, (("Input", "Reroute.101", "Output"), )),
            "Reroute.042": ("NodeReroute", (39.48, -35.21), "Frame.011", ()),
            "Reroute.044": ("NodeReroute", (-281.58, 367.0), None, (("Input", "Reroute.110", "Output"), )),
            "Reroute.045": ("NodeReroute", (-297.09, 382.33), None, (("Input", "Reroute.109", "Output"), )),
            "Reroute.046": ("NodeReroute", (-188.24, -112.5), None, (("Input", "Reroute.106", "Output"), )),
            "Reroute.047": ("NodeReroute", (-825.44, 777.74), None, (("Input", "Separate Bundle", "Clamped U"), )),
            "Reroute.048": ("NodeReroute", (347.61, -307.25), "Frame.008", (("Input", "Reroute.065", "Output"), )),
            "Reroute.049": ("NodeReroute", (180.0, -35.21), "Frame.010", ()),
            "Reroute.050": ("NodeReroute", (87.03, -279.98), "Frame.008", (("Input", "Reroute.045", "Output"), )),
            "Reroute.051": ("NodeReroute", (112.74, -35.72), "Frame.010", ()),
            "Reroute.052": ("NodeReroute", (599.52, -124.27), "Frame.004", (("Input", "Reroute.037", "Output"), )),
            "Reroute.053": ("NodeReroute", (856.88, -59.78), None, (("Input", "Reroute.064", "Output"), )),
            "Reroute.054": ("NodeReroute", (845.52, -78.36), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.056": ("NodeReroute", (35.21, -142.46), "Frame.011", ()),
            "Reroute.057": ("NodeReroute", (148.55, -108.48), "Frame.012", ()),
            "Reroute.058": ("NodeReroute", (39.98, -76.42), "Frame.011", ()),
            "Reroute.059": ("NodeReroute", (382.79, -190.56), None, (("Input", "Separate Bundle", "Cyclic U"), )),
            "Reroute.060": ("NodeReroute", (35.21, -297.62), "Frame.013", (("Input", "Separate Bundle", "Clamped U"), )),
            "Reroute.061": ("NodeReroute", (41.87, -328.41), "Frame.013", (("Input", "Separate Bundle", "Cyclic U"), )),
            "Reroute.062": ("NodeReroute", (379.0, -213.77), None, (("Input", "Separate Bundle", "Cyclic V"), )),
            "Reroute.064": ("NodeReroute", (-573.0, -57.69), None, (("Input", "Reroute.108", "Output"), )),
            "Reroute.065": ("NodeReroute", (93.6, -309.61), "Frame.008", (("Input", "Reroute.044", "Output"), )),
            "Reroute.070": ("NodeReroute", (694.76, -159.33), "Frame.008", (("Input", "Group.010", "Index U"), )),
            "Reroute.076": ("NodeReroute", (473.44, 37.11), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.079": ("NodeReroute", (448.13, 15.57), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.080": ("NodeReroute", (957.66, 34.22), None, (("Input", "Reroute.076", "Output"), )),
            "Reroute.081": ("NodeReroute", (1138.83, 463.56), None, (("Input", "Reroute.062", "Output"), )),
            "Reroute.082": ("NodeReroute", (1131.35, 478.14), None, (("Input", "Reroute.059", "Output"), )),
            "Reroute.088": ("NodeReroute", (43.26, -368.8), "Frame.013", (("Input", "Separate Bundle", "Clamped V"), )),
            "Reroute.089": ("NodeReroute", (49.93, -399.6), "Frame.013", (("Input", "Separate Bundle", "Cyclic V"), )),
            "Reroute.101": ("NodeReroute", (379.17, -71.54), "Frame.005", (("Input", "Index Switch", "Output"), )),
            "Reroute.103": ("NodeReroute", (-1046.63, -76.73), None, (("Input", "Separate Bundle", "Degree V"), )),
            "Reroute.104": ("NodeReroute", (-1112.08, -122.25), None, (("Input", "Separate Bundle", "V Count"), )),
            "Reroute.106": ("NodeReroute", (379.17, -288.06), "Frame.005", (("Input", "Index Switch.001", "Output"), )),
            "Reroute.107": ("NodeReroute", (-1198.63, -99.49), None, (("Input", "Separate Bundle", "U Count"), )),
            "Reroute.108": ("NodeReroute", (-1145.02, -53.96), None, (("Input", "Separate Bundle", "Degree U"), )),
            "Reroute.109": ("NodeReroute", (-573.0, -95.91), None, (("Input", "Reroute.107", "Output"), )),
            "Reroute.110": ("NodeReroute", (-573.0, -115.01), None, (("Input", "Reroute.104", "Output"), )),
            "Reroute.111": ("NodeReroute", (35.21, -336.27), "Frame.008", (("Input", "Reroute.024", "Output"), )),
            "Reroute.114": ("NodeReroute", (532.3, -226.88), "Frame.004", (("Input", "Reroute.030", "Output"), )),
            "Reroute.115": ("NodeReroute", (565.91, -175.58), "Frame.004", (("Input", "Reroute.053", "Output"), )),
            "Reroute.116": ("NodeReroute", (543.51, -209.78), "Frame.004", (("Input", "Reroute.034", "Output"), )),
            "Reroute.117": ("NodeReroute", (554.71, -192.68), "Frame.004", (("Input", "Reroute.054", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (208.72, -192.13), "Frame.004", (("Geometry", "Reroute.027", "Output"), ("Index", "Index.004", "Index"), ("Value", "Position.001", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1669.26, 6.14), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (373.1, -264.55), "Frame.004", (("Vector", "Sample Index.003", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (232.9, -325.85), "Frame.008", (("False", "Reroute.111", "Output"), ("Switch", "Reroute.047", "Output"), ("True", "Integer Math", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (1398.21, 744.18), None, (("False", "Switch.006", "Output"), ("Switch", "Reroute.081", "Output"), ("True", "Integer Math.017", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (1215.28, 739.43), None, (("False", "Group.010", "Index U"), ("Switch", "Reroute.082", "Output"), ("True", "Integer Math.011", "Value"), )),
        }