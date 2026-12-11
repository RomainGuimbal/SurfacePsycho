from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineDerivatives import SPBSplineDerivatives
from nodebpy_lib.SPBezierDerivatives import SPBezierDerivatives
from nodebpy_lib.utils.SPEllipseDerivatives import SPEllipseDerivatives


class OLDDerivativesAtSegmentParameters(CustomGeometryGroup):
    _name = "OLD Derivatives at Segment Parameters "
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_derivatives_at_segment_parameters_old", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        parameter_support = tree.inputs.geometry("Parameter Support")
        parameter = tree.inputs.float("Parameter", 0.0, description="Range 0,1", min_value=0.0, max_value=1.0, subtype="FACTOR")
        n_0_1_range = tree.inputs.boolean("[0,1] Range", True)
        _clamped = tree.inputs.boolean("Clamped", True)
        periodic = tree.inputs.boolean("Periodic", False)
        segment_info = tree.inputs.bundle("Segment Info")
        position = tree.outputs.vector("Position")
        tangent = tree.outputs.vector("Tangent")
        curvature = tree.outputs.vector("Curvature")
        jerk = tree.outputs.vector("Jerk")
        snap = tree.outputs.vector("Snap")

        index = g.Index()
        reroute = g.Reroute(input=parameter).props(width=19.0)
        reroute_1 = g.Reroute(input=parameter_support).props(width=19.0)
        domain_size = g.DomainSize(reroute_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=cp).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle.items.float("Knot", structure_type="SINGLE")
        separate_bundle.items.float("Unique Knot", structure_type="SINGLE")
        separate_bundle.items.integer("Multiplicity", structure_type="SINGLE")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        map_range = reroute.o.output.map_range(to_min=min_parameter.output, to_max=max_parameter.output, clamp=False)
        reroute_4 = g.Reroute(input=scaled_basis.output).props(width=19.0)
        reroute_5 = g.Reroute(input=segment_type.output).props(width=19.0)
        switch = n_0_1_range.switch.float(reroute, map_range)
        sp_ellipse_derivatives = SPEllipseDerivatives(Parameter=switch, **{"Scaled Basis": reroute_4}).props(width=215.92)
        sp_ellipse_derivatives_1 = SPEllipseDerivatives(Parameter=switch, **{"Scaled Basis": reroute_4}).props(width=215.92)
        sp_ellipse_derivatives_2 = SPEllipseDerivatives(Parameter=switch, **{"Scaled Basis": reroute_4}).props(width=215.92)
        sp_ellipse_derivatives_3 = SPEllipseDerivatives(Parameter=switch, **{"Scaled Basis": reroute_4}).props(width=215.92)
        sp_b_spline_derivatives = SPBSplineDerivatives(**{"Bezier CP": reroute_3}, Degree=degree.output, Knot=knot.output, Parameter=switch, **{"Point Count": domain_size.o.point_count}, Cyclic=periodic).props(width=215.59)
        sp_bezier_derivatives = SPBezierDerivatives(**{"Bezier CP": reroute_3}, Parameter=switch, **{"Sample Count": domain_size.o.point_count}).props(width=221.0)
        index_switch = g.IndexSwitch.vector(reroute_5, (sp_bezier_derivatives.o.position, sp_b_spline_derivatives.o.position, sp_ellipse_derivatives.o.position, sp_ellipse_derivatives_1.o.position, sp_ellipse_derivatives_2.o.position, sp_ellipse_derivatives_3.o.position))
        index_switch_1 = g.IndexSwitch.vector(reroute_5, (sp_bezier_derivatives.o.tangent, sp_b_spline_derivatives.o.tangent, sp_ellipse_derivatives.o.tangent, sp_ellipse_derivatives_1.o.tangent, sp_ellipse_derivatives_2.o.tangent, sp_ellipse_derivatives_3.o.tangent))
        index_switch_2 = g.IndexSwitch.vector(reroute_5, (sp_bezier_derivatives.o.acceleration, sp_b_spline_derivatives.o.acceleration, sp_ellipse_derivatives.o.acceleration, sp_ellipse_derivatives_1.o.acceleration, sp_ellipse_derivatives_2.o.acceleration, sp_ellipse_derivatives_3.o.acceleration))
        index_switch_3 = g.IndexSwitch.vector(reroute_5, (sp_bezier_derivatives.o.jerk, sp_b_spline_derivatives.o.jerk, sp_ellipse_derivatives.o.jerk, sp_ellipse_derivatives_1.o.jerk, sp_ellipse_derivatives_2.o.jerk, sp_ellipse_derivatives_3.o.jerk))
        index_switch_4 = g.IndexSwitch.vector(reroute_5, (sp_bezier_derivatives.o.snap, sp_b_spline_derivatives.o.snap, sp_ellipse_derivatives.o.snap, sp_ellipse_derivatives_1.o.snap, sp_ellipse_derivatives_2.o.snap, sp_ellipse_derivatives_3.o.snap))
        sample_index = g.SampleIndex.point.vector(reroute_2, index_switch, index)
        sample_index_1 = g.SampleIndex.point.vector(reroute_2, index_switch_1, index)
        sample_index_2 = g.SampleIndex.point.vector(reroute_2, index_switch_2, index)
        sample_index_3 = g.SampleIndex.point.vector(reroute_2, index_switch_3, index)
        sample_index_4 = g.SampleIndex.point.vector(reroute_2, index_switch_4, index)

        sample_index >> position
        sample_index_1 >> tangent
        sample_index_2 >> curvature
        sample_index_3 >> jerk
        sample_index_4 >> snap

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-1194.48, 727.4), None, (("Geometry", "Reroute.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1975.97, 545.88), None, ()),
            "Group Output": ("NodeGroupOutput", (174.22, 618.22), None, (("Curvature", "Sample Index.002", "Value"), ("Jerk", "Sample Index.003", "Value"), ("Position", "Sample Index", "Value"), ("Snap", "Sample Index.004", "Value"), ("Tangent", "Sample Index.001", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (-818.51, 641.44), None, (("Parameter", "Switch", "Output"), ("Scaled Basis", "Reroute", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (-818.51, 413.5), None, (("Parameter", "Switch", "Output"), ("Scaled Basis", "Reroute", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (-809.55, 163.31), None, (("Parameter", "Switch", "Output"), ("Scaled Basis", "Reroute", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (-809.55, -92.3), None, (("Parameter", "Switch", "Output"), ("Scaled Basis", "Reroute", "Output"), )),
            "Group.023": ("GeometryNodeGroup", (-822.59, 1074.45), None, (("Bezier CP", "Reroute.006", "Output"), ("Cyclic", "Group Input", "Periodic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Parameter", "Switch", "Output"), ("Point Count", "Domain Size", "Point Count"), )),
            "Group.024": ("GeometryNodeGroup", (-825.14, 1340.91), None, (("Bezier CP", "Reroute.006", "Output"), ("Parameter", "Switch", "Output"), ("Sample Count", "Domain Size", "Point Count"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (-372.71, 1267.38), None, (("0", "Group.024", "Position"), ("1", "Group.023", "Position"), ("2", "Group.006", "Position"), ("3", "Group.010", "Position"), ("4", "Group.015", "Position"), ("5", "Group.019", "Position"), ("Index", "Reroute.004", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (-379.0, 932.49), None, (("0", "Group.024", "Tangent"), ("1", "Group.023", "Tangent"), ("2", "Group.006", "Tangent"), ("3", "Group.010", "Tangent"), ("4", "Group.015", "Tangent"), ("5", "Group.019", "Tangent"), ("Index", "Reroute.004", "Output"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (-380.16, 601.65), None, (("0", "Group.024", "Acceleration"), ("1", "Group.023", "Acceleration"), ("2", "Group.006", "Acceleration"), ("3", "Group.010", "Acceleration"), ("4", "Group.015", "Acceleration"), ("5", "Group.019", "Acceleration"), ("Index", "Reroute.004", "Output"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (-384.8, 267.32), None, (("0", "Group.024", "Jerk"), ("1", "Group.023", "Jerk"), ("2", "Group.006", "Jerk"), ("3", "Group.010", "Jerk"), ("4", "Group.015", "Jerk"), ("5", "Group.019", "Jerk"), ("Index", "Reroute.004", "Output"), )),
            "Index Switch.005": ("GeometryNodeIndexSwitch", (-385.96, -63.53), None, (("0", "Group.024", "Snap"), ("1", "Group.023", "Snap"), ("2", "Group.006", "Snap"), ("3", "Group.010", "Snap"), ("4", "Group.015", "Snap"), ("5", "Group.019", "Snap"), ("Index", "Reroute.004", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (-228.74, 1002.98), None, ()),
            "Map Range": ("ShaderNodeMapRange", (-1310.71, 435.9), None, (("To Max", "Separate Bundle", "Max Parameter"), ("To Min", "Separate Bundle", "Min Parameter"), ("Value", "Reroute.002", "Output"), )),
            "Reroute": ("NodeReroute", (-864.26, 196.91), None, (("Input", "Separate Bundle", "Scaled Basis"), )),
            "Reroute.002": ("NodeReroute", (-1363.54, 478.01), None, (("Input", "Group Input", "Parameter"), )),
            "Reroute.003": ("NodeReroute", (-1227.51, 686.08), None, (("Input", "Group Input", "Parameter Support"), )),
            "Reroute.004": ("NodeReroute", (-465.67, 1251.7), None, (("Input", "Separate Bundle", "Segment Type"), )),
            "Reroute.005": ("NodeReroute", (-164.84, 586.5), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.006": ("NodeReroute", (-1259.99, 718.05), None, (("Input", "Group Input", "CP"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-66.82, 1187.98), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.001", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-66.82, 928.7), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.002", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-66.82, 669.42), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.003", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-66.82, 411.57), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.004", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-66.82, 153.72), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.005", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1482.49, 1087.09), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (-1137.75, 550.88), None, (("False", "Reroute.002", "Output"), ("Switch", "Group Input", "[0,1] Range"), ("True", "Map Range", "Result"), )),
        }