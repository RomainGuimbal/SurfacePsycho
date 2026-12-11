from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPCommonPointOf2Segments import SPCommonPointOf2Segments


class SPCommonPointsForRail(CustomGeometryGroup):
    _name = "SP - Common Points for Rail"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.nodegroup", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True)
        tangent = tree.inputs.vector("Tangent", (0.0, 0.0, 0.0), hide_value=True)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        max_distance = tree.inputs.float("Max Distance", 0.0, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        common_point = tree.outputs.integer("Common Point")
        matrix = tree.outputs.matrix("Matrix")

        (
            SPCommonPointOf2Segments(**{"Segment 1": segment_1, "Segment 2": segment_2, "Max Distance": max_distance}).props(width=262.71).o.index_on_segment_2
            >> common_point
        )
        with g.Frame():
            reroute = g.Reroute(input=normal).props(width=19.0)
            reroute_1 = g.Reroute(input=position).props(width=19.0)
            reroute_2 = g.Reroute(input=tangent).props(width=19.0)
            with g.Frame():
                reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                vector = reroute_4.o.output.cross(reroute_3)
                combine_matrix = g.CombineMatrix(column_1_row_1=reroute_4.o.output.x, column_1_row_2=reroute_4.o.output.y, column_1_row_3=reroute_4.o.output.z, column_2_row_1=reroute_3.o.output.x, column_2_row_2=reroute_3.o.output.y, column_2_row_3=reroute_3.o.output.z, column_3_row_1=vector.x, column_3_row_2=vector.y, column_3_row_3=vector.z, column_4_row_1=reroute_1.o.output.x, column_4_row_2=reroute_1.o.output.y, column_4_row_3=reroute_1.o.output.z)

        combine_matrix >> matrix

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (549.01, -53.48), "Frame.005", (("Column 1 Row 1", "Separate XYZ.001", "X"), ("Column 1 Row 2", "Separate XYZ.001", "Y"), ("Column 1 Row 3", "Separate XYZ.001", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.003", "X"), ("Column 3 Row 2", "Separate XYZ.003", "Y"), ("Column 3 Row 3", "Separate XYZ.003", "Z"), ("Column 4 Row 1", "Separate XYZ", "X"), ("Column 4 Row 2", "Separate XYZ", "Y"), ("Column 4 Row 3", "Separate XYZ", "Z"), )),
            "Frame.005": ("NodeFrame", (294.93, -30.18), "Frame.012", ()),
            "Frame.012": ("NodeFrame", (-425.96, 805.24), None, ()),
            "Group": ("GeometryNodeGroup", (-98.2, 1054.69), None, (("Max Distance", "Group Input", "Max Distance"), ("Segment 1", "Group Input", "Segment 1"), ("Segment 2", "Group Input", "Segment 2"), )),
            "Group Input": ("NodeGroupInput", (-790.02, 829.7), None, ()),
            "Group Output": ("NodeGroupOutput", (871.58, 751.6), None, (("Common Point", "Group", "Index on Segment 2"), ("Matrix", "Combine Matrix", "Matrix"), )),
            "Reroute.005": ("NodeReroute", (57.53, -377.77), "Frame.005", (("Input", "Reroute.018", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -274.16), "Frame.005", (("Input", "Reroute.020", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -464.98), "Frame.012", (("Input", "Group Input", "Normal"), )),
            "Reroute.019": ("NodeReroute", (41.77, -397.02), "Frame.012", (("Input", "Group Input", "Position"), )),
            "Reroute.020": ("NodeReroute", (39.28, -433.49), "Frame.012", (("Input", "Group Input", "Tangent"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (339.94, -476.21), "Frame.005", (("Vector", "Reroute.019", "Output"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (339.23, -30.3), "Frame.005", (("Vector", "Reroute.006", "Output"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (346.61, -163.08), "Frame.005", (("Vector", "Reroute.005", "Output"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (347.39, -298.27), "Frame.005", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (156.39, -273.36), "Frame.005", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
        }