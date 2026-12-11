from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineDerivatives import SPBSplineDerivatives
from nodebpy_lib.SPBezierDerivatives import SPBezierDerivatives
from nodebpy_lib.utils.SPEllipseDerivatives import SPEllipseDerivatives


class SPSegmentDerivatives(CustomGeometryGroup):
    _name = "SP - Segment Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_segment_derivatives", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        parameter_support = tree.inputs.geometry("Parameter Support")
        parameter = tree.inputs.float("Parameter", 0.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        n_0_1_range = tree.inputs.boolean("[0,1] Range", True, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.inputs.bundle("Segment Info")
        position = tree.outputs.vector("Position")
        velocity = tree.outputs.vector("Velocity")
        acceleration = tree.outputs.vector("Acceleration")
        jerk = tree.outputs.vector("Jerk")
        snap = tree.outputs.vector("Snap")

        index = g.Index()
        reroute = g.Reroute(input=parameter_support).props(width=19.0)
        domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=control_geom).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        with g.Frame("Param"):
            reroute_3 = g.Reroute(input=parameter).props(width=19.0)
            switch = n_0_1_range.switch.float(reroute_3, reroute_3.o.output.map_range(to_min=min_parameter.output, to_max=max_parameter.output)).props(hide=True)
        reroute_4 = g.Reroute(input=segment_type.output).props(width=19.0)
        with g.Frame("Knot"):
            reroute_5 = g.Reroute(input=knot.output).props(width=19.0)
            switch_1 = n_0_1_range.switch.float(reroute_5, reroute_5.o.output.map_range(min_parameter.output, max_parameter.output, clamp=False)).props(hide=True)
        sp_ellipse_derivatives = SPEllipseDerivatives(Parameter=switch, **{"Scaled Basis": scaled_basis.output}).props(width=215.92)
        sp_bezier_derivatives = SPBezierDerivatives(**{"Bezier CP": reroute_2}, Parameter=switch, **{"Sample Count": domain_size.o.point_count}, Rational=rational.output).props(width=221.0)
        sp_b_spline_derivatives = SPBSplineDerivatives(**{"Bezier CP": reroute_2}, Degree=degree.output, Knot=switch_1, Parameter=switch, **{"Point Count": domain_size.o.point_count}, Clamped=clamped.output, Cyclic=cyclic.output, **{"Min Parameter": min_parameter.output, "Max Parameter": max_parameter.output}).props(width=215.59)
        index_switch = g.IndexSwitch.vector(reroute_4, (sp_bezier_derivatives.o.position, sp_b_spline_derivatives.o.position, sp_ellipse_derivatives.o.position, sp_ellipse_derivatives.o.position, sp_ellipse_derivatives.o.position, sp_ellipse_derivatives.o.position))
        index_switch_1 = g.IndexSwitch.vector(reroute_4, (sp_bezier_derivatives.o.tangent, sp_b_spline_derivatives.o.tangent, sp_ellipse_derivatives.o.tangent, sp_ellipse_derivatives.o.tangent, sp_ellipse_derivatives.o.tangent, sp_ellipse_derivatives.o.tangent))
        index_switch_2 = g.IndexSwitch.vector(reroute_4, (sp_bezier_derivatives.o.acceleration, sp_b_spline_derivatives.o.acceleration, sp_ellipse_derivatives.o.acceleration, sp_ellipse_derivatives.o.acceleration, sp_ellipse_derivatives.o.acceleration, sp_ellipse_derivatives.o.acceleration))
        index_switch_3 = g.IndexSwitch.vector(reroute_4, (sp_bezier_derivatives.o.jerk, sp_b_spline_derivatives.o.jerk, sp_ellipse_derivatives.o.jerk, sp_ellipse_derivatives.o.jerk, sp_ellipse_derivatives.o.jerk, sp_ellipse_derivatives.o.jerk))
        index_switch_4 = g.IndexSwitch.vector(reroute_4, (sp_bezier_derivatives.o.snap, sp_b_spline_derivatives.o.snap, sp_ellipse_derivatives.o.snap, sp_ellipse_derivatives.o.snap, sp_ellipse_derivatives.o.snap, sp_ellipse_derivatives.o.snap))
        sample_index = g.SampleIndex.point.vector(reroute_1, index_switch, index)
        sample_index_1 = g.SampleIndex.point.vector(reroute_1, index_switch_1, index)
        sample_index_2 = g.SampleIndex.point.vector(reroute_1, index_switch_2, index)
        sample_index_3 = g.SampleIndex.point.vector(reroute_1, index_switch_3, index)
        sample_index_4 = g.SampleIndex.point.vector(reroute_1, index_switch_4, index)

        sample_index >> position
        sample_index_1 >> velocity
        sample_index_2 >> acceleration
        sample_index_3 >> jerk
        sample_index_4 >> snap