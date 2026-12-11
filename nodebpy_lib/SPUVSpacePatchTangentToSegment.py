from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPUVSpacePatchTangentToSegment(CustomGeometryGroup):
    _name = "SP - UV Space Patch Tangent to Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        uv_segment_cp = tree.inputs.geometry("UV Segment CP")
        segment_info = tree.inputs.bundle("Segment Info")
        tension = tree.inputs.float("Tension", 0.0)
        angle = tree.inputs.float("Angle", 0.0, subtype="ANGLE")
        direction_method = tree.inputs.integer("Direction Method", 0, structure_type="SINGLE", force_non_field=True)
        u_count = tree.inputs.integer("U Count", 0)
        _continuity_level = tree.inputs.integer("Continuity Level", 0, structure_type="SINGLE", force_non_field=True)
        tension_bias = tree.inputs.float("Tension Bias", 0.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        interpolation_method = tree.inputs.integer("Interpolation Method", 0, min_value=0, max_value=2)
        grid = tree.outputs.geometry("Grid")
        geom_info = tree.outputs.bundle("Geom Info")

        with g.Frame("Always build G4 so it doesn't break for G1"):
            integer = g.Integer(4)
        reroute = g.Reroute(input=angle).props(width=19.0)
        reroute_1 = g.Reroute(input=uv_segment_cp).props(width=19.0)
        reroute_2 = g.Reroute(input=interpolation_method).props(width=19.0)
        reroute_3 = g.Reroute(input=u_count).props(label="U Count", width=19.0)
        integer_math = reroute_3.o.output - 1
        reroute_4 = g.Reroute(input=g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=integer.o.integer).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output + 1).props(label="V Count", width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=g.Reroute(input=reroute_7.o.output).props(width=19.0).o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_5})
        reroute_11 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        reroute_12 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="V", width=19.0)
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
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.string(type.output, "Type")
        combine_bundle.items.integer(segment_type.output, "Segment Type")
        combine_bundle.items.integer(point_count.output, "Point Count")
        combine_bundle.items.integer(degree.output, "Degree")
        combine_bundle.items.integer(integer_math, "Resolution")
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
        reroute_13 = g.Reroute(input=combine_bundle.o.bundle).props(width=19.0)
        with g.Frame():
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": reroute_1, "Segment Info": combine_bundle.o.bundle}).props(width=246.81)
        reroute_14 = g.Reroute(input=sp_evaluate_segment.o.meshed).props(width=19.0)
        domain_size = g.DomainSize(reroute_14).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math_1 = g.Reroute(input=reroute_11.o.output).props(width=19.0).o.output % domain_size.o.point_count
        reroute_15 = g.Reroute(input=sp_evaluate_segment.o.meshed).props(width=19.0)
        with g.Frame("Perpendicular (aligned with sides)"):
            math_1 = (g.Index().props(hide=True).o.index / (reroute_5.o.output - 1).props(hide=True)).props(hide=True)
            reroute_16 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": reroute_1, "Parameter Support": reroute_15}, Parameter=math_1, **{"Segment Info": reroute_13}).props(width=209.51)
            evaluate_at_index = sp_segment_derivatives.o.velocity.normalize().cross().point.at(reroute_16).props(hide=True)
        with g.Frame("Angle"):
            evaluate_at_index_1 = reroute.o.output.point.at(reroute_16).props(label="Tech. possible but need att transfer", width=223.16, mute=True)
            vector_rotate = g.VectorRotate(vector=g.Vector((1.0, 0.0, 0.0)), angle=evaluate_at_index_1)
        _attribute_statistic = g.AttributeStatistic.point.vector(reroute_15, attribute=(0.0, 0.0, 0.0))
        with g.Frame("Interpolation method"):
            reroute_17 = g.Reroute(input=SPGridUVMap(**{"U Count": reroute_5, "V Count": reroute_8}).o.uv_map.x).props(width=19.0)
            index_switch = g.IndexSwitch.float(reroute_2, (reroute_17.o.output.map_range(to_min=-1.0), reroute_17.o.output.map_range(to_min=-1.0, interpolation_type="SMOOTHSTEP"), reroute_17.o.output.map_range(to_min=-1.0, interpolation_type="SMOOTHERSTEP")))
        math_2 = (1.0 + g.Reroute(input=tension_bias).props(width=19.0).o.output * index_switch) * g.Reroute(input=tension).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=g.Grid(vertices_x=reroute_9, vertices_y=reroute_4).props(hide=True))
        capture.props(mute=True)
        vector_001 = capture.items.vector(vector_rotate, "Vector.001")
        vector = capture.items.vector(evaluate_at_index, "Vector")
        index_switch_1 = g.IndexSwitch.vector(g.Reroute(input=direction_method).props(width=19.0), (capture.o["Vector.001"], vector.output))
        vector_math = (index_switch_1.o.output.point.at(reroute_12).props(hide=True) * (math_2 / g.Math.multiply(reroute_10, reroute_10).props(hide=True)).props(mute=True)).props(hide=True)
        capture_1 = g.CaptureAttribute.point(geometry=capture.o.geometry)
        vector_1 = capture_1.items.vector(vector_math, "Vector")
        output = capture_1.items.integer(reroute_12, "Output")
        vector_math_1 = (vector_1.output + vector_1.output).props(hide=True)
        index_switch_2 = g.IndexSwitch.vector(output.output, ((0.0, 0.0, 0.0), vector_1.output, vector_math_1, (vector_math_1 + vector_1.output).props(hide=True), (vector_math_1 + vector_math_1).props(hide=True)))
        _set_position = g.SetPosition(geometry=capture_1.o.geometry, position=index_switch_2).props(hide=True)
        vector_math_2 = g.SampleIndex.point.vector(reroute_14, g.Position(), integer_math_1).o.value + index_switch_2
        set_position_1 = g.SetPosition(geometry=capture_1.o.geometry, position=vector_math_2).props(hide=True)
        combine_bundle_1 = g.CombineBundle(define_signature=True)
        combine_bundle_1.items.geometry(set_position_1, "Grid")
        combine_bundle_1.items.integer((reroute_6.o.output - 1).props(hide=True), "Degree U")
        combine_bundle_1.items.integer(3, "Degree V")
        combine_bundle_1.items.integer(reroute_6, "U Count")
        combine_bundle_1.items.integer(reroute_9, "V Count")
        combine_bundle_1.items.boolean(True, "Clamped U")
        combine_bundle_1.items.boolean(True, "Clamped V")
        combine_bundle_1.items.boolean(name="Cyclic U")
        combine_bundle_1.items.boolean(name="Cyclic V")
        viewer = g.Viewer()
        viewer.items.integer(integer_math, "Value")

        set_position_1 >> grid
        combine_bundle_1.o.bundle >> geom_info

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (846.93, -135.06), None, (("Geometry", "Reroute.024", "Output"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (2736.92, 468.46), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Output", "Reroute.020", "Output"), ("Vector", "Vector Math.003", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1876.26, 745.87), None, (("Geometry", "Grid.001", "Mesh"), ("Vector", "Evaluate at Index.002", "Value"), ("Vector.001", "Vector Rotate", "Vector"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (4096.5, 1156.17), None, (("Degree U", "Integer Math.005", "Value"), ("Grid", "Set Position", "Geometry"), ("U Count", "Reroute.013", "Output"), ("V Count", "Reroute.010", "Output"), )),
            "Combine Bundle.002": ("NodeCombineBundle", (-907.04, 197.17), None, (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Point Count", "Separate Bundle", "Point Count"), ("Rational", "Separate Bundle", "Rational"), ("Resolution", "Integer Math.007", "Value"), ("Scaled Basis", "Separate Bundle", "Scaled Basis"), ("Segment Type", "Separate Bundle", "Segment Type"), ("Type", "Separate Bundle", "Type"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (2752.87, 738.42), None, (("Geometry", "Reroute.015", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (2491.1, 293.89), None, (("Index", "Reroute.020", "Output"), ("Value", "Index Switch.003", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (30.4, -238.99), "Frame", (("Index", "Reroute.021", "Output"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (910.67, -40.23), "Frame.003", (("Index", "Reroute.021", "Output"), ("Value", "Vector Math.002", "Vector"), )),
            "Frame": ("NodeFrame", (1049.29, -95.26), None, ()),
            "Frame.001": ("NodeFrame", (-168.08, 17.51), None, ()),
            "Frame.002": ("NodeFrame", (-370.59, 855.0), None, ()),
            "Frame.003": ("NodeFrame", (729.0, -517.41), None, ()),
            "Frame.004": ("NodeFrame", (-1771.41, 763.45), None, ()),
            "Grid.001": ("GeometryNodeMeshGrid", (1680.98, 696.28), None, (("Vertices X", "Reroute.010", "Output"), ("Vertices Y", "Reroute.005", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1751.39, 607.29), None, ()),
            "Group Output": ("NodeGroupOutput", (4557.87, 517.23), None, (("Geom Info", "Combine Bundle.001", "Bundle"), ("Grid", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (30.4, -180.27), "Frame.003", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (285.79, -205.58), "Frame.001", (("0", "Map Range", "Result"), ("1", "Map Range.001", "Result"), ("2", "Map Range.002", "Result"), ("Index", "Reroute.008", "Output"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (2092.04, 583.64), None, (("0", "Capture Attribute.001", "Vector.001"), ("1", "Capture Attribute.001", "Vector"), ("Index", "Reroute.009", "Output"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (3150.21, 346.5), None, (("1", "Capture Attribute", "Vector"), ("2", "Vector Math.001", "Vector"), ("3", "Vector Math.005", "Vector"), ("4", "Vector Math.007", "Vector"), ("Index", "Capture Attribute", "Output"), )),
            "Integer": ("FunctionNodeInputInt", (29.95, -36.24), "Frame.004", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (2962.25, 726.23), None, (("Value", "Reroute.022", "Output"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-1287.6, 1017.74), None, (("Value", "Reroute.019", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (3899.55, 1077.03), None, (("Value", "Reroute.013", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.4, -218.73), "Frame.003", (("Value", "Reroute.011", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (-1097.69, 351.63), None, (("Value", "Reroute.014", "Output"), )),
            "Map Range": ("ShaderNodeMapRange", (111.44, -36.27), "Frame.001", (("Value", "Reroute.017", "Output"), )),
            "Map Range.001": ("ShaderNodeMapRange", (106.58, -301.57), "Frame.001", (("Value", "Reroute.017", "Output"), )),
            "Map Range.002": ("ShaderNodeMapRange", (103.92, -533.67), "Frame.001", (("Value", "Reroute.017", "Output"), )),
            "Math": ("ShaderNodeMath", (30.4, -257.19), "Frame.003", (("Value", "Index", "Index"), ("Value#1", "Integer Math.006", "Value"), )),
            "Math.001": ("ShaderNodeMath", (2034.01, 213.18), None, (("Value", "Math.005", "Value"), ("Value#1", "Math.004", "Value"), )),
            "Math.002": ("ShaderNodeMath", (1002.06, 134.27), None, (("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (836.03, 131.92), None, (("Value", "Reroute.007", "Output"), ("Value#1", "Index Switch", "Output"), )),
            "Math.004": ("ShaderNodeMath", (1838.54, 180.59), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.005": ("ShaderNodeMath", (1168.9, 147.26), None, (("Value", "Math.002", "Value"), ("Value#1", "Reroute.004", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (2993.45, 848.76), None, ()),
            "Reroute": ("NodeReroute", (315.51, 513.9), None, (("Input", "Group Input", "Angle"), )),
            "Reroute.001": ("NodeReroute", (1783.04, 180.01), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.002": ("NodeReroute", (-189.6, -826.8), None, (("Input", "Combine Bundle.002", "Bundle"), )),
            "Reroute.003": ("NodeReroute", (-497.76, 577.33), None, (("Input", "Group Input", "UV Segment CP"), )),
            "Reroute.004": ("NodeReroute", (323.91, 536.91), None, (("Input", "Group Input", "Tension"), )),
            "Reroute.005": ("NodeReroute", (1537.91, 1037.89), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.006": ("NodeReroute", (-983.94, 1020.22), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.007": ("NodeReroute", (-582.16, 422.5), None, (("Input", "Group Input", "Tension Bias"), )),
            "Reroute.008": ("NodeReroute", (-1132.33, -288.18), None, (("Input", "Group Input", "Interpolation Method"), )),
            "Reroute.009": ("NodeReroute", (307.12, 490.9), None, (("Input", "Group Input", "Direction Method"), )),
            "Reroute.010": ("NodeReroute", (1527.29, 1005.75), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.011": ("NodeReroute", (-536.0, 461.87), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.012": ("NodeReroute", (271.94, 335.76), None, (("Input", "SP - Grid Coordinates", "Index U"), )),
            "Reroute.013": ("NodeReroute", (3812.38, 1031.8), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.014": ("NodeReroute", (-1219.35, 462.44), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.015": ("NodeReroute", (2697.26, 788.85), None, (("Input", "SP - Isolate Segment from Flat List.001", "Meshed"), )),
            "Reroute.016": ("NodeReroute", (-969.14, 988.94), None, (("Input", "Integer Math.002", "Value"), )),
            "Reroute.017": ("NodeReroute", (35.21, -255.08), "Frame.001", (("Input", "Separate XYZ", "X"), )),
            "Reroute.018": ("NodeReroute", (-554.15, 441.12), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.019": ("NodeReroute", (-1469.19, 442.58), None, (("Input", "Integer", "Integer"), )),
            "Reroute.020": ("NodeReroute", (2362.89, 329.45), None, (("Input", "SP - Grid Coordinates", "Index V"), )),
            "Reroute.021": ("NodeReroute", (193.19, -41.13), "Frame.003", (("Input", "Reroute.012", "Output"), )),
            "Reroute.022": ("NodeReroute", (2516.5, 377.63), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.024": ("NodeReroute", (766.84, -470.3), None, (("Input", "SP - Isolate Segment from Flat List.001", "Meshed"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (-406.52, 364.38), None, (("U Count", "Reroute.011", "Output"), )),
            "SP - Grid Coordinates.001": ("GeometryNodeGroup", (-493.83, -41.03), None, (("U Count", "Reroute.011", "Output"), ("V Count", "Reroute.016", "Output"), )),
            "SP - Isolate Segment from Flat List.001": ("GeometryNodeGroup", (30.02, -30.0), "Frame.002", (("Segment CP", "Reroute.003", "Output"), ("Segment Info", "Combine Bundle.002", "Bundle"), )),
            "SP - Isolate Segment from Flat List.004": ("GeometryNodeGroup", (278.36, -54.15), "Frame.003", (("Control Geom", "Reroute.003", "Output"), ("Parameter", "Math", "Value"), ("Parameter Support", "Reroute.024", "Output"), ("Segment Info", "Reroute.002", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (3190.41, 873.68), None, (("Geometry", "Reroute.015", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1094.84, 197.17), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-340.55, -49.35), None, (("Vector", "SP - Grid Coordinates.001", "UV Map"), )),
            "Set Position": ("GeometryNodeSetPosition", (3722.18, 433.86), None, (("Geometry", "Capture Attribute", "Geometry"), ("Position", "Vector Math.006", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (3492.87, 152.83), None, (("Geometry", "Capture Attribute", "Geometry"), ("Position", "Index Switch.004", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (2972.51, 168.56), None, (("Vector", "Capture Attribute", "Vector"), ("Vector#1", "Capture Attribute", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (705.85, -79.68), "Frame.003", (("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (2488.37, 248.43), None, (("Scale", "Math.001", "Value"), ("Vector", "Evaluate at Index", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (535.25, -76.7), "Frame.003", (("Vector", "SP - Isolate Segment from Flat List.004", "Velocity"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (2969.75, 132.86), None, (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Capture Attribute", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (3435.23, 792.87), None, (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Index Switch.004", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (2968.55, 95.39), None, (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (293.09, -36.03), "Frame", (("Angle", "Evaluate at Index.001", "Value"), ("Vector", "Vector.001", "Vector"), )),
            "Vector.001": ("FunctionNodeInputVector", (112.3, -132.7), "Frame", ()),
            "Viewer": ("GeometryNodeViewer", (-936.29, 427.76), None, (("Value", "Integer Math.007", "Value"), )),
        }