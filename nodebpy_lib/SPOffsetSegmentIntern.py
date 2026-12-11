from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.SPCircleInfo import SPCircleInfo
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.math_utils.SPCurveNormalFromDerivatives import SPCurveNormalFromDerivatives


class SPOffsetSegmentIntern(CustomGeometryGroup):
    _name = "SP - Offset Segment [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        segment_info = tree.inputs.bundle("Segment Info")
        distance = tree.inputs.float("Distance", 0.04000002, min_value=-10_000.0, max_value=10_000.0)
        degree = tree.inputs.integer("Degree", 3, structure_type="SINGLE", force_non_field=True)
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 1.0), min_value=-10_000.0, max_value=10_000.0)
        segment_cp_1 = tree.outputs.geometry("Segment CP")

        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": segment_cp, "Lines as 2 points": True, "Segment Info": segment_info}).props(width=213.2)
        domain_size = g.DomainSize(sp_evaluate_segment).props(width=100.0, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        math_1 = (g.Index().o.index / (domain_size.o.point_count - 1).props(hide=True)).props(width=100.0, hide=True)
        reroute = g.Reroute(input=sp_evaluate_segment.o.meshed).props(width=19.0)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": segment_cp, "Parameter Support": reroute}, Parameter=math_1, **{"Segment Info": segment_info}).props(width=310.16)
        _sp_curve_normal_from_derivatives = SPCurveNormalFromDerivatives(Velocity=sp_segment_derivatives.o.velocity, Acceleration=sp_segment_derivatives.o.acceleration).props(width=240.0)
        with g.Frame():
            _reroute_1 = g.Reroute().props(label="0 Bezier", width=19.0)
            _reroute_2 = g.Reroute().props(label="1 Nurbs", width=19.0)
            _reroute_3 = g.Reroute().props(label="2 Circle Arc", width=19.0)
            _reroute_4 = g.Reroute().props(label="3 Circle", width=19.0)
            _reroute_5 = g.Reroute().props(label="4 Ellipse Arc", width=19.0)
            _reroute_6 = g.Reroute().props(label="5 Ellipse", width=19.0)
        reroute_7 = g.Reroute(input=distance).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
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
        with g.Frame("Straight line"):
            position = g.Position()
            reroute_8 = g.Reroute(input=segment_cp).props(width=19.0)
            boolean_math = ((segment_type.output < 2) & g.Compare.integer.equal(point_count.output, 2)).props(hide=True)
            vector_math = g.SampleIndex.point.vector(reroute_8, position, 1).o.value - g.SampleIndex.point.vector(reroute_8, position)
            vector_math_1 = (vector_math.cross(vector).props(hide=True).normalize().props(hide=True) * reroute_7).props(hide=True)
            set_position = g.SetPosition(geometry=reroute_8, offset=vector_math_1)
        with g.Frame("Circles"):
            with g.Frame():
                reroute_9 = g.Reroute(input=segment_cp).props(width=19.0)
                sp_arc_info = SPArcInfo(Geometry=reroute_9).props(width=173.0)
                sp_circle_info = SPCircleInfo(Input=reroute_9).props(width=173.0)
            compare = g.Compare.integer.equal(segment_type.output, 3)
            switch = compare.o.result.switch.float(sp_arc_info.o.radius, sp_circle_info.o.raduis)
            switch_1 = compare.o.result.switch.vector(sp_arc_info.o.center, sp_circle_info.o.center)
            combine_transform = g.CombineTransform(translation=switch_1, scale=((switch + distance).props(hide=True) / switch).props(hide=True)).props(hide=True)
            multiply_matrices = g.MultiplyMatrices(matrix=combine_transform, matrix_001=g.CombineTransform(((0.0, 0.0, 0.0) - switch_1).props(hide=True)).props(hide=True)).props(hide=True)
            transform_geometry = g.TransformGeometry(geometry=segment_cp, transform=multiply_matrices, mode="Matrix").props(width=140.0)
        reroute_10 = g.Reroute(input=transform_geometry.o.geometry).props(width=19.0)
        set_position_1 = g.SetPosition(geometry=reroute, offset=sp_segment_derivatives.o.velocity.cross(vector).normalize().props(hide=True) * reroute_7)
        _extrude_mesh = g.ExtrudeMesh.vertices(set_position_1, offset=sp_segment_derivatives.o.velocity, offset_scale=0.1)
        store_named_attribute = g.StoreNamedAttribute.point.integer(set_position_1, name="Degree", value=degree).props(width=140.0)
        sp_interpolate_segment = SPInterpolateSegment(CP=store_named_attribute, **{"Segment Info": SPSegmentInfo(**{"Segment CP": store_named_attribute}).props(width=210.0)}).props(width=375.66)
        switch_2 = boolean_math.switch.geometry(sp_interpolate_segment, set_position)
        (
            g.IndexSwitch.geometry(segment_type.output, (switch_2, switch_2, reroute_10, reroute_10, sp_interpolate_segment, sp_interpolate_segment))
            >> segment_cp_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (262.18, -158.47), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (920.7, -293.7), "Frame", (("Scale", "Math.001", "Value"), ("Translation", "Switch.001", "Output"), )),
            "Combine Transform.001": ("FunctionNodeCombineTransform", (922.06, -357.71), "Frame", (("Translation", "Vector Math", "Vector"), )),
            "Compare": ("FunctionNodeCompare", (449.01, -44.72), "Frame", (("A", "Separate Bundle.001", "Segment Type"), )),
            "Compare.001": ("FunctionNodeCompare", (90.17, -194.15), "Frame.001", (("A", "Separate Bundle.001", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (90.17, -36.15), "Frame.001", (("A", "Separate Bundle.001", "Segment Type"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (-1150.07, -319.17), None, (("Geometry", "Group.008", "Meshed"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (678.17, 108.47), None, (("Mesh", "Set Position", "Geometry"), ("Offset", "Group", "Velocity"), )),
            "Frame": ("NodeFrame", (-877.11, -914.26), None, ()),
            "Frame.001": ("NodeFrame", (-400.76, 887.33), None, ()),
            "Frame.004": ("NodeFrame", (2199.15, 433.83), None, ()),
            "Frame.011": ("NodeFrame", (30.18, -36.04), "Frame", ()),
            "Group": ("GeometryNodeGroup", (-547.03, -102.3), None, (("Control Geom", "Group Input", "Segment CP"), ("Parameter", "Math.018", "Value"), ("Parameter Support", "Reroute", "Output"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-1551.82, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2547.98, 0.0), None, (("Segment CP", "Index Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-133.8, -90.65), None, (("Acceleration", "Group", "Acceleration"), ("Velocity", "Group", "Velocity"), )),
            "Group.005": ("GeometryNodeGroup", (1026.87, -236.35), None, (("Segment CP", "Store Named Attribute", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (-1257.37, 179.16), None, (("Segment CP", "Group Input", "Segment CP"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group.011": ("GeometryNodeGroup", (82.38, -30.22), "Frame.011", (("Geometry", "Reroute.022", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (86.11, -270.2), "Frame.011", (("Input", "Reroute.022", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (2285.8, 200.41), None, (("0", "Switch.002", "Output"), ("1", "Switch.002", "Output"), ("2", "Reroute.001", "Output"), ("3", "Reroute.001", "Output"), ("4", "SP - Crop or Extend Curve.003", "Output"), ("5", "SP - Crop or Extend Curve.003", "Output"), ("Index", "Separate Bundle.001", "Segment Type"), )),
            "Index.005": ("GeometryNodeInputIndex", (-1030.72, -264.69), None, ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-1028.14, -327.92), None, (("Value", "Domain Size.001", "Point Count"), )),
            "Math": ("ShaderNodeMath", (662.33, -478.27), "Frame", (("Value", "Switch", "Output"), ("Value#1", "Group Input", "Distance"), )),
            "Math.001": ("ShaderNodeMath", (669.16, -433.96), "Frame", (("Value", "Math", "Value"), ("Value#1", "Switch", "Output"), )),
            "Math.018": ("ShaderNodeMath", (-867.76, -307.62), None, (("Value", "Index.005", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Multiply Matrices": ("FunctionNodeMatrixMultiply", (1096.37, -333.18), "Frame", (("Matrix", "Combine Transform", "Transform"), ("Matrix#1", "Combine Transform.001", "Transform"), )),
            "Position": ("GeometryNodeInputPosition", (30.07, -499.1), "Frame.001", ()),
            "Reroute": ("NodeReroute", (-669.07, 75.91), None, (("Input", "Group.008", "Meshed"), )),
            "Reroute.001": ("NodeReroute", (2264.98, 36.59), None, (("Input", "Transform Geometry", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (36.14, -35.21), "Frame.004", ()),
            "Reroute.003": ("NodeReroute", (36.14, -71.33), "Frame.004", ()),
            "Reroute.004": ("NodeReroute", (175.65, -424.8), "Frame.001", (("Input", "Group Input", "Segment CP"), )),
            "Reroute.005": ("NodeReroute", (36.14, -106.8), "Frame.004", ()),
            "Reroute.006": ("NodeReroute", (36.14, -144.46), "Frame.004", ()),
            "Reroute.007": ("NodeReroute", (170.67, 6.21), None, (("Input", "Group Input", "Distance"), )),
            "Reroute.020": ("NodeReroute", (35.21, -181.75), "Frame.004", ()),
            "Reroute.021": ("NodeReroute", (35.21, -219.4), "Frame.004", ()),
            "Reroute.022": ("NodeReroute", (35.21, -307.07), "Frame.011", (("Input", "Group Input", "Segment CP"), )),
            "SP - Crop or Extend Curve.003": ("GeometryNodeGroup", (1301.93, 10.81), None, (("CP", "Store Named Attribute", "Geometry"), ("Segment Info", "Group.005", "Segment Info"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (269.0, -211.25), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (259.04, -439.28), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-1257.82, 649.81), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Set Position": ("GeometryNodeSetPosition", (467.71, 90.35), None, (("Geometry", "Reroute", "Output"), ("Offset", "Vector Math.001", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (860.98, -391.38), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Offset", "Vector Math.003", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (715.65, -138.47), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Group Input", "Degree"), )),
            "Switch": ("GeometryNodeSwitch", (446.27, -415.19), "Frame", (("False", "Group.011", "Radius"), ("Switch", "Compare", "Result"), ("True", "Group.012", "Raduis"), )),
            "Switch.001": ("GeometryNodeSwitch", (458.17, -227.56), "Frame", (("False", "Group.011", "Center"), ("Switch", "Compare", "Result"), ("True", "Group.012", "Center"), )),
            "Switch.002": ("GeometryNodeSwitch", (1846.61, 518.7), None, (("False", "SP - Crop or Extend Curve.003", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Set Position.001", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1257.91, -279.25), "Frame", (("Geometry", "Group Input", "Segment CP"), ("Transform", "Multiply Matrices", "Matrix"), )),
            "Vector Math": ("ShaderNodeVectorMath", (685.2, -306.22), "Frame", (("Vector#1", "Switch.001", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (292.32, 37.22), None, (("Scale", "Reroute.007", "Output"), ("Vector", "Vector Math.034", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (442.0, -275.56), "Frame.001", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (648.19, -518.53), "Frame.001", (("Scale", "Reroute.007", "Output"), ("Vector", "Vector Math.035", "Vector"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (-5.75, -294.36), None, (("Vector", "Group", "Velocity"), ("Vector#1", "Group Input", "Vector"), )),
            "Vector Math.034": ("ShaderNodeVectorMath", (-8.73, -253.93), None, (("Vector", "Vector Math.031", "Vector"), )),
            "Vector Math.035": ("ShaderNodeVectorMath", (645.69, -446.11), "Frame.001", (("Vector", "Vector Math.036", "Vector"), )),
            "Vector Math.036": ("ShaderNodeVectorMath", (642.85, -361.79), "Frame.001", (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Group Input", "Vector"), )),
        }