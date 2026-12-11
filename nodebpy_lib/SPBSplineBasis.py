from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPInitBasis import SPInitBasis
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPBSplineBasis(CustomGeometryGroup):
    _name = "SP - B-Spline Basis"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_b_spline_basis", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        degree = tree.inputs.integer("Degree", 0)
        cp_count = tree.inputs.integer("CP Count", 1, min_value=0)
        t_count = tree.inputs.integer("t Count", 0)
        t = tree.inputs.float("t", 1.0)
        knot = tree.inputs.float("Knot", 1.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0)
        matrix_t_count_cp_count = tree.outputs.float("Matrix (t_count*CP_count)", 1.0)

        with g.Frame():
            reroute = g.Reroute(input=cp_count).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute}, Index=g.Index())
            reroute_1 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="CP i", width=19.0)
            reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_3 = g.Reroute(input=t_count).props(width=19.0)
            points = g.Points((reroute.o.output * reroute_3).props(width=100.0, hide=True)).props(hide=True)
            reroute_4 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="t index", width=19.0)
        with g.Frame("structure"):
            _reroute_5 = g.Reroute().props(label="t1", width=19.0)
            _reroute_6 = g.Reroute().props(label="t2", width=19.0)
            _reroute_7 = g.Reroute().props(label="t3", width=19.0)
            _reroute_8 = g.Reroute().props(label="k0", width=19.0)
            _reroute_9 = g.Reroute().props(label="k2", width=19.0)
            _reroute_10 = g.Reroute().props(label="t0", width=19.0)
            _reroute_11 = g.Reroute().props(label="Cp3 U", width=19.0)
            _reroute_12 = g.Reroute().props(width=19.0)
            _reroute_13 = g.Reroute().props(label="ki = CP or knot in this case", width=19.0)
        reroute_14 = g.Reroute(input=knot).props(label="Knot", width=19.0)
        evaluate_at_index = g.Reroute(input=t).props(width=19.0).o.output.point.at(reroute_4).props(label="t", hide=True)
        reroute_15 = g.Reroute(input=evaluate_at_index).props(label="t", width=19.0)
        sp_init_basis = SPInitBasis(knot=reroute_14, t=reroute_15, **{"CP Count": reroute_2, "CP i": reroute_1, "Max Parameter": max_parameter}).props(width=180.38)
        capture = g.CaptureAttribute.point(geometry=points)
        basis = capture.items.float(sp_init_basis, "Basis")
        t_1 = capture.items.float(reroute_15, "t")
        cp_i = capture.items.integer(reroute_1, "CP i")
        knot_1 = capture.items.float(reroute_14, "Knot")
        with g.Frame():
            repeat_zone = g.RepeatZone(degree)
            geometry = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
            n_i_n = repeat_zone.items.float(basis.output, "N_(i,n)")
            integer_math = (repeat_zone.iteration + 1).props(label="Degree (n)", hide=True)
            reroute_16 = g.Reroute(input=cp_i.output).props(width=19.0)
            reroute_17 = g.Reroute(input=knot_1.output).props(width=19.0)
            reroute_18 = g.Reroute(input=t_1.output).props(width=19.0)
            with g.Frame("g_(i+1,n) (t)"):
                integer_math_1 = (reroute_16.o.output + 1).props(label="i+1", width=100.0, hide=True)
                reroute_19 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
                evaluate_at_index_1 = reroute_19.o.output.point.at((integer_math_1 + integer_math).props(width=100.0, hide=True)).props(label="k_(i+n)", width=100.0, hide=True)
                math_1 = (evaluate_at_index_1 - reroute_19.o.output.point.at(integer_math_1).props(label="k_i", width=100.0, hide=True)).props(width=100.0, hide=True)
                math_2 = ((evaluate_at_index_1 - reroute_18).props(width=100.0, hide=True) / math_1).props(width=100.0, hide=True)
            with g.Frame("f_(i,n) (t)"):
                reroute_20 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
                reroute_21 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
                evaluate_at_index_2 = reroute_21.o.output.point.at(reroute_20).props(label="k_i", width=100.0, hide=True)
                evaluate_at_index_3 = reroute_21.o.output.point.at((reroute_20.o.output + integer_math).props(width=100.0, hide=True)).props(label="k_(i+n)", width=100.0, hide=True)
                math_3 = ((reroute_18.o.output - evaluate_at_index_2).props(width=100.0, hide=True) / (evaluate_at_index_3 - evaluate_at_index_2).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            reroute_22 = g.Reroute(input=n_i_n.current).props(width=19.0)
            evaluate_at_index_4 = reroute_22.o.output.point.at((g.Index().o.index + 1).props(width=100.0, hide=True)).props(hide=True)
            math_4 = ((math_3 * reroute_22).props(hide=True) + (math_2 * evaluate_at_index_4).props(hide=True)).props(width=100.0, hide=True)
            capture_1 = g.CaptureAttribute.point(geometry=geometry.current)
            n_i_n_1 = capture_1.items.float(math_4, "N_(i,n)")
            capture_1.o.geometry >> geometry.next
            n_i_n_1.output >> n_i_n.next
            sample_index = (geometry.result >> g.SampleIndex.point.float(value=n_i_n.result, index=g.Index())).props(label="N(i,t)")
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_3, "n (col count)": reroute_2}, Matrix=sample_index)
        sample_index_1 = g.SampleIndex.point.float(capture.o.geometry, basis.output, g.Index()).props(label="N0(i,t)")
        _sp_matrix_viewer_1 = SPMatrixViewer(**{"m (row count)": reroute_3, "n (col count)": reroute}, Matrix=sample_index_1)
        _viewer = g.Viewer(1)
        _viewer_1 = g.Viewer(2)

        sample_index >> matrix_t_count_cp_count