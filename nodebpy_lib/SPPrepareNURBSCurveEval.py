from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPVirtualCPCount import SPVirtualCPCount
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPPrepareNURBSCurveEval(CustomGeometryGroup):
    _name = "SP - Prepare NURBS Curve Eval"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_prepare_nurbs_curve_eval", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom", description="Geometry to get the domain sizes of. Only the root geometry is considered, not nested instances")
        resolution = tree.inputs.integer("Resolution", 0)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t = tree.inputs.float("Custom t", 0.0)
        min_parameter = tree.inputs.float("Min Parameter", 0.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0)
        switch = tree.inputs.boolean("Switch", False)
        virtual_cp_count = tree.outputs.integer("Virtual CP Count")
        cp_index = tree.outputs.integer("CP index")
        t_index = tree.outputs.integer("t index", description="Row of vertex (0,0,0,1,1,1...)")
        parametric_space_support = tree.outputs.geometry("Parametric space support")
        t_count = tree.outputs.integer("t count")
        t = tree.outputs.float("t")

        domain_size = g.DomainSize(control_geom).props(label="P count", width=125.65, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_virtual_cp_count = SPVirtualCPCount(**{"CP Count": domain_size.o.point_count}, Degree=degree, Clamped=clamped, Cyclic=cyclic).props(width=201.11)
        reroute = g.Reroute(input=cyclic).props(width=19.0)
        with g.Frame("t count"):
            reroute_1 = g.Reroute(input=use_custom_t).props(width=19.0)
            boolean_math = ((~reroute.o.output).props(width=100.0, hide=True) | reroute_1).props(width=100.0, hide=True)
            reroute_2 = g.Reroute(input=resolution).props(width=19.0)
            integer_math = g.IntegerMath(value=boolean_math, value_001=reroute_2).props(width=102.15, hide=True)
        with g.Frame("Line"):
            mesh_circle = g.MeshCircle(integer_math).props(hide=True)
            mesh_line = g.MeshLine(integer_math).props(hide=True)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": sp_virtual_cp_count}).props(width=160.0)
        (
            (g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="CP index", width=19.0).o.output % domain_size.o.point_count).props(hide=True)
            >> cp_index
        )
        (
            g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="t index", width=19.0)
            >> t_index
        )
        switch_1 = reroute.o.output.switch.geometry(mesh_line, mesh_circle)
        with g.Frame("t"):
            reroute_3 = g.Reroute(input=custom_t).props(width=19.0)
            reroute_4 = g.Reroute(input=max_parameter).props(width=19.0)
            reroute_5 = g.Reroute(input=min_parameter).props(width=19.0)
            map_range = g.MapRange.float(g.Index(), from_max=reroute_2, to_min=min_parameter, to_max=max_parameter, clamp=False)
            switch_2 = reroute_1.o.output.switch.float(map_range.o.result, reroute_3.o.output.clamp(reroute_5, reroute_4)).props(hide=True)
            switch_3 = switch.switch.float(switch_2, reroute_3.o.output.map_range(to_min=reroute_5, to_max=reroute_4, clamp=False))
            sample_index = g.SampleIndex.point.float(switch_1, switch_3, g.Index())

        sp_virtual_cp_count >> virtual_cp_count
        switch_1 >> parametric_space_support
        integer_math >> t_count
        sample_index >> t