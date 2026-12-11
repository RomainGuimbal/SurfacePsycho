from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class PROTOUVSpacePatchTangentToSegmentFdsfs(CustomGeometryGroup):
    _name = "PROTO- UV Space Patch Tangent to Segment fdsfs"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 290}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        uv_segment_cp = tree.inputs.geometry("UV Segment CP")
        segment_info = tree.inputs.bundle("Segment Info")
        tension = tree.inputs.float("Tension", 0.0)
        angle = tree.inputs.float("Angle", 0.0, subtype="ANGLE")
        method = tree.inputs.integer("Method", 0, structure_type="SINGLE", force_non_field=True)
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        bias = tree.inputs.float("Bias", 0.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        interpolation_method = tree.inputs.integer("Interpolation Method", 0, min_value=0, max_value=2)
        grid = tree.outputs.geometry("Grid")
        geom_info = tree.outputs.bundle("Geom Info")

        reroute = g.Reroute(input=g.Reroute(input=angle).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=uv_segment_cp).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        type = separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle.items.float("Knot", structure_type="SINGLE")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="SINGLE")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="SINGLE")
        compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        with g.Frame("degree = mp + np"):
            reroute_2 = g.Reroute(input=degree.output).props(width=19.0)
            integer_math = reroute_2.o.output * (u_count - 1) + reroute_2.o.output * (v_count - 1)
            reroute_3 = g.Reroute(input=integer_math).props(label="Degree U", width=19.0)
        combine_bundle = g.CombineBundle()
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
        reroute_4 = g.Reroute(input=combine_bundle.o.bundle).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_3.o.output + 1).props(label="U Count", width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_6})
        with g.Frame():
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": reroute_1, "Segment Info": reroute_4})
        with g.Frame("Perpendicular (aligned with sides)"):
            sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": reroute_1, "Parameter Support": sp_evaluate_segment}, Parameter=(g.Index().props(hide=True).o.index / reroute_3).props(hide=True), **{"Segment Info": reroute_4}).props(width=209.51)
            vector_math = sp_segment_derivatives.o.velocity.normalize().cross()
        sample_index = g.SampleIndex.point.vector(sp_evaluate_segment, g.Position(), sp_grid_coordinates.o.index_u)
        uv_map = SPGridUVMap(**{"U Count": reroute_5}).o.uv_map
        index_switch = g.IndexSwitch.float(interpolation_method, (uv_map.x.map_range(to_min=-1.0), uv_map.x.map_range(to_min=-1.0, interpolation_type="SMOOTHSTEP"), uv_map.x.map_range(to_min=-1.0, interpolation_type="SMOOTHERSTEP")))
        math_1 = (1.0 + g.Reroute(input=bias).props(width=19.0).o.output * index_switch) * g.Reroute(input=g.Reroute(input=tension).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Angle"):
            vector_rotate = g.VectorRotate(vector=g.Vector((1.0, 0.0, 0.0)), angle=reroute)
        index_switch_1 = g.IndexSwitch.vector(g.Reroute(input=g.Reroute(input=method).props(width=19.0).o.output).props(width=19.0), (vector_rotate, vector_math))
        reroute_8 = g.Reroute(input=index_switch_1.o.output.point.at(sp_grid_coordinates.o.index_v) * math_1).props(width=19.0)
        vector_math_1 = (reroute_8.o.output + reroute_8).props(hide=True)
        index_switch_2 = g.IndexSwitch.vector(sp_grid_coordinates.o.index_v, ((0.0, 0.0, 0.0), reroute_8, vector_math_1, (vector_math_1 + reroute_8).props(hide=True)))
        set_position = (
            SPGridMesh(**{"U Count": reroute_7, "V Count": 4})
            >> g.SetPosition(position=sample_index.o.value + index_switch_2)
        )
        combine_bundle_1 = g.CombineBundle(define_signature=True)
        combine_bundle_1.items.geometry(set_position, "Grid")
        combine_bundle_1.items.integer(reroute_7.o.output - 1, "Degree U")
        combine_bundle_1.items.integer(3, "Degree V")
        combine_bundle_1.items.integer(reroute_7, "U Count")
        combine_bundle_1.items.integer(4, "V Count")
        combine_bundle_1.items.boolean(True, "Clamped U")
        combine_bundle_1.items.boolean(True, "Clamped V")
        combine_bundle_1.items.boolean(name="Cyclic U")
        combine_bundle_1.items.boolean(name="Cyclic V")

        set_position >> grid
        combine_bundle_1.o.bundle >> geom_info

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (-661.12, -88.82), None, (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Point Count", "Separate Bundle", "Point Count"), ("Rational", "Separate Bundle", "Rational"), ("Resolution", "Integer Math.001", "Value"), ("Scaled Basis", "Separate Bundle", "Scaled Basis"), ("Segment Type", "Separate Bundle", "Segment Type"), ("Type", "Separate Bundle", "Type"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (3258.75, 1256.07), None, (("Degree U", "Integer Math.005", "Value"), ("Grid", "Set Position", "Geometry"), ("U Count", "Reroute.005", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1671.35, 488.99), None, (("Index", "SP - Grid Coordinates", "Index V"), ("Value", "Index Switch.003", "Output"), )),
            "Frame": ("NodeFrame", (708.88, 841.8), None, ()),
            "Frame.002": ("NodeFrame", (158.82, 1165.24), None, ()),
            "Frame.003": ("NodeFrame", (412.94, -109.02), None, ()),
            "Frame.004": ("NodeFrame", (-1317.71, 346.27), None, ()),
            "Group Input": ("NodeGroupInput", (-1751.39, 607.29), None, ()),
            "Group Output": ("NodeGroupOutput", (3622.08, 808.11), None, (("Geom Info", "Combine Bundle.001", "Bundle"), ("Grid", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (30.32, -160.38), "Frame.003", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (261.04, 194.02), None, (("0", "Map Range", "Result"), ("1", "Map Range.001", "Result"), ("2", "Map Range.002", "Result"), ("Index", "Group Input", "Interpolation Method"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (1492.3, 554.63), None, (("0", "Vector Rotate", "Vector"), ("1", "Vector Math.002", "Vector"), ("Index", "Reroute.008", "Output"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (2349.54, 695.82), None, (("1", "Reroute.016", "Output"), ("2", "Vector Math.001", "Vector"), ("3", "Vector Math.005", "Vector"), ("Index", "SP - Grid Coordinates", "Index V"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (230.36, -167.76), "Frame.004", (("Value", "Reroute.021", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (411.34, -212.14), "Frame.004", (("Value", "Integer Math", "Value"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (227.86, -298.69), "Frame.004", (("Value", "Reroute.021", "Output"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (33.74, -35.81), "Frame.004", (("Value", "Group Input", "U Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.22, -183.12), "Frame.004", (("Value", "Group Input", "V Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (2838.91, 1301.7), None, (("Value", "Reroute.005", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (-561.22, 169.38), None, (("Value", "Reroute.012", "Output"), )),
            "Map Range": ("ShaderNodeMapRange", (47.5, 90.98), None, (("Value", "Separate XYZ", "X"), )),
            "Map Range.001": ("ShaderNodeMapRange", (42.63, -174.32), None, (("Value", "Separate XYZ", "X"), )),
            "Map Range.002": ("ShaderNodeMapRange", (39.97, -406.42), None, (("Value", "Separate XYZ", "X"), )),
            "Math": ("ShaderNodeMath", (32.79, -205.14), "Frame.003", (("Value", "Index", "Index"), ("Value#1", "Reroute.012", "Output"), )),
            "Math.002": ("ShaderNodeMath", (615.72, 152.56), None, (("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (445.52, 146.06), None, (("Value", "Reroute.007", "Output"), ("Value#1", "Index Switch", "Output"), )),
            "Math.005": ("ShaderNodeMath", (914.47, 282.76), None, (("Value", "Math.002", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (2115.62, 877.79), None, ()),
            "Reroute": ("NodeReroute", (-498.64, 524.54), None, (("Input", "Group Input", "Angle"), )),
            "Reroute.001": ("NodeReroute", (615.81, 484.64), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.002": ("NodeReroute", (600.12, 460.36), None, (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (-498.64, 593.16), None, (("Input", "Group Input", "UV Segment CP"), )),
            "Reroute.004": ("NodeReroute", (-498.64, 548.7), None, (("Input", "Group Input", "Tension"), )),
            "Reroute.005": ("NodeReroute", (2703.49, 1116.18), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.006": ("NodeReroute", (1465.86, 1106.73), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.007": ("NodeReroute", (-498.64, 424.48), None, (("Input", "Group Input", "Bias"), )),
            "Reroute.008": ("NodeReroute", (1363.7, 385.09), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.009": ("NodeReroute", (-498.32, 500.22), None, (("Input", "Group Input", "Method"), )),
            "Reroute.010": ("NodeReroute", (-339.78, -121.06), None, (("Input", "Combine Bundle", "Bundle"), )),
            "Reroute.011": ("NodeReroute", (1054.12, 351.39), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.012": ("NodeReroute", (589.99, -247.28), "Frame.004", (("Input", "Integer Math.001", "Value"), )),
            "Reroute.013": ("NodeReroute", (1221.8, 628.24), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.014": ("NodeReroute", (-350.97, 121.72), None, (("Input", "Integer Math.011", "Value"), )),
            "Reroute.016": ("NodeReroute", (2113.56, 471.13), None, (("Input", "Vector Math.003", "Vector"), )),
            "Reroute.021": ("NodeReroute", (167.85, -382.97), "Frame.004", (("Input", "Separate Bundle", "Degree"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (1374.73, 804.9), None, (("U Count", "Reroute.013", "Output"), )),
            "SP - Grid Coordinates.001": ("GeometryNodeGroup", (-292.51, -226.81), None, (("U Count", "Reroute.014", "Output"), )),
            "SP - Isolate Segment from Flat List.001": ("GeometryNodeGroup", (29.96, -30.01), "Frame.002", (("Segment CP", "Reroute.003", "Output"), ("Segment Info", "Reroute.010", "Output"), )),
            "SP - Isolate Segment from Flat List.004": ("GeometryNodeGroup", (245.79, -35.93), "Frame.003", (("Control Geom", "Reroute.003", "Output"), ("Parameter", "Math", "Value"), ("Parameter Support", "SP - Isolate Segment from Flat List.001", "Meshed"), ("Segment Info", "Reroute.010", "Output"), )),
            "SP - Isolate Segment from Flat List.005": ("GeometryNodeGroup", (2800.47, 1130.6), None, (("U Count", "Reroute.005", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (2325.24, 1011.96), None, (("Geometry", "SP - Isolate Segment from Flat List.001", "Meshed"), ("Index", "SP - Grid Coordinates", "Index U"), ("Value", "Position", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1514.88, -99.68), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-138.73, -235.71), None, (("Vector", "SP - Grid Coordinates.001", "UV Map"), )),
            "Set Position": ("GeometryNodeSetPosition", (3011.04, 932.84), None, (("Geometry", "SP - Isolate Segment from Flat List.005", "Mesh"), ("Position", "Vector Math.006", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (2149.35, 468.48), None, (("Vector", "Reroute.016", "Output"), ("Vector#1", "Reroute.016", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (673.28, -61.45), "Frame.003", (("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1911.6, 441.76), None, (("Scale", "Math.005", "Value"), ("Vector", "Evaluate at Index", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (502.69, -58.48), "Frame.003", (("Vector", "SP - Isolate Segment from Flat List.004", "Velocity"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (2146.59, 432.78), None, (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Reroute.016", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (2540.31, 792.87), None, (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Index Switch.004", "Output"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (211.15, -35.89), "Frame", (("Angle", "Reroute.002", "Output"), ("Vector", "Vector.001", "Vector"), )),
            "Vector.001": ("FunctionNodeInputVector", (30.36, -132.56), "Frame", ()),
        }