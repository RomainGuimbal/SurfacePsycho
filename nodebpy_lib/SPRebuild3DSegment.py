from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFitBezierSegment import SPFitBezierSegment
from nodebpy_lib.SPInterpolateBezierSegment import SPInterpolateBezierSegment
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples
from nodebpy_lib.utils.math_utils.SoftMax import SoftMax


class SPRebuild3DSegment(CustomGeometryGroup):
    _name = "SP - Rebuild 3D Segment "
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        uv_segment = tree.inputs.geometry("UV Segment")
        segment_info = tree.inputs.bundle("Segment Info")
        grid_info = tree.inputs.bundle("Grid Info")
        n_3d_segment = tree.outputs.geometry("3D Segment")

        separate_bundle = g.SeparateBundle(segment_info)
        type = separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle.items.float("Knot", structure_type="FIELD")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        separate_bundle_1 = g.SeparateBundle(grid_info)
        grid = separate_bundle_1.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
        with g.Frame("Find sampling resolution"):
            separate_bundle_2 = g.SeparateBundle(segment_info)
            separate_bundle_2.items.string("Type", structure_type="SINGLE")
            segment_type_1 = separate_bundle_2.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle_2.items.integer("Point Count", structure_type="SINGLE")
            degree_1 = separate_bundle_2.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_2.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle_2.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle_2.items.float("Knot", structure_type="FIELD")
            separate_bundle_2.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle_2.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle_2.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle_2.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle_2.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle_2.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle_2.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle_2.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle_2.items.boolean("Cyclic", structure_type="SINGLE")
            compare = g.Compare.integer.not_equal(segment_type_1.output, 0)
            reroute = g.Reroute(input=v_count.output).props(width=19.0)
            reroute_1 = g.Reroute(input=u_count.output).props(width=19.0)
            with g.Frame("np+mp (+1 but res 1 = 2 pts)"):
                reroute_2 = g.Reroute(input=degree_1.output).props(width=19.0)
                integer_math = (reroute_1.o.output - 1) * reroute_2 + (reroute.o.output - 1) * reroute_2
            boolean_math = (compare.o.result | (integer_math > 16)).props(hide=True)
            float_to_integer = g.FloatToInteger(SoftMax(Value=integer_math, Max=16.0, Hardness=1.08).props(width=207.82))
            switch = compare.o.result.switch.integer(integer_math, 32)
            switch_1 = compare.o.result.switch.integer(float_to_integer, 9)
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.string(type.output, "Type")
        combine_bundle.items.integer(segment_type.output, "Segment Type")
        combine_bundle.items.integer(point_count.output, "Point Count")
        combine_bundle.items.integer(degree.output, "Degree")
        combine_bundle.items.integer(switch, "Resolution")
        combine_bundle.items.geometry(knot_support.output, "Knot Support")
        combine_bundle.items.float(knot.output, "Knot")
        combine_bundle.items.float(unique_knot.output, "Unique Knot")
        combine_bundle.items.integer(multiplicity.output, "Multiplicity")
        combine_bundle.items.integer(compact_knot_length.output, "Compact Knot Length")
        combine_bundle.items.matrix(scaled_basis.output, "Scaled Basis")
        combine_bundle.items.float(min_parameter.output, "Min Parameter")
        combine_bundle.items.float(max_parameter.output, "Max Parameter")
        combine_bundle.items.boolean(rational.output, "Rational")
        combine_bundle.items.boolean(clamped.output, "Clamped")
        combine_bundle.items.boolean(cyclic.output, "Cyclic")
        with g.Frame("Sample 3D edge"):
            with g.Frame("UV samples"):
                sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": uv_segment, "Segment Info": combine_bundle.o.bundle}).props(width=226.41)
            sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": sp_evaluate_segment}).props(width=270.07)
        with g.Frame("Interpolate"):
            sp_interpolate_bezier_segment = SPInterpolateBezierSegment(Geometry=sp_evaluate_bezier_patch).props(width=267.3)
        integer_math_1 = switch_1.min(9)
        with g.Frame("Fit Bezier"):
            reroute_3 = g.Reroute(input=sp_evaluate_bezier_patch.o._3d_mesh).props(width=19.0)
            domain_size = g.DomainSize(reroute_3).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sp_fit_bezier_segment = SPFitBezierSegment(Geometry=reroute_3, **{"Use Custom Parameter": True}, Parameter=SPParametrizeSegmentSamples(**{"Segment CP": reroute_3}).props(width=285.56).o.t_k, **{"Control Point Count": integer_math_1}).props(width=200.0)
            switch_2 = (domain_size.o.point_count <= 2).switch.geometry(sp_fit_bezier_segment, reroute_3)
        (
            boolean_math.switch.geometry(sp_interpolate_bezier_segment, switch_2)
            >> n_3d_segment
        )
        g.Frame("Bezier only").props(width=663.42, height=68.6)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1347.65, -43.91), "Frame.002", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (131.31, 261.28), None, (("Clamped", "Separate Bundle.002", "Clamped"), ("Compact Knot Length", "Separate Bundle.002", "Compact Knot Length"), ("Cyclic", "Separate Bundle.002", "Cyclic"), ("Degree", "Separate Bundle.002", "Degree"), ("Knot", "Separate Bundle.002", "Knot"), ("Knot Support", "Separate Bundle.002", "Knot Support"), ("Max Parameter", "Separate Bundle.002", "Max Parameter"), ("Min Parameter", "Separate Bundle.002", "Min Parameter"), ("Multiplicity", "Separate Bundle.002", "Multiplicity"), ("Point Count", "Separate Bundle.002", "Point Count"), ("Rational", "Separate Bundle.002", "Rational"), ("Resolution", "Switch", "Output"), ("Scaled Basis", "Separate Bundle.002", "Scaled Basis"), ("Segment Type", "Separate Bundle.002", "Segment Type"), ("Type", "Separate Bundle.002", "Type"), ("Unique Knot", "Separate Bundle.002", "Unique Knot"), )),
            "Compare.002": ("FunctionNodeCompare", (1145.2, -36.3), "Frame.002", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.003": ("FunctionNodeCompare", (1140.37, -195.08), "Frame.002", (("A", "Integer Math.003", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (529.73, -36.28), "Frame.005", (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (335.28, -95.06), "Frame.005", (("Geometry", "Reroute.004", "Output"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (1148.75, -446.21), "Frame.002", (("Float", "Group.002", "Value"), )),
            "Frame": ("NodeFrame", (355.24, 653.74), None, ()),
            "Frame.001": ("NodeFrame", (1547.47, 669.21), None, ()),
            "Frame.002": ("NodeFrame", (-1415.87, -201.67), None, ()),
            "Frame.003": ("NodeFrame", (135.22, -245.12), "Frame.002", ()),
            "Frame.004": ("NodeFrame", (30.18, -196.41), "Frame", ()),
            "Frame.005": ("NodeFrame", (1107.74, 351.04), None, ()),
            "Frame.006": ("NodeFrame", (1486.94, 921.8), None, ()),
            "Group Input": ("NodeGroupInput", (-1858.19, 367.53), None, ()),
            "Group Output": ("NodeGroupOutput", (2655.75, 414.86), None, (("3D Segment", "Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (898.26, -424.23), "Frame.002", (("Value", "Integer Math.003", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (73.53, -365.68), "Frame.005", (("Segment CP", "Reroute.004", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (494.44, -306.51), "Frame.005", (("Control Point Count", "Integer Math.004", "Value"), ("Geometry", "Reroute.004", "Output"), ("Parameter", "Group.003", "t_k"), )),
            "Group.018": ("GeometryNodeGroup", (30.02, -35.81), "Frame.001", (("Geometry", "SP - Evaluate Bezier Patch", "3D Mesh"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (31.81, -62.01), "Frame.003", (("Value", "Reroute.007", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.13, -203.08), "Frame.003", (("Value", "Reroute.006", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (298.08, -35.96), "Frame.003", (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.027", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (487.05, -87.94), "Frame.003", (("Value", "Integer Math.002", "Value"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (148.6, -563.08), None, (("Value", "Switch.003", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (297.93, -171.34), "Frame.003", (("Value", "Integer Math.001", "Value"), ("Value#1", "Reroute.027", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -269.76), "Frame.005", (("Input", "SP - Evaluate Bezier Patch", "3D Mesh"), )),
            "Reroute.006": ("NodeReroute", (35.21, -274.46), "Frame.002", (("Input", "Separate Bundle.004", "V Count"), )),
            "Reroute.007": ("NodeReroute", (49.78, -257.75), "Frame.002", (("Input", "Separate Bundle.004", "U Count"), )),
            "Reroute.027": ("NodeReroute", (224.64, -191.99), "Frame.003", (("Input", "Separate Bundle", "Degree"), )),
            "SP - Evaluate Bezier Patch": ("GeometryNodeGroup", (363.17, -56.15), "Frame", (("Control Grid", "Separate Bundle.004", "Grid"), ("U Count", "Separate Bundle.004", "U Count"), ("UV Mesh", "SP - Evaluate Segment", "Meshed"), ("V Count", "Separate Bundle.004", "V Count"), )),
            "SP - Evaluate Segment": ("GeometryNodeGroup", (30.44, -56.12), "Frame.004", (("Segment CP", "Group Input", "UV Segment"), ("Segment Info", "Combine Bundle.001", "Bundle"), )),
            "Separate Bundle": ("NodeSeparateBundle", (168.29, -95.06), "Frame.002", (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (-295.94, 261.28), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (-1597.42, 522.71), None, (("Bundle", "Group Input", "Grid Info"), )),
            "Switch": ("GeometryNodeSwitch", (1349.65, -86.67), "Frame.002", (("False", "Integer Math.003", "Value"), ("Switch", "Compare.002", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (2376.54, 488.8), None, (("False", "Group.018", "Geometry"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Switch.002", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (779.47, -148.79), "Frame.005", (("False", "Group.007", "Geometry"), ("Switch", "Compare.004", "Result"), ("True", "Reroute.004", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (1350.77, -369.67), "Frame.002", (("False", "Float to Integer.001", "Integer"), ("Switch", "Compare.002", "Result"), )),
        }