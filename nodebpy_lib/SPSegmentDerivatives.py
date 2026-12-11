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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-581.52, 232.17), None, (("Geometry", "Reroute.003", "Output"), )),
            "Frame.001": ("NodeFrame", (-792.65, -686.56), None, ()),
            "Frame.002": ("NodeFrame", (-793.91, -337.15), None, ()),
            "Group Input": ("NodeGroupInput", (-1392.77, 44.27), None, ()),
            "Group Output": ("NodeGroupOutput", (838.36, 0.0), None, (("Acceleration", "Sample Index.002", "Value"), ("Jerk", "Sample Index.003", "Value"), ("Position", "Sample Index", "Value"), ("Snap", "Sample Index.004", "Value"), ("Velocity", "Sample Index.001", "Value"), )),
            "Group.010": ("GeometryNodeGroup", (-101.67, -56.03), None, (("Parameter", "Switch", "Output"), ("Scaled Basis", "Separate Bundle.001", "Scaled Basis"), )),
            "Group.023": ("GeometryNodeGroup", (-106.77, 409.59), None, (("Bezier CP", "Reroute.006", "Output"), ("Clamped", "Separate Bundle.001", "Clamped"), ("Cyclic", "Separate Bundle.001", "Cyclic"), ("Degree", "Separate Bundle.001", "Degree"), ("Knot", "Switch.001", "Output"), ("Max Parameter", "Separate Bundle.001", "Max Parameter"), ("Min Parameter", "Separate Bundle.001", "Min Parameter"), ("Parameter", "Switch", "Output"), ("Point Count", "Domain Size", "Point Count"), )),
            "Group.024": ("GeometryNodeGroup", (-106.93, 722.05), None, (("Bezier CP", "Reroute.006", "Output"), ("Parameter", "Switch", "Output"), ("Rational", "Separate Bundle.001", "Rational"), ("Sample Count", "Domain Size", "Point Count"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (342.47, 643.07), None, (("0", "Group.024", "Position"), ("1", "Group.023", "Position"), ("2", "Group.010", "Position"), ("3", "Group.010", "Position"), ("4", "Group.010", "Position"), ("5", "Group.010", "Position"), ("Index", "Reroute.004", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (336.19, 308.18), None, (("0", "Group.024", "Tangent"), ("1", "Group.023", "Tangent"), ("2", "Group.010", "Tangent"), ("3", "Group.010", "Tangent"), ("4", "Group.010", "Tangent"), ("5", "Group.010", "Tangent"), ("Index", "Reroute.004", "Output"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (335.02, -22.66), None, (("0", "Group.024", "Acceleration"), ("1", "Group.023", "Acceleration"), ("2", "Group.010", "Acceleration"), ("3", "Group.010", "Acceleration"), ("4", "Group.010", "Acceleration"), ("5", "Group.010", "Acceleration"), ("Index", "Reroute.004", "Output"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (330.38, -356.99), None, (("0", "Group.024", "Jerk"), ("1", "Group.023", "Jerk"), ("2", "Group.010", "Jerk"), ("3", "Group.010", "Jerk"), ("4", "Group.010", "Jerk"), ("5", "Group.010", "Jerk"), ("Index", "Reroute.004", "Output"), )),
            "Index Switch.005": ("GeometryNodeIndexSwitch", (329.22, -687.83), None, (("0", "Group.024", "Snap"), ("1", "Group.023", "Snap"), ("2", "Group.010", "Snap"), ("3", "Group.010", "Snap"), ("4", "Group.010", "Snap"), ("5", "Group.010", "Snap"), ("Index", "Reroute.004", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (486.44, 378.68), None, ()),
            "Map Range": ("ShaderNodeMapRange", (82.18, -62.23), "Frame.002", (("To Max", "Separate Bundle.001", "Max Parameter"), ("To Min", "Separate Bundle.001", "Min Parameter"), ("Value", "Reroute.002", "Output"), )),
            "Map Range.001": ("ShaderNodeMapRange", (82.18, -61.19), "Frame.001", (("From Max", "Separate Bundle.001", "Max Parameter"), ("From Min", "Separate Bundle.001", "Min Parameter"), ("Value", "Reroute.007", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.21, -50.25), "Frame.002", (("Input", "Group Input", "Parameter"), )),
            "Reroute.003": ("NodeReroute", (-625.43, 196.45), None, (("Input", "Group Input", "Parameter Support"), )),
            "Reroute.004": ("NodeReroute", (253.24, 562.08), None, (("Input", "Separate Bundle.001", "Segment Type"), )),
            "Reroute.005": ("NodeReroute", (550.34, -37.8), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.006": ("NodeReroute", (-563.57, 274.6), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.007": ("NodeReroute", (35.21, -49.21), "Frame.001", (("Input", "Separate Bundle.001", "Knot"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (648.36, 563.67), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.001", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (648.36, 304.39), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.002", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (648.36, 45.11), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.003", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (648.36, -212.74), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.004", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (648.36, -470.59), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Index Switch.005", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-1139.05, -2.86), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (239.62, -45.26), "Frame.002", (("False", "Reroute.002", "Output"), ("Switch", "Group Input", "[0,1] Range"), ("True", "Map Range", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (244.47, -45.19), "Frame.001", (("False", "Reroute.007", "Output"), ("Switch", "Group Input", "[0,1] Range"), ("True", "Map Range.001", "Result"), )),
        }