from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPInterpolate4Segments(CustomGeometryGroup):
    _name = "SP - Interpolate 4 Segments"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        side_0 = tree.inputs.geometry("Side 0")
        side_1 = tree.inputs.geometry("Side 1")
        side_2 = tree.inputs.geometry("Side 2")
        side_3 = tree.inputs.geometry("Side 3")
        vector = tree.outputs.vector("Vector")

        with g.Frame("Corners"):
            position = g.Position()
            sample_index = (g.Reroute(input=side_0).props(width=19.0) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_1 = (g.Reroute(input=side_1).props(width=19.0) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_2 = (g.Reroute(input=side_2).props(width=19.0) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            sample_index_3 = (g.Reroute(input=side_3).props(width=19.0) >> g.SampleIndex.point.vector(value=position)).props(hide=True)
            uv_map = SPGridUVMap(**{"U Count": u_count, "V Count": v_count}).o.uv_map
            mix = uv_map.y.mix.vector(uv_map.x.mix.vector(sample_index, sample_index_1), uv_map.x.mix.vector(sample_index_3, sample_index_2))
        reroute = g.Reroute(input=side_3).props(width=19.0)
        reroute_1 = g.Reroute(input=side_1).props(width=19.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=u_count).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_2})
            integer_math = ((g.Reroute(input=v_count).props(width=19.0).o.output - 1).props(width=133.9, hide=True) - sp_grid_coordinates.o.index_v).props(hide=True)
            integer_math_1 = ((reroute_2.o.output - 1).props(width=133.9, hide=True) - sp_grid_coordinates.o.index_u).props(hide=True)
        with g.Frame("Su"):
            reroute_3 = g.Reroute(input=side_0).props(width=19.0)
            with g.Frame():
                sample_index_4 = (reroute_3 >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates.o.index_u)).props(hide=True)
            reroute_4 = g.Reroute(input=side_2).props(width=19.0)
            with g.Frame():
                sample_index_5 = (reroute_4 >> g.SampleIndex.point.vector(value=g.Position(), index=integer_math_1)).props(hide=True)
            mix_1 = uv_map.y.mix.vector(sample_index_4, sample_index_5)
        with g.Frame("Sv"):
            reroute_5 = g.Reroute(input=reroute.o.output).props(width=19.0)
            with g.Frame():
                sample_index_6 = (reroute_5 >> g.SampleIndex.point.vector(value=g.Position(), index=integer_math)).props(hide=True)
            reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame():
                sample_index_7 = (reroute_6 >> g.SampleIndex.point.vector(value=g.Position(), index=sp_grid_coordinates.o.index_v)).props(hide=True)
            mix_2 = uv_map.x.mix.vector(sample_index_6, sample_index_7)
        with g.Frame("Gordon Su + Sv - S_corners"):
            ((mix_1 + mix_2).props(hide=True) - mix).props(hide=True) >> vector

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-496.91, -79.09), None, ()),
            "Frame.001": ("NodeFrame", (1021.76, 208.41), None, ()),
            "Frame.002": ("NodeFrame", (-446.43, 699.39), None, ()),
            "Frame.007": ("NodeFrame", (81.88, -251.51), "Frame.008", ()),
            "Frame.008": ("NodeFrame", (66.89, 130.32), None, ()),
            "Frame.009": ("NodeFrame", (92.42, -36.04), "Frame.010", ()),
            "Frame.010": ("NodeFrame", (50.52, -349.32), None, ()),
            "Frame.011": ("NodeFrame", (63.35, -36.04), "Frame.008", ()),
            "Frame.012": ("NodeFrame", (109.89, -277.98), "Frame.010", ()),
            "Group Input": ("NodeGroupInput", (-1148.96, 273.49), None, ()),
            "Group Output": ("NodeGroupOutput", (1331.51, 176.23), None, (("Vector", "Vector Math", "Vector"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (249.79, -206.39), "Frame", (("Value", "Integer Math.017", "Value"), ("Value#1", "SP - Raise or Lower Degree Bezier Patch.007", "Index V"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (253.7, -166.98), "Frame", (("Value", "Reroute.006", "Output"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (236.61, -73.6), "Frame", (("Value", "Integer Math.019", "Value"), ("Value#1", "SP - Raise or Lower Degree Bezier Patch.007", "Index U"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (240.52, -34.19), "Frame", (("Value", "Reroute.007", "Output"), )),
            "Mix": ("ShaderNodeMix", (340.81, -86.69), "Frame.008", (("A#1", "Sample Index.007", "Value"), ("B#1", "Sample Index.008", "Value"), ("Factor", "Separate XYZ", "Y"), )),
            "Mix.001": ("ShaderNodeMix", (382.7, -84.8), "Frame.010", (("A#1", "Sample Index.010", "Value"), ("B#1", "Sample Index.009", "Value"), ("Factor", "Separate XYZ", "X"), )),
            "Mix.002": ("ShaderNodeMix", (581.27, -88.02), "Frame.002", (("A#1", "Sample Index", "Value"), ("B#1", "Sample Index.001", "Value"), ("Factor", "Separate XYZ", "X"), )),
            "Mix.003": ("ShaderNodeMix", (803.41, -98.44), "Frame.002", (("A#1", "Mix.002", "Result#1"), ("B#1", "Mix.004", "Result#1"), ("Factor", "Separate XYZ", "Y"), )),
            "Mix.004": ("ShaderNodeMix", (584.51, -293.15), "Frame.002", (("A#1", "Sample Index.003", "Value"), ("B#1", "Sample Index.002", "Value"), ("Factor", "Separate XYZ", "X"), )),
            "Position.002": ("GeometryNodeInputPosition", (143.46, -330.06), "Frame.002", ()),
            "Position.006": ("GeometryNodeInputPosition", (31.12, -81.0), "Frame.011", ()),
            "Position.007": ("GeometryNodeInputPosition", (36.08, -81.02), "Frame.007", ()),
            "Position.008": ("GeometryNodeInputPosition", (31.34, -81.1), "Frame.012", ()),
            "Position.009": ("GeometryNodeInputPosition", (35.99, -80.96), "Frame.009", ()),
            "Reroute": ("NodeReroute", (-548.84, -480.29), None, (("Input", "Group Input", "Side 3"), )),
            "Reroute.001": ("NodeReroute", (-476.49, -516.11), None, (("Input", "Group Input", "Side 1"), )),
            "Reroute.006": ("NodeReroute", (35.21, -172.84), "Frame", (("Input", "Group Input", "V Count"), )),
            "Reroute.007": ("NodeReroute", (50.4, -153.22), "Frame", (("Input", "Group Input", "U Count"), )),
            "Reroute.010": ("NodeReroute", (39.3, -152.71), "Frame.010", (("Input", "Reroute", "Output"), )),
            "Reroute.011": ("NodeReroute", (35.21, -179.31), "Frame.010", (("Input", "Reroute.001", "Output"), )),
            "Reroute.013": ("NodeReroute", (35.21, -294.77), "Frame.002", (("Input", "Group Input", "Side 1"), )),
            "Reroute.016": ("NodeReroute", (35.21, -242.87), "Frame.002", (("Input", "Group Input", "Side 0"), )),
            "Reroute.017": ("NodeReroute", (35.21, -398.58), "Frame.002", (("Input", "Group Input", "Side 3"), )),
            "Reroute.018": ("NodeReroute", (35.21, -346.67), "Frame.002", (("Input", "Group Input", "Side 2"), )),
            "Reroute.019": ("NodeReroute", (40.64, -47.06), "Frame.008", (("Input", "Group Input", "Side 0"), )),
            "Reroute.024": ("NodeReroute", (35.21, -80.46), "Frame.008", (("Input", "Group Input", "Side 2"), )),
            "SP - Raise or Lower Degree Bezier Patch.007": ("GeometryNodeGroup", (74.95, -76.84), "Frame", (("U Count", "Reroute.007", "Output"), )),
            "SP - Raise or Lower Degree Bezier Patch.009": ("GeometryNodeGroup", (142.46, -36.0), "Frame.002", (("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (324.91, -260.7), "Frame.002", (("Geometry", "Reroute.016", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (324.91, -309.88), "Frame.002", (("Geometry", "Reroute.013", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (324.91, -359.06), "Frame.002", (("Geometry", "Reroute.018", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (324.91, -408.24), "Frame.002", (("Geometry", "Reroute.017", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (30.09, -39.24), "Frame.011", (("Geometry", "Reroute.019", "Output"), ("Index", "SP - Raise or Lower Degree Bezier Patch.007", "Index U"), ("Value", "Position.006", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (30.31, -39.36), "Frame.007", (("Geometry", "Reroute.024", "Output"), ("Index", "Integer Math.018", "Value"), ("Value", "Position.007", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (30.3, -39.33), "Frame.012", (("Geometry", "Reroute.011", "Output"), ("Index", "SP - Raise or Lower Degree Bezier Patch.007", "Index V"), ("Value", "Position.008", "Position"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (30.22, -39.3), "Frame.009", (("Geometry", "Reroute.010", "Output"), ("Index", "Integer Math.016", "Value"), ("Value", "Position.009", "Position"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (352.8, -67.74), "Frame.002", (("Vector", "SP - Raise or Lower Degree Bezier Patch.009", "UV Map"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.25, -40.31), "Frame.001", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Mix.003", "Result#1"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (35.34, -105.56), "Frame.001", (("Vector", "Mix", "Result#1"), ("Vector#1", "Mix.001", "Result#1"), )),
        }