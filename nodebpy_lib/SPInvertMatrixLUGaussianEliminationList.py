from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ListArgmax import ListArgmax
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.index_utils.GridCoordinatesToIndex import GridCoordinatesToIndex
from nodebpy_lib.utils.math_utils.ListSwitch import ListSwitch
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPInvertMatrixLUGaussianEliminationList(CustomGeometryGroup):
    _name = "SP - Invert Matrix (LU + Gaussian elimination) [List]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 320, "node_tool_idname": "geometry.sp_invert_matrix_lu_gaussian_elimination_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        size = tree.inputs.integer("Size", 0)
        matrix = tree.inputs.float("Matrix", 0.0, hide_value=True, structure_type="LIST")
        already_sorted_for_pivot = tree.inputs.boolean("Already sorted for pivot", False, structure_type="SINGLE", force_non_field=True)
        pivot = tree.inputs.boolean("Pivot", True, structure_type="SINGLE", force_non_field=True)
        inverted_matrix = tree.outputs.float("Inverted Matrix")

        reroute = g.Reroute(input=size).props(width=19.0)
        integer_math = (reroute.o.output + reroute).props(label="*2", width=100.0, hide=True)
        integer_math_1 = (reroute.o.output * integer_math).props(width=100.0, hide=True)
        reroute_1 = g.Reroute(input=matrix).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=integer_math).props(label="2n", width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute.o.output).props(label="n", width=19.0)
        with g.Frame("Augmented matrix"):
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": integer_math}).props(width=151.5)
            reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
            compare = g.Compare.integer.equal((sp_grid_coordinates.o.index_u - reroute_4).props(hide=True), sp_grid_coordinates.o.index_v)
            integer_math_2 = (g.Index().props(hide=True).o.index - (sp_grid_coordinates.o.index_v * reroute_4).props(hide=True)).props(hide=True)
            switch = (sp_grid_coordinates.o.index_u < reroute_3).switch.float(compare, reroute_1.o.output[integer_math_2])
            field_to_list = g.FieldToList(count=integer_math_1, items={"Output": switch, "Index U": sp_grid_coordinates.o.index_u, "Index V": sp_grid_coordinates.o.index_v})
        reroute_5 = g.Reroute(input=g.Reroute(input=integer_math_1).props(label="2n*n", width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=g.Reroute(input=reroute_12.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        repeat_zone = g.RepeatZone(reroute_7)
        repeat_zone.output.node.inspection_index = 1
        value = repeat_zone.items.float(field_to_list.o.output, "Value")
        reroute_15 = g.Reroute(input=repeat_zone.iteration).props(label="k", width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=g.Reroute(input=field_to_list.o.index_v).props(label="Index V", width=19.0).o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=reroute_25.o.output).props(width=19.0)
        reroute_27 = g.Reroute(input=g.Reroute(input=field_to_list.o.index_u).props(label="Index U", width=19.0).o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=g.Reroute(input=reroute_23.o.output).props(width=19.0).o.output).props(width=19.0)
        compare_1 = g.Compare.integer.not_equal(reroute_28, g.Reroute(input=reroute_26.o.output).props(width=19.0)).props(label="k != i", hide=True)
        reroute_29 = g.Reroute(input=value.current).props(width=19.0)
        with g.Frame("Max row on collumn k"):
            reroute_30 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            boolean_math = (g.Compare.integer.equal(field_to_list.o.index_u, reroute_30).props(hide=True).o.result & (field_to_list.o.index_v >= reroute_30).props(hide=True)).props(width=100.0, hide=True)
            list_argmax = ListArgmax(Attribute=abs(reroute_29.o.output.filter(boolean_math)).props(width=100.0, hide=True))
            integer_math_3 = (reroute_16.o.output + list_argmax.o.argmax).props(width=100.0, hide=True)
        reroute_31 = g.Reroute(input=reroute_29.o.output).props(width=19.0)
        reroute_32 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
        reroute_33 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
        reroute_34 = g.Reroute(input=reroute_33.o.output).props(width=19.0)
        switch_1 = g.Reroute(input=already_sorted_for_pivot).props(width=19.0).o.output.switch.integer(integer_math_3, reroute_16).props(width=100.0, hide=True)
        with g.Frame("Partial pivoting"):
            index = g.Index().props(width=100.0, hide=True)
            reroute_35 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_36 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
            reroute_37 = g.Reroute(input=reroute_31.o.output).props(width=19.0)
            reroute_38 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
            field_to_list_1 = g.FieldToList(count=reroute_5, items={"Value": switch_1})
            integer_math_4 = ((reroute_17.o.output - field_to_list_1).props(width=100.0, hide=True) * g.Reroute(input=reroute_2.o.output).props(width=19.0)).props(width=100.0, hide=True)
            get_list_item = reroute_38.o.output[(index.o.index - integer_math_4).props(width=100.0, hide=True)].props(hide=True)
            get_list_item_1 = reroute_38.o.output[(index.o.index + integer_math_4).props(width=100.0, hide=True)].props(hide=True)
            reroute_39 = g.Reroute(input=field_to_list_1.o.value).props(width=19.0)
            list_switch = ListSwitch(Count=reroute_35, Switch=g.Compare.integer.equal(reroute_39, reroute_36).props(hide=True), **{"False": g.Reroute(input=reroute_37.o.output).props(width=19.0), "True": get_list_item_1}).props(width=100.0, hide=True)
            list_switch_1 = ListSwitch(Count=reroute_35, Switch=g.Compare.integer.equal(reroute_18, reroute_36).props(hide=True), **{"False": list_switch, "True": get_list_item}).props(width=100.0, hide=True)
            list_switch_2 = ListSwitch(Count=reroute_12, Switch=g.Compare.integer.not_equal(reroute_19, reroute_39).props(width=100.0, hide=True), **{"False": list_switch, "True": list_switch_1}).props(hide=True)
        switch_2 = g.Reroute(input=pivot).props(width=19.0).o.output.switch.float(reroute_31, list_switch_2).props(hide=True)
        with g.Frame("make the diagonal 1"):
            reroute_40 = g.Reroute(input=switch_2).props(width=19.0)
            with g.Frame("M[k,k]"):
                reroute_41 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
                grid_coordinates_to_index = GridCoordinatesToIndex(**{"U Count": reroute_8}, U=reroute_41, V=reroute_41).props(width=170.06)
                get_list_item_2 = reroute_40.o.output[grid_coordinates_to_index].props(width=112.5, hide=True)
            list_switch_3 = ListSwitch(Count=reroute_13, Switch=g.Compare.integer.equal(reroute_25, reroute_21).props(hide=True), **{"False": reroute_40, "True": (reroute_40.o.output / get_list_item_2).props(hide=True)})
        reroute_42 = g.Reroute(input=list_switch_3.o.output).props(width=19.0)
        with g.Frame("M[i,k] Factor"):
            reroute_43 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
            with g.Frame():
                integer_math_5 = (reroute_43.o.output + (reroute_10.o.output * reroute_26).props(hide=True)).props(hide=True)
            switch_3 = g.Compare.integer.not_equal(reroute_27, reroute_43).props(width=100.0, hide=True).o.result.switch.float(reroute_42)
            get_list_item_3 = switch_3[integer_math_5].props(hide=True)
        reroute_44 = g.Reroute(input=reroute_42.o.output).props(width=19.0)
        with g.Frame("k row"):
            integer_math_6 = (reroute_32.o.output + (reroute_10.o.output * reroute_23).props(hide=True)).props(hide=True)
            get_list_item_4 = reroute_44.o.output[integer_math_6].props(hide=True)
        reroute_45 = g.Reroute(input=reroute_44.o.output).props(width=19.0)
        math_1 = (reroute_45.o.output - (get_list_item_4 * get_list_item_3).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        list_switch_4 = ListSwitch(Count=reroute_14, Switch=((reroute_33 >= reroute_28).props(hide=True) & compare_1).props(width=100.0, hide=True), **{"False": reroute_45, "True": math_1})
        list_switch_4 >> value.next
        field_to_list_2 = g.FieldToList(count=g.Reroute(input=reroute_14.o.output).props(width=19.0), items={"Value": value.result[g.Index()]})
        with g.Frame("Keep only right half"):
            field_to_list_2.o.value.filter(reroute_11 <= reroute_34) >> inverted_matrix
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_11, "n (col count)": g.Reroute(input=reroute_9.o.output).props(width=19.0)}, Matrix=field_to_list_2.o.value[g.Index().props(mute=True)].props(mute=True)).props(mute=True)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (228.48, -105.54), "Frame.001", (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (-66.43, -171.09), None, (("Boolean", "Compare.018", "Result"), ("Boolean#1", "Compare.015", "Result"), )),
            "Compare": ("FunctionNodeCompare", (30.33, -39.68), "Frame.004", (("A", "Reroute.052", "Output"), ("B", "Reroute.014", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (630.64, -219.17), "Frame", (("A", "Integer Math", "Value"), ("B", "Group", "Index V"), )),
            "Compare.003": ("FunctionNodeCompare", (816.85, -73.43), "Frame.002", (("A", "Reroute.010", "Output"), ("B", "Reroute.012", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (609.07, -222.02), "Frame.002", (("A", "Reroute.018", "Output"), ("B", "Reroute.003", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (612.11, -140.11), "Frame.002", (("A", "Reroute.012", "Output"), ("B", "Reroute.003", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (68.21, -121.09), "Frame.001", (("A", "Field to List", "Index V"), ("B", "Reroute.035", "Output"), )),
            "Compare.008": ("FunctionNodeCompare", (70.43, -83.12), "Frame.001", (("A", "Field to List", "Index U"), ("B", "Reroute.035", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (474.77, -106.48), "Frame.008", (("A", "Reroute.030", "Output"), ("B", "Reroute.021", "Output"), )),
            "Compare.010": ("FunctionNodeCompare", (630.64, -52.44), "Frame", (("A", "Group", "Index U"), ("B", "Reroute.026", "Output"), )),
            "Compare.015": ("FunctionNodeCompare", (-226.61, -190.98), None, (("A", "Reroute.023", "Output"), ("B", "Reroute.017", "Output"), )),
            "Compare.016": ("FunctionNodeCompare", (93.87, -99.96), "Frame.009", (("A", "Reroute.039", "Output"), ("B", "Reroute.041", "Output"), )),
            "Compare.018": ("FunctionNodeCompare", (-226.61, -151.21), None, (("A", "Reroute.045", "Output"), ("B", "Reroute.023", "Output"), )),
            "Field to List": ("GeometryNodeFieldToList", (1047.39, -36.24), "Frame", (("Count", "Integer Math.023", "Value"), ("Index U", "Group", "Index U"), ("Index V", "Group", "Index V"), ("Output", "Switch", "Output"), )),
            "Field to List.002": ("GeometryNodeFieldToList", (698.41, 58.96), None, (("Count", "Reroute.057", "Output"), ("Value", "Get List Item.013", "Value"), )),
            "Field to List.005": ("GeometryNodeFieldToList", (64.82, -35.91), "Frame.002", (("Count", "Reroute.019", "Output"), ("Value", "Switch.001", "Output"), )),
            "Filter List": ("GeometryNodeFilterList", (207.92, -36.12), "Frame.004", (("List", "Field to List.002", "Value"), ("Selection", "Compare", "Result"), )),
            "Filter List.001": ("GeometryNodeFilterList", (376.96, -35.94), "Frame.001", (("List", "Reroute.042", "Output"), ("Selection", "Boolean Math.003", "Boolean"), )),
            "Frame": ("NodeFrame", (-5598.72, 218.68), None, ()),
            "Frame.001": ("NodeFrame", (-4034.13, 160.98), None, ()),
            "Frame.002": ("NodeFrame", (-2993.68, 168.39), None, ()),
            "Frame.003": ("NodeFrame", (30.18, -203.51), "Frame.008", ()),
            "Frame.004": ("NodeFrame", (867.18, 124.98), None, ()),
            "Frame.007": ("NodeFrame", (-730.06, 25.76), None, ()),
            "Frame.008": ("NodeFrame", (-1736.54, 262.09), None, ()),
            "Frame.009": ("NodeFrame", (-1010.82, -179.44), None, ()),
            "Frame.010": ("NodeFrame", (263.29, -190.84), "Frame.009", ()),
            "Get List Item.002": ("GeometryNodeListGetItem", (630.64, -385.37), "Frame", (("Index", "Integer Math.022", "Value"), ("List", "Reroute.001", "Output"), )),
            "Get List Item.003": ("GeometryNodeListGetItem", (248.6, -40.32), "Frame.003", (("Index", "Group.003", "Value"), ("List", "Reroute.056", "Output"), )),
            "Get List Item.004": ("GeometryNodeListGetItem", (614.06, -180.58), "Frame.002", (("Index", "Integer Math.007", "Value"), ("List", "Reroute.002", "Output"), )),
            "Get List Item.005": ("GeometryNodeListGetItem", (610.25, -261.74), "Frame.002", (("Index", "Integer Math.006", "Value"), ("List", "Reroute.002", "Output"), )),
            "Get List Item.006": ("GeometryNodeListGetItem", (472.09, -76.72), "Frame.009", (("Index", "Integer Math.013", "Value"), ("List", "Switch.006", "Output"), )),
            "Get List Item.007": ("GeometryNodeListGetItem", (207.09, -76.15), "Frame.007", (("Index", "Integer Math.011", "Value"), ("List", "Reroute.037", "Output"), )),
            "Get List Item.013": ("GeometryNodeListGetItem", (525.83, 19.23), None, (("Index", "Index.007", "Index"), ("List", "Repeat Output", "Value"), )),
            "Get List Item.014": ("GeometryNodeListGetItem", (860.06, -404.79), None, (("Index", "Index.009", "Index"), ("List", "Field to List.002", "Value"), )),
            "Group": ("GeometryNodeGroup", (96.65, -106.87), "Frame", (("U Count", "Integer Math.020", "Value"), )),
            "Group Input": ("NodeGroupInput", (-6180.12, -294.31), None, ()),
            "Group Output": ("NodeGroupOutput", (1371.79, 83.17), None, (("Inverted Matrix", "Filter List", "Selection"), )),
            "Group.001": ("GeometryNodeGroup", (108.86, -80.0), None, (("Count", "Reroute.049", "Output"), ("False", "Reroute.044", "Output"), ("Switch", "Boolean Math.006", "Boolean"), ("True", "Math.025", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (650.84, -35.85), "Frame.008", (("Count", "Reroute.053", "Output"), ("False", "Reroute.056", "Output"), ("Switch", "Compare.009", "Result"), ("True", "Math.004", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (49.54, -55.95), "Frame.003", (("U", "Reroute.013", "Output"), ("U Count", "Reroute.051", "Output"), ("V", "Reroute.013", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (814.12, -168.39), "Frame.002", (("Count", "Reroute.058", "Output"), ("False", "Reroute.007", "Output"), ("Switch", "Compare.005", "Result"), ("True", "Get List Item.004", "Value"), )),
            "Group.005": ("GeometryNodeGroup", (976.94, -76.21), "Frame.002", (("Count", "Reroute.055", "Output"), ("False", "Group.004", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Group.007", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (672.1, -35.94), "Frame.001", (("Attribute", "Math", "Value"), )),
            "Group.007": ("GeometryNodeGroup", (814.12, -228.39), "Frame.002", (("Count", "Reroute.058", "Output"), ("False", "Group.004", "Output"), ("Switch", "Compare.004", "Result"), ("True", "Get List Item.005", "Value"), )),
            "Group.011": ("GeometryNodeGroup", (1051.09, -312.96), None, (("Matrix", "Get List Item.014", "Value"), ("m (row count)", "Reroute.052", "Output"), ("n (col count)", "Reroute.050", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (247.27, -109.41), "Frame.002", ()),
            "Index.007": ("GeometryNodeInputIndex", (519.38, -118.83), None, ()),
            "Index.008": ("GeometryNodeInputIndex", (455.22, -407.63), "Frame", ()),
            "Index.009": ("GeometryNodeInputIndex", (680.42, -475.11), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (444.69, -238.14), "Frame", (("Value", "Group", "Index U"), ("Value#1", "Reroute.036", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (837.75, -54.23), "Frame.001", (("Value", "Reroute.020", "Output"), ("Value#1", "Group.006", "Argmax"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (246.1, -154.59), "Frame.002", (("Value", "Reroute.016", "Output"), ("Value#1", "Field to List.005", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (398.13, -190.49), "Frame.002", (("Value", "Index.003", "Index"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (401.4, -152.63), "Frame.002", (("Value", "Index.003", "Index"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (245.85, -195.14), "Frame.002", (("Value", "Integer Math.004", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (30.13, -78.58), "Frame.007", (("Value", "Reroute.047", "Output"), ("Value#1", "Integer Math.012", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (31.34, -39.92), "Frame.007", (("Value", "Reroute.027", "Output"), ("Value#1", "Reroute.025", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (30.42, -73.22), "Frame.010", (("Value", "Reroute.041", "Output"), ("Value#1", "Integer Math.014", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (32.21, -33.98), "Frame.010", (("Value", "Reroute.027", "Output"), ("Value#1", "Reroute.032", "Output"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (-5777.12, 450.91), None, (("Value", "Reroute", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (289.36, -443.8), "Frame", (("Value", "Group", "Index V"), ("Value#1", "Reroute.036", "Output"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (459.94, -447.42), "Frame", (("Value", "Index.008", "Index"), ("Value#1", "Integer Math.021", "Value"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (-5779.88, 413.53), None, (("Value", "Reroute", "Output"), ("Value#1", "Integer Math.020", "Value"), )),
            "Math": ("ShaderNodeMath", (550.25, -71.62), "Frame.001", (("Value", "Filter List.001", "Selection"), )),
            "Math.004": ("ShaderNodeMath", (477.21, -178.49), "Frame.008", (("Value", "Reroute.056", "Output"), ("Value#1", "Get List Item.003", "Value"), )),
            "Math.022": ("ShaderNodeMath", (-289.85, -245.01), None, (("Value", "Get List Item.007", "Value"), ("Value#1", "Get List Item.006", "Value"), )),
            "Math.025": ("ShaderNodeMath", (-122.04, -238.47), None, (("Value", "Reroute.044", "Output"), ("Value#1", "Math.022", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-4187.78, 343.78), None, (("Iterations", "Reroute.046", "Output"), ("Value", "Field to List", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (332.64, -2.51), None, (("Value", "Group.001", "Output"), )),
            "Reroute": ("NodeReroute", (-5851.03, 462.82), None, (("Input", "Group Input", "Size"), )),
            "Reroute.001": ("NodeReroute", (-5083.47, -351.5), None, (("Input", "Group Input", "Matrix"), )),
            "Reroute.002": ("NodeReroute", (563.65, -225.1), "Frame.002", (("Input", "Reroute.005", "Output"), )),
            "Reroute.003": ("NodeReroute", (565.98, -151.43), "Frame.002", (("Input", "Reroute.028", "Output"), )),
            "Reroute.004": ("NodeReroute", (-4019.92, 308.66), None, (("Input", "Repeat Input", "Iteration"), )),
            "Reroute.005": ("NodeReroute", (533.0, -113.95), "Frame.002", (("Input", "Reroute.034", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -203.57), "Frame.002", (("Input", "Reroute.011", "Output"), )),
            "Reroute.007": ("NodeReroute", (769.13, -113.95), "Frame.002", (("Input", "Reroute.005", "Output"), )),
            "Reroute.008": ("NodeReroute", (-790.89, 41.91), None, (("Input", "Group.002", "Output"), )),
            "Reroute.009": ("NodeReroute", (-5428.97, 454.55), None, (("Input", "Integer Math.020", "Value"), )),
            "Reroute.010": ("NodeReroute", (-2248.88, 308.66), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.011": ("NodeReroute", (-3066.71, 456.24), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.012": ("NodeReroute", (599.34, -91.05), "Frame.002", (("Input", "Field to List.005", "Value"), )),
            "Reroute.013": ("NodeReroute", (35.21, -168.25), "Frame.003", (("Input", "Reroute.033", "Output"), )),
            "Reroute.014": ("NodeReroute", (428.03, 410.94), None, (("Input", "Reroute.045", "Output"), )),
            "Reroute.015": ("NodeReroute", (-3547.95, -356.04), None, (("Input", "Group Input", "Already sorted for pivot"), )),
            "Reroute.016": ("NodeReroute", (-2878.51, 308.66), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.017": ("NodeReroute", (-348.47, 387.91), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.018": ("NodeReroute", (-2486.97, 308.66), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.019": ("NodeReroute", (-3007.82, 427.7), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.020": ("NodeReroute", (-3260.37, 308.66), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.021": ("NodeReroute", (-1334.78, 308.66), None, (("Input", "Reroute.033", "Output"), )),
            "Reroute.022": ("NodeReroute", (-1134.66, 308.66), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.023": ("NodeReroute", (-253.69, -182.34), None, (("Input", "Reroute.040", "Output"), )),
            "Reroute.024": ("NodeReroute", (-2338.42, 428.44), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.025": ("NodeReroute", (-776.66, 308.66), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.026": ("NodeReroute", (-5428.97, 482.18), None, (("Input", "Reroute", "Output"), )),
            "Reroute.027": ("NodeReroute", (-819.8, -15.05), None, (("Input", "Reroute.043", "Output"), )),
            "Reroute.028": ("NodeReroute", (-2523.81, 376.65), None, (("Input", "Reroute.038", "Output"), )),
            "Reroute.029": ("NodeReroute", (-4201.03, 393.19), None, (("Input", "Field to List", "Index U"), )),
            "Reroute.030": ("NodeReroute", (-1341.54, 376.65), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.031": ("NodeReroute", (-5428.97, 425.46), None, (("Input", "Integer Math.023", "Value"), )),
            "Reroute.032": ("NodeReroute", (-942.08, 380.42), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.033": ("NodeReroute", (-1740.47, 308.66), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.034": ("NodeReroute", (-2520.83, 262.79), None, (("Input", "Reroute.042", "Output"), )),
            "Reroute.035": ("NodeReroute", (35.21, -112.69), "Frame.001", (("Input", "Reroute.004", "Output"), )),
            "Reroute.036": ("NodeReroute", (35.21, -382.93), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.037": ("NodeReroute", (-552.31, 41.91), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.038": ("NodeReroute", (-4193.43, 371.52), None, (("Input", "Field to List", "Index V"), )),
            "Reroute.039": ("NodeReroute", (-1078.18, 399.14), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.040": ("NodeReroute", (-363.66, 308.66), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.041": ("NodeReroute", (35.21, -137.32), "Frame.009", (("Input", "Reroute.022", "Output"), )),
            "Reroute.042": ("NodeReroute", (-3661.8, 260.84), None, (("Input", "Repeat Input", "Value"), )),
            "Reroute.043": ("NodeReroute", (-945.61, 454.99), None, (("Input", "Reroute.051", "Output"), )),
            "Reroute.044": ("NodeReroute", (-221.54, 41.91), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.045": ("NodeReroute", (-343.88, 407.56), None, (("Input", "Reroute.047", "Output"), )),
            "Reroute.046": ("NodeReroute", (-4311.41, 479.02), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.047": ("NodeReroute", (-812.76, 399.52), None, (("Input", "Reroute.039", "Output"), )),
            "Reroute.049": ("NodeReroute", (-10.81, 430.85), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.050": ("NodeReroute", (447.5, 451.5), None, (("Input", "Reroute.043", "Output"), )),
            "Reroute.051": ("NodeReroute", (-1728.6, 454.03), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.052": ("NodeReroute", (457.67, 472.69), None, (("Input", "Reroute.046", "Output"), )),
            "Reroute.053": ("NodeReroute", (-1151.26, 429.43), None, (("Input", "Reroute.054", "Output"), )),
            "Reroute.054": ("NodeReroute", (-1701.25, 428.8), None, (("Input", "Reroute.055", "Output"), )),
            "Reroute.055": ("NodeReroute", (-2127.68, 428.68), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.056": ("NodeReroute", (191.82, -150.7), "Frame.008", (("Input", "Switch.009", "Output"), )),
            "Reroute.057": ("NodeReroute", (436.88, 429.39), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.058": ("NodeReroute", (793.96, -143.62), "Frame.002", (("Input", "Reroute.024", "Output"), )),
            "Reroute.059": ("NodeReroute", (-2110.69, -393.11), None, (("Input", "Group Input", "Pivot"), )),
            "Switch": ("GeometryNodeSwitch", (834.98, -191.29), "Frame", (("False", "Compare.001", "Result"), ("Switch", "Compare.010", "Result"), ("True", "Get List Item.002", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (-3190.19, 208.88), None, (("False", "Integer Math.001", "Value"), ("Switch", "Reroute.015", "Output"), ("True", "Reroute.020", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (299.32, -36.0), "Frame.009", (("False", "Reroute.008", "Output"), ("Switch", "Compare.016", "Result"), )),
            "Switch.009": ("GeometryNodeSwitch", (-1899.4, 221.1), None, (("False", "Reroute.034", "Output"), ("Switch", "Reroute.059", "Output"), ("True", "Group.005", "Output"), )),
        }