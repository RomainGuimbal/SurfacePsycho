from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitBSplineSegment import SPFitBSplineSegment
from nodebpy_lib.SPFitBezierSegment import SPFitBezierSegment
from nodebpy_lib.SPFitCircle import SPFitCircle
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples


class SPFitSegment(CustomGeometryGroup):
    _name = "SP - Fit Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_samples = tree.inputs.geometry("Segment Samples", description="The parts of the geometry in the selection")
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0)
        segment_info = tree.inputs.bundle("Segment Info")
        is_3d = tree.inputs.boolean("Is 3D", True, structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.geometry("Output")

        domain_size = g.DomainSize(segment_samples).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_parametrize_segment_samples = SPParametrizeSegmentSamples(**{"Segment CP": segment_samples}, Method=auto_knot_method).props(width=285.56)
        reroute = g.Reroute(input=segment_samples).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=SPFitCircle(Mesh=segment_samples, **{"Is 3D": is_3d}).props(width=200.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=sp_parametrize_segment_samples.o.t_k).props(width=19.0)
        sp_fit_b_spline_segment = SPFitBSplineSegment(**{"Segment Samples": reroute}, t_k=reroute_3, **{"Segment Info": segment_info}).props(width=200.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        resolution = separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        sp_fit_bezier_segment = SPFitBezierSegment(Geometry=reroute, **{"Use Custom Parameter": True}, Parameter=reroute_3, **{"Control Point Count": (resolution.output + 1).props(hide=True)}).props(width=200.0)
        index_switch = g.IndexSwitch.geometry(segment_type.output, (sp_fit_bezier_segment, sp_fit_b_spline_segment, reroute_2, reroute_2, reroute_1, reroute_1))
        (
            (domain_size.o.point_count <= 2).switch.geometry(index_switch, segment_samples)
            >> output
        )
        _warning = g.Warning.warning(segment_type.output > 3, "Ellipses ignored").props(width=276.41)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-334.69, 240.7), None, (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.001": ("FunctionNodeCompare", (-243.83, 509.7), None, (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-438.28, 450.93), None, (("Geometry", "Group Input", "Segment Samples"), )),
            "Group Input": ("NodeGroupInput", (-815.84, -47.53), None, ()),
            "Group Output": ("NodeGroupOutput", (925.45, -69.74), None, (("Output", "Switch", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-464.79, -115.32), None, (("Method", "Group Input", "Auto Knot Method"), ("Segment CP", "Group Input", "Segment Samples"), )),
            "Group.004": ("GeometryNodeGroup", (-0.2, 55.65), None, (("Control Point Count", "Integer Math", "Value"), ("Geometry", "Reroute.001", "Output"), ("Parameter", "Reroute.004", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (-6.58, -136.96), None, (("Segment Info", "Group Input", "Segment Info"), ("Segment Samples", "Reroute.001", "Output"), ("t_k", "Reroute.004", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (-11.63, -311.98), None, (("Is 3D", "Group Input", "Is 3D"), ("Mesh", "Group Input", "Segment Samples"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (409.79, 16.29), None, (("0", "Group.004", "Geometry"), ("1", "Group.005", "Geometry"), ("2", "Reroute.002", "Output"), ("3", "Reroute.002", "Output"), ("4", "Reroute", "Output"), ("5", "Reroute", "Output"), ("Index", "Separate Bundle", "Segment Type"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-360.67, -0.01), None, (("Value", "Separate Bundle", "Resolution"), )),
            "Reroute": ("NodeReroute", (377.26, -188.61), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (-146.14, -99.48), None, (("Input", "Group Input", "Segment Samples"), )),
            "Reroute.002": ("NodeReroute", (375.61, -157.42), None, (("Input", "Group.006", "Output"), )),
            "Reroute.004": ("NodeReroute", (-148.31, -120.96), None, (("Input", "Group.003", "t_k"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-574.6, 91.65), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (639.65, 73.68), None, (("False", "Index Switch", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Group Input", "Segment Samples"), )),
            "Warning": ("GeometryNodeWarning", (-160.54, 235.31), None, (("Show", "Compare", "Result"), )),
        }