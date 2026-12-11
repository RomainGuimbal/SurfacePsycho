from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OptiWriteMatrixInMatrix import OptiWriteMatrixInMatrix
from nodebpy_lib.SPInvertMatrixLUGaussianEliminationList import SPInvertMatrixLUGaussianEliminationList
from nodebpy_lib.SPMatrixFloatViewer import SPMatrixFloatViewer
from nodebpy_lib.SPMatrixMultiplicationList import SPMatrixMultiplicationList
from nodebpy_lib.SPTransposeIndex import SPTransposeIndex
from nodebpy_lib.WriteMatrixInMatrix import WriteMatrixInMatrix
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.index_utils.GridCoordinatesToIndex import GridCoordinatesToIndex
from nodebpy_lib.utils.index_utils.SPColwiseReverse import SPColwiseReverse
from nodebpy_lib.utils.index_utils.SPRowwiseReverse import SPRowwiseReverse
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPInvertCentrosymmetricMatrixListFailedImprovment(CustomGeometryGroup):
    _name = "SP - Invert Centrosymmetric Matrix [List] Failed Improvment"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 350, "node_tool_idname": "geometry.sp_invert_centrosymmetric_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        size = tree.inputs.integer("Size", 4)
        matrix = tree.inputs.float("Matrix", 0.0, hide_value=True, structure_type="LIST")
        already_sorted_for_pivot = tree.inputs.boolean("Already sorted for pivot", True, structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.float("Output")

        reroute = g.Reroute(input=matrix).props(width=19.0)
        reroute_1 = g.Reroute(input=size).props(width=19.0)
        reroute_2 = g.Reroute(input=(size // 2).props(hide=True)).props(label="m", width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=(size % 2).props(hide=True)).props(width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=size).props(label="n", width=19.0).o.output).props(width=19.0)
        with g.Frame("Sub grid coord"):
            reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_7})
            grid_coordinates_to_index = GridCoordinatesToIndex(**{"U Count": reroute_6}, U=sp_grid_coordinates.o.index_u, V=sp_grid_coordinates.o.index_v).props(width=180.0)
            reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            integer_math = ((reroute_8.o.output - 1).props(hide=True) - sp_grid_coordinates.o.index_u).props(hide=True)
            integer_math_1 = (grid_coordinates_to_index.o.value + (reroute_8.o.output + reroute_5).props(hide=True)).props(hide=True)
            grid_coordinates_to_index_1 = GridCoordinatesToIndex(**{"U Count": g.Reroute(input=reroute_8.o.output).props(width=19.0)}, U=integer_math, V=sp_grid_coordinates.o.index_v).props(width=180.0)
        reroute_9 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=(reroute_3.o.output * reroute_3).props(hide=True)).props(label="m*m", width=19.0)
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=already_sorted_for_pivot).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=(reroute_1.o.output * reroute_1).props(hide=True)).props(label="n*n", width=19.0)
        reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        with g.Frame("Even").props(color=(0.1803, 0.1803, 0.1803)):
            reroute_21 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_22 = g.Reroute(input=g.Reroute(input=reroute_9.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_23 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            field_to_list = g.FieldToList(count=reroute_23, items={"Value": reroute_21.o.output[integer_math_1].props(label="BJ")})
            field_to_list_1 = g.FieldToList(count=reroute_23, items={"Value": reroute_21.o.output[grid_coordinates_to_index].props(label="A"), "Value.001": field_to_list.o.value[grid_coordinates_to_index_1].props(label="B")})
            reroute_24 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            with g.Frame("Recompose coordinate"):
                integer_math_2 = g.IntegerMath.divide(reroute_24, 2)
                integer_math_3 = ((g.Index().o.index // integer_math_2).props(hide=True) % 2).props(hide=True)
                reroute_25 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
                sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": reroute_25})
                with g.Frame("Rotated half index"):
                    reroute_26 = g.Reroute(input=reroute_25.o.output).props(width=19.0)
                    integer_math_4 = (reroute_26.o.output - 1).props(hide=True)
                    integer_math_5 = (integer_math_4 - sp_grid_coordinates_1.o.index_v).props(hide=True).mul_add(reroute_26, (integer_math_4 - sp_grid_coordinates_1.o.index_u).props(hide=True)).props(hide=True)
                with g.Frame("2nd quarter index"):
                    reroute_27 = g.Reroute(input=integer_math_2.o.value).props(width=19.0)
                    reroute_28 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
                    reroute_29 = g.Reroute(input=reroute_27.o.output).props(width=19.0)
                    integer_math_6 = ((reroute_28.o.output - 1).props(hide=True) - (sp_grid_coordinates_1.o.index_u - reroute_28).props(hide=True)).props(hide=True)
                    reroute_30 = g.Reroute(input=sp_grid_coordinates_1.o.index_v).props(width=19.0)
                    integer_math_7 = (reroute_29.o.output * (reroute_30.o.output * integer_math_3).props(hide=True)).props(hide=True)
                    integer_math_8 = (sp_grid_coordinates_1.o.index_v.mul_add(reroute_26, integer_math_6).props(hide=True) - integer_math_7).props(hide=True)
                with g.Frame("1st qarter index"):
                    reroute_31 = g.Reroute(input=integer_math_2.o.value).props(width=19.0)
                    integer_math_9 = (reroute_31.o.output * ((1 - integer_math_3).props(hide=True) * reroute_30).props(hide=True)).props(hide=True)
                    integer_math_10 = g.Index().o.index - integer_math_9
            reroute_32 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
            reroute_33 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            sp_invert_matrix_lu_gaussian_elimination_list = SPInvertMatrixLUGaussianEliminationList(Size=reroute_22, Matrix=(field_to_list_1.o.value + field_to_list_1.o.value_001).props(label="A+B", hide=True), **{"Already sorted for pivot": reroute_33}).props(width=313.13)
            sp_invert_matrix_lu_gaussian_elimination_list_1 = SPInvertMatrixLUGaussianEliminationList(Size=reroute_22, Matrix=(field_to_list_1.o.value - field_to_list_1.o.value_001).props(label="A-B", hide=True), **{"Already sorted for pivot": reroute_33}).props(width=313.13)
            math_1 = sp_invert_matrix_lu_gaussian_elimination_list.o.inverted_matrix + sp_invert_matrix_lu_gaussian_elimination_list_1
            math_2 = sp_invert_matrix_lu_gaussian_elimination_list.o.inverted_matrix - sp_invert_matrix_lu_gaussian_elimination_list_1
            switch = (sp_grid_coordinates_1.o.index_u >= reroute_31).switch.float((math_1 / 2.0).props(label="C")[integer_math_10].props(label="C"), (math_2 / 2.0).props(label="D")[integer_math_8].props(label="DJ"))
            get_list_item = g.FieldToList(count=reroute_32, items={"Input": switch}).o.input[(reroute_30 >= reroute_29).switch.integer(g.Index(), integer_math_5)]
            field_to_list_2 = g.FieldToList(count=reroute_32, items={"Input": get_list_item})
        reroute_34 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        reroute_35 = g.Reroute(input=g.Reroute(input=reroute_16.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_36 = g.Reroute(input=g.Reroute(input=reroute_18.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_37 = g.Reroute(input=reroute_36.o.output).props(width=19.0)
        reroute_38 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
        reroute_39 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
        reroute_40 = g.Reroute(input=reroute_39.o.output).props(width=19.0)
        reroute_41 = g.Reroute(input=reroute_35.o.output).props(width=19.0)
        reroute_42 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
        sp_invert_matrix_lu_gaussian_elimination_list_2 = SPInvertMatrixLUGaussianEliminationList(Size=reroute_42, Matrix=g.Reroute(input=reroute_4.o.output).props(width=19.0), **{"Already sorted for pivot": g.Reroute(input=reroute_13.o.output).props(width=19.0)}).props(width=313.13)
        reroute_43 = g.Reroute(input=sp_invert_matrix_lu_gaussian_elimination_list_2.o.inverted_matrix).props(width=19.0)
        reroute_44 = g.Reroute(input=g.Reroute(input=reroute_42.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_45 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
        reroute_46 = g.Reroute(input=reroute_45.o.output).props(width=19.0)
        reroute_47 = g.Reroute(input=reroute_46.o.output).props(width=19.0)
        with g.Frame():
            with g.Frame("gamma"):
                _sp_matrix_multiplication_list = SPMatrixMultiplicationList().props(width=200.0)
                separate_bundle = g.SeparateBundle()
                type = separate_bundle.items.string("Type")
                rows = separate_bundle.items.integer("Rows")
                collumns = separate_bundle.items.integer("Collumns")
                values = separate_bundle.items.float("Values")
                math_3 = 1.0 - (values.output + values.output).props(hide=True)
                combine_bundle = g.CombineBundle(define_signature=True)
                combine_bundle.items.string(type.output, "Type")
                combine_bundle.items.integer(rows.output, "Rows")
                combine_bundle.items.integer(collumns.output, "Collumns")
                combine_bundle.items.float(math_3, "Values")
            with g.Frame("Beta"):
                reroute_48 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
                grid_coordinates_to_index_2 = GridCoordinatesToIndex(**{"U Count": reroute_6}, U=reroute_48, V=reroute_48).props(width=180.0)
                get_list_item_1 = reroute.o.output[grid_coordinates_to_index_2].props(label="Beta")
                compare = g.Compare.float.equal(get_list_item_1, 0.0, 0.0).props(hide=True)
            with g.Frame("T"):
                switch_1 = compare.o.result.switch.float(reroute_4.o.output / get_list_item_1, reroute_4)
            reroute_49 = g.Reroute(input=reroute_37.o.output).props(width=19.0)
            reroute_50 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            reroute_51 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            with g.Frame("Jx"):
                reroute_52 = g.Reroute(input=reroute_50.o.output).props(width=19.0)
                reroute_53 = g.Reroute(input=reroute_52.o.output).props(width=19.0)
                grid_coordinates_to_index_3 = GridCoordinatesToIndex(**{"U Count": reroute_51}, U=reroute_52, V=g.Index()).props(width=180.0)
                field_to_list_3 = g.FieldToList(count=reroute_53, items={"Value": g.GetListItem.float(switch_1, grid_coordinates_to_index_3).props(label="Jx")})
                combine_bundle_1 = g.CombineBundle()
                combine_bundle_1.items.string("MatrixFloat", "Type")
                combine_bundle_1.items.integer(reroute_53, "Rows")
                combine_bundle_1.items.integer(1, "Collumns")
                combine_bundle_1.items.float(field_to_list_3.o.value, "Values")
            with g.Frame("ξt"):
                reroute_54 = g.Reroute(input=reroute_50.o.output).props(width=19.0)
                reroute_55 = g.Reroute(input=reroute_54.o.output).props(width=19.0)
                reroute_56 = g.Reroute(input=reroute_54.o.output).props(width=19.0)
                reroute_57 = g.Reroute(input=g.Reroute(input=reroute_55.o.output).props(width=19.0).o.output).props(width=19.0)
                grid_coordinates_to_index_4 = GridCoordinatesToIndex(**{"U Count": g.Reroute(input=reroute_51.o.output).props(width=19.0)}, U=g.Index().props(width=100.0, hide=True), V=reroute_56).props(width=180.0)
                integer_math_11 = (grid_coordinates_to_index_4.o.value + (reroute_56.o.output + 1).props(hide=True)).props(hide=True)
                reroute_58 = g.Reroute(input=switch_1).props(width=19.0)
                field_to_list_4 = g.FieldToList(count=reroute_55, items={"Value": g.GetListItem.float(reroute_58, grid_coordinates_to_index_4)}).props(label="ξtJ")
                field_to_list_5 = g.FieldToList(count=reroute_55, items={"Value": g.GetListItem.float(reroute_58, integer_math_11)}).props(label="ξt")
                combine_bundle_2 = g.CombineBundle()
                combine_bundle_2.items.string("MatrixFloat", "Type")
                combine_bundle_2.items.integer(1, "Rows")
                combine_bundle_2.items.integer(reroute_57, "Collumns")
                combine_bundle_2.items.float(g.Reroute(input=field_to_list_5.o.value).props(width=19.0), "Values")
                reroute_59 = g.Reroute(input=field_to_list_4.o.value).props(width=19.0)
                combine_bundle_3 = g.CombineBundle()
                combine_bundle_3.items.string("MatrixFloat", "Type")
                combine_bundle_3.items.integer(1, "Rows")
                combine_bundle_3.items.integer(reroute_57, "Collumns")
                combine_bundle_3.items.float(reroute_59, "Values")
                combine_bundle_4 = g.CombineBundle()
                combine_bundle_4.items.string("MatrixFloat", "Type")
                combine_bundle_4.items.integer(reroute_57, "Rows")
                combine_bundle_4.items.integer(1, "Collumns")
                combine_bundle_4.items.float(reroute_59, "Values")
            reroute_60 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
            reroute_61 = g.Reroute(input=reroute_49.o.output).props(width=19.0)
            reroute_62 = g.Reroute(input=reroute_47.o.output).props(width=19.0)
            with g.Frame("A"):
                get_list_item_2 = g.GetListItem.float(switch_1, grid_coordinates_to_index).props(label="A")
            with g.Frame("BJ"):
                field_to_list_6 = g.FieldToList(count=reroute_34, items={"Value": g.GetListItem.float(switch_1, integer_math_1).props(label="BJ")})
            with g.Frame("B"):
                reroute_63 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
                get_list_item_3 = field_to_list_6.o.value[SPRowwiseReverse(**{"U Count": reroute_63, "V Count": reroute_63}).props(width=160.0)].props(label="B")
            with g.Frame("M_inv"):
                _sp_matrix_multiplication_list_1 = SPMatrixMultiplicationList().props(width=200.0)
                separate_bundle_1 = g.SeparateBundle()
                separate_bundle_1.items.string("Type", structure_type="SINGLE")
                rows_1 = separate_bundle_1.items.integer("Rows", structure_type="SINGLE")
                separate_bundle_1.items.integer("Collumns", structure_type="SINGLE")
                values_1 = separate_bundle_1.items.float("Values", structure_type="LIST")
                field_to_list_7 = g.FieldToList(count=reroute_39, items={"Value": (get_list_item_2.o.value + get_list_item_3).props(hide=True)})
                math_4 = (field_to_list_7.o.value - (values_1.output + values_1.output).props(hide=True)).props(hide=True)
                sp_invert_matrix_lu_gaussian_elimination_list_3 = SPInvertMatrixLUGaussianEliminationList(Size=rows_1.output, Matrix=math_4).props(width=313.13)
            with g.Frame("y"):
                _sp_matrix_multiplication_list_2 = SPMatrixMultiplicationList().props(width=200.0)
                reroute_64 = g.Reroute(input=reroute_45.o.output).props(width=19.0)
                reroute_65 = g.Reroute(input=reroute_40.o.output).props(width=19.0)
                separate_bundle_2 = g.SeparateBundle()
                separate_bundle_2.items.string("Type")
                rows_2 = separate_bundle_2.items.integer("Rows")
                collumns_1 = separate_bundle_2.items.integer("Collumns")
                values_2 = separate_bundle_2.items.float("Values")
                combine_bundle_5 = g.CombineBundle(define_signature=True)
                combine_bundle_5.items.string("MatrixFloat", "Type")
                combine_bundle_5.items.integer(rows_2.output, "Rows")
                combine_bundle_5.items.integer(collumns_1.output, "Collumns")
                combine_bundle_5.items.float((0.0 - values_2.output).props(hide=True), "Values")
                get_list_item_4 = sp_invert_matrix_lu_gaussian_elimination_list_3.o.inverted_matrix[SPColwiseReverse(**{"U Count": reroute_49})]
                combine_bundle_6 = g.CombineBundle()
                combine_bundle_6.items.string("MatrixFloat", "Type")
                combine_bundle_6.items.integer(reroute_64, "Rows")
                combine_bundle_6.items.integer(reroute_64, "Collumns")
                combine_bundle_6.items.float(g.FieldToList(count=reroute_65, items={"Value": get_list_item_4}).o.value, "Values")
            with g.Frame("Jy"):
                reroute_66 = g.Reroute(input=reroute_46.o.output).props(width=19.0)
                integer_math_12 = ((reroute_66.o.output - 1).props(width=100.0, hide=True) - g.Index().props(width=100.0, hide=True)).props(width=100.0, hide=True)
                separate_bundle_3 = g.SeparateBundle(combine_bundle_5.o.bundle)
                type_1 = separate_bundle_3.items.string("Type", structure_type="SINGLE")
                separate_bundle_3.items.integer("Rows", structure_type="DYNAMIC")
                separate_bundle_3.items.integer("Collumns", structure_type="DYNAMIC")
                values_3 = separate_bundle_3.items.float("Values", structure_type="DYNAMIC")
                field_to_list_8 = g.FieldToList(count=reroute_66, items={"Value": g.GetListItem.float(values_3.output, integer_math_12)})
                combine_bundle_7 = g.CombineBundle(define_signature=True)
                combine_bundle_7.items.string(type_1.output, "Type")
                combine_bundle_7.items.integer(reroute_66, "Rows")
                combine_bundle_7.items.integer(1, "Collumns")
                combine_bundle_7.items.float(field_to_list_8.o.value, "Values")
            reroute_67 = g.Reroute(input=reroute_65.o.output).props(width=19.0)
            with g.Frame("n"):
                _sp_matrix_multiplication_list_3 = SPMatrixMultiplicationList().props(width=200.0)
                reroute_68 = g.Reroute(input=reroute_64.o.output).props(width=19.0)
                reroute_69 = g.Reroute(input=reroute_61.o.output).props(width=19.0)
                sp_transpose_index = SPTransposeIndex(**{"U Count": reroute_69, "V Count": reroute_69}, Index=SPColwiseReverse(**{"U Count": reroute_69}))
                separate_bundle_4 = g.SeparateBundle()
                separate_bundle_4.items.string("Type")
                rows_3 = separate_bundle_4.items.integer("Rows")
                collumns_2 = separate_bundle_4.items.integer("Collumns")
                values_4 = separate_bundle_4.items.float("Values")
                math_5 = (0.0 - values_4.output).props(hide=True)
                combine_bundle_8 = g.CombineBundle(define_signature=True)
                combine_bundle_8.items.string("MatrixFloat", "Type")
                combine_bundle_8.items.integer(rows_3.output, "Rows")
                combine_bundle_8.items.integer(collumns_2.output, "Collumns")
                combine_bundle_8.items.float(math_5, "Values")
                combine_bundle_9 = g.CombineBundle(define_signature=True)
                combine_bundle_9.items.string("MatrixFloat", "Type")
                combine_bundle_9.items.integer(collumns_2.output, "Rows")
                combine_bundle_9.items.integer(rows_3.output, "Collumns")
                combine_bundle_9.items.float(math_5, "Values")
                field_to_list_9 = g.FieldToList(count=reroute_67, items={"Value": sp_invert_matrix_lu_gaussian_elimination_list_3.o.inverted_matrix[sp_transpose_index]})
                combine_bundle_10 = g.CombineBundle()
                combine_bundle_10.items.string("MatrixFloat", "Type")
                combine_bundle_10.items.integer(reroute_68, "Rows")
                combine_bundle_10.items.integer(reroute_68, "Collumns")
                combine_bundle_10.items.float(field_to_list_9.o.value, "Values")
            with g.Frame("ntJ"):
                reroute_70 = g.Reroute(input=reroute_66.o.output).props(width=19.0)
                separate_bundle_5 = g.SeparateBundle(combine_bundle_9.o.bundle)
                type_2 = separate_bundle_5.items.string("Type", structure_type="SINGLE")
                rows_4 = separate_bundle_5.items.integer("Rows", structure_type="DYNAMIC")
                collumns_3 = separate_bundle_5.items.integer("Collumns", structure_type="DYNAMIC")
                values_5 = separate_bundle_5.items.float("Values", structure_type="DYNAMIC")
                reroute_71 = g.Reroute(input=collumns_3.output).props(width=19.0)
                integer_math_13 = ((reroute_71.o.output - 1).props(width=100.0, hide=True) - g.Index().props(width=100.0, hide=True)).props(width=100.0, hide=True)
                field_to_list_10 = g.FieldToList(count=reroute_71, items={"Value": g.GetListItem.float(values_5.output, integer_math_13)})
                combine_bundle_11 = g.CombineBundle(define_signature=True)
                combine_bundle_11.items.string(type_2.output, "Type")
                combine_bundle_11.items.integer(rows_4.output, "Rows")
                combine_bundle_11.items.integer(collumns_3.output, "Collumns")
                combine_bundle_11.items.float(field_to_list_10.o.value, "Values")
            reroute_72 = g.Reroute(input=reroute_67.o.output).props(width=19.0)
            reroute_73 = g.Reroute(input=combine_bundle_7.o.bundle).props(width=19.0)
            with g.Frame("(A-B)inv"):
                field_to_list_11 = g.FieldToList(count=reroute_39, items={"Value": get_list_item_2.o.value - get_list_item_3})
                sp_invert_matrix_lu_gaussian_elimination_list_4 = SPInvertMatrixLUGaussianEliminationList(Size=reroute_18, Matrix=field_to_list_11).props(width=313.13)
            reroute_74 = g.Reroute(input=sp_invert_matrix_lu_gaussian_elimination_list_4.o.inverted_matrix).props(width=19.0)
            reroute_75 = g.Reroute(input=sp_invert_matrix_lu_gaussian_elimination_list_3.o.inverted_matrix).props(width=19.0)
            with g.Frame("C"):
                reroute_76 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
                combine_bundle_12 = g.CombineBundle(define_signature=True)
                combine_bundle_12.items.string("MatrixFloat", "Type")
                combine_bundle_12.items.integer(reroute_76, "Rows")
                combine_bundle_12.items.integer(reroute_76, "Collumns")
                combine_bundle_12.items.float((reroute_75.o.output + reroute_74) / 2.0, "Values")
            with g.Frame():
                with g.Frame("D"):
                    math_6 = (reroute_75.o.output - reroute_74) / 2.0
                reroute_77 = g.Reroute(input=math_6).props(width=19.0)
                with g.Frame("DJ"):
                    reroute_78 = g.Reroute(input=reroute_76.o.output).props(width=19.0)
                    reroute_79 = g.Reroute(input=reroute_78.o.output).props(width=19.0)
                    reroute_80 = g.Reroute(input=reroute_72.o.output).props(width=19.0)
                    reroute_81 = g.Reroute(input=reroute_80.o.output).props(width=19.0)
                    field_to_list_12 = g.FieldToList(count=reroute_81, items={"Value": reroute_77.o.output[SPRowwiseReverse(**{"U Count": reroute_78, "V Count": reroute_78})]})
                    combine_bundle_13 = g.CombineBundle(define_signature=True)
                    combine_bundle_13.items.string("MatrixFloat", "Type")
                    combine_bundle_13.items.integer(reroute_79, "Rows")
                    combine_bundle_13.items.integer(reroute_79, "Collumns")
                    combine_bundle_13.items.float(field_to_list_12.o.value, "Values")
                with g.Frame("JD"):
                    reroute_82 = g.Reroute(input=reroute_78.o.output).props(width=19.0)
                    reroute_83 = g.Reroute(input=reroute_82.o.output).props(width=19.0)
                    field_to_list_13 = g.FieldToList(count=reroute_81, items={"Value": reroute_77.o.output[SPColwiseReverse(**{"U Count": reroute_82})]})
                    combine_bundle_14 = g.CombineBundle(define_signature=True)
                    combine_bundle_14.items.string("MatrixFloat", "Type")
                    combine_bundle_14.items.integer(reroute_83, "Rows")
                    combine_bundle_14.items.integer(reroute_83, "Collumns")
                    combine_bundle_14.items.float(field_to_list_13.o.value, "Values")
            reroute_84 = g.Reroute(input=combine_bundle_12.o.bundle).props(width=19.0)
            with g.Frame("JCJ"):
                separate_bundle_6 = g.SeparateBundle(combine_bundle_12.o.bundle)
                type_3 = separate_bundle_6.items.string("Type", structure_type="SINGLE")
                rows_5 = separate_bundle_6.items.integer("Rows", structure_type="SINGLE")
                collumns_4 = separate_bundle_6.items.integer("Collumns", structure_type="SINGLE")
                values_6 = separate_bundle_6.items.float("Values", structure_type="LIST")
                sp_rowwise_reverse = SPRowwiseReverse(**{"U Count": rows_5.output, "V Count": collumns_4.output}).props(width=160.0)
                sp_colwise_reverse = SPColwiseReverse(**{"U Count": rows_5.output}, Index=sp_rowwise_reverse).props(width=160.0)
                combine_bundle_15 = g.CombineBundle(define_signature=True)
                combine_bundle_15.items.string(type_3.output, "Type")
                combine_bundle_15.items.integer(rows_5.output, "Rows")
                combine_bundle_15.items.integer(collumns_4.output, "Collumns")
                combine_bundle_15.items.float(g.FieldToList(count=reroute_72, items={"Value": values_6.output[sp_colwise_reverse]}).o.value, "Values")
            with g.Frame("T inv"):
                with g.Frame("Init"):
                    reroute_85 = g.Reroute(input=reroute_35.o.output).props(width=19.0)
                    combine_bundle_16 = g.CombineBundle(define_signature=True)
                    combine_bundle_16.items.string("MatrixFloat", "Type")
                    combine_bundle_16.items.integer(reroute_85, "Rows")
                    combine_bundle_16.items.integer(reroute_85, "Collumns")
                    combine_bundle_16.items.float(name="Values")
                reroute_86 = g.Reroute(input=reroute_70.o.output).props(width=19.0)
                reroute_87 = g.Reroute(input=(reroute_86.o.output + 1).props(hide=True)).props(width=19.0)
                reroute_88 = g.Reroute(input=reroute_86.o.output).props(width=19.0)
                reroute_89 = g.Reroute(input=reroute_88.o.output).props(width=19.0)
                reroute_90 = g.Reroute(input=reroute_87.o.output).props(width=19.0)
                write_matrix_in_matrix = WriteMatrixInMatrix(**{"Big Matrix": combine_bundle_16.o.bundle, "Small Matrix": reroute_84}).props(width=160.0)
                write_matrix_in_matrix_1 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix, "Small Matrix": reroute_73, "Column Offset": reroute_89}).props(width=160.0)
                write_matrix_in_matrix_2 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_1, "Small Matrix": combine_bundle_13.o.bundle, "Column Offset": reroute_90}).props(width=160.0)
                write_matrix_in_matrix_3 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_2, "Small Matrix": combine_bundle_11.o.bundle, "Row Offset": reroute_88}).props(width=160.0)
                write_matrix_in_matrix_4 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_3, "Small Matrix": combine_bundle.o.bundle, "Row Offset": reroute_89, "Column Offset": reroute_89}).props(width=160.0)
                write_matrix_in_matrix_5 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_4, "Small Matrix": combine_bundle_9.o.bundle, "Row Offset": g.Reroute(input=reroute_89.o.output).props(width=19.0), "Column Offset": reroute_90}).props(width=160.0)
                write_matrix_in_matrix_6 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_5, "Small Matrix": combine_bundle_14.o.bundle, "Row Offset": reroute_87}).props(width=160.0)
                write_matrix_in_matrix_7 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_6, "Small Matrix": combine_bundle_5.o.bundle, "Row Offset": reroute_87, "Column Offset": reroute_89}).props(width=160.0)
                write_matrix_in_matrix_8 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_7, "Small Matrix": combine_bundle_15.o.bundle, "Row Offset": reroute_90, "Column Offset": reroute_90}).props(width=160.0)
            with g.Frame():
                reroute_91 = g.Reroute(input=write_matrix_in_matrix_8.o.big_matrix).props(width=19.0)
                with g.Frame("Beta = 0"):
                    _sp_matrix_multiplication_list_4 = SPMatrixMultiplicationList().props(width=200.0)
                    with g.Frame():
                        combine_bundle_17 = g.CombineBundle(define_signature=True)
                        combine_bundle_17.items.string("MatrixFloat", "Type")
                        combine_bundle_17.items.integer(reroute_60, "Rows")
                        combine_bundle_17.items.integer(1, "Collumns")
                        combine_bundle_17.items.float(name="Values")
                        reroute_92 = g.Reroute(input=reroute_62.o.output).props(width=19.0)
                        write_matrix_in_matrix_9 = WriteMatrixInMatrix(**{"Big Matrix": combine_bundle_17.o.bundle, "Small Matrix": combine_bundle_7.o.bundle}).props(width=160.0)
                        write_matrix_in_matrix_10 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_9, "Small Matrix": combine_bundle.o.bundle, "Row Offset": reroute_92}).props(width=160.0)
                        _write_matrix_in_matrix_11 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_10, "Small Matrix": combine_bundle_5.o.bundle, "Row Offset": (reroute_92.o.output + 1).props(hide=True)}).props(width=160.0)
                    with g.Frame():
                        combine_bundle_18 = g.CombineBundle(define_signature=True)
                        combine_bundle_18.items.string("MatrixFloat", "Type")
                        combine_bundle_18.items.integer(1, "Rows")
                        combine_bundle_18.items.integer(reroute_60, "Collumns")
                        combine_bundle_18.items.float(name="Values")
                        reroute_93 = g.Reroute(input=reroute_62.o.output).props(width=19.0)
                        write_matrix_in_matrix_12 = WriteMatrixInMatrix(**{"Big Matrix": combine_bundle_18.o.bundle, "Small Matrix": combine_bundle_11.o.bundle}).props(width=160.0)
                        write_matrix_in_matrix_13 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_12, "Small Matrix": combine_bundle.o.bundle, "Column Offset": reroute_93}).props(width=160.0)
                        _write_matrix_in_matrix_14 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_13, "Small Matrix": combine_bundle_9.o.bundle, "Column Offset": (reroute_93.o.output + 1).props(hide=True)}).props(width=160.0)
                    separate_bundle_7 = g.SeparateBundle()
                    separate_bundle_7.items.string("Type")
                    separate_bundle_7.items.integer("Rows")
                    separate_bundle_7.items.integer("Collumns")
                    values_7 = separate_bundle_7.items.float("Values")
                    separate_bundle_8 = g.SeparateBundle(reroute_91)
                    type_4 = separate_bundle_8.items.string("Type", structure_type="SINGLE")
                    rows_6 = separate_bundle_8.items.integer("Rows", structure_type="SINGLE")
                    collumns_5 = separate_bundle_8.items.integer("Collumns", structure_type="SINGLE")
                    values_8 = separate_bundle_8.items.float("Values", structure_type="LIST")
                    combine_bundle_19 = g.CombineBundle(define_signature=True)
                    combine_bundle_19.items.string(type_4.output, "Type")
                    combine_bundle_19.items.integer(rows_6.output, "Rows")
                    combine_bundle_19.items.integer(collumns_5.output, "Collumns")
                    combine_bundle_19.items.float(1.0 / (1.0 - math_3) * values_7.output + values_8.output, "Values")
                with g.Frame("Beta != 0"):
                    separate_bundle_9 = g.SeparateBundle(reroute_91)
                    type_5 = separate_bundle_9.items.string("Type", structure_type="SINGLE")
                    rows_7 = separate_bundle_9.items.integer("Rows", structure_type="SINGLE")
                    collumns_6 = separate_bundle_9.items.integer("Collumns", structure_type="SINGLE")
                    values_9 = separate_bundle_9.items.float("Values", structure_type="LIST")
                    combine_bundle_20 = g.CombineBundle(define_signature=True)
                    combine_bundle_20.items.string(type_5.output, "Type")
                    combine_bundle_20.items.integer(rows_7.output, "Rows")
                    combine_bundle_20.items.integer(collumns_6.output, "Collumns")
                    combine_bundle_20.items.float(values_9.output / get_list_item_1, "Values")
                switch_2 = compare.o.result.switch.bundle(combine_bundle_20.o.bundle, combine_bundle_19.o.bundle)
        with g.Frame():
            with g.Frame("gamma"):
                _sp_matrix_multiplication_list_5 = SPMatrixMultiplicationList().props(width=200.0)
                separate_bundle_10 = g.SeparateBundle()
                type_6 = separate_bundle_10.items.string("Type")
                rows_8 = separate_bundle_10.items.integer("Rows")
                collumns_7 = separate_bundle_10.items.integer("Collumns")
                values_10 = separate_bundle_10.items.float("Values")
                math_7 = 1.0 - (values_10.output + values_10.output).props(hide=True)
                combine_bundle_21 = g.CombineBundle(define_signature=True)
                combine_bundle_21.items.string(type_6.output, "Type")
                combine_bundle_21.items.integer(rows_8.output, "Rows")
                combine_bundle_21.items.integer(collumns_7.output, "Collumns")
                combine_bundle_21.items.float(math_7, "Values")
            _sp_matrix_multiplication_list_6 = SPMatrixMultiplicationList().props(width=200.0)
            with g.Frame("Beta"):
                reroute_94 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
                grid_coordinates_to_index_5 = GridCoordinatesToIndex(**{"U Count": reroute_6}, U=reroute_94, V=reroute_94).props(width=180.0)
                get_list_item_5 = reroute.o.output[grid_coordinates_to_index_5].props(label="Beta")
                compare_1 = g.Compare.float.equal(get_list_item_5, 0.0, 0.0).props(hide=True)
            with g.Frame("T"):
                switch_3 = compare_1.o.result.switch.float(reroute_4.o.output / get_list_item_5, reroute_4)
            reroute_95 = g.Reroute(input=reroute_61.o.output).props(width=19.0)
            reroute_96 = g.Reroute(input=reroute_35.o.output).props(width=19.0)
            sp_grid_coordinates_2 = SPGridCoordinates(**{"U Count": reroute_96})
            reroute_97 = g.Reroute(input=reroute_34.o.output).props(width=19.0)
            reroute_98 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            reroute_99 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            with g.Frame("Jx"):
                reroute_100 = g.Reroute(input=reroute_98.o.output).props(width=19.0)
                reroute_101 = g.Reroute(input=reroute_100.o.output).props(width=19.0)
                grid_coordinates_to_index_6 = GridCoordinatesToIndex(**{"U Count": reroute_99}, U=reroute_100, V=g.Index()).props(width=180.0)
                field_to_list_14 = g.FieldToList(count=reroute_101, items={"Value": g.GetListItem.float(switch_3, grid_coordinates_to_index_6).props(label="Jx")})
                combine_bundle_22 = g.CombineBundle()
                combine_bundle_22.items.string("MatrixFloat", "Type")
                combine_bundle_22.items.integer(reroute_101, "Rows")
                combine_bundle_22.items.integer(1, "Collumns")
                combine_bundle_22.items.float(field_to_list_14.o.value, "Values")
            with g.Frame("ξt"):
                reroute_102 = g.Reroute(input=reroute_98.o.output).props(width=19.0)
                reroute_103 = g.Reroute(input=reroute_102.o.output).props(width=19.0)
                reroute_104 = g.Reroute(input=reroute_102.o.output).props(width=19.0)
                reroute_105 = g.Reroute(input=g.Reroute(input=reroute_103.o.output).props(width=19.0).o.output).props(width=19.0)
                grid_coordinates_to_index_7 = GridCoordinatesToIndex(**{"U Count": g.Reroute(input=reroute_99.o.output).props(width=19.0)}, U=g.Index().props(width=100.0, hide=True), V=reroute_104).props(width=180.0)
                integer_math_14 = (grid_coordinates_to_index_7.o.value + (reroute_104.o.output + 1).props(hide=True)).props(hide=True)
                reroute_106 = g.Reroute(input=switch_3).props(width=19.0)
                field_to_list_15 = g.FieldToList(count=reroute_103, items={"Value": g.GetListItem.float(reroute_106, grid_coordinates_to_index_7)}).props(label="ξtJ")
                combine_bundle_23 = g.CombineBundle()
                combine_bundle_23.items.string("MatrixFloat", "Type")
                combine_bundle_23.items.integer(1, "Rows")
                combine_bundle_23.items.integer(reroute_105, "Collumns")
                combine_bundle_23.items.float(field_to_list_15.o.value, "Values")
                combine_bundle_24 = g.CombineBundle()
                combine_bundle_24.items.string("MatrixFloat", "Type")
                combine_bundle_24.items.integer(reroute_105, "Rows")
                combine_bundle_24.items.integer(1, "Collumns")
                combine_bundle_24.items.float(field_to_list_15.o.value, "Values")
                field_to_list_16 = g.FieldToList(count=reroute_103, items={"Value": g.GetListItem.float(reroute_106, integer_math_14)}).props(label="ξt")
                combine_bundle_25 = g.CombineBundle()
                combine_bundle_25.items.string("MatrixFloat", "Type")
                combine_bundle_25.items.integer(1, "Rows")
                combine_bundle_25.items.integer(reroute_105, "Collumns")
                combine_bundle_25.items.float(field_to_list_16.o.value, "Values")
            reroute_107 = g.Reroute(input=reroute_41.o.output).props(width=19.0)
            reroute_108 = g.Reroute(input=reroute_47.o.output).props(width=19.0)
            reroute_109 = g.Reroute(input=reroute_96.o.output).props(width=19.0)
            reroute_110 = g.Reroute(input=reroute_96.o.output).props(width=19.0)
            reroute_111 = g.Reroute(input=reroute_97.o.output).props(width=19.0)
            separate_bundle_11 = g.SeparateBundle()
            separate_bundle_11.items.string("Type")
            separate_bundle_11.items.integer("Rows")
            separate_bundle_11.items.integer("Collumns")
            values_11 = separate_bundle_11.items.float("Values")
            with g.Frame("A"):
                field_to_list_17 = g.FieldToList(count=reroute_111, items={"Value": g.GetListItem.float(switch_3, grid_coordinates_to_index).props(label="A")})
            with g.Frame("BJ"):
                field_to_list_18 = g.FieldToList(count=reroute_97, items={"Value": g.GetListItem.float(switch_3, integer_math_1).props(label="BJ")})
            with g.Frame("B"):
                reroute_112 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
                get_list_item_6 = field_to_list_18.o.value[SPRowwiseReverse(**{"U Count": reroute_112, "V Count": reroute_112}).props(width=160.0)].props(label="B")
                field_to_list_19 = g.FieldToList(count=reroute_111, items={"Value": get_list_item_6})
            reroute_113 = g.Reroute(input=field_to_list_17.o.value).props(width=19.0)
            reroute_114 = g.Reroute(input=field_to_list_19.o.value).props(width=19.0)
            with g.Frame("M_inv"):
                _sp_matrix_multiplication_list_7 = SPMatrixMultiplicationList().props(width=200.0)
                separate_bundle_12 = g.SeparateBundle()
                separate_bundle_12.items.string("Type", structure_type="SINGLE")
                rows_9 = separate_bundle_12.items.integer("Rows", structure_type="SINGLE")
                separate_bundle_12.items.integer("Collumns", structure_type="SINGLE")
                values_12 = separate_bundle_12.items.float("Values", structure_type="LIST")
                math_8 = ((reroute_113.o.output + reroute_114).props(hide=True) - (values_12.output + values_12.output).props(hide=True)).props(hide=True)
                sp_invert_matrix_lu_gaussian_elimination_list_5 = SPInvertMatrixLUGaussianEliminationList(Size=rows_9.output, Matrix=math_8).props(width=313.13)
            with g.Frame("y"):
                _sp_matrix_multiplication_list_8 = SPMatrixMultiplicationList().props(width=200.0)
                reroute_115 = g.Reroute(input=reroute_45.o.output).props(width=19.0)
                reroute_116 = g.Reroute(input=reroute_80.o.output).props(width=19.0)
                separate_bundle_13 = g.SeparateBundle()
                separate_bundle_13.items.string("Type")
                rows_10 = separate_bundle_13.items.integer("Rows")
                collumns_8 = separate_bundle_13.items.integer("Collumns")
                values_13 = separate_bundle_13.items.float("Values")
                combine_bundle_26 = g.CombineBundle(define_signature=True)
                combine_bundle_26.items.string("MatrixFloat", "Type")
                combine_bundle_26.items.integer(rows_10.output, "Rows")
                combine_bundle_26.items.integer(collumns_8.output, "Collumns")
                combine_bundle_26.items.float((0.0 - values_13.output).props(hide=True), "Values")
                get_list_item_7 = sp_invert_matrix_lu_gaussian_elimination_list_5.o.inverted_matrix[SPColwiseReverse(**{"U Count": reroute_95})]
                combine_bundle_27 = g.CombineBundle()
                combine_bundle_27.items.string("MatrixFloat", "Type")
                combine_bundle_27.items.integer(reroute_115, "Rows")
                combine_bundle_27.items.integer(reroute_115, "Collumns")
                combine_bundle_27.items.float(g.FieldToList(count=reroute_116, items={"Value": get_list_item_7}).o.value, "Values")
            with g.Frame("n"):
                _sp_matrix_multiplication_list_9 = SPMatrixMultiplicationList().props(width=200.0)
                reroute_117 = g.Reroute(input=reroute_95.o.output).props(width=19.0)
                sp_transpose_index_1 = SPTransposeIndex(**{"U Count": reroute_117, "V Count": reroute_117}, Index=SPColwiseReverse(**{"U Count": reroute_117}))
                reroute_118 = g.Reroute(input=reroute_115.o.output).props(width=19.0)
                reroute_119 = g.Reroute(input=reroute_116.o.output).props(width=19.0)
                separate_bundle_14 = g.SeparateBundle()
                separate_bundle_14.items.string("Type")
                rows_11 = separate_bundle_14.items.integer("Rows")
                collumns_9 = separate_bundle_14.items.integer("Collumns")
                values_14 = separate_bundle_14.items.float("Values")
                combine_bundle_28 = g.CombineBundle(define_signature=True)
                combine_bundle_28.items.string("MatrixFloat", "Type")
                combine_bundle_28.items.integer(collumns_9.output, "Rows")
                combine_bundle_28.items.integer(rows_11.output, "Collumns")
                combine_bundle_28.items.float((0.0 - values_14.output).props(hide=True), "Values")
                field_to_list_20 = g.FieldToList(count=reroute_119, items={"Value": sp_invert_matrix_lu_gaussian_elimination_list_5.o.inverted_matrix[sp_transpose_index_1]})
                combine_bundle_29 = g.CombineBundle()
                combine_bundle_29.items.string("MatrixFloat", "Type")
                combine_bundle_29.items.integer(reroute_118, "Rows")
                combine_bundle_29.items.integer(reroute_118, "Collumns")
                combine_bundle_29.items.float(field_to_list_20.o.value, "Values")
            with g.Frame("Jy"):
                reroute_120 = g.Reroute(input=reroute_46.o.output).props(width=19.0)
                integer_math_15 = ((reroute_120.o.output - 1).props(width=100.0, hide=True) - g.Index().props(width=100.0, hide=True)).props(width=100.0, hide=True)
                separate_bundle_15 = g.SeparateBundle(combine_bundle_26.o.bundle)
                type_7 = separate_bundle_15.items.string("Type", structure_type="SINGLE")
                separate_bundle_15.items.integer("Rows", structure_type="DYNAMIC")
                separate_bundle_15.items.integer("Collumns", structure_type="DYNAMIC")
                values_15 = separate_bundle_15.items.float("Values", structure_type="DYNAMIC")
                field_to_list_21 = g.FieldToList(count=reroute_120, items={"Value": g.GetListItem.float(values_15.output, integer_math_15)})
                combine_bundle_30 = g.CombineBundle(define_signature=True)
                combine_bundle_30.items.string(type_7.output, "Type")
                combine_bundle_30.items.integer(reroute_120, "Rows")
                combine_bundle_30.items.integer(1, "Collumns")
                combine_bundle_30.items.float(field_to_list_21.o.value, "Values")
            with g.Frame("ntJ"):
                reroute_121 = g.Reroute(input=reroute_120.o.output).props(width=19.0)
                separate_bundle_16 = g.SeparateBundle(combine_bundle_28.o.bundle)
                type_8 = separate_bundle_16.items.string("Type", structure_type="SINGLE")
                rows_12 = separate_bundle_16.items.integer("Rows", structure_type="DYNAMIC")
                collumns_10 = separate_bundle_16.items.integer("Collumns", structure_type="DYNAMIC")
                values_16 = separate_bundle_16.items.float("Values", structure_type="DYNAMIC")
                reroute_122 = g.Reroute(input=collumns_10.output).props(width=19.0)
                integer_math_16 = ((reroute_122.o.output - 1).props(width=100.0, hide=True) - g.Index().props(width=100.0, hide=True)).props(width=100.0, hide=True)
                field_to_list_22 = g.FieldToList(count=reroute_122, items={"Value": g.GetListItem.float(values_16.output, integer_math_16)})
                combine_bundle_31 = g.CombineBundle(define_signature=True)
                combine_bundle_31.items.string(type_8.output, "Type")
                combine_bundle_31.items.integer(rows_12.output, "Rows")
                combine_bundle_31.items.integer(collumns_10.output, "Collumns")
                combine_bundle_31.items.float(field_to_list_22.o.value, "Values")
            reroute_123 = g.Reroute(input=reroute_121.o.output).props(width=19.0)
            reroute_124 = g.Reroute(input=(reroute_123.o.output + 1).props(hide=True)).props(width=19.0)
            reroute_125 = g.Reroute(input=reroute_124.o.output).props(width=19.0)
            reroute_126 = g.Reroute(input=reroute_123.o.output).props(width=19.0)
            reroute_127 = g.Reroute(input=reroute_126.o.output).props(width=19.0)
            with g.Frame():
                combine_bundle_32 = g.CombineBundle(define_signature=True)
                combine_bundle_32.items.string("MatrixFloat", "Type")
                combine_bundle_32.items.integer(reroute_107, "Rows")
                combine_bundle_32.items.integer(1, "Collumns")
                combine_bundle_32.items.float(name="Values")
                reroute_128 = g.Reroute(input=reroute_108.o.output).props(width=19.0)
                write_matrix_in_matrix_15 = WriteMatrixInMatrix(**{"Big Matrix": combine_bundle_32.o.bundle, "Small Matrix": combine_bundle_30.o.bundle}).props(width=160.0)
                write_matrix_in_matrix_16 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_15, "Small Matrix": combine_bundle_21.o.bundle, "Row Offset": reroute_128}).props(width=160.0)
                _write_matrix_in_matrix_17 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_16, "Small Matrix": combine_bundle_26.o.bundle, "Row Offset": (reroute_128.o.output + 1).props(hide=True)}).props(width=160.0)
            with g.Frame():
                combine_bundle_33 = g.CombineBundle(define_signature=True)
                combine_bundle_33.items.string("MatrixFloat", "Type")
                combine_bundle_33.items.integer(1, "Rows")
                combine_bundle_33.items.integer(reroute_107, "Collumns")
                combine_bundle_33.items.float(name="Values")
                reroute_129 = g.Reroute(input=reroute_108.o.output).props(width=19.0)
                write_matrix_in_matrix_18 = WriteMatrixInMatrix(**{"Big Matrix": combine_bundle_33.o.bundle, "Small Matrix": combine_bundle_31.o.bundle}).props(width=160.0)
                write_matrix_in_matrix_19 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_18, "Small Matrix": combine_bundle_21.o.bundle, "Column Offset": reroute_129}).props(width=160.0)
                _write_matrix_in_matrix_20 = WriteMatrixInMatrix(**{"Big Matrix": write_matrix_in_matrix_19, "Small Matrix": combine_bundle_28.o.bundle, "Column Offset": (reroute_129.o.output + 1).props(hide=True)}).props(width=160.0)
            reroute_130 = g.Reroute(input=reroute_119.o.output).props(width=19.0)
            opti_write_matrix_in_matrix = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": combine_bundle_28.o.bundle, "Row Offset": g.Reroute(input=reroute_127.o.output).props(width=19.0), "Column Offset": reroute_125, "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            opti_write_matrix_in_matrix_1 = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": g.Reroute(input=combine_bundle_26.o.bundle).props(width=19.0), "Row Offset": reroute_124, "Column Offset": reroute_127, "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            opti_write_matrix_in_matrix_2 = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": g.Reroute(input=combine_bundle_30.o.bundle).props(width=19.0), "Column Offset": reroute_127, "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            opti_write_matrix_in_matrix_3 = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": combine_bundle_21.o.bundle, "Row Offset": reroute_127, "Column Offset": reroute_127, "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            opti_write_matrix_in_matrix_4 = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": combine_bundle_31.o.bundle, "Row Offset": reroute_126, "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            with g.Frame("(A-B)inv"):
                sp_invert_matrix_lu_gaussian_elimination_list_6 = SPInvertMatrixLUGaussianEliminationList(Size=reroute_18, Matrix=(reroute_113.o.output - reroute_114).props(hide=True)).props(width=313.13)
            reroute_131 = g.Reroute(input=sp_invert_matrix_lu_gaussian_elimination_list_6.o.inverted_matrix).props(width=19.0)
            reroute_132 = g.Reroute(input=sp_invert_matrix_lu_gaussian_elimination_list_5.o.inverted_matrix).props(width=19.0)
            with g.Frame("C"):
                reroute_133 = g.Reroute(input=reroute_38.o.output).props(width=19.0)
                combine_bundle_34 = g.CombineBundle(define_signature=True)
                combine_bundle_34.items.string("MatrixFloat", "Type")
                combine_bundle_34.items.integer(reroute_133, "Rows")
                combine_bundle_34.items.integer(reroute_133, "Collumns")
                combine_bundle_34.items.float((reroute_132.o.output + reroute_131) / 2.0, "Values")
            with g.Frame():
                with g.Frame("D"):
                    math_9 = (reroute_132.o.output - reroute_131) / 2.0
                reroute_134 = g.Reroute(input=math_9).props(width=19.0)
                with g.Frame("DJ"):
                    reroute_135 = g.Reroute(input=reroute_133.o.output).props(width=19.0)
                    reroute_136 = g.Reroute(input=reroute_135.o.output).props(width=19.0)
                    reroute_137 = g.Reroute(input=reroute_130.o.output).props(width=19.0)
                    get_list_item_8 = reroute_134.o.output[SPRowwiseReverse(**{"U Count": reroute_135, "V Count": reroute_135})]
                    combine_bundle_35 = g.CombineBundle(define_signature=True)
                    combine_bundle_35.items.string("MatrixFloat", "Type")
                    combine_bundle_35.items.integer(reroute_136, "Rows")
                    combine_bundle_35.items.integer(reroute_136, "Collumns")
                    combine_bundle_35.items.float(g.FieldToList(count=reroute_137, items={"Value": get_list_item_8}).o.value, "Values")
                with g.Frame("JD"):
                    reroute_138 = g.Reroute(input=reroute_135.o.output).props(width=19.0)
                    reroute_139 = g.Reroute(input=reroute_138.o.output).props(width=19.0)
                    field_to_list_23 = g.FieldToList(count=reroute_137, items={"Value": reroute_134.o.output[SPColwiseReverse(**{"U Count": reroute_138})]})
                    combine_bundle_36 = g.CombineBundle(define_signature=True)
                    combine_bundle_36.items.string("MatrixFloat", "Type")
                    combine_bundle_36.items.integer(reroute_139, "Rows")
                    combine_bundle_36.items.integer(reroute_139, "Collumns")
                    combine_bundle_36.items.float(field_to_list_23.o.value, "Values")
            opti_write_matrix_in_matrix_5 = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": combine_bundle_35.o.bundle, "Column Offset": reroute_125, "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            opti_write_matrix_in_matrix_6 = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": combine_bundle_36.o.bundle, "Row Offset": reroute_124, "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            opti_write_matrix_in_matrix_7 = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": g.Reroute(input=combine_bundle_34.o.bundle).props(width=19.0), "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            with g.Frame("JCJ"):
                separate_bundle_17 = g.SeparateBundle(combine_bundle_34.o.bundle)
                type_9 = separate_bundle_17.items.string("Type", structure_type="SINGLE")
                rows_13 = separate_bundle_17.items.integer("Rows", structure_type="SINGLE")
                collumns_11 = separate_bundle_17.items.integer("Collumns", structure_type="SINGLE")
                values_17 = separate_bundle_17.items.float("Values", structure_type="LIST")
                sp_rowwise_reverse_1 = SPRowwiseReverse(**{"U Count": rows_13.output, "V Count": collumns_11.output}).props(width=160.0)
                sp_colwise_reverse_1 = SPColwiseReverse(**{"U Count": rows_13.output}, Index=sp_rowwise_reverse_1).props(width=160.0)
                field_to_list_24 = g.FieldToList(count=reroute_130, items={"Value": values_17.output[sp_colwise_reverse_1]})
                combine_bundle_37 = g.CombineBundle(define_signature=True)
                combine_bundle_37.items.string(type_9.output, "Type")
                combine_bundle_37.items.integer(rows_13.output, "Rows")
                combine_bundle_37.items.integer(collumns_11.output, "Collumns")
                combine_bundle_37.items.float(field_to_list_24.o.value, "Values")
            opti_write_matrix_in_matrix_8 = OptiWriteMatrixInMatrix(**{"Big Size": reroute_110, "Small Matrix": combine_bundle_37.o.bundle, "Row Offset": reroute_125, "Column Offset": reroute_125, "Index U": sp_grid_coordinates_2.o.index_u, "Index V": sp_grid_coordinates_2.o.index_v}).props(width=160.0)
            with g.Frame():
                switch_4 = opti_write_matrix_in_matrix_2.o.where.switch.integer(opti_write_matrix_in_matrix_7.o.where.switch.integer(-1), 1)
                switch_5 = opti_write_matrix_in_matrix_4.o.where.switch.integer(opti_write_matrix_in_matrix_5.o.where.switch.integer(switch_4, 2), 3)
                switch_6 = opti_write_matrix_in_matrix.o.where.switch.integer(opti_write_matrix_in_matrix_3.o.where.switch.integer(switch_5, 4), 5)
                switch_7 = opti_write_matrix_in_matrix_1.o.where.switch.integer(opti_write_matrix_in_matrix_6.o.where.switch.integer(switch_6, 6), 7)
                switch_8 = opti_write_matrix_in_matrix_8.o.where.switch.integer(switch_7, 8)
            index_switch = g.IndexSwitch.float(switch_8, (opti_write_matrix_in_matrix_7.o.what, opti_write_matrix_in_matrix_2.o.what, opti_write_matrix_in_matrix_5.o.what, opti_write_matrix_in_matrix_4.o.what, opti_write_matrix_in_matrix_3.o.what, opti_write_matrix_in_matrix.o.what, opti_write_matrix_in_matrix_6.o.what, opti_write_matrix_in_matrix_1.o.what, opti_write_matrix_in_matrix_8.o.what))
            combine_bundle_38 = g.CombineBundle(define_signature=True)
            combine_bundle_38.items.string("MatrixFloat", "Type")
            combine_bundle_38.items.integer(reroute_109, "Rows")
            combine_bundle_38.items.integer(reroute_109, "Collumns")
            combine_bundle_38.items.float(g.FieldToList(count=reroute_20, items={"Output": index_switch}).o.output, "Values")
            reroute_140 = g.Reroute(input=combine_bundle_38.o.bundle).props(width=19.0)
            separate_bundle_18 = g.SeparateBundle(reroute_140)
            type_10 = separate_bundle_18.items.string("Type", structure_type="SINGLE")
            rows_14 = separate_bundle_18.items.integer("Rows", structure_type="SINGLE")
            collumns_12 = separate_bundle_18.items.integer("Collumns", structure_type="SINGLE")
            values_18 = separate_bundle_18.items.float("Values", structure_type="LIST")
            combine_bundle_39 = g.CombineBundle(define_signature=True)
            combine_bundle_39.items.string(type_10.output, "Type")
            combine_bundle_39.items.integer(rows_14.output, "Rows")
            combine_bundle_39.items.integer(collumns_12.output, "Collumns")
            combine_bundle_39.items.float(1.0 / (1.0 - math_7) * values_11.output + values_18.output, "Values")
            with g.Frame("Beta != 0"):
                separate_bundle_19 = g.SeparateBundle(reroute_140)
                type_11 = separate_bundle_19.items.string("Type", structure_type="SINGLE")
                rows_15 = separate_bundle_19.items.integer("Rows", structure_type="SINGLE")
                collumns_13 = separate_bundle_19.items.integer("Collumns", structure_type="SINGLE")
                values_19 = separate_bundle_19.items.float("Values", structure_type="LIST")
                combine_bundle_40 = g.CombineBundle(define_signature=True)
                combine_bundle_40.items.string(type_11.output, "Type")
                combine_bundle_40.items.integer(rows_15.output, "Rows")
                combine_bundle_40.items.integer(collumns_13.output, "Collumns")
                combine_bundle_40.items.float(values_19.output / get_list_item_5, "Values")
            switch_9 = compare_1.o.result.switch.bundle(combine_bundle_40.o.bundle, combine_bundle_39.o.bundle)
        _sp_matrixfloat_viewer = SPMatrixFloatViewer(Output=switch_2).props(width=160.0)
        separate_bundle_20 = g.SeparateBundle(g.Switch.bundle(True, switch_2, switch_9))
        separate_bundle_20.items.string("Type", structure_type="SINGLE")
        separate_bundle_20.items.integer("Rows", structure_type="SINGLE")
        separate_bundle_20.items.integer("Collumns", structure_type="SINGLE")
        values_20 = separate_bundle_20.items.float("Values", structure_type="LIST")
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_44, "n (col count)": reroute_44}, Matrix=abs(values_20.output - reroute_43)[g.Index()])
        switch_10 = g.Switch.float(reroute_5, field_to_list_2, g.Switch.float(True, reroute_43, values_20.output).props(label="Even/Odd")).props(label="Even/Odd")

        switch_10 >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle.002": ("NodeCombineBundle", (788.36, -54.54), "Frame.022", (("Collumns", "Reroute.088", "Output"), ("Rows", "Reroute.088", "Output"), ("Values", "Field to List.012", "Value"), )),
            "Combine Bundle.003": ("NodeCombineBundle", (588.49, -68.55), "Frame.020", (("Collumns", "Reroute.091", "Output"), ("Rows", "Reroute.091", "Output"), ("Values", "Field to List.017", "Value"), )),
            "Combine Bundle.004": ("NodeCombineBundle", (1059.9, -302.63), "Frame.014", (("Collumns", "Reroute.062", "Output"), ("Values", "Reroute.058", "Output"), )),
            "Combine Bundle.005": ("NodeCombineBundle", (1059.9, -137.53), "Frame.014", (("Collumns", "Reroute.062", "Output"), ("Values", "Reroute.067", "Output"), )),
            "Combine Bundle.006": ("NodeCombineBundle", (75.99, -35.86), "Frame.030", (("Collumns", "Reroute.054", "Output"), ("Rows", "Reroute.054", "Output"), )),
            "Combine Bundle.007": ("NodeCombineBundle", (395.59, -35.87), "Frame.018", (("Collumns", "Reroute.101", "Output"), ("Rows", "Reroute.101", "Output"), ("Values", "Math.006", "Value"), )),
            "Combine Bundle.008": ("NodeCombineBundle", (588.03, -72.24), "Frame.025", (("Collumns", "Reroute.105", "Output"), ("Rows", "Reroute.105", "Output"), ("Values", "Field to List.019", "Value"), )),
            "Combine Bundle.009": ("NodeCombineBundle", (586.64, -35.82), "Frame.027", (("Collumns", "Reroute.108", "Output"), ("Rows", "Reroute.108", "Output"), ("Values", "Field to List.020", "Value"), )),
            "Combine Bundle.010": ("NodeCombineBundle", (1013.94, -36.11), "Frame.029", (("Collumns", "Separate Bundle.006", "Collumns"), ("Rows", "Separate Bundle.006", "Rows"), ("Type", "Separate Bundle.006", "Type"), ("Values", "Field to List.022", "Value"), )),
            "Combine Bundle.011": ("NodeCombineBundle", (806.2, -51.94), "Frame.024", (("Collumns", "Separate Bundle.005", "Collumns"), ("Rows", "Separate Bundle.005", "Rows"), ("Type", "Separate Bundle.005", "Type"), ("Values", "Field to List.016", "Value"), )),
            "Combine Bundle.012": ("NodeCombineBundle", (787.29, -50.98), "Frame.023", (("Rows", "Reroute.066", "Output"), ("Type", "Separate Bundle.003", "Type"), ("Values", "Field to List.015", "Value"), )),
            "Combine Bundle.013": ("NodeCombineBundle", (789.1, -36.04), "Frame.048", (("Collumns", "Reroute.116", "Output"), ("Rows", "Reroute.116", "Output"), ("Values", "Field to List.023", "Value"), )),
            "Combine Bundle.014": ("NodeCombineBundle", (1055.89, -479.59), "Frame.014", (("Rows", "Reroute.062", "Output"), ("Values", "Reroute.067", "Output"), )),
            "Combine Bundle.015": ("NodeCombineBundle", (30.16, -31.45), "Frame.031", (("Rows", "Reroute.086", "Output"), )),
            "Combine Bundle.016": ("NodeCombineBundle", (911.25, -48.56), "Frame.013", (("Rows", "Reroute.024", "Output"), ("Values", "Field to List.007", "Value"), )),
            "Combine Bundle.017": ("NodeCombineBundle", (1359.06, -36.04), "Frame.022", (("Collumns", "Separate Bundle.001", "Collumns"), ("Rows", "Separate Bundle.001", "Rows"), ("Values", "Math.010", "Value"), )),
            "Combine Bundle.018": ("NodeCombineBundle", (1142.86, -104.31), "Frame.020", (("Collumns", "Separate Bundle.002", "Collumns"), ("Rows", "Separate Bundle.002", "Rows"), ("Values", "Math.013", "Value"), )),
            "Combine Bundle.019": ("NodeCombineBundle", (788.61, -35.84), "Frame.026", (("Collumns", "Separate Bundle.004", "Collumns"), ("Rows", "Separate Bundle.004", "Rows"), ("Type", "Separate Bundle.004", "Type"), ("Values", "Math.011", "Value"), )),
            "Combine Bundle.020": ("NodeCombineBundle", (1374.7, -222.7), "Frame.022", (("Collumns", "Separate Bundle.001", "Rows"), ("Rows", "Separate Bundle.001", "Collumns"), ("Values", "Math.010", "Value"), )),
            "Combine Bundle.021": ("NodeCombineBundle", (30.27, -31.19), "Frame.032", (("Collumns", "Reroute.086", "Output"), )),
            "Combine Bundle.022": ("NodeCombineBundle", (1934.12, -359.4), "Frame.033", (("Collumns", "Separate Bundle.007", "Collumns"), ("Rows", "Separate Bundle.007", "Rows"), ("Type", "Separate Bundle.007", "Type"), ("Values", "Math.016", "Value"), )),
            "Combine Bundle.023": ("NodeCombineBundle", (382.53, -35.87), "Frame.034", (("Collumns", "Separate Bundle.010", "Collumns"), ("Rows", "Separate Bundle.010", "Rows"), ("Type", "Separate Bundle.010", "Type"), ("Values", "Math.021", "Value"), )),
            "Combine Bundle.024": ("NodeCombineBundle", (1055.38, -480.76), "Frame.042", (("Collumns", "Reroute.129", "Output"), ("Values", "Field to List.014", "Value"), )),
            "Combine Bundle.025": ("NodeCombineBundle", (1060.26, -137.53), "Frame.042", (("Collumns", "Reroute.129", "Output"), ("Values", "Field to List.013", "Value"), )),
            "Combine Bundle.027": ("NodeCombineBundle", (395.46, -36.27), "Frame.045", (("Collumns", "Reroute.121", "Output"), ("Rows", "Reroute.121", "Output"), ("Values", "Math.032", "Value"), )),
            "Combine Bundle.028": ("NodeCombineBundle", (588.03, -72.24), "Frame.051", (("Collumns", "Reroute.122", "Output"), ("Rows", "Reroute.122", "Output"), ("Values", "Field to List.024", "Value"), )),
            "Combine Bundle.029": ("NodeCombineBundle", (586.64, -35.86), "Frame.052", (("Collumns", "Reroute.124", "Output"), ("Rows", "Reroute.124", "Output"), ("Values", "Field to List.025", "Value"), )),
            "Combine Bundle.030": ("NodeCombineBundle", (1014.3, -36.15), "Frame.054", (("Collumns", "Separate Bundle.017", "Collumns"), ("Rows", "Separate Bundle.017", "Rows"), ("Type", "Separate Bundle.017", "Type"), ("Values", "Field to List.026", "Value"), )),
            "Combine Bundle.031": ("NodeCombineBundle", (806.03, -51.98), "Frame.050", (("Collumns", "Separate Bundle.016", "Collumns"), ("Rows", "Separate Bundle.016", "Rows"), ("Type", "Separate Bundle.016", "Type"), ("Values", "Field to List.021", "Value"), )),
            "Combine Bundle.032": ("NodeCombineBundle", (787.66, -51.01), "Frame.049", (("Rows", "Reroute.114", "Output"), ("Type", "Separate Bundle.014", "Type"), ("Values", "Field to List.018", "Value"), )),
            "Combine Bundle.033": ("NodeCombineBundle", (1057.06, -308.77), "Frame.042", (("Rows", "Reroute.129", "Output"), ("Values", "Field to List.013", "Value"), )),
            "Combine Bundle.034": ("NodeCombineBundle", (588.71, -50.83), "Frame.047", (("Collumns", "Reroute.135", "Output"), ("Rows", "Reroute.135", "Output"), ("Values", "Field to List.027", "Value"), )),
            "Combine Bundle.035": ("NodeCombineBundle", (911.25, -48.56), "Frame.041", (("Rows", "Reroute.096", "Output"), ("Values", "Field to List.011", "Value"), )),
            "Combine Bundle.037": ("NodeCombineBundle", (1143.08, -86.59), "Frame.047", (("Collumns", "Separate Bundle.013", "Collumns"), ("Rows", "Separate Bundle.013", "Rows"), ("Values", "Math.038", "Value"), )),
            "Combine Bundle.038": ("NodeCombineBundle", (788.97, -35.88), "Frame.056", (("Collumns", "Separate Bundle.015", "Collumns"), ("Rows", "Separate Bundle.015", "Rows"), ("Type", "Separate Bundle.015", "Type"), ("Values", "Math.036", "Value"), )),
            "Combine Bundle.039": ("NodeCombineBundle", (1371.38, -72.43), "Frame.048", (("Collumns", "Separate Bundle.012", "Rows"), ("Rows", "Separate Bundle.012", "Collumns"), ("Values", "Math.035", "Value"), )),
            "Combine Bundle.040": ("NodeCombineBundle", (30.0, -31.48), "Frame.058", (("Rows", "Reroute.147", "Output"), )),
            "Combine Bundle.041": ("NodeCombineBundle", (30.1, -31.22), "Frame.059", (("Collumns", "Reroute.147", "Output"), )),
            "Combine Bundle.042": ("NodeCombineBundle", (1933.95, -359.44), "Frame.060", (("Collumns", "Separate Bundle.018", "Collumns"), ("Rows", "Separate Bundle.018", "Rows"), ("Type", "Separate Bundle.018", "Type"), ("Values", "Math.041", "Value"), )),
            "Combine Bundle.043": ("NodeCombineBundle", (382.36, -35.91), "Frame.061", (("Collumns", "Separate Bundle.020", "Collumns"), ("Rows", "Separate Bundle.020", "Rows"), ("Type", "Separate Bundle.020", "Type"), ("Values", "Math.043", "Value"), )),
            "Combine Bundle.044": ("NodeCombineBundle", (2061.84, -42.69), "Frame.055", (("Collumns", "Reroute.152", "Output"), ("Rows", "Reroute.152", "Output"), ("Values", "Field to List.030", "Output"), )),
            "Compare": ("FunctionNodeCompare", (302.39, -45.07), "Frame.008", (("A", "Get List Item.005", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (276.89, -44.86), "Frame.036", (("A", "Get List Item.010", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (2205.56, -517.42), "Frame.004", (("A", "Group.007", "Index U"), ("B", "Reroute.001", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (2255.41, -808.29), "Frame.004", (("A", "Reroute.030", "Output"), ("B", "Reroute.033", "Output"), )),
            "Field to List": ("GeometryNodeFieldToList", (432.73, -36.08), "Frame.016", (("Count", "Reroute.068", "Output"), ("Value", "Math.001", "Value"), )),
            "Field to List.001": ("GeometryNodeFieldToList", (692.32, -268.44), "Frame.004", (("Count", "Reroute.032", "Output"), ("Value", "Get List Item.003", "Value"), ("Value.001", "Get List Item.004", "Value"), )),
            "Field to List.002": ("GeometryNodeFieldToList", (192.32, -55.62), "Frame.002", (("Count", "Reroute.032", "Output"), ("Value", "Get List Item.002", "Value"), )),
            "Field to List.003": ("GeometryNodeFieldToList", (2835.69, -802.61), "Frame.004", (("Count", "Reroute.004", "Output"), ("Input", "Switch.001", "Output"), )),
            "Field to List.004": ("GeometryNodeFieldToList", (3187.5, -975.18), "Frame.004", (("Count", "Reroute.004", "Output"), ("Input", "Get List Item.013", "Value"), )),
            "Field to List.005": ("GeometryNodeFieldToList", (198.37, -77.76), "Frame.017", (("Count", "Reroute.068", "Output"), ("Value", "Math.004", "Value"), )),
            "Field to List.006": ("GeometryNodeFieldToList", (199.52, -63.76), "Frame.011", (("Count", "Reroute.049", "Output"), ("Value", "Get List Item.007", "Value"), )),
            "Field to List.007": ("GeometryNodeFieldToList", (695.83, -79.55), "Frame.013", (("Count", "Reroute.024", "Output"), ("Value", "Get List Item.009", "Value"), )),
            "Field to List.008": ("GeometryNodeFieldToList", (749.48, -140.6), "Frame.014", (("Count", "Reroute.044", "Output"), ("Value", "Get List Item.011", "Value"), )),
            "Field to List.009": ("GeometryNodeFieldToList", (751.46, -261.17), "Frame.014", (("Count", "Reroute.044", "Output"), ("Value", "Get List Item.012", "Value"), )),
            "Field to List.010": ("GeometryNodeFieldToList", (199.35, -63.8), "Frame.039", (("Count", "Reroute.143", "Output"), ("Value", "Get List Item.015", "Value"), )),
            "Field to List.011": ("GeometryNodeFieldToList", (695.83, -79.55), "Frame.041", (("Count", "Reroute.096", "Output"), ("Value", "Get List Item.018", "Value"), )),
            "Field to List.012": ("GeometryNodeFieldToList", (586.52, -139.35), "Frame.022", (("Count", "Reroute.104", "Output"), ("Value", "Get List Item.020", "Value"), )),
            "Field to List.013": ("GeometryNodeFieldToList", (749.84, -140.6), "Frame.042", (("Count", "Reroute.099", "Output"), ("Value", "Get List Item.019", "Value"), )),
            "Field to List.014": ("GeometryNodeFieldToList", (751.82, -261.17), "Frame.042", (("Count", "Reroute.099", "Output"), ("Value", "Get List Item.021", "Value"), )),
            "Field to List.015": ("GeometryNodeFieldToList", (599.22, -36.02), "Frame.023", (("Count", "Reroute.066", "Output"), ("Value", "Get List Item.022", "Value"), )),
            "Field to List.016": ("GeometryNodeFieldToList", (619.17, -35.85), "Frame.024", (("Count", "Reroute.072", "Output"), ("Value", "Get List Item.023", "Value"), )),
            "Field to List.017": ("GeometryNodeFieldToList", (353.65, -75.66), "Frame.020", (("Count", "Reroute.098", "Output"), ("Value", "Get List Item.017", "Value"), )),
            "Field to List.018": ("GeometryNodeFieldToList", (599.58, -36.06), "Frame.049", (("Count", "Reroute.114", "Output"), ("Value", "Get List Item.030", "Value"), )),
            "Field to List.019": ("GeometryNodeFieldToList", (424.55, -71.53), "Frame.025", (("Count", "Reroute.053", "Output"), ("Value", "Get List Item.026", "Value"), )),
            "Field to List.020": ("GeometryNodeFieldToList", (421.5, -37.45), "Frame.027", (("Count", "Reroute.053", "Output"), ("Value", "Get List Item.027", "Value"), )),
            "Field to List.021": ("GeometryNodeFieldToList", (619.0, -35.88), "Frame.050", (("Count", "Reroute.138", "Output"), ("Value", "Get List Item.031", "Value"), )),
            "Field to List.022": ("GeometryNodeFieldToList", (835.48, -151.42), "Frame.029", (("Count", "Reroute.157", "Output"), ("Value", "Get List Item.029", "Value"), )),
            "Field to List.023": ("GeometryNodeFieldToList", (605.43, -120.85), "Frame.048", (("Count", "Reroute.136", "Output"), ("Value", "Get List Item.028", "Value"), )),
            "Field to List.024": ("GeometryNodeFieldToList", (424.55, -71.53), "Frame.051", (("Count", "Reroute.127", "Output"), ("Value", "Get List Item.032", "Value"), )),
            "Field to List.025": ("GeometryNodeFieldToList", (421.5, -37.49), "Frame.052", (("Count", "Reroute.127", "Output"), ("Value", "Get List Item.033", "Value"), )),
            "Field to List.026": ("GeometryNodeFieldToList", (835.84, -151.46), "Frame.054", (("Count", "Reroute.137", "Output"), ("Value", "Get List Item.034", "Value"), )),
            "Field to List.027": ("GeometryNodeFieldToList", (353.87, -57.94), "Frame.047", (("Count", "Reroute.154", "Output"), ("Value", "Get List Item.024", "Value"), )),
            "Field to List.030": ("GeometryNodeFieldToList", (1892.99, -147.65), "Frame.055", (("Count", "Reroute.031", "Output"), ("Output", "Index Switch", "Output"), )),
            "Field to List.031": ("GeometryNodeFieldToList", (242.23, -35.8), "Frame.038", (("Count", "Reroute.156", "Output"), ("Value", "Get List Item.014", "Value"), )),
            "Field to List.032": ("GeometryNodeFieldToList", (442.79, -55.3), "Frame.040", (("Count", "Reroute.156", "Output"), ("Value", "Get List Item.016", "Value"), )),
            "Frame": ("NodeFrame", (-2437.71, 1623.21), None, ()),
            "Frame.001": ("NodeFrame", (713.83, -36.04), "Frame.007", ()),
            "Frame.002": ("NodeFrame", (176.57, -430.45), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (340.69, -36.04), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-1139.57, 2775.21), None, ()),
            "Frame.005": ("NodeFrame", (673.7, -574.13), "Frame.007", ()),
            "Frame.006": ("NodeFrame", (673.29, -304.64), "Frame.007", ()),
            "Frame.007": ("NodeFrame", (401.39, -696.67), "Frame.004", ()),
            "Frame.008": ("NodeFrame", (30.18, -30.18), "Frame.015", ()),
            "Frame.009": ("NodeFrame", (579.92, -247.82), "Frame.015", ()),
            "Frame.010": ("NodeFrame", (1875.39, -155.17), "Frame.015", ()),
            "Frame.011": ("NodeFrame", (1226.86, -398.17), "Frame.015", ()),
            "Frame.012": ("NodeFrame", (1636.54, -383.88), "Frame.015", ()),
            "Frame.013": ("NodeFrame", (1065.07, -746.72), "Frame.015", ()),
            "Frame.014": ("NodeFrame", (929.33, -1040.7), "Frame.015", ()),
            "Frame.015": ("NodeFrame", (-2060.16, 812.21), None, ()),
            "Frame.016": ("NodeFrame", (2305.27, -81.58), "Frame.015", ()),
            "Frame.017": ("NodeFrame", (2626.63, -470.17), "Frame.015", ()),
            "Frame.018": ("NodeFrame", (3745.8, -1366.46), "Frame.015", ()),
            "Frame.019": ("NodeFrame", (30.18, -229.78), "Frame.028", ()),
            "Frame.020": ("NodeFrame", (4218.57, -227.99), "Frame.015", ()),
            "Frame.021": ("NodeFrame", (6300.36, -1539.58), "Frame.015", ()),
            "Frame.022": ("NodeFrame", (3911.45, -805.29), "Frame.015", ()),
            "Frame.023": ("NodeFrame", (5641.1, -582.94), "Frame.015", ()),
            "Frame.024": ("NodeFrame", (5647.98, -879.94), "Frame.015", ()),
            "Frame.025": ("NodeFrame", (443.9, -30.18), "Frame.028", ()),
            "Frame.026": ("NodeFrame", (5652.21, -247.82), "Frame.015", ()),
            "Frame.027": ("NodeFrame", (444.83, -323.49), "Frame.028", ()),
            "Frame.028": ("NodeFrame", (3840.57, -1849.8), "Frame.015", ()),
            "Frame.029": ("NodeFrame", (4675.98, -1477.11), "Frame.015", ()),
            "Frame.030": ("NodeFrame", (41.95, -53.47), "Frame.021", ()),
            "Frame.031": ("NodeFrame", (30.18, -36.04), "Frame.033", ()),
            "Frame.032": ("NodeFrame", (40.24, -455.33), "Frame.033", ()),
            "Frame.033": ("NodeFrame", (30.18, -30.18), "Frame.035", ()),
            "Frame.034": ("NodeFrame", (1415.65, -828.53), "Frame.035", ()),
            "Frame.035": ("NodeFrame", (7172.69, -192.23), "Frame.015", ()),
            "Frame.036": ("NodeFrame", (30.18, -30.18), "Frame.063", ()),
            "Frame.037": ("NodeFrame", (624.56, -228.23), "Frame.063", ()),
            "Frame.038": ("NodeFrame", (1695.56, -97.99), "Frame.063", ()),
            "Frame.039": ("NodeFrame", (1227.03, -378.58), "Frame.063", ()),
            "Frame.040": ("NodeFrame", (1636.54, -364.29), "Frame.063", ()),
            "Frame.041": ("NodeFrame", (1065.07, -727.17), "Frame.063", ()),
            "Frame.042": ("NodeFrame", (928.97, -1021.15), "Frame.063", ()),
            "Frame.043": ("NodeFrame", (2400.74, -890.52), "Frame.063", ()),
            "Frame.044": ("NodeFrame", (2646.91, -1213.46), "Frame.063", ()),
            "Frame.045": ("NodeFrame", (3826.44, -1350.58), "Frame.063", ()),
            "Frame.046": ("NodeFrame", (30.18, -241.92), "Frame.053", ()),
            "Frame.047": ("NodeFrame", (4126.62, -227.13), "Frame.063", ()),
            "Frame.048": ("NodeFrame", (3910.71, -804.23), "Frame.063", ()),
            "Frame.049": ("NodeFrame", (5640.74, -563.35), "Frame.063", ()),
            "Frame.050": ("NodeFrame", (5648.15, -860.35), "Frame.063", ()),
            "Frame.051": ("NodeFrame", (440.02, -30.18), "Frame.053", ()),
            "Frame.052": ("NodeFrame", (440.95, -323.45), "Frame.053", ()),
            "Frame.053": ("NodeFrame", (3844.44, -1830.25), "Frame.063", ()),
            "Frame.054": ("NodeFrame", (4675.62, -1457.52), "Frame.063", ()),
            "Frame.055": ("NodeFrame", (6304.98, -1492.46), "Frame.063", ()),
            "Frame.056": ("NodeFrame", (5651.85, -228.23), "Frame.063", ()),
            "Frame.058": ("NodeFrame", (30.18, -36.04), "Frame.060", ()),
            "Frame.059": ("NodeFrame", (40.24, -455.33), "Frame.060", ()),
            "Frame.060": ("NodeFrame", (30.18, -30.18), "Frame.062", ()),
            "Frame.061": ("NodeFrame", (1415.65, -828.53), "Frame.062", ()),
            "Frame.062": ("NodeFrame", (7172.85, -172.64), "Frame.063", ()),
            "Frame.063": ("NodeFrame", (-1960.8, -1766.03), None, ()),
            "Frame.064": ("NodeFrame", (1130.99, -36.04), "Frame.055", ()),
            "Get List Item": ("GeometryNodeListGetItem", (1570.83, -36.95), "Frame.003", (("Index", "Integer Math.026", "Value"), ("List", "Math.020", "Value"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (1735.47, -32.67), "Frame.002", (("Index", "Integer Math.022", "Value"), ("List", "Math.022", "Value"), )),
            "Get List Item.002": ("GeometryNodeListGetItem", (30.22, -52.05), "Frame.002", (("Index", "Integer Math.005", "Value"), ("List", "Reroute.009", "Output"), )),
            "Get List Item.003": ("GeometryNodeListGetItem", (29.97, -81.75), "Frame.003", (("Index", "Group.011", "Value"), ("List", "Reroute.009", "Output"), )),
            "Get List Item.004": ("GeometryNodeListGetItem", (351.96, -36.5), "Frame.002", (("Index", "Group.006", "Value"), ("List", "Field to List.002", "Value"), )),
            "Get List Item.005": ("GeometryNodeListGetItem", (295.34, -85.41), "Frame.008", (("Index", "Group.012", "Value"), ("List", "Reroute.010", "Output"), )),
            "Get List Item.006": ("GeometryNodeListGetItem", (30.1, -36.14), "Frame.010", (("Index", "Group.011", "Value"), ("List", "Switch.003", "Output"), )),
            "Get List Item.007": ("GeometryNodeListGetItem", (30.35, -36.08), "Frame.011", (("Index", "Integer Math.005", "Value"), ("List", "Switch.003", "Output"), )),
            "Get List Item.008": ("GeometryNodeListGetItem", (259.15, -35.95), "Frame.012", (("Index", "Group.002", "Index"), ("List", "Field to List.006", "Value"), )),
            "Get List Item.009": ("GeometryNodeListGetItem", (517.43, -74.67), "Frame.013", (("Index", "Group.014", "Value"), ("List", "Switch.003", "Output"), )),
            "Get List Item.010": ("GeometryNodeListGetItem", (269.85, -85.2), "Frame.036", (("Index", "Group.013", "Value"), ("List", "Reroute.010", "Output"), )),
            "Get List Item.011": ("GeometryNodeListGetItem", (567.51, -158.56), "Frame.014", (("Index", "Group.015", "Value"), ("List", "Reroute.045", "Output"), )),
            "Get List Item.012": ("GeometryNodeListGetItem", (568.17, -291.65), "Frame.014", (("Index", "Integer Math.004", "Value"), ("List", "Reroute.045", "Output"), )),
            "Get List Item.013": ("GeometryNodeListGetItem", (2998.7, -829.23), "Frame.004", (("Index", "Switch.002", "Output"), ("List", "Field to List.003", "Input"), )),
            "Get List Item.014": ("GeometryNodeListGetItem", (30.3, -57.6), "Frame.038", (("Index", "Group.011", "Value"), ("List", "Switch.006", "Output"), )),
            "Get List Item.015": ("GeometryNodeListGetItem", (30.18, -36.12), "Frame.039", (("Index", "Integer Math.005", "Value"), ("List", "Switch.006", "Output"), )),
            "Get List Item.016": ("GeometryNodeListGetItem", (259.15, -35.99), "Frame.040", (("Index", "Group.072", "Index"), ("List", "Field to List.010", "Value"), )),
            "Get List Item.017": ("GeometryNodeListGetItem", (196.14, -78.02), "Frame.020", (("Index", "Group", "Index"), ("List", "Group.016", "Inverted Matrix"), )),
            "Get List Item.018": ("GeometryNodeListGetItem", (517.43, -74.67), "Frame.041", (("Index", "Group.018", "Value"), ("List", "Switch.006", "Output"), )),
            "Get List Item.019": ("GeometryNodeListGetItem", (567.87, -158.56), "Frame.042", (("Index", "Group.021", "Value"), ("List", "Reroute.100", "Output"), )),
            "Get List Item.020": ("GeometryNodeListGetItem", (416.51, -123.38), "Frame.022", (("Index", "Group.048", "Index"), ("List", "Group.016", "Inverted Matrix"), )),
            "Get List Item.021": ("GeometryNodeListGetItem", (568.53, -291.65), "Frame.042", (("Index", "Integer Math.007", "Value"), ("List", "Reroute.100", "Output"), )),
            "Get List Item.022": ("GeometryNodeListGetItem", (433.56, -81.72), "Frame.023", (("Index", "Integer Math.032", "Value"), ("List", "Separate Bundle.003", "Values"), )),
            "Get List Item.023": ("GeometryNodeListGetItem", (438.74, -85.31), "Frame.024", (("Index", "Integer Math.034", "Value"), ("List", "Separate Bundle.005", "Values"), )),
            "Get List Item.024": ("GeometryNodeListGetItem", (196.36, -60.3), "Frame.047", (("Index", "Group.008", "Index"), ("List", "Group.022", "Inverted Matrix"), )),
            "Get List Item.025": ("GeometryNodeListGetItem", (8375.02, 475.93), None, (("Index", "Index", "Index"), ("List", "Math.025", "Value"), )),
            "Get List Item.026": ("GeometryNodeListGetItem", (254.09, -78.59), "Frame.025", (("Index", "Group.023", "Index"), ("List", "Reroute.107", "Output"), )),
            "Get List Item.027": ("GeometryNodeListGetItem", (249.71, -35.92), "Frame.027", (("Index", "Group.031", "Index"), ("List", "Reroute.107", "Output"), )),
            "Get List Item.028": ("GeometryNodeListGetItem", (417.25, -104.89), "Frame.048", (("Index", "Group.073", "Index"), ("List", "Group.022", "Inverted Matrix"), )),
            "Get List Item.029": ("GeometryNodeListGetItem", (665.01, -158.47), "Frame.029", (("Index", "Group.036", "Index"), ("List", "Separate Bundle.006", "Values"), )),
            "Get List Item.030": ("GeometryNodeListGetItem", (433.92, -81.76), "Frame.049", (("Index", "Integer Math.036", "Value"), ("List", "Separate Bundle.014", "Values"), )),
            "Get List Item.031": ("GeometryNodeListGetItem", (438.57, -85.35), "Frame.050", (("Index", "Integer Math.038", "Value"), ("List", "Separate Bundle.016", "Values"), )),
            "Get List Item.032": ("GeometryNodeListGetItem", (254.09, -78.59), "Frame.051", (("Index", "Group.064", "Index"), ("List", "Reroute.128", "Output"), )),
            "Get List Item.033": ("GeometryNodeListGetItem", (249.71, -35.96), "Frame.052", (("Index", "Group.055", "Index"), ("List", "Reroute.128", "Output"), )),
            "Get List Item.034": ("GeometryNodeListGetItem", (665.37, -158.51), "Frame.054", (("Index", "Group.054", "Index"), ("List", "Separate Bundle.017", "Values"), )),
            "Group": ("GeometryNodeGroup", (30.04, -78.55), "Frame.020", (("U Count", "Reroute.063", "Output"), )),
            "Group Input": ("NodeGroupInput", (-3169.24, 1028.67), None, ()),
            "Group Output": ("NodeGroupOutput", (8503.61, 1060.35), None, (("Output", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (298.05, -145.88), "Frame.029", (("U Count", "Separate Bundle.006", "Rows"), ("V Count", "Separate Bundle.006", "Collumns"), )),
            "Group.002": ("GeometryNodeGroup", (60.51, -36.21), "Frame.012", (("U Count", "Reroute.080", "Output"), ("V Count", "Reroute.080", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (154.59, -78.08), "Frame", (("U Count", "Reroute.026", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (5526.26, 984.5), None, (("Already sorted for pivot", "Reroute.060", "Output"), ("Matrix", "Reroute.029", "Output"), ("Size", "Reroute.056", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (326.08, -36.23), "Frame.021", (("Big Matrix", "Combine Bundle.006", "Bundle"), ("Small Matrix", "Reroute.089", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (633.9, -278.85), "Frame", (("U", "Integer Math.001", "Value"), ("U Count", "Reroute.013", "Output"), ("V", "Group.003", "Index V"), )),
            "Group.007": ("GeometryNodeGroup", (230.77, -418.23), "Frame.007", (("U Count", "Reroute.034", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (30.26, -60.82), "Frame.047", (("U Count", "Reroute.113", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (801.76, -60.83), "Frame.003", (("Already sorted for pivot", "Reroute.084", "Output"), ("Matrix", "Math.014", "Value"), ("Size", "Reroute.005", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (934.7, -38.09), "Frame.002", (("Already sorted for pivot", "Reroute.084", "Output"), ("Matrix", "Math.018", "Value"), ("Size", "Reroute.005", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (415.9, -36.15), "Frame", (("U", "Group.003", "Index U"), ("U Count", "Reroute.008", "Output"), ("V", "Group.003", "Index V"), )),
            "Group.012": ("GeometryNodeGroup", (59.22, -83.47), "Frame.008", (("U", "Reroute.021", "Output"), ("U Count", "Reroute.008", "Output"), ("V", "Reroute.021", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (59.22, -63.92), "Frame.036", (("U", "Reroute.065", "Output"), ("U Count", "Reroute.008", "Output"), ("V", "Reroute.065", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (244.77, -57.35), "Frame.013", (("U", "Reroute.038", "Output"), ("U Count", "Reroute.079", "Output"), ("V", "Index.004", "Index"), )),
            "Group.015": ("GeometryNodeGroup", (163.32, -244.15), "Frame.014", (("U", "Index.005", "Index"), ("U Count", "Reroute.050", "Output"), ("V", "Reroute.048", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (773.54, -114.92), "Frame.016", (("Matrix", "Math.002", "Value"), ("Size", "Separate Bundle", "Rows"), )),
            "Group.017": ("GeometryNodeGroup", (365.59, -36.17), "Frame.017", (("Matrix", "Field to List.005", "Value"), ("Size", "Reroute.037", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (244.77, -57.35), "Frame.041", (("U", "Reroute.069", "Output"), ("U Count", "Reroute.145", "Output"), ("V", "Index.006", "Index"), )),
            "Group.019": ("GeometryNodeGroup", (94.57, -219.38), "Frame.022", (("U Count", "Reroute.158", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (768.55, -45.01), "Frame.021", (("Big Matrix", "Group.030", "Big Matrix"), ("Column Offset", "Reroute.081", "Output"), ("Small Matrix", "Combine Bundle.008", "Bundle"), )),
            "Group.021": ("GeometryNodeGroup", (163.69, -244.15), "Frame.042", (("U", "Index.007", "Index"), ("U Count", "Reroute.112", "Output"), ("V", "Reroute.111", "Output"), )),
            "Group.022": ("GeometryNodeGroup", (773.93, -36.19), "Frame.043", (("Matrix", "Math.028", "Value"), ("Size", "Separate Bundle.011", "Rows"), )),
            "Group.023": ("GeometryNodeGroup", (64.51, -85.96), "Frame.025", (("U Count", "Reroute.106", "Output"), ("V Count", "Reroute.106", "Output"), )),
            "Group.024": ("GeometryNodeGroup", (216.71, -36.1), "Frame.044", (("Matrix", "Math.030", "Value"), ("Size", "Reroute.037", "Output"), )),
            "Group.025": ("GeometryNodeGroup", (30.05, -141.72), "Frame.016", ()),
            "Group.026": ("GeometryNodeGroup", (967.69, -121.42), "Frame.022", ()),
            "Group.027": ("GeometryNodeGroup", (316.44, -480.61), "Frame.021", (("Big Matrix", "Group.038", "Big Matrix"), ("Row Offset", "Reroute.070", "Output"), ("Small Matrix", "Combine Bundle.009", "Bundle"), )),
            "Group.028": ("GeometryNodeGroup", (30.44, -62.98), "Frame.043", ()),
            "Group.029": ("GeometryNodeGroup", (765.23, -472.9), "Frame.021", (("Big Matrix", "Group.040", "Big Matrix"), ("Column Offset", "Reroute.081", "Output"), ("Row Offset", "Reroute.081", "Output"), ("Small Matrix", "Combine Bundle.010", "Bundle"), )),
            "Group.030": ("GeometryNodeGroup", (547.46, -36.43), "Frame.021", (("Big Matrix", "Group.005", "Big Matrix"), ("Column Offset", "Reroute.077", "Output"), ("Small Matrix", "Reroute.092", "Output"), )),
            "Group.031": ("GeometryNodeGroup", (75.55, -39.58), "Frame.027", (("U Count", "Reroute.109", "Output"), )),
            "Group.032": ("GeometryNodeGroup", (199.83, -30.37), "Frame.031", (("Big Matrix", "Combine Bundle.015", "Bundle"), ("Small Matrix", "Combine Bundle.012", "Bundle"), )),
            "Group.033": ("GeometryNodeGroup", (968.43, -102.93), "Frame.048", ()),
            "Group.034": ("GeometryNodeGroup", (8385.62, 309.77), None, (("Output", "Switch.004", "Output"), )),
            "Group.035": ("GeometryNodeGroup", (322.93, -243.9), "Frame.021", (("Big Matrix", "Group.020", "Big Matrix"), ("Row Offset", "Reroute.076", "Output"), ("Small Matrix", "Combine Bundle.011", "Bundle"), )),
            "Group.036": ("GeometryNodeGroup", (477.61, -150.24), "Frame.029", (("Index", "Group.001", "Index"), ("U Count", "Separate Bundle.006", "Rows"), )),
            "Group.037": ("GeometryNodeGroup", (8545.39, 528.66), None, (("Matrix", "Get List Item.025", "Value"), ("m (row count)", "Reroute.064", "Output"), ("n (col count)", "Reroute.064", "Output"), )),
            "Group.038": ("GeometryNodeGroup", (770.49, -252.68), "Frame.021", (("Big Matrix", "Group.039", "Big Matrix"), ("Column Offset", "Reroute.081", "Output"), ("Row Offset", "Reroute.083", "Output"), ("Small Matrix", "Combine Bundle.020", "Bundle"), )),
            "Group.039": ("GeometryNodeGroup", (549.39, -244.1), "Frame.021", (("Big Matrix", "Group.035", "Big Matrix"), ("Column Offset", "Reroute.077", "Output"), ("Row Offset", "Reroute.077", "Output"), ("Small Matrix", "Combine Bundle.019", "Bundle"), )),
            "Group.040": ("GeometryNodeGroup", (542.16, -484.57), "Frame.021", (("Big Matrix", "Group.027", "Big Matrix"), ("Column Offset", "Reroute.077", "Output"), ("Row Offset", "Reroute.070", "Output"), ("Small Matrix", "Combine Bundle.018", "Bundle"), )),
            "Group.041": ("GeometryNodeGroup", (745.12, -126.56), "Frame.020", ()),
            "Group.042": ("GeometryNodeGroup", (29.99, -42.77), "Frame.026", ()),
            "Group.043": ("GeometryNodeGroup", (389.88, -30.37), "Frame.031", (("Big Matrix", "Group.032", "Big Matrix"), ("Row Offset", "Reroute.027", "Output"), ("Small Matrix", "Combine Bundle.019", "Bundle"), )),
            "Group.044": ("GeometryNodeGroup", (579.93, -30.37), "Frame.031", (("Big Matrix", "Group.043", "Big Matrix"), ("Row Offset", "Integer Math.028", "Value"), ("Small Matrix", "Combine Bundle.018", "Bundle"), )),
            "Group.045": ("GeometryNodeGroup", (939.75, -334.13), "Frame.033", ()),
            "Group.046": ("GeometryNodeGroup", (419.1, -267.11), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Small Matrix", "Reroute.149", "Output"), )),
            "Group.047": ("GeometryNodeGroup", (825.1, -267.11), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Column Offset", "Reroute.132", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Small Matrix", "Combine Bundle.028", "Bundle"), )),
            "Group.048": ("GeometryNodeGroup", (254.27, -215.12), "Frame.022", (("Index", "Group.019", "Index"), ("U Count", "Reroute.158", "Output"), ("V Count", "Reroute.158", "Output"), )),
            "Group.049": ("GeometryNodeGroup", (200.55, -30.1), "Frame.032", (("Big Matrix", "Combine Bundle.021", "Bundle"), ("Small Matrix", "Combine Bundle.011", "Bundle"), )),
            "Group.050": ("GeometryNodeGroup", (582.02, -30.1), "Frame.032", (("Big Matrix", "Group.051", "Big Matrix"), ("Column Offset", "Integer Math.031", "Value"), ("Small Matrix", "Combine Bundle.020", "Bundle"), )),
            "Group.051": ("GeometryNodeGroup", (391.29, -30.1), "Frame.032", (("Big Matrix", "Group.049", "Big Matrix"), ("Column Offset", "Reroute.051", "Output"), ("Small Matrix", "Combine Bundle.019", "Bundle"), )),
            "Group.052": ("GeometryNodeGroup", (419.1, -778.11), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Row Offset", "Reroute.131", "Output"), ("Small Matrix", "Combine Bundle.029", "Bundle"), )),
            "Group.053": ("GeometryNodeGroup", (825.1, -778.11), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Column Offset", "Reroute.132", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Row Offset", "Reroute.132", "Output"), ("Small Matrix", "Combine Bundle.030", "Bundle"), )),
            "Group.054": ("GeometryNodeGroup", (477.97, -150.27), "Frame.054", (("Index", "Group.063", "Index"), ("U Count", "Separate Bundle.017", "Rows"), )),
            "Group.055": ("GeometryNodeGroup", (75.55, -39.62), "Frame.052", (("U Count", "Reroute.125", "Output"), )),
            "Group.056": ("GeometryNodeGroup", (622.1, -267.11), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Column Offset", "Reroute.130", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Small Matrix", "Reroute.150", "Output"), )),
            "Group.057": ("GeometryNodeGroup", (419.1, -522.61), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Row Offset", "Reroute.133", "Output"), ("Small Matrix", "Combine Bundle.031", "Bundle"), )),
            "Group.058": ("GeometryNodeGroup", (834.07, -530.58), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Column Offset", "Reroute.132", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Row Offset", "Reroute.134", "Output"), ("Small Matrix", "Combine Bundle.039", "Bundle"), )),
            "Group.059": ("GeometryNodeGroup", (614.07, -530.58), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Column Offset", "Reroute.130", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Row Offset", "Reroute.130", "Output"), ("Small Matrix", "Combine Bundle.038", "Bundle"), )),
            "Group.060": ("GeometryNodeGroup", (622.1, -778.11), "Frame.055", (("Big Size", "Reroute.153", "Output"), ("Column Offset", "Reroute.130", "Output"), ("Index U", "Group.075", "Index U"), ("Index V", "Group.075", "Index V"), ("Row Offset", "Reroute.131", "Output"), ("Small Matrix", "Reroute.151", "Output"), )),
            "Group.061": ("GeometryNodeGroup", (745.34, -108.84), "Frame.047", ()),
            "Group.062": ("GeometryNodeGroup", (30.35, -42.81), "Frame.056", ()),
            "Group.063": ("GeometryNodeGroup", (298.41, -145.92), "Frame.054", (("U Count", "Separate Bundle.017", "Rows"), ("V Count", "Separate Bundle.017", "Collumns"), )),
            "Group.064": ("GeometryNodeGroup", (64.51, -85.96), "Frame.051", (("U Count", "Reroute.123", "Output"), ("V Count", "Reroute.123", "Output"), )),
            "Group.065": ("GeometryNodeGroup", (199.66, -30.4), "Frame.058", (("Big Matrix", "Combine Bundle.040", "Bundle"), ("Small Matrix", "Combine Bundle.032", "Bundle"), )),
            "Group.066": ("GeometryNodeGroup", (389.71, -30.4), "Frame.058", (("Big Matrix", "Group.065", "Big Matrix"), ("Row Offset", "Reroute.139", "Output"), ("Small Matrix", "Combine Bundle.038", "Bundle"), )),
            "Group.067": ("GeometryNodeGroup", (579.76, -30.4), "Frame.058", (("Big Matrix", "Group.066", "Big Matrix"), ("Row Offset", "Integer Math.040", "Value"), ("Small Matrix", "Combine Bundle.037", "Bundle"), )),
            "Group.068": ("GeometryNodeGroup", (939.59, -334.17), "Frame.060", ()),
            "Group.069": ("GeometryNodeGroup", (200.38, -30.14), "Frame.059", (("Big Matrix", "Combine Bundle.041", "Bundle"), ("Small Matrix", "Combine Bundle.031", "Bundle"), )),
            "Group.070": ("GeometryNodeGroup", (581.86, -30.14), "Frame.059", (("Big Matrix", "Group.071", "Big Matrix"), ("Column Offset", "Integer Math.043", "Value"), ("Small Matrix", "Combine Bundle.039", "Bundle"), )),
            "Group.071": ("GeometryNodeGroup", (391.12, -30.14), "Frame.059", (("Big Matrix", "Group.069", "Big Matrix"), ("Column Offset", "Reroute.140", "Output"), ("Small Matrix", "Combine Bundle.038", "Bundle"), )),
            "Group.072": ("GeometryNodeGroup", (60.51, -36.25), "Frame.040", (("U Count", "Reroute.146", "Output"), ("V Count", "Reroute.146", "Output"), )),
            "Group.073": ("GeometryNodeGroup", (255.01, -196.63), "Frame.048", (("Index", "Group.074", "Index"), ("U Count", "Reroute.117", "Output"), ("V Count", "Reroute.117", "Output"), )),
            "Group.074": ("GeometryNodeGroup", (95.31, -200.89), "Frame.048", (("U Count", "Reroute.117", "Output"), )),
            "Group.075": ("GeometryNodeGroup", (92.36, -497.0), "Frame.055", (("U Count", "Reroute.120", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (8183.08, 330.49), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1742.13, -425.62), "Frame.055", (("0", "Group.046", "What"), ("1", "Group.056", "What"), ("2", "Group.047", "What"), ("3", "Group.057", "What"), ("4", "Group.059", "What"), ("5", "Group.058", "What"), ("6", "Group.052", "What"), ("7", "Group.060", "What"), ("8", "Group.053", "What"), ("Index", "Switch.016", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (214.96, -84.17), "Frame.007", ()),
            "Index.003": ("GeometryNodeInputIndex", (2236.51, -967.83), "Frame.004", ()),
            "Index.004": ("GeometryNodeInputIndex", (69.27, -131.46), "Frame.013", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.02, -334.2), "Frame.014", ()),
            "Index.006": ("GeometryNodeInputIndex", (69.27, -131.46), "Frame.041", ()),
            "Index.007": ("GeometryNodeInputIndex", (30.38, -334.2), "Frame.042", ()),
            "Index.008": ("GeometryNodeInputIndex", (357.31, -172.27), "Frame.001", ()),
            "Index.011": ("GeometryNodeInputIndex", (185.42, -174.94), "Frame.023", ()),
            "Index.012": ("GeometryNodeInputIndex", (190.6, -178.52), "Frame.024", ()),
            "Index.013": ("GeometryNodeInputIndex", (185.79, -174.98), "Frame.049", ()),
            "Index.014": ("GeometryNodeInputIndex", (190.43, -178.56), "Frame.050", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-2861.59, 1084.61), None, (("Value", "Group Input", "Size"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (350.61, -382.92), "Frame", (("Value", "Integer Math.002", "Value"), ("Value#1", "Group.003", "Index U"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (348.52, -348.36), "Frame", (("Value", "Reroute.017", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (489.05, -230.51), "Frame", (("Value", "Reroute.017", "Output"), ("Value#1", "Reroute.023", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (380.65, -370.37), "Frame.014", (("Value", "Group.015", "Value"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (656.11, -216.08), "Frame", (("Value", "Group.011", "Value"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (371.39, -410.61), "Frame.014", (("Value", "Reroute.048", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (381.01, -370.37), "Frame.042", (("Value", "Group.021", "Value"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (371.75, -410.61), "Frame.042", (("Value", "Reroute.111", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (162.72, -196.48), "Frame.005", (("Value", "Reroute.020", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (342.69, -39.95), "Frame.005", (("Value", "Integer Math.009", "Value"), ("Value#1", "Group.007", "Index V"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (339.43, -176.92), "Frame.005", (("Value", "Integer Math.009", "Value"), ("Value#1", "Group.007", "Index U"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (209.78, -146.51), "Frame.007", (("Value", "Reroute.003", "Output"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (79.62, -193.39), "Frame.006", (("Value", "Group.007", "Index U"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (554.33, -98.59), "Frame.005", (("Value", "Integer Math.010", "Value"), ("Value#1", "Reroute.020", "Output"), ("Value#2", "Integer Math.011", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (424.83, -135.86), "Frame.006", (("Value", "Group.007", "Index V"), ("Value#1", "Reroute.020", "Output"), ("Value#2", "Integer Math.017", "Value"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (79.78, -159.53), "Frame.006", (("Value", "Reroute.018", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (249.74, -177.55), "Frame.006", (("Value", "Integer Math.016", "Value"), ("Value#1", "Integer Math.013", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (431.52, -121.47), "Frame.007", (("Value", "Index.002", "Index"), ("Value#1", "Integer Math.012", "Value"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (433.63, -160.45), "Frame.007", (("Value", "Integer Math.018", "Value"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (253.13, -86.25), "Frame.006", (("Value", "Reroute.030", "Output"), ("Value#1", "Integer Math.019", "Value"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (429.76, -86.72), "Frame.006", (("Value", "Reroute.033", "Output"), ("Value#1", "Integer Math.020", "Value"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (589.2, -83.38), "Frame.006", (("Value", "Integer Math.015", "Value"), ("Value#1", "Integer Math.021", "Value"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (30.13, -146.95), "Frame.001", (("Value#1", "Integer Math.019", "Value"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (205.97, -143.57), "Frame.001", (("Value", "Integer Math.023", "Value"), ("Value#1", "Reroute.030", "Output"), )),
            "Integer Math.025": ("FunctionNodeIntegerMath", (368.32, -112.62), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Integer Math.024", "Value"), )),
            "Integer Math.026": ("FunctionNodeIntegerMath", (526.73, -36.09), "Frame.001", (("Value", "Index.008", "Index"), ("Value#1", "Integer Math.025", "Value"), )),
            "Integer Math.027": ("FunctionNodeIntegerMath", (-2861.59, 1052.82), None, (("Value", "Group Input", "Size"), )),
            "Integer Math.028": ("FunctionNodeIntegerMath", (384.4, -216.72), "Frame.031", (("Value", "Reroute.027", "Output"), )),
            "Integer Math.029": ("FunctionNodeIntegerMath", (-2601.18, 1143.91), None, (("Value", "Reroute.006", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.030": ("FunctionNodeIntegerMath", (-2861.59, 1022.04), None, (("Value", "Reroute.011", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Integer Math.031": ("FunctionNodeIntegerMath", (404.98, -215.98), "Frame.032", (("Value", "Reroute.051", "Output"), )),
            "Integer Math.032": ("FunctionNodeIntegerMath", (302.9, -177.43), "Frame.023", (("Value", "Integer Math.033", "Value"), ("Value#1", "Index.011", "Index"), )),
            "Integer Math.033": ("FunctionNodeIntegerMath", (306.15, -136.26), "Frame.023", (("Value", "Reroute.066", "Output"), )),
            "Integer Math.034": ("FunctionNodeIntegerMath", (308.08, -181.02), "Frame.024", (("Value", "Integer Math.035", "Value"), ("Value#1", "Index.012", "Index"), )),
            "Integer Math.035": ("FunctionNodeIntegerMath", (311.32, -139.85), "Frame.024", (("Value", "Reroute.072", "Output"), )),
            "Integer Math.036": ("FunctionNodeIntegerMath", (303.26, -177.47), "Frame.049", (("Value", "Integer Math.037", "Value"), ("Value#1", "Index.013", "Index"), )),
            "Integer Math.037": ("FunctionNodeIntegerMath", (306.51, -136.3), "Frame.049", (("Value", "Reroute.114", "Output"), )),
            "Integer Math.038": ("FunctionNodeIntegerMath", (307.91, -181.05), "Frame.050", (("Value", "Integer Math.039", "Value"), ("Value#1", "Index.014", "Index"), )),
            "Integer Math.039": ("FunctionNodeIntegerMath", (311.16, -139.89), "Frame.050", (("Value", "Reroute.138", "Output"), )),
            "Integer Math.040": ("FunctionNodeIntegerMath", (384.23, -216.76), "Frame.058", (("Value", "Reroute.139", "Output"), )),
            "Integer Math.041": ("FunctionNodeIntegerMath", (81.59, -437.3), "Frame.021", (("Value", "Reroute.110", "Output"), )),
            "Integer Math.042": ("FunctionNodeIntegerMath", (81.59, -675.77), "Frame.055", (("Value", "Reroute.126", "Output"), )),
            "Integer Math.043": ("FunctionNodeIntegerMath", (404.81, -216.02), "Frame.059", (("Value", "Reroute.140", "Output"), )),
            "Math": ("ShaderNodeMath", (30.31, -98.96), "Frame.009", (("Value", "Reroute.022", "Output"), ("Value#1", "Get List Item.005", "Value"), )),
            "Math.001": ("ShaderNodeMath", (53.13, -69.45), "Frame.016", (("Value", "Get List Item.006", "Value"), ("Value#1", "Get List Item.008", "Value"), )),
            "Math.002": ("ShaderNodeMath", (598.21, -219.09), "Frame.016", (("Value", "Field to List", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (427.01, -227.55), "Frame.016", (("Value", "Separate Bundle", "Values"), ("Value#1", "Separate Bundle", "Values"), )),
            "Math.004": ("ShaderNodeMath", (30.34, -36.61), "Frame.017", (("Value", "Get List Item.006", "Value"), ("Value#1", "Get List Item.008", "Value"), )),
            "Math.005": ("ShaderNodeMath", (30.12, -40.1), "Frame.018", (("Value", "Reroute.095", "Output"), ("Value#1", "Reroute.094", "Output"), )),
            "Math.006": ("ShaderNodeMath", (201.76, -39.62), "Frame.018", (("Value", "Math.005", "Value"), )),
            "Math.007": ("ShaderNodeMath", (30.02, -36.59), "Frame.019", (("Value", "Reroute.095", "Output"), ("Value#1", "Reroute.094", "Output"), )),
            "Math.008": ("ShaderNodeMath", (201.67, -36.12), "Frame.019", (("Value", "Math.007", "Value"), )),
            "Math.009": ("ShaderNodeMath", (1296.39, -130.03), "Frame.033", (("Value#1", "Math.015", "Value"), )),
            "Math.010": ("ShaderNodeMath", (1189.43, -235.66), "Frame.022", (("Value#1", "Separate Bundle.001", "Values"), )),
            "Math.011": ("ShaderNodeMath", (615.31, -51.72), "Frame.026", (("Value#1", "Math.012", "Value"), )),
            "Math.012": ("ShaderNodeMath", (449.66, -156.7), "Frame.026", (("Value", "Separate Bundle.004", "Values"), ("Value#1", "Separate Bundle.004", "Values"), )),
            "Math.013": ("ShaderNodeMath", (965.63, -215.65), "Frame.020", (("Value#1", "Separate Bundle.002", "Values"), )),
            "Math.014": ("ShaderNodeMath", (556.93, -106.62), "Frame.003", (("Value", "Field to List.001", "Value"), ("Value#1", "Field to List.001", "Value.001"), )),
            "Math.015": ("ShaderNodeMath", (1132.92, -127.53), "Frame.033", (("Value#1", "Math.011", "Value"), )),
            "Math.016": ("ShaderNodeMath", (1647.82, -330.36), "Frame.033", (("Value", "Math.017", "Value"), ("Value#1", "Separate Bundle.007", "Values"), )),
            "Math.017": ("ShaderNodeMath", (1479.7, -282.8), "Frame.033", (("Value", "Math.009", "Value"), ("Value#1", "Separate Bundle.008", "Values"), )),
            "Math.018": ("ShaderNodeMath", (718.8, -82.71), "Frame.002", (("Value", "Field to List.001", "Value"), ("Value#1", "Field to List.001", "Value.001"), )),
            "Math.019": ("ShaderNodeMath", (1168.71, -30.17), "Frame.003", (("Value", "Group.009", "Inverted Matrix"), ("Value#1", "Group.010", "Inverted Matrix"), )),
            "Math.020": ("ShaderNodeMath", (1336.48, -30.86), "Frame.003", (("Value", "Math.019", "Value"), )),
            "Math.021": ("ShaderNodeMath", (211.1, -146.36), "Frame.034", (("Value", "Separate Bundle.010", "Values"), ("Value#1", "Get List Item.005", "Value"), )),
            "Math.022": ("ShaderNodeMath", (1484.12, -30.29), "Frame.002", (("Value", "Math.023", "Value"), )),
            "Math.023": ("ShaderNodeMath", (1314.86, -34.41), "Frame.002", (("Value", "Group.009", "Inverted Matrix"), ("Value#1", "Group.010", "Inverted Matrix"), )),
            "Math.024": ("ShaderNodeMath", (8005.82, 480.7), None, (("Value", "Separate Bundle.009", "Values"), ("Value#1", "Reroute.078", "Output"), )),
            "Math.025": ("ShaderNodeMath", (8170.25, 485.95), None, (("Value", "Math.024", "Value"), )),
            "Math.026": ("ShaderNodeMath", (30.32, -72.19), "Frame.037", (("Value", "Reroute.022", "Output"), ("Value#1", "Get List Item.010", "Value"), )),
            "Math.027": ("ShaderNodeMath", (597.49, -100.6), "Frame.043", (("Value", "Reroute.142", "Output"), ("Value#1", "Reroute.155", "Output"), )),
            "Math.028": ("ShaderNodeMath", (598.6, -140.36), "Frame.043", (("Value", "Math.027", "Value"), ("Value#1", "Math.029", "Value"), )),
            "Math.029": ("ShaderNodeMath", (427.4, -148.82), "Frame.043", (("Value", "Separate Bundle.011", "Values"), ("Value#1", "Separate Bundle.011", "Values"), )),
            "Math.030": ("ShaderNodeMath", (29.96, -117.13), "Frame.044", (("Value", "Reroute.142", "Output"), ("Value#1", "Reroute.155", "Output"), )),
            "Math.031": ("ShaderNodeMath", (29.98, -40.5), "Frame.045", (("Value", "Reroute.119", "Output"), ("Value#1", "Reroute.118", "Output"), )),
            "Math.032": ("ShaderNodeMath", (201.63, -40.02), "Frame.045", (("Value", "Math.031", "Value"), )),
            "Math.033": ("ShaderNodeMath", (30.14, -36.45), "Frame.046", (("Value", "Reroute.119", "Output"), ("Value#1", "Reroute.118", "Output"), )),
            "Math.034": ("ShaderNodeMath", (201.79, -35.98), "Frame.046", (("Value", "Math.033", "Value"), )),
            "Math.035": ("ShaderNodeMath", (1190.17, -217.17), "Frame.048", (("Value#1", "Separate Bundle.012", "Values"), )),
            "Math.036": ("ShaderNodeMath", (615.67, -51.75), "Frame.056", (("Value#1", "Math.037", "Value"), )),
            "Math.037": ("ShaderNodeMath", (450.02, -156.74), "Frame.056", (("Value", "Separate Bundle.015", "Values"), ("Value#1", "Separate Bundle.015", "Values"), )),
            "Math.038": ("ShaderNodeMath", (965.85, -197.93), "Frame.047", (("Value#1", "Separate Bundle.013", "Values"), )),
            "Math.039": ("ShaderNodeMath", (1296.22, -130.07), "Frame.060", (("Value#1", "Math.040", "Value"), )),
            "Math.040": ("ShaderNodeMath", (1132.75, -127.56), "Frame.060", (("Value#1", "Math.036", "Value"), )),
            "Math.041": ("ShaderNodeMath", (1647.65, -330.39), "Frame.060", (("Value", "Math.042", "Value"), ("Value#1", "Separate Bundle.018", "Values"), )),
            "Math.042": ("ShaderNodeMath", (1479.53, -282.83), "Frame.060", (("Value", "Math.039", "Value"), ("Value#1", "Separate Bundle.019", "Values"), )),
            "Math.043": ("ShaderNodeMath", (210.93, -146.4), "Frame.061", (("Value", "Separate Bundle.020", "Values"), ("Value#1", "Get List Item.010", "Value"), )),
            "Reroute": ("NodeReroute", (35.21, -59.65), "Frame.006", (("Input", "Integer Math.012", "Value"), )),
            "Reroute.001": ("NodeReroute", (289.47, -52.86), "Frame.001", (("Input", "Integer Math.012", "Value"), )),
            "Reroute.002": ("NodeReroute", (1451.58, 1098.96), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.003": ("NodeReroute", (76.02, -1464.72), "Frame.004", (("Input", "Reroute.014", "Output"), )),
            "Reroute.004": ("NodeReroute", (2781.45, -1025.31), "Frame.004", (("Input", "Reroute.031", "Output"), )),
            "Reroute.005": ("NodeReroute", (890.67, -323.26), "Frame.004", (("Input", "Reroute.012", "Output"), )),
            "Reroute.006": ("NodeReroute", (-2629.96, 1133.11), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.007": ("NodeReroute", (-2228.85, 1741.91), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.008": ("NodeReroute", (-2157.09, 1101.56), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.009": ("NodeReroute", (35.21, -591.2), "Frame.004", (("Input", "Reroute.022", "Output"), )),
            "Reroute.010": ("NodeReroute", (-1874.5, 981.13), None, (("Input", "Group Input", "Matrix"), )),
            "Reroute.011": ("NodeReroute", (-2889.24, 1011.31), None, (("Input", "Group Input", "Size"), )),
            "Reroute.012": ("NodeReroute", (104.48, -343.13), "Frame.004", (("Input", "Reroute.007", "Output"), )),
            "Reroute.013": ("NodeReroute", (572.62, -314.82), "Frame", (("Input", "Reroute.017", "Output"), )),
            "Reroute.014": ("NodeReroute", (-1175.71, 1104.88), None, (("Input", "Reroute.040", "Output"), )),
            "Reroute.015": ("NodeReroute", (2199.97, 1129.17), None, (("Input", "Reroute.068", "Output"), )),
            "Reroute.016": ("NodeReroute", (-1252.21, 1128.98), None, (("Input", "Reroute.035", "Output"), )),
            "Reroute.017": ("NodeReroute", (270.04, -293.63), "Frame", (("Input", "Reroute.026", "Output"), )),
            "Reroute.018": ("NodeReroute", (43.33, -149.12), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.019": ("NodeReroute", (-2701.09, 1076.59), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.020": ("NodeReroute", (35.21, -188.81), "Frame.005", (("Input", "Reroute.034", "Output"), )),
            "Reroute.021": ("NodeReroute", (35.21, -186.39), "Frame.008", (("Input", "Reroute.028", "Output"), )),
            "Reroute.022": ("NodeReroute", (-1556.05, 985.79), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.023": ("NodeReroute", (-2033.45, 1043.58), None, (("Input", "Integer Math.027", "Value"), )),
            "Reroute.024": ("NodeReroute", (680.3, -41.06), "Frame.013", (("Input", "Reroute.038", "Output"), )),
            "Reroute.025": ("NodeReroute", (-2910.34, 1103.77), None, (("Input", "Group Input", "Size"), )),
            "Reroute.026": ("NodeReroute", (35.21, -295.02), "Frame", (("Input", "Reroute.006", "Output"), )),
            "Reroute.027": ("NodeReroute", (356.15, -212.28), "Frame.031", (("Input", "Reroute.087", "Output"), )),
            "Reroute.028": ("NodeReroute", (-2188.07, 1076.8), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.029": ("NodeReroute", (5342.92, 962.86), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.030": ("NodeReroute", (177.52, -41.06), "Frame.006", (("Input", "Group.007", "Index V"), )),
            "Reroute.031": ("NodeReroute", (1066.59, 1003.7), None, (("Input", "Reroute.042", "Output"), )),
            "Reroute.032": ("NodeReroute", (228.15, -872.84), "Frame.004", (("Input", "Reroute.016", "Output"), )),
            "Reroute.033": ("NodeReroute", (412.4, -62.43), "Frame.006", (("Input", "Reroute", "Output"), )),
            "Reroute.034": ("NodeReroute", (35.21, -764.39), "Frame.007", (("Input", "Reroute.003", "Output"), )),
            "Reroute.035": ("NodeReroute", (-2418.79, 1127.36), None, (("Input", "Integer Math.029", "Value"), )),
            "Reroute.036": ("NodeReroute", (-462.27, 961.89), None, (("Input", "Group Input", "Already sorted for pivot"), )),
            "Reroute.037": ("NodeReroute", (502.65, 1066.43), None, (("Input", "Reroute.041", "Output"), )),
            "Reroute.038": ("NodeReroute", (35.21, -45.98), "Frame.013", (("Input", "Reroute.074", "Output"), )),
            "Reroute.039": ("NodeReroute", (-1402.11, 1074.54), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.040": ("NodeReroute", (-1395.63, 1099.99), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.041": ("NodeReroute", (-651.42, 1070.95), None, (("Input", "Reroute.039", "Output"), )),
            "Reroute.042": ("NodeReroute", (-2702.32, 1012.19), None, (("Input", "Integer Math.030", "Value"), )),
            "Reroute.043": ("NodeReroute", (65.69, -56.65), "Frame.014", (("Input", "Reroute.074", "Output"), )),
            "Reroute.044": ("NodeReroute", (619.13, -62.04), "Frame.014", (("Input", "Reroute.043", "Output"), )),
            "Reroute.045": ("NodeReroute", (495.49, -243.29), "Frame.014", (("Input", "Switch.003", "Output"), )),
            "Reroute.046": ("NodeReroute", (871.33, 1066.42), None, (("Input", "Reroute.037", "Output"), )),
            "Reroute.047": ("NodeReroute", (898.28, -72.16), "Frame.014", (("Input", "Reroute.044", "Output"), )),
            "Reroute.048": ("NodeReroute", (103.74, -391.32), "Frame.014", (("Input", "Reroute.043", "Output"), )),
            "Reroute.049": ("NodeReroute", (-886.75, 1133.82), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.050": ("NodeReroute", (88.23, -41.06), "Frame.014", (("Input", "Reroute.079", "Output"), )),
            "Reroute.051": ("NodeReroute", (368.61, -198.78), "Frame.032", (("Input", "Reroute.087", "Output"), )),
            "Reroute.052": ("NodeReroute", (3297.33, 1093.43), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.053": ("NodeReroute", (409.02, -41.06), "Frame.025", (("Input", "Reroute.103", "Output"), )),
            "Reroute.054": ("NodeReroute", (35.21, -126.34), "Frame.030", (("Input", "Reroute.052", "Output"), )),
            "Reroute.055": ("NodeReroute", (1790.84, 1063.78), None, (("Input", "Reroute.059", "Output"), )),
            "Reroute.056": ("NodeReroute", (5401.74, 1089.88), None, (("Input", "Reroute.082", "Output"), )),
            "Reroute.057": ("NodeReroute", (1035.04, -973.52), "Frame.035", (("Input", "Group.029", "Big Matrix"), )),
            "Reroute.058": ("NodeReroute", (986.65, -412.92), "Frame.014", (("Input", "Field to List.009", "Value"), )),
            "Reroute.059": ("NodeReroute", (1448.22, 1062.87), None, (("Input", "Reroute.061", "Output"), )),
            "Reroute.060": ("NodeReroute", (5333.3, 946.17), None, (("Input", "Reroute.036", "Output"), )),
            "Reroute.061": ("NodeReroute", (1379.29, 1063.3), None, (("Input", "Reroute.046", "Output"), )),
            "Reroute.062": ("NodeReroute", (988.38, -205.72), "Frame.014", (("Input", "Reroute.047", "Output"), )),
            "Reroute.063": ("NodeReroute", (3603.61, -317.9), "Frame.015", (("Input", "Reroute.059", "Output"), )),
            "Reroute.064": ("NodeReroute", (8508.85, 507.03), None, (("Input", "Reroute.085", "Output"), )),
            "Reroute.065": ("NodeReroute", (35.21, -166.84), "Frame.036", (("Input", "Reroute.028", "Output"), )),
            "Reroute.066": ("NodeReroute", (277.98, -67.51), "Frame.023", (("Input", "Reroute.071", "Output"), )),
            "Reroute.067": ("NodeReroute", (911.9, -245.38), "Frame.014", (("Input", "Field to List.008", "Value"), )),
            "Reroute.068": ("NodeReroute", (387.99, 1131.41), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.069": ("NodeReroute", (35.21, -45.98), "Frame.041", (("Input", "Reroute.144", "Output"), )),
            "Reroute.070": ("NodeReroute", (258.13, -453.43), "Frame.021", (("Input", "Integer Math.041", "Value"), )),
            "Reroute.071": ("NodeReroute", (3354.91, 1063.78), None, (("Input", "Reroute.093", "Output"), )),
            "Reroute.072": ("NodeReroute", (296.53, -114.23), "Frame.024", (("Input", "Separate Bundle.005", "Collumns"), )),
            "Reroute.073": ("NodeReroute", (246.2, -54.92), "Frame.024", (("Input", "Reroute.066", "Output"), )),
            "Reroute.074": ("NodeReroute", (882.63, -666.42), "Frame.015", (("Input", "Reroute.039", "Output"), )),
            "Reroute.075": ("NodeReroute", (4707.67, 1063.78), None, (("Input", "Reroute.071", "Output"), )),
            "Reroute.076": ("NodeReroute", (255.84, -428.67), "Frame.021", (("Input", "Reroute.110", "Output"), )),
            "Reroute.077": ("NodeReroute", (502.07, -425.8), "Frame.021", (("Input", "Reroute.076", "Output"), )),
            "Reroute.078": ("NodeReroute", (7981.97, 904.15), None, (("Input", "Group.004", "Inverted Matrix"), )),
            "Reroute.079": ("NodeReroute", (900.98, -653.07), "Frame.015", (("Input", "Reroute.040", "Output"), )),
            "Reroute.080": ("NodeReroute", (35.21, -126.25), "Frame.012", (("Input", "Reroute.041", "Output"), )),
            "Reroute.081": ("NodeReroute", (729.3, -445.84), "Frame.021", (("Input", "Reroute.070", "Output"), )),
            "Reroute.082": ("NodeReroute", (4650.86, 1089.19), None, (("Input", "Reroute.052", "Output"), )),
            "Reroute.083": ("NodeReroute", (722.44, -422.1), "Frame.021", (("Input", "Reroute.077", "Output"), )),
            "Reroute.084": ("NodeReroute", (830.92, -161.16), "Frame.002", (("Input", "Reroute.036", "Output"), )),
            "Reroute.085": ("NodeReroute", (7126.08, 1071.58), None, (("Input", "Reroute.056", "Output"), )),
            "Reroute.086": ("NodeReroute", (6920.22, -74.56), "Frame.015", (("Input", "Reroute.082", "Output"), )),
            "Reroute.087": ("NodeReroute", (6946.42, -56.48), "Frame.015", (("Input", "Reroute.075", "Output"), )),
            "Reroute.088": ("NodeReroute", (748.91, -121.54), "Frame.022", (("Input", "Reroute.091", "Output"), )),
            "Reroute.089": ("NodeReroute", (5741.03, -1416.56), "Frame.015", (("Input", "Combine Bundle.007", "Bundle"), )),
            "Reroute.090": ("NodeReroute", (3724.72, -1018.41), "Frame.015", (("Input", "Reroute.063", "Output"), )),
            "Reroute.091": ("NodeReroute", (528.34, -112.87), "Frame.020", (("Input", "Reroute.093", "Output"), )),
            "Reroute.092": ("NodeReroute", (6742.1, -747.72), "Frame.015", (("Input", "Combine Bundle.012", "Bundle"), )),
            "Reroute.093": ("NodeReroute", (2668.38, 1063.78), None, (("Input", "Reroute.055", "Output"), )),
            "Reroute.094": ("NodeReroute", (3598.77, -1485.28), "Frame.015", (("Input", "Group.017", "Inverted Matrix"), )),
            "Reroute.095": ("NodeReroute", (3601.49, -1454.33), "Frame.015", (("Input", "Group.016", "Inverted Matrix"), )),
            "Reroute.096": ("NodeReroute", (680.3, -41.06), "Frame.041", (("Input", "Reroute.069", "Output"), )),
            "Reroute.097": ("NodeReroute", (66.05, -56.65), "Frame.042", (("Input", "Reroute.144", "Output"), )),
            "Reroute.098": ("NodeReroute", (280.98, -41.06), "Frame.020", (("Input", "Reroute.015", "Output"), )),
            "Reroute.099": ("NodeReroute", (619.49, -62.04), "Frame.042", (("Input", "Reroute.097", "Output"), )),
            "Reroute.100": ("NodeReroute", (495.85, -243.29), "Frame.042", (("Input", "Switch.006", "Output"), )),
            "Reroute.101": ("NodeReroute", (358.31, -128.66), "Frame.018", (("Input", "Reroute.055", "Output"), )),
            "Reroute.102": ("NodeReroute", (898.64, -72.16), "Frame.042", (("Input", "Reroute.099", "Output"), )),
            "Reroute.103": ("NodeReroute", (137.19, -43.18), "Frame.025", (("Input", "Reroute.157", "Output"), )),
            "Reroute.104": ("NodeReroute", (4318.73, -892.77), "Frame.015", (("Input", "Reroute.098", "Output"), )),
            "Reroute.105": ("NodeReroute", (543.3, -238.06), "Frame.025", (("Input", "Reroute.106", "Output"), )),
            "Reroute.106": ("NodeReroute", (35.21, -241.37), "Frame.025", (("Input", "Reroute.101", "Output"), )),
            "Reroute.107": ("NodeReroute", (672.51, -312.65), "Frame.028", (("Input", "Math.008", "Value"), )),
            "Reroute.108": ("NodeReroute", (546.97, -171.73), "Frame.027", (("Input", "Reroute.109", "Output"), )),
            "Reroute.109": ("NodeReroute", (35.21, -175.04), "Frame.027", (("Input", "Reroute.106", "Output"), )),
            "Reroute.110": ("NodeReroute", (35.21, -420.9), "Frame.021", (("Input", "Reroute.073", "Output"), )),
            "Reroute.111": ("NodeReroute", (104.1, -391.32), "Frame.042", (("Input", "Reroute.097", "Output"), )),
            "Reroute.112": ("NodeReroute", (88.59, -41.06), "Frame.042", (("Input", "Reroute.145", "Output"), )),
            "Reroute.113": ("NodeReroute", (3835.39, -420.04), "Frame.063", (("Input", "Reroute.090", "Output"), )),
            "Reroute.114": ("NodeReroute", (278.34, -67.54), "Frame.049", (("Input", "Reroute.071", "Output"), )),
            "Reroute.115": ("NodeReroute", (246.03, -54.95), "Frame.050", (("Input", "Reroute.114", "Output"), )),
            "Reroute.116": ("NodeReroute", (749.65, -103.05), "Frame.048", (("Input", "Reroute.135", "Output"), )),
            "Reroute.117": ("NodeReroute", (35.21, -184.87), "Frame.048", (("Input", "Reroute.113", "Output"), )),
            "Reroute.118": ("NodeReroute", (3592.03, -1463.51), "Frame.063", (("Input", "Group.024", "Inverted Matrix"), )),
            "Reroute.119": ("NodeReroute", (3608.23, -1437.0), "Frame.063", (("Input", "Group.022", "Inverted Matrix"), )),
            "Reroute.120": ("NodeReroute", (271.22, -103.19), "Frame.055", (("Input", "Reroute.052", "Output"), )),
            "Reroute.121": ("NodeReroute", (358.17, -129.05), "Frame.045", (("Input", "Reroute.055", "Output"), )),
            "Reroute.122": ("NodeReroute", (543.3, -238.06), "Frame.051", (("Input", "Reroute.123", "Output"), )),
            "Reroute.123": ("NodeReroute", (35.21, -241.37), "Frame.051", (("Input", "Reroute.121", "Output"), )),
            "Reroute.124": ("NodeReroute", (546.97, -171.77), "Frame.052", (("Input", "Reroute.125", "Output"), )),
            "Reroute.125": ("NodeReroute", (35.21, -175.08), "Frame.052", (("Input", "Reroute.123", "Output"), )),
            "Reroute.126": ("NodeReroute", (35.21, -659.37), "Frame.055", (("Input", "Reroute.115", "Output"), )),
            "Reroute.127": ("NodeReroute", (409.02, -41.06), "Frame.051", (("Input", "Reroute.137", "Output"), )),
            "Reroute.128": ("NodeReroute", (668.64, -312.65), "Frame.053", (("Input", "Math.034", "Value"), )),
            "Reroute.129": ("NodeReroute", (988.74, -205.72), "Frame.042", (("Input", "Reroute.102", "Output"), )),
            "Reroute.130": ("NodeReroute", (692.6, -751.42), "Frame.055", (("Input", "Reroute.133", "Output"), )),
            "Reroute.131": ("NodeReroute", (258.13, -691.9), "Frame.055", (("Input", "Integer Math.042", "Value"), )),
            "Reroute.132": ("NodeReroute", (895.6, -758.09), "Frame.055", (("Input", "Reroute.131", "Output"), )),
            "Reroute.133": ("NodeReroute", (255.84, -667.14), "Frame.055", (("Input", "Reroute.126", "Output"), )),
            "Reroute.134": ("NodeReroute", (895.6, -738.08), "Frame.055", (("Input", "Reroute.130", "Output"), )),
            "Reroute.135": ("NodeReroute", (528.56, -95.15), "Frame.047", (("Input", "Reroute.093", "Output"), )),
            "Reroute.136": ("NodeReroute", (575.76, -127.48), "Frame.048", (("Input", "Reroute.154", "Output"), )),
            "Reroute.137": ("NodeReroute", (4576.6, -1326.5), "Frame.063", (("Input", "Reroute.136", "Output"), )),
            "Reroute.138": ("NodeReroute", (296.36, -114.26), "Frame.050", (("Input", "Separate Bundle.016", "Collumns"), )),
            "Reroute.139": ("NodeReroute", (355.98, -212.32), "Frame.058", (("Input", "Reroute.148", "Output"), )),
            "Reroute.140": ("NodeReroute", (368.44, -198.82), "Frame.059", (("Input", "Reroute.148", "Output"), )),
            "Reroute.141": ("NodeReroute", (1034.87, -973.56), "Frame.062", (("Input", "Combine Bundle.044", "Bundle"), )),
            "Reroute.142": ("NodeReroute", (2311.54, -365.58), "Frame.063", (("Input", "Field to List.031", "Value"), )),
            "Reroute.143": ("NodeReroute", (1382.91, -57.54), "Frame.063", (("Input", "Reroute.049", "Output"), )),
            "Reroute.144": ("NodeReroute", (882.63, -646.87), "Frame.063", (("Input", "Reroute.039", "Output"), )),
            "Reroute.145": ("NodeReroute", (900.98, -633.52), "Frame.063", (("Input", "Reroute.040", "Output"), )),
            "Reroute.146": ("NodeReroute", (35.21, -126.29), "Frame.040", (("Input", "Reroute.041", "Output"), )),
            "Reroute.147": ("NodeReroute", (6920.22, -55.01), "Frame.063", (("Input", "Reroute.082", "Output"), )),
            "Reroute.148": ("NodeReroute", (6946.42, -36.93), "Frame.063", (("Input", "Reroute.075", "Output"), )),
            "Reroute.149": ("NodeReroute", (5992.08, -1419.23), "Frame.063", (("Input", "Combine Bundle.027", "Bundle"), )),
            "Reroute.150": ("NodeReroute", (6705.35, -734.66), "Frame.063", (("Input", "Combine Bundle.032", "Bundle"), )),
            "Reroute.151": ("NodeReroute", (37.64, -792.07), "Frame.055", (("Input", "Combine Bundle.037", "Bundle"), )),
            "Reroute.152": ("NodeReroute", (1987.74, -118.88), "Frame.055", (("Input", "Reroute.120", "Output"), )),
            "Reroute.153": ("NodeReroute", (6678.63, -1821.72), "Frame.063", (("Input", "Reroute.120", "Output"), )),
            "Reroute.154": ("NodeReroute", (227.43, -41.06), "Frame.047", (("Input", "Reroute.103", "Output"), )),
            "Reroute.155": ("NodeReroute", (2296.3, -550.71), "Frame.063", (("Input", "Field to List.032", "Value"), )),
            "Reroute.156": ("NodeReroute", (1536.35, -88.05), "Frame.063", (("Input", "Reroute.143", "Output"), )),
            "Reroute.157": ("NodeReroute", (4348.08, -1318.54), "Frame.015", (("Input", "Reroute.104", "Output"), )),
            "Reroute.158": ("NodeReroute", (35.21, -265.68), "Frame.022", (("Input", "Reroute.090", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (257.32, -132.4), "Frame.016", ()),
            "Separate Bundle.001": ("NodeSeparateBundle", (1187.09, -164.85), "Frame.022", ()),
            "Separate Bundle.002": ("NodeSeparateBundle", (965.43, -161.03), "Frame.020", ()),
            "Separate Bundle.003": ("NodeSeparateBundle", (30.0, -56.17), "Frame.023", (("Bundle", "Combine Bundle.018", "Bundle"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (277.99, -71.41), "Frame.026", ()),
            "Separate Bundle.005": ("NodeSeparateBundle", (30.17, -59.36), "Frame.024", (("Bundle", "Combine Bundle.020", "Bundle"), )),
            "Separate Bundle.006": ("NodeSeparateBundle", (30.01, -52.68), "Frame.029", (("Bundle", "Combine Bundle.007", "Bundle"), )),
            "Separate Bundle.007": ("NodeSeparateBundle", (1185.35, -494.85), "Frame.033", (("Bundle", "Reroute.057", "Output"), )),
            "Separate Bundle.008": ("NodeSeparateBundle", (1193.25, -315.4), "Frame.033", ()),
            "Separate Bundle.009": ("NodeSeparateBundle", (7768.61, 522.42), None, (("Bundle", "Switch.017", "Output"), )),
            "Separate Bundle.010": ("NodeSeparateBundle", (30.35, -51.8), "Frame.034", (("Bundle", "Reroute.057", "Output"), )),
            "Separate Bundle.011": ("NodeSeparateBundle", (257.71, -53.66), "Frame.043", ()),
            "Separate Bundle.012": ("NodeSeparateBundle", (1187.83, -146.36), "Frame.048", ()),
            "Separate Bundle.013": ("NodeSeparateBundle", (965.64, -143.31), "Frame.047", ()),
            "Separate Bundle.014": ("NodeSeparateBundle", (30.36, -56.21), "Frame.049", (("Bundle", "Combine Bundle.037", "Bundle"), )),
            "Separate Bundle.015": ("NodeSeparateBundle", (278.35, -71.45), "Frame.056", ()),
            "Separate Bundle.016": ("NodeSeparateBundle", (30.0, -59.4), "Frame.050", (("Bundle", "Combine Bundle.039", "Bundle"), )),
            "Separate Bundle.017": ("NodeSeparateBundle", (30.37, -52.71), "Frame.054", (("Bundle", "Combine Bundle.027", "Bundle"), )),
            "Separate Bundle.018": ("NodeSeparateBundle", (1185.19, -494.89), "Frame.060", (("Bundle", "Reroute.141", "Output"), )),
            "Separate Bundle.019": ("NodeSeparateBundle", (1193.08, -315.44), "Frame.060", ()),
            "Separate Bundle.020": ("NodeSeparateBundle", (30.18, -51.83), "Frame.061", (("Bundle", "Reroute.141", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (8308.37, 1099.64), None, (("False", "Field to List.004", "Input"), ("Switch", "Reroute.023", "Output"), ("True", "Switch.005", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (2432.29, -328.98), "Frame.004", (("False", "Get List Item", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Get List Item.001", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (2479.49, -890.74), "Frame.004", (("False", "Index.003", "Index"), ("Switch", "Compare.003", "Result"), ("True", "Integer Math.014", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (317.43, -36.06), "Frame.009", (("False", "Math", "Value"), ("Switch", "Compare", "Result"), ("True", "Reroute.022", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (2257.58, -663.09), "Frame.035", (("False", "Combine Bundle.023", "Bundle"), ("Switch", "Compare", "Result"), ("True", "Combine Bundle.022", "Bundle"), )),
            "Switch.005": ("GeometryNodeSwitch", (8133.22, 973.48), None, (("False", "Reroute.078", "Output"), ("True", "Separate Bundle.009", "Values"), )),
            "Switch.006": ("GeometryNodeSwitch", (272.79, -36.09), "Frame.037", (("False", "Math.026", "Value"), ("Switch", "Compare.001", "Result"), ("True", "Reroute.022", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (2257.41, -663.13), "Frame.062", (("False", "Combine Bundle.043", "Bundle"), ("Switch", "Compare.001", "Result"), ("True", "Combine Bundle.042", "Bundle"), )),
            "Switch.008": ("GeometryNodeSwitch", (34.06, -29.94), "Frame.064", (("Switch", "Group.046", "Where"), )),
            "Switch.009": ("GeometryNodeSwitch", (191.28, -34.4), "Frame.064", (("False", "Switch.008", "Output"), ("Switch", "Group.056", "Where"), )),
            "Switch.010": ("GeometryNodeSwitch", (353.59, -37.22), "Frame.064", (("False", "Switch.009", "Output"), ("Switch", "Group.047", "Where"), )),
            "Switch.011": ("GeometryNodeSwitch", (30.4, -193.19), "Frame.064", (("False", "Switch.010", "Output"), ("Switch", "Group.057", "Where"), )),
            "Switch.012": ("GeometryNodeSwitch", (187.62, -197.66), "Frame.064", (("False", "Switch.011", "Output"), ("Switch", "Group.059", "Where"), )),
            "Switch.013": ("GeometryNodeSwitch", (349.93, -200.47), "Frame.064", (("False", "Switch.012", "Output"), ("Switch", "Group.058", "Where"), )),
            "Switch.014": ("GeometryNodeSwitch", (33.33, -350.59), "Frame.064", (("False", "Switch.013", "Output"), ("Switch", "Group.052", "Where"), )),
            "Switch.015": ("GeometryNodeSwitch", (190.55, -355.06), "Frame.064", (("False", "Switch.014", "Output"), ("Switch", "Group.060", "Where"), )),
            "Switch.016": ("GeometryNodeSwitch", (352.85, -357.87), "Frame.064", (("False", "Switch.015", "Output"), ("Switch", "Group.053", "Where"), )),
            "Switch.017": ("GeometryNodeSwitch", (7710.04, 197.85), None, (("False", "Switch.004", "Output"), ("True", "Switch.007", "Output"), )),
        }