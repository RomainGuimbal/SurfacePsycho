from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFitSegment import SPFitSegment
from nodebpy_lib.SPInterpolateBezierSegment import SPInterpolateBezierSegment
from nodebpy_lib.SPMengerCurvature import SPMengerCurvature
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentType import SPSegmentType
from nodebpy_lib.utils.SPIsRational import SPIsRational
from nodebpy_lib.utils.math_utils.SoftMax import SoftMax


class PROTORebuild3DSegmentNEW(CustomGeometryGroup):
    _name = "PROTO Rebuild 3D Segment NEW "
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        uv_segment = tree.inputs.geometry("UV Segment")
        segment_info = tree.inputs.bundle("Segment Info")
        grid_info = tree.inputs.bundle("Grid Info")
        n_3d_segment = tree.outputs.geometry("3D Segment")

        index = g.Index()
        integer = g.Integer(64)
        integer_math = (integer.o.integer - 1).props(hide=True)
        position = g.Position()
        sp_menger_curvature = SPMengerCurvature(P1=position.o.position.point.at((index.o.index - 1).props(hide=True)), Center=position, P2=position.o.position.point.at((index.o.index + 1).props(hide=True)))
        reroute = g.Reroute(input=integer.o.integer).props(width=19.0)
        reroute_1 = g.Reroute(input=integer_math).props(width=19.0)
        with g.Frame("Endpoints"):
            index_1 = g.Index()
            boolean_math = (g.Compare.integer.equal(index_1, 0).o.result | g.Compare.integer.equal(index_1, reroute_1)).props(hide=True)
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
        separate_bundle_1 = g.SeparateBundle(segment_info)
        type_1 = separate_bundle_1.items.string("Type", structure_type="SINGLE")
        segment_type_1 = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
        point_count_1 = separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        degree_1 = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
        knot_support_1 = separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
        knot_1 = separate_bundle_1.items.float("Knot", structure_type="FIELD")
        unique_knot_1 = separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
        multiplicity_1 = separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
        compact_knot_length_1 = separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
        scaled_basis_1 = separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter_1 = separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter_1 = separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
        rational_1 = separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
        clamped_1 = separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
        cyclic_1 = separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.string(type_1.output, "Type")
        combine_bundle.items.integer(segment_type_1.output, "Segment Type")
        combine_bundle.items.integer(point_count_1.output, "Point Count")
        combine_bundle.items.integer(degree_1.output, "Degree")
        combine_bundle.items.integer(integer_math, "Resolution")
        combine_bundle.items.geometry(knot_support_1.output, "Knot Support")
        combine_bundle.items.float(knot_1.output, "Knot")
        combine_bundle.items.float(unique_knot_1.output, "Unique Knot")
        combine_bundle.items.integer(multiplicity_1.output, "Multiplicity")
        combine_bundle.items.integer(compact_knot_length_1.output, "Compact Knot Length")
        combine_bundle.items.matrix(scaled_basis_1.output, "Scaled Basis")
        combine_bundle.items.float(min_parameter_1.output, "Min Parameter")
        combine_bundle.items.float(max_parameter_1.output, "Max Parameter")
        combine_bundle.items.boolean(rational_1.output, "Rational")
        combine_bundle.items.boolean(clamped_1.output, "Clamped")
        combine_bundle.items.boolean(cyclic_1.output, "Cyclic")
        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": g.Reroute(input=uv_segment).props(width=19.0), "Segment Info": combine_bundle.o.bundle}).props(width=226.41)
        separate_bundle_2 = g.SeparateBundle(grid_info)
        grid = separate_bundle_2.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle_2.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle_2.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle_2.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle_2.items.integer("V Count", structure_type="SINGLE")
        separate_bundle_2.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle_2.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle_2.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle_2.items.boolean("Cyclic V", structure_type="SINGLE")
        with g.Frame("Find sampling resolution"):
            separate_bundle_3 = g.SeparateBundle(segment_info)
            separate_bundle_3.items.string("Type", structure_type="SINGLE")
            segment_type_2 = separate_bundle_3.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle_3.items.integer("Point Count", structure_type="SINGLE")
            degree_2 = separate_bundle_3.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_3.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle_3.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle_3.items.float("Knot", structure_type="FIELD")
            separate_bundle_3.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle_3.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle_3.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle_3.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle_3.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle_3.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Cyclic", structure_type="SINGLE")
            compare = g.Compare.integer.not_equal(segment_type_2.output, 0)
            reroute_2 = g.Reroute(input=v_count.output).props(width=19.0)
            reroute_3 = g.Reroute(input=u_count.output).props(width=19.0)
            with g.Frame("np+mp (+1 but res 1 = 2 pts)"):
                reroute_4 = g.Reroute(input=degree_2.output).props(width=19.0)
                integer_math_1 = (reroute_3.o.output - 1) * reroute_4 + (reroute_2.o.output - 1) * reroute_4
            float_to_integer = g.FloatToInteger(SoftMax(Value=integer_math_1, Max=25.0, Hardness=1.5).props(width=207.82))
            float_to_integer_1 = g.FloatToInteger(SoftMax(Value=integer_math_1, Max=16.0, Hardness=1.06).props(width=207.82))
            switch = compare.o.result.switch.integer(integer_math_1, 16)
            _warning = g.Warning.warning(compare.o.result | (float_to_integer > 25), "Use NURBS for more precision").props(width=213.26, mute=True)
        sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": sp_evaluate_segment}).props(width=270.07)
        mesh_to_curve = g.MeshToCurve(sp_evaluate_bezier_patch)
        _sample_curve = g.SampleCurve.length.float(mesh_to_curve, length=g.Index().o.index / g.CurveLength(mesh_to_curve))
        field_to_list = g.FieldToList(count=reroute, items={"Value": g.SampleIndex.point.float(sp_evaluate_bezier_patch, sp_menger_curvature, g.Index())})
        field_to_list_1 = g.FieldToList(count=reroute, items={"Value.001": g.SampleIndex.point.vector(sp_evaluate_bezier_patch, g.Position(), index)})
        filter_list = field_to_list_1.o.value_001.filter((field_to_list > 1.0) | boolean_math)
        _set_position = g.SetPosition(geometry=g.MeshLine(filter_list.list_length()), position=filter_list[g.Index()])
        combine_bundle_1 = g.CombineBundle(define_signature=True)
        combine_bundle_1.items.string(type.output, "Type")
        combine_bundle_1.items.integer(segment_type.output, "Segment Type")
        combine_bundle_1.items.integer(point_count.output, "Point Count")
        combine_bundle_1.items.integer(degree.output, "Degree")
        combine_bundle_1.items.integer(switch, "Resolution")
        combine_bundle_1.items.geometry(knot_support.output, "Knot Support")
        combine_bundle_1.items.float(knot.output, "Knot")
        combine_bundle_1.items.float(unique_knot.output, "Unique Knot")
        combine_bundle_1.items.integer(multiplicity.output, "Multiplicity")
        combine_bundle_1.items.integer(compact_knot_length.output, "Compact Knot Length")
        combine_bundle_1.items.matrix(scaled_basis.output, "Scaled Basis")
        combine_bundle_1.items.float(min_parameter.output, "Min Parameter")
        combine_bundle_1.items.float(max_parameter.output, "Max Parameter")
        combine_bundle_1.items.boolean(rational.output, "Rational")
        combine_bundle_1.items.boolean(clamped.output, "Clamped")
        combine_bundle_1.items.boolean(cyclic.output, "Cyclic")
        with g.Frame("Sample 3D edge"):
            with g.Frame("UV samples"):
                sp_evaluate_segment_1 = SPEvaluateSegment(**{"Segment CP": uv_segment, "Segment Info": combine_bundle_1.o.bundle}).props(width=226.41)
            sp_evaluate_bezier_patch_1 = SPEvaluateBezierPatch(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": sp_evaluate_segment_1}).props(width=270.07)
        with g.Frame("Fit"):
            integer_1 = g.Integer()
            reroute_5 = g.Reroute(input=cyclic.output).props(width=19.0)
            reroute_6 = g.Reroute(input=clamped.output).props(width=19.0)
            reroute_7 = g.Reroute(input=float_to_integer_1.o.integer).props(width=19.0)
            integer_math_2 = (reroute_7.o.output - 1).props(hide=True)
            mesh_line = g.MeshLine(count=reroute_7, offset=(0.0, 0.0, 0.0)).props(hide=True)
            reroute_8 = g.Reroute(input=sp_evaluate_bezier_patch_1.o._3d_mesh).props(width=19.0)
            sp_segment_type = SPSegmentType(**{"Segment CP": reroute_8, "Segment Count": 1}, Clamped=reroute_6, **{"Closed Wire": reroute_5, "Is Rational": SPIsRational(Geometry=reroute_8).props(width=180.0)}).props(width=226.91)
            integer_math_3 = sp_segment_type.o.degree.min(25).min(integer_math_2).props(hide=True)
            with g.Frame():
                store_named_attribute = g.StoreNamedAttribute.point.integer(mesh_line, name="Degree", value=integer_math_3)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": store_named_attribute, "Fallback Resolution": integer_math_2}, Clamped=reroute_6, **{"On Closed Wire": reroute_5, "Auto Knot Method": integer_1}).props(width=180.0)
            sp_fit_segment = SPFitSegment(**{"Segment Samples": g.Reroute(input=reroute_8.o.output).props(width=19.0), "Auto Knot Method": integer_1, "Segment Info": sp_segment_info}).props(width=200.0)
        with g.Frame("Interpolate"):
            sp_interpolate_bezier_segment = SPInterpolateBezierSegment(Geometry=sp_evaluate_bezier_patch_1, **{"Is Symmetric": True}).props(width=267.3)
        (
            (integer_math_1 <= 19).switch.geometry(sp_fit_segment, sp_interpolate_bezier_segment)
            >> n_3d_segment
        )
        g.Frame("Bezier only").props(width=663.42, height=68.6)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1601.45, -338.81), "Frame.002", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1914.44, 1586.48), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (367.22, -99.44), "Frame.007", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (128.74, 285.3), None, (("Clamped", "Separate Bundle.002", "Clamped"), ("Compact Knot Length", "Separate Bundle.002", "Compact Knot Length"), ("Cyclic", "Separate Bundle.002", "Cyclic"), ("Degree", "Separate Bundle.002", "Degree"), ("Knot", "Separate Bundle.002", "Knot"), ("Knot Support", "Separate Bundle.002", "Knot Support"), ("Max Parameter", "Separate Bundle.002", "Max Parameter"), ("Min Parameter", "Separate Bundle.002", "Min Parameter"), ("Multiplicity", "Separate Bundle.002", "Multiplicity"), ("Point Count", "Separate Bundle.002", "Point Count"), ("Rational", "Separate Bundle.002", "Rational"), ("Resolution", "Switch", "Output"), ("Scaled Basis", "Separate Bundle.002", "Scaled Basis"), ("Segment Type", "Separate Bundle.002", "Segment Type"), ("Type", "Separate Bundle.002", "Type"), ("Unique Knot", "Separate Bundle.002", "Unique Knot"), )),
            "Combine Bundle.002": ("NodeCombineBundle", (-169.98, 1300.85), None, (("Clamped", "Separate Bundle.003", "Clamped"), ("Compact Knot Length", "Separate Bundle.003", "Compact Knot Length"), ("Cyclic", "Separate Bundle.003", "Cyclic"), ("Degree", "Separate Bundle.003", "Degree"), ("Knot", "Separate Bundle.003", "Knot"), ("Knot Support", "Separate Bundle.003", "Knot Support"), ("Max Parameter", "Separate Bundle.003", "Max Parameter"), ("Min Parameter", "Separate Bundle.003", "Min Parameter"), ("Multiplicity", "Separate Bundle.003", "Multiplicity"), ("Point Count", "Separate Bundle.003", "Point Count"), ("Rational", "Separate Bundle.003", "Rational"), ("Resolution", "Integer Math.009", "Value"), ("Scaled Basis", "Separate Bundle.003", "Scaled Basis"), ("Segment Type", "Separate Bundle.003", "Segment Type"), ("Type", "Separate Bundle.003", "Type"), ("Unique Knot", "Separate Bundle.003", "Unique Knot"), )),
            "Compare": ("FunctionNodeCompare", (1659.28, 1557.7), None, (("A", "Field to List", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (1368.23, -397.72), "Frame.002", (("A", "Float to Integer", "Integer"), )),
            "Compare.002": ("FunctionNodeCompare", (566.12, -36.1), "Frame.002", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.003": ("FunctionNodeCompare", (825.35, 87.67), None, (("A", "Integer Math.003", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (211.38, -36.2), "Frame.007", (("A", "Index.004", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (209.87, -193.78), "Frame.007", (("A", "Index.004", "Index"), ("B", "Reroute.005", "Output"), )),
            "Curve Length": ("GeometryNodeCurveLength", (1388.07, 794.94), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (848.94, 1809.52), None, (("Index", "Integer Math.010", "Value"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (848.94, 1638.29), None, (("Index", "Integer Math.011", "Value"), ("Value", "Position", "Position"), )),
            "Field to List": ("GeometryNodeFieldToList", (1463.19, 1557.37), None, (("Count", "Reroute.003", "Output"), ("Value", "Sample Index", "Value"), )),
            "Field to List.001": ("GeometryNodeFieldToList", (1497.78, 1358.21), None, (("Count", "Reroute.003", "Output"), ("Value.001", "Sample Index.001", "Value"), )),
            "Filter List": ("GeometryNodeFilterList", (2150.06, 1465.61), None, (("List", "Field to List.001", "Value.001"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (1147.47, -381.73), "Frame.002", (("Float", "Group", "Value"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (1175.35, -676.84), "Frame.002", (("Float", "Group.002", "Value"), )),
            "Frame": ("NodeFrame", (355.24, 633.74), None, ()),
            "Frame.001": ("NodeFrame", (1585.06, 537.92), None, ()),
            "Frame.002": ("NodeFrame", (-1297.03, -193.2), None, ()),
            "Frame.003": ("NodeFrame", (134.97, -295.94), "Frame.002", ()),
            "Frame.004": ("NodeFrame", (30.18, -196.41), "Frame", ()),
            "Frame.005": ("NodeFrame", (1117.59, -10.22), None, ()),
            "Frame.006": ("NodeFrame", (1776.02, 636.94), None, ()),
            "Frame.007": ("NodeFrame", (1542.71, 1969.98), None, ()),
            "Frame.008": ("NodeFrame", (1006.94, -81.37), "Frame.005", ()),
            "Get List Item": ("GeometryNodeListGetItem", (2595.59, 1396.17), None, (("Index", "Index.001", "Index"), ("List", "Filter List", "Selection"), )),
            "Group": ("GeometryNodeGroup", (907.46, -422.09), "Frame.002", (("Value", "Integer Math.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-1858.19, 367.53), None, ()),
            "Group Output": ("NodeGroupOutput", (3329.72, 190.19), None, (("3D Segment", "Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (924.86, -654.85), "Frame.002", (("Value", "Integer Math.003", "Value"), )),
            "Group.004": ("GeometryNodeGroup", (1565.76, -149.47), "Frame.005", (("Auto Knot Method", "Integer", "Integer"), ("Segment Info", "Group.012", "Segment Info"), ("Segment Samples", "Reroute.004", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (329.55, -85.53), "Frame.005", (("Clamped", "Reroute.010", "Output"), ("Closed Wire", "Reroute.008", "Output"), ("Is Rational", "Group.006", "Is Rational"), ("Segment CP", "Reroute", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (61.9, -172.6), "Frame.005", (("Geometry", "Reroute", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (1259.75, -131.05), "Frame.005", (("Auto Knot Method", "Integer", "Integer"), ("Clamped", "Reroute.010", "Output"), ("Fallback Resolution", "Integer Math.006", "Value"), ("On Closed Wire", "Reroute.008", "Output"), ("Segment CP", "Store Named Attribute.001", "Geometry"), )),
            "Group.018": ("GeometryNodeGroup", (30.06, -35.78), "Frame.001", (("Geometry", "SP - Evaluate Bezier Patch", "3D Mesh"), )),
            "Index": ("GeometryNodeInputIndex", (1390.35, 859.13), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (2383.22, 1277.93), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (1114.81, 1562.05), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (384.39, 1502.67), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (30.25, -164.48), "Frame.007", ()),
            "Integer": ("FunctionNodeInputInt", (1083.7, -486.74), "Frame.005", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (32.07, -62.19), "Frame.003", (("Value", "Reroute.007", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.39, -203.26), "Frame.003", (("Value", "Reroute.006", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (298.34, -36.14), "Frame.003", (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.027", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (487.31, -88.12), "Frame.003", (("Value", "Integer Math.002", "Value"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (613.79, -199.97), "Frame.005", (("Value", "Group.005", "Degree"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (298.18, -171.52), "Frame.003", (("Value", "Integer Math.001", "Value"), ("Value#1", "Reroute.027", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (636.72, -447.08), "Frame.005", (("Value", "Reroute.002", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (848.66, -234.26), "Frame.005", (("Value", "Integer Math.004", "Value"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (-345.0, 1331.09), None, (("Value", "Integer.001", "Integer"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (596.92, 1505.2), None, (("Value", "Index.003", "Index"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (596.92, 1468.31), None, (("Value", "Index.003", "Index"), )),
            "Integer.001": ("FunctionNodeInputInt", (-346.03, 1393.81), None, ()),
            "List Length": ("GeometryNodeListLength", (2360.46, 1758.15), None, (("List", "Filter List", "Selection"), )),
            "Math": ("ShaderNodeMath", (1564.46, 862.49), None, (("Value", "Index", "Index"), ("Value#1", "Curve Length", "Length"), )),
            "Menger curvature": ("GeometryNodeGroup", (1097.69, 1780.77), None, (("Center", "Position", "Position"), ("P1", "Evaluate at Index", "Value"), ("P2", "Evaluate at Index.001", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (617.44, -159.2), "Frame.005", (("Count", "Reroute.002", "Output"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (2588.42, 1858.91), None, (("Count", "List Length", "Length"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1161.18, 910.99), None, (("Mesh", "SP - Evaluate Bezier Patch.001", "3D Mesh"), )),
            "Position": ("GeometryNodeInputPosition", (405.68, 1601.94), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (525.68, 1150.05), None, ()),
            "Reroute": ("NodeReroute", (35.21, -41.06), "Frame.005", (("Input", "SP - Evaluate Bezier Patch", "3D Mesh"), )),
            "Reroute.001": ("NodeReroute", (1.67, 689.7), None, (("Input", "Group Input", "UV Segment"), )),
            "Reroute.002": ("NodeReroute", (553.14, -465.56), "Frame.005", (("Input", "Float to Integer.001", "Integer"), )),
            "Reroute.003": ("NodeReroute", (1425.97, 1373.11), None, (("Input", "Integer.001", "Integer"), )),
            "Reroute.004": ("NodeReroute", (1450.72, -46.67), "Frame.005", (("Input", "Reroute", "Output"), )),
            "Reroute.005": ("NodeReroute", (1426.2, 1346.7), None, (("Input", "Integer Math.009", "Value"), )),
            "Reroute.006": ("NodeReroute", (35.21, -325.46), "Frame.002", (("Input", "Separate Bundle.004", "V Count"), )),
            "Reroute.007": ("NodeReroute", (49.78, -308.76), "Frame.002", (("Input", "Separate Bundle.004", "U Count"), )),
            "Reroute.008": ("NodeReroute", (59.43, -374.39), "Frame.005", (("Input", "Separate Bundle.002", "Cyclic"), )),
            "Reroute.010": ("NodeReroute", (66.69, -350.3), "Frame.005", (("Input", "Separate Bundle.002", "Clamped"), )),
            "Reroute.027": ("NodeReroute", (224.9, -192.17), "Frame.003", (("Input", "Separate Bundle", "Degree"), )),
            "SP - Evaluate Bezier Patch": ("GeometryNodeGroup", (363.17, -36.15), "Frame", (("Control Grid", "Separate Bundle.004", "Grid"), ("U Count", "Separate Bundle.004", "U Count"), ("UV Mesh", "SP - Evaluate Segment", "Meshed"), ("V Count", "Separate Bundle.004", "V Count"), )),
            "SP - Evaluate Bezier Patch.001": ("GeometryNodeGroup", (401.32, 943.48), None, (("Control Grid", "Separate Bundle.004", "Grid"), ("U Count", "Separate Bundle.004", "U Count"), ("UV Mesh", "SP - Evaluate Segment.001", "Meshed"), ("V Count", "Separate Bundle.004", "V Count"), )),
            "SP - Evaluate Segment": ("GeometryNodeGroup", (30.44, -36.12), "Frame.004", (("Segment CP", "Group Input", "UV Segment"), ("Segment Info", "Combine Bundle.001", "Bundle"), )),
            "SP - Evaluate Segment.001": ("GeometryNodeGroup", (88.08, 1124.94), None, (("Segment CP", "Reroute.001", "Output"), ("Segment Info", "Combine Bundle.002", "Bundle"), )),
            "Sample Curve": ("GeometryNodeSampleCurve", (1514.46, 1134.22), None, (("Curves", "Mesh to Curve", "Curve"), ("Length", "Math", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1304.28, 1819.86), None, (("Geometry", "SP - Evaluate Bezier Patch.001", "3D Mesh"), ("Index", "Index.002", "Index"), ("Value", "Menger curvature", "Menger curvature"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (792.68, 1359.26), None, (("Geometry", "SP - Evaluate Bezier Patch.001", "3D Mesh"), ("Index", "Index.003", "Index"), ("Value", "Position.001", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (168.29, -146.06), "Frame.002", (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (-298.51, 285.3), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (-350.26, 1296.16), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (-1597.42, 522.71), None, (("Bundle", "Group Input", "Grid Info"), )),
            "Set Position": ("GeometryNodeSetPosition", (2794.63, 1611.57), None, (("Geometry", "Mesh Line.001", "Mesh"), ("Position", "Get List Item", "Value"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (30.14, -30.03), "Frame.008", (("Geometry", "Mesh Line", "Mesh"), ("Value", "Integer Math.007", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (1107.54, -64.25), "Frame.002", (("False", "Integer Math.003", "Value"), ("Switch", "Compare.002", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (3050.51, 264.13), None, (("False", "Group.004", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Group.018", "Geometry"), )),
            "Warning": ("GeometryNodeWarning", (1799.74, -332.33), "Frame.002", (("Show", "Boolean Math", "Boolean"), )),
        }