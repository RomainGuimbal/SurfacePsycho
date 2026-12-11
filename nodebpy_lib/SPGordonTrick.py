from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPGordonTrick(CustomGeometryGroup):
    _name = "SP - Gordon Trick"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 150}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        segment_3 = tree.inputs.geometry("Segment 3")
        segment_4 = tree.inputs.geometry("Segment 4")
        vector = tree.outputs.vector("Vector")

        reroute = g.Reroute(input=u_count).props(width=9.5)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=9.5)
        reroute_2 = g.Reroute(input=v_count).props(width=9.5)
        with g.Frame():
            reroute_3 = g.Reroute(input=segment_2).props(width=9.5)
            reroute_4 = g.Reroute(input=segment_1).props(width=9.5)
            reroute_5 = g.Reroute(input=segment_3).props(width=9.5)
            reroute_6 = g.Reroute(input=segment_4).props(width=9.5)
            integer_math = (reroute.o.output - 1).props(hide=True)
            integer_math_1 = (reroute_2.o.output - 1).props(hide=True)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute_4, "Fallback Resolution": integer_math}).props(width=180.0)
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": reroute_4, "Segment Info": sp_segment_info}).props(width=231.66)
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": reroute_3, "Fallback Resolution": integer_math_1}).props(width=180.0)
            sp_evaluate_segment_1 = SPEvaluateSegment(**{"Segment CP": reroute_3, "Segment Info": sp_segment_info_1}).props(width=231.66)
            sp_segment_info_2 = SPSegmentInfo(**{"Segment CP": reroute_5, "Fallback Resolution": integer_math}).props(width=180.0)
            sp_evaluate_segment_2 = SPEvaluateSegment(**{"Segment CP": reroute_5, "Segment Info": sp_segment_info_2}).props(width=231.66)
            sp_segment_info_3 = SPSegmentInfo(**{"Segment CP": reroute_6, "Fallback Resolution": integer_math_1}).props(width=180.0)
            sp_evaluate_segment_3 = SPEvaluateSegment(**{"Segment CP": reroute_6, "Segment Info": sp_segment_info_3}).props(width=231.66)
        reroute_7 = g.Reroute(input=reroute_2.o.output).props(width=9.5)
        with g.Frame("Corners"):
            position = g.Position()
            sample_index = (g.Reroute(input=sp_evaluate_segment.o.meshed).props(width=9.5) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_1 = (g.Reroute(input=sp_evaluate_segment_1.o.meshed).props(width=9.5) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_2 = (g.Reroute(input=sp_evaluate_segment_2.o.meshed).props(width=9.5) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_3 = (g.Reroute(input=sp_evaluate_segment_3.o.meshed).props(width=9.5) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            uv_map = SPGridUVMap(**{"U Count": reroute_1, "V Count": reroute_7}).o.uv_map
            mix = uv_map.y.mix.vector(uv_map.x.mix.vector(sample_index, sample_index_1), uv_map.x.mix.vector(sample_index_3, sample_index_2))
        with g.Frame():
            reroute_8 = g.Reroute(input=reroute_1.o.output).props(width=9.5)
            integer_math_2 = (g.Reroute(input=reroute_7.o.output).props(width=9.5).o.output - 1).props(width=133.9, hide=True)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_8})
            integer_math_3 = (integer_math_2 - sp_grid_coordinates.o.index_v).props(hide=True)
            integer_math_4 = ((reroute_8.o.output - 1).props(width=133.9, hide=True) - sp_grid_coordinates.o.index_u).props(hide=True)
        with g.Frame("Su"):
            reroute_9 = g.Reroute(input=sp_evaluate_segment.o.meshed).props(width=9.5)
            with g.Frame():
                sample_index_4 = (reroute_9 >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates.o.index_u)).props(hide=True)
            reroute_10 = g.Reroute(input=sp_evaluate_segment_2.o.meshed).props(width=9.5)
            with g.Frame():
                sample_index_5 = (reroute_10 >> g.SampleIndex.point.vector(value=g.Position(), index=integer_math_4)).props(hide=True)
            mix_1 = uv_map.y.mix.vector(sample_index_4, sample_index_5)
        reroute_11 = g.Reroute(input=sp_evaluate_segment_1.o.meshed).props(width=9.5)
        reroute_12 = g.Reroute(input=sp_evaluate_segment_3.o.meshed).props(width=9.5)
        with g.Frame("Sv"):
            reroute_13 = g.Reroute(input=reroute_11.o.output).props(width=9.5)
            with g.Frame():
                sample_index_6 = (reroute_13 >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates.o.index_v)).props(hide=True)
            reroute_14 = g.Reroute(input=reroute_12.o.output).props(width=9.5)
            with g.Frame():
                sample_index_7 = (reroute_14 >> g.SampleIndex.point.vector(value=g.Position(), index=integer_math_3)).props(hide=True)
            mix_2 = uv_map.x.mix.vector(sample_index_7, sample_index_6)
        with g.Frame("Gordon Su + Sv - S_corners"):
            ((mix_1 + mix_2).props(hide=True) - mix).props(hide=True) >> vector

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-1081.59, 638.79), None, ()),
            "Frame.001": ("NodeFrame", (1063.59, 145.94), None, ()),
            "Frame.002": ("NodeFrame", (-66.07, 637.45), None, ()),
            "Frame.003": ("NodeFrame", (-116.55, -141.56), None, ()),
            "Frame.007": ("NodeFrame", (81.64, -250.98), "Frame.008", ()),
            "Frame.008": ("NodeFrame", (447.25, 67.85), None, ()),
            "Frame.009": ("NodeFrame", (92.7, -36.04), "Frame.010", ()),
            "Frame.010": ("NodeFrame", (430.88, -411.79), None, ()),
            "Frame.011": ("NodeFrame", (63.64, -36.04), "Frame.008", ()),
            "Frame.012": ("NodeFrame", (109.65, -277.45), "Frame.010", ()),
            "Group Input": ("NodeGroupInput", (-1573.29, 475.45), None, ()),
            "Group Output": ("NodeGroupOutput", (1557.61, 100.17), None, (("Vector", "Vector Math", "Vector"), )),
            "Group.004": ("GeometryNodeGroup", (510.75, -73.8), "Frame", (("Segment CP", "Reroute.001", "Output"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Group.005": ("GeometryNodeGroup", (510.75, -297.21), "Frame", (("Segment CP", "Reroute", "Output"), ("Segment Info", "SP - Segment Info.001", "Segment Info"), )),
            "Group.006": ("GeometryNodeGroup", (510.75, -520.63), "Frame", (("Segment CP", "Reroute.002", "Output"), ("Segment Info", "SP - Segment Info.002", "Segment Info"), )),
            "Group.007": ("GeometryNodeGroup", (510.75, -744.05), "Frame", (("Segment CP", "Reroute.003", "Output"), ("Segment Info", "SP - Segment Info.003", "Segment Info"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (29.88, -70.18), "Frame", (("Value", "Reroute.022", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.87, -34.61), "Frame", (("Value", "Reroute.021", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (249.79, -206.15), "Frame.003", (("Value", "Integer Math.017", "Value"), ("Value#1", "SP - Raise or Lower Degree Bezier Patch.007", "Index V"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (253.7, -166.74), "Frame.003", (("Value", "Reroute.006", "Output"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (236.61, -73.35), "Frame.003", (("Value", "Integer Math.019", "Value"), ("Value#1", "SP - Raise or Lower Degree Bezier Patch.007", "Index U"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (240.52, -33.94), "Frame.003", (("Value", "Reroute.007", "Output"), )),
            "Mix": ("ShaderNodeMix", (340.81, -86.44), "Frame.008", (("A#1", "Sample Index.007", "Value"), ("B#1", "Sample Index.008", "Value"), ("Factor", "Separate XYZ", "Y"), )),
            "Mix.001": ("ShaderNodeMix", (382.7, -84.56), "Frame.010", (("A#1", "Sample Index.010", "Value"), ("B#1", "Sample Index.009", "Value"), ("Factor", "Separate XYZ", "X"), )),
            "Mix.002": ("ShaderNodeMix", (581.27, -88.3), "Frame.002", (("A#1", "Sample Index", "Value"), ("B#1", "Sample Index.001", "Value"), ("Factor", "Separate XYZ", "X"), )),
            "Mix.003": ("ShaderNodeMix", (803.41, -98.72), "Frame.002", (("A#1", "Mix.002", "Result#1"), ("B#1", "Mix.004", "Result#1"), ("Factor", "Separate XYZ", "Y"), )),
            "Mix.004": ("ShaderNodeMix", (584.51, -293.44), "Frame.002", (("A#1", "Sample Index.003", "Value"), ("B#1", "Sample Index.002", "Value"), ("Factor", "Separate XYZ", "X"), )),
            "Position.002": ("GeometryNodeInputPosition", (143.46, -330.34), "Frame.002", ()),
            "Position.006": ("GeometryNodeInputPosition", (30.84, -80.76), "Frame.011", ()),
            "Position.007": ("GeometryNodeInputPosition", (36.32, -81.3), "Frame.007", ()),
            "Position.008": ("GeometryNodeInputPosition", (31.58, -81.38), "Frame.012", ()),
            "Position.009": ("GeometryNodeInputPosition", (35.7, -80.71), "Frame.009", ()),
            "Reroute": ("NodeReroute", (115.13, -191.27), "Frame", (("Input", "Group Input", "Segment 2"), )),
            "Reroute.001": ("NodeReroute", (115.13, -164.32), "Frame", (("Input", "Group Input", "Segment 1"), )),
            "Reroute.002": ("NodeReroute", (115.13, -218.21), "Frame", (("Input", "Group Input", "Segment 3"), )),
            "Reroute.003": ("NodeReroute", (115.13, -245.16), "Frame", (("Input", "Group Input", "Segment 4"), )),
            "Reroute.004": ("NodeReroute", (-317.16, 762.08), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.005": ("NodeReroute", (-331.22, 736.0), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -172.59), "Frame.003", (("Input", "Reroute.005", "Output"), )),
            "Reroute.007": ("NodeReroute", (50.4, -152.97), "Frame.003", (("Input", "Reroute.004", "Output"), )),
            "Reroute.010": ("NodeReroute", (39.3, -152.46), "Frame.010", (("Input", "Reroute.012", "Output"), )),
            "Reroute.011": ("NodeReroute", (35.21, -179.06), "Frame.010", (("Input", "Reroute.020", "Output"), )),
            "Reroute.012": ("NodeReroute", (-168.48, -542.52), None, (("Input", "Group.007", "Meshed"), )),
            "Reroute.013": ("NodeReroute", (35.21, -295.06), "Frame.002", (("Input", "Group.005", "Meshed"), )),
            "Reroute.016": ("NodeReroute", (35.21, -243.15), "Frame.002", (("Input", "Group.004", "Meshed"), )),
            "Reroute.017": ("NodeReroute", (35.21, -398.86), "Frame.002", (("Input", "Group.007", "Meshed"), )),
            "Reroute.018": ("NodeReroute", (35.21, -346.96), "Frame.002", (("Input", "Group.006", "Meshed"), )),
            "Reroute.019": ("NodeReroute", (40.64, -46.82), "Frame.008", (("Input", "Group.004", "Meshed"), )),
            "Reroute.020": ("NodeReroute", (-96.13, -578.33), None, (("Input", "Group.005", "Meshed"), )),
            "Reroute.021": ("NodeReroute", (-1102.42, 746.16), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.022": ("NodeReroute", (-1105.3, 727.46), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.024": ("NodeReroute", (35.21, -80.21), "Frame.008", (("Input", "Group.006", "Meshed"), )),
            "SP - Raise or Lower Degree Bezier Patch.007": ("GeometryNodeGroup", (74.95, -76.6), "Frame.003", (("U Count", "Reroute.007", "Output"), )),
            "SP - Raise or Lower Degree Bezier Patch.009": ("GeometryNodeGroup", (142.46, -36.28), "Frame.002", (("U Count", "Reroute.004", "Output"), ("V Count", "Reroute.005", "Output"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (270.09, -31.37), "Frame", (("Fallback Resolution", "Integer Math.001", "Value"), ("Segment CP", "Reroute.001", "Output"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (270.09, -315.25), "Frame", (("Fallback Resolution", "Integer Math", "Value"), ("Segment CP", "Reroute", "Output"), )),
            "SP - Segment Info.002": ("GeometryNodeGroup", (270.09, -599.13), "Frame", (("Fallback Resolution", "Integer Math.001", "Value"), ("Segment CP", "Reroute.002", "Output"), )),
            "SP - Segment Info.003": ("GeometryNodeGroup", (270.09, -883.01), "Frame", (("Fallback Resolution", "Integer Math", "Value"), ("Segment CP", "Reroute.003", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (324.91, -260.98), "Frame.002", (("Geometry", "Reroute.016", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (324.91, -310.16), "Frame.002", (("Geometry", "Reroute.013", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (324.91, -359.34), "Frame.002", (("Geometry", "Reroute.018", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (324.91, -408.53), "Frame.002", (("Geometry", "Reroute.017", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (29.8, -39.0), "Frame.011", (("Geometry", "Reroute.019", "Output"), ("Index", "SP - Raise or Lower Degree Bezier Patch.007", "Index U"), ("Value", "Position.006", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (30.55, -39.65), "Frame.007", (("Geometry", "Reroute.024", "Output"), ("Index", "Integer Math.018", "Value"), ("Value", "Position.007", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (30.54, -39.62), "Frame.012", (("Geometry", "Reroute.011", "Output"), ("Index", "SP - Raise or Lower Degree Bezier Patch.007", "Index V"), ("Value", "Position.008", "Position"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (29.93, -39.06), "Frame.009", (("Geometry", "Reroute.010", "Output"), ("Index", "Integer Math.016", "Value"), ("Value", "Position.009", "Position"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (352.8, -68.02), "Frame.002", (("Vector", "SP - Raise or Lower Degree Bezier Patch.009", "UV Map"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.28, -40.07), "Frame.001", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Mix.003", "Result#1"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (35.37, -105.31), "Frame.001", (("Vector", "Mix", "Result#1"), ("Vector#1", "Mix.001", "Result#1"), )),
        }