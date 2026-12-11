from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRaiseDegreeBezierPatchIntern import SPRaiseDegreeBezierPatchIntern


class SPBezierPatchPartialDerivativeCP(CustomGeometryGroup):
    _name = "SP - Bezier Patch Partial Derivative CP"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_bezier_patch_partial_derivative_cp", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True, default_input="POSITION")
        geometry = tree.outputs.geometry("Geometry")
        partial_derivative_u_cp = tree.outputs.vector("Partial Derivative U CP")
        geometry_1 = tree.outputs.geometry("Geometry")
        partial_derivative_v_cp = tree.outputs.vector("Partial Derivative V CP")

        index = g.Index()
        position_1 = g.Position()
        reroute = g.Reroute(input=v_count).props(label="V Count", width=19.0)
        reroute_1 = g.Reroute(input=u_count).props(label="U count", width=19.0)
        reroute_2 = g.Reroute(input=position).props(width=19.0)
        _reroute_3 = g.Reroute().props(label="I don't know why but this isn't the same", width=19.0)
        reroute_4 = g.Reroute(input=control_geom).props(width=19.0)
        with g.Frame():
            _reroute_5 = g.Reroute().props(label="TODO Make elevation optionnal", width=19.0)
            reroute_6 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_7 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame("Partial Derivative V"):
                reroute_8 = g.Reroute(input=(reroute_6.o.output - 1).props(label="Degree")).props(label="V Degree", width=19.0)
                vector_math = (g.Position().o.position.point.at((g.Index().o.index + reroute_7).props(hide=True)) - reroute_2).props(label="P_i+1 - P_i")
                vector_math_1 = (vector_math * reroute_8).props(label="*n")
            reroute_9 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            grid = g.Grid(vertices_x=g.Reroute(input=reroute_10.o.output).props(width=19.0), vertices_y=g.Reroute(input=reroute_9.o.output).props(width=19.0))
            sp_raise_degree_bezier_patch_intern = SPRaiseDegreeBezierPatchIntern(Geometry=grid, **{"U Count": reroute_9, "V Count": reroute_10, "U|V": True}, Position=g.SampleIndex.point.vector(reroute_4, vector_math_1, g.Index()).props(hide=True)).props(width=274.49)
        with g.Frame():
            reroute_11 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame("Partial Derivative U"):
                index_1 = g.Index()
                reroute_13 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                reroute_14 = g.Reroute(input=(reroute_12.o.output - 1).props(label="Degree")).props(label="U Degree", width=19.0)
                integer_math = (index_1.o.index + (index_1.o.index // reroute_14).props(hide=True)).props(hide=True)
                reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
                vector_math_2 = (reroute_13.o.output.point.at((integer_math + 1).props(hide=True)) - reroute_13.o.output.point.at(integer_math)).props(label="P_i+1 - P_i")
                vector_math_3 = (vector_math_2 * reroute_15).props(label="*n")
            reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            grid_1 = g.Grid(vertices_x=g.Reroute(input=reroute_11.o.output).props(width=19.0), vertices_y=g.Reroute(input=reroute_16.o.output).props(width=19.0))
            sp_raise_degree_bezier_patch_intern_1 = SPRaiseDegreeBezierPatchIntern(Geometry=grid_1, **{"U Count": reroute_16, "V Count": reroute_11}, Position=g.SampleIndex.point.vector(reroute_4, vector_math_3, g.Index()).props(hide=True)).props(width=274.49)
        with g.Frame():
            _warning = g.Warning.warning(g.SampleIndex.point.boolean(reroute_4, g.NamedAttribute.float("Weight").o.exists), "Weights NOT supported for Bezier patch exact normals").props(width=310.84)
        _reroute_17 = g.Reroute().props(label="as same length geom", width=19.0)
        reroute_18 = g.Reroute(input=sp_raise_degree_bezier_patch_intern.o.geometry).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute_18, position_1, index)
        sample_index_1 = g.SampleIndex.point.vector(sp_raise_degree_bezier_patch_intern_1, position_1, index)

        sp_raise_degree_bezier_patch_intern_1 >> geometry
        sample_index_1 >> partial_derivative_u_cp
        reroute_18 >> geometry_1
        sample_index >> partial_derivative_v_cp