from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPRaiseDegreeBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Raise Degree Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_raise_degree_bezier_patch_intern_", "show_modifier_manage_panel": False, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        u_count = tree.inputs.integer("U Count", 0, min_value=0)
        v_count = tree.inputs.integer("V Count", 0, min_value=0)
        u_v = tree.inputs.boolean("U|V", False)
        iterations = tree.inputs.integer("Iterations", 1, min_value=0, max_value=6, structure_type="SINGLE", force_non_field=True)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True, subtype="TRANSLATION", default_input="POSITION")
        geometry_1 = tree.outputs.geometry("Geometry")
        u_count_1 = tree.outputs.integer("U Count", min_value=0)
        v_count_1 = tree.outputs.integer("V Count")

        reroute = g.Reroute(input=iterations).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=u_v).props(width=19.0)
        sp_switch_u_and_v = SPSwitchUAndV(Enable=u_v, **{"U Count": v_count, "V Count": u_count}, Index=0).props(width=165.11)
        reroute_4 = g.Reroute(input=sp_switch_u_and_v.o.v_count).props(width=19.0)
        integer_math = (reroute_1.o.output + reroute_4).props(width=100.0, hide=True)
        with g.Frame():
            reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": integer_math})
            integer_math_1 = (g.Index().props(hide=True).o.index - (sp_grid_coordinates.o.index_v * reroute_5).props(hide=True)).props(hide=True)
            integer_math_2 = (sp_grid_coordinates.o.index_u - g.Reroute(input=reroute_4.o.output).props(width=19.0)).props(hide=True)
            with g.Frame("clamp"):
                integer_math_3 = integer_math_2.max(0).props(hide=True).min(reroute_5).props(hide=True)
            integer_math_4 = (integer_math_1 - integer_math_3).props(hide=True)
        reroute_6 = g.Reroute(input=integer_math).props(width=19.0)
        reroute_7 = g.Reroute(input=sp_switch_u_and_v.o.u_count).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(geometry, position.point.at(sp_switch_u_and_v.o.index), integer_math_4).props(width=153.51)
        reroute_8 = g.Reroute(input=reroute_3.o.output.switch.integer(reroute_6, reroute_7)).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_3.o.output.switch.integer(reroute_7, reroute_6)).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=g.Grid(vertices_x=reroute_10, vertices_y=reroute_8))
        index_u = capture.items.integer(SPGridCoordinates(**{"U Count": integer_math}).o.index_u, "Index U")
        with g.Frame():
            index = g.Index()
            repeat_zone = g.RepeatZone(reroute_2)
            geometry_2 = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
            value = repeat_zone.items.vector(sample_index, "Value")
            point_count = repeat_zone.items.integer(reroute_4, "Point Count")
            reroute_11 = g.Reroute(input=index_u.output).props(width=19.0)
            math_1 = (reroute_11.o.output / point_count.current).props(hide=True)
            vector_math = (value.current.point.at(index).props(hide=True) * (1.0 - math_1).props(hide=True)).props(hide=True)
            vector_math_1 = (value.current.point.at((index.o.index - 1).props(hide=True)).props(hide=True) * math_1).props(hide=True)
            switch = g.Compare.integer.equal(reroute_11, 0).o.result.switch.vector((vector_math + vector_math_1).props(hide=True), value.current)
            capture_1 = g.CaptureAttribute.point(geometry=geometry_2.current)
            value_1 = capture_1.items.vector(switch, "Value")
            capture_1.o.geometry >> geometry_2.next
            value_1.output >> value.next
            (point_count.current + 1).props(hide=True) >> point_count.next
        reroute_12 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        sp_switch_u_and_v_1 = SPSwitchUAndV(Enable=g.Reroute(input=reroute_3.o.output).props(width=19.0), **{"U Count": reroute_9, "V Count": reroute_12}, Index=g.Index()).props(width=165.11)
        set_position = (
            geometry_2.result
            >> g.SetPosition(position=value.result.point.at(sp_switch_u_and_v_1.o.index).props(hide=True))
        )
        with g.Frame("skip cond"):
            (
                g.Compare.integer.equal(iterations, 0).o.result.switch.geometry(set_position, geometry)
                >> geometry_1
            )

        reroute_9 >> u_count_1
        reroute_12 >> v_count_1