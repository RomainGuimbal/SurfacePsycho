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