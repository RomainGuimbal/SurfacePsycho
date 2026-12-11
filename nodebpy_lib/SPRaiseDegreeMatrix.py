from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPRaiseDegreeMatrix(CustomGeometryGroup):
    _name = "SP - Raise Degree Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_raise_degree_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        current_point_count_k = tree.inputs.integer("Current Point Count k", 0)
        sample_index = tree.inputs.boolean("Sample Index", True, structure_type="SINGLE", force_non_field=True)
        row_count_k_1 = tree.outputs.integer("row count k+1")
        col_count_k = tree.outputs.integer("col count k")
        matrix = tree.outputs.float("Matrix")

        reroute = g.Reroute(input=(current_point_count_k + 1.0).props(hide=True)).props(label="row count", width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=current_point_count_k).props(width=19.0).o.output).props(label="col count", width=19.0)
        with g.Frame():
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_4}, Index=g.Index()).props(width=179.66)
            reroute_5 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)
            reroute_6 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
            math_1 = ((g.Reroute(input=reroute_4.o.output).props(width=19.0).o.output - 1.0).props(hide=True) - reroute_6).props(hide=True)
            reroute_7 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
            math_2 = ((reroute_7.o.output - 1.0).props(hide=True) - reroute_5).props(hide=True)
            reroute_8 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_3.o.output).props(label="k", width=19.0)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        with g.Frame("Null triangles"):
            reroute_12 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=g.Reroute(input=reroute_9.o.output).props(width=19.0).o.output).props(width=19.0)
            compare = g.Compare.integer.less_equal((reroute_12.o.output - 1.0).props(width=100.0, hide=True), reroute_13)
            boolean_math = (reroute_12 >= reroute_13) & compare
        reroute_14 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        with g.Frame():
            math_3 = reroute_14.o.output / reroute_11 * g.Compare.integer.less_equal(math_2, math_1)
        with g.Frame():
            math_4 = math_2 / reroute_10 * (reroute_14 <= reroute_9)
        math_5 = (boolean_math * (math_4 + math_3).props(hide=True)).props(hide=True)
        reroute_15 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        with g.Frame():
            sample_index_1 = g.SampleIndex.point.float(g.Points((reroute_1.o.output * reroute_15).props(hide=True)).props(hide=True), math_5, g.Index())
        reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        switch = sample_index.switch.float(math_5, sample_index_1)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_2, "n (col count)": reroute_16}, Matrix=switch).props(width=195.78)
        viewer = g.Viewer(domain="FACE")
        viewer.items.geometry(name="Geometry")
        viewer.items.float(name="Value")

        reroute_2 >> row_count_k_1
        reroute_16 >> col_count_k
        switch >> matrix

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (353.37, -122.46), "Frame.002", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (188.17, -36.13), "Frame.002", (("A", "Reroute.013", "Output"), ("B", "Reroute.015", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (187.7, -207.44), "Frame.002", (("A", "Math.008", "Value"), ("B", "Reroute.015", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (30.32, -186.75), "Frame.003", (("A", "Reroute.018", "Output"), ("B", "Reroute.022", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (30.39, -190.12), "Frame.004", (("A", "Math.007", "Value"), ("B", "Math.010", "Value"), )),
            "Frame": ("NodeFrame", (1159.41, -27.53), None, ()),
            "Frame.001": ("NodeFrame", (-671.82, -92.12), None, ()),
            "Frame.002": ("NodeFrame", (245.53, 469.09), None, ()),
            "Frame.003": ("NodeFrame", (381.18, -16.41), None, ()),
            "Frame.004": ("NodeFrame", (374.82, -407.65), None, ()),
            "Group Input": ("NodeGroupInput", (-849.98, 67.36), None, ()),
            "Group Output": ("NodeGroupOutput", (2023.3, 47.73), None, (("Matrix", "Switch", "Output"), ("col count k", "Reroute.001", "Output"), ("row count k+1", "Reroute.002", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (315.67, -30.13), "Frame.001", (("Index", "Index.004", "Index"), ("U Count", "Reroute", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1841.26, 335.02), None, (("Matrix", "Switch", "Output"), ("m (row count)", "Reroute.002", "Output"), ("n (col count)", "Reroute.001", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (163.95, -208.61), "Frame", ()),
            "Index.004": ("GeometryNodeInputIndex", (30.26, -205.83), "Frame.001", ()),
            "Math": ("ShaderNodeMath", (971.27, -205.72), None, (("Value", "Boolean Math", "Boolean"), ("Value#1", "Math.005", "Value"), )),
            "Math.001": ("ShaderNodeMath", (30.66, -30.27), "Frame.003", (("Value", "Math.007", "Value"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.002": ("ShaderNodeMath", (192.96, -67.02), "Frame.003", (("Value", "Math.001", "Value"), ("Value#1", "Compare.002", "Result"), )),
            "Math.003": ("ShaderNodeMath", (32.5, -30.13), "Frame.004", (("Value", "Reroute.018", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Math.004": ("ShaderNodeMath", (205.02, -68.13), "Frame.004", (("Value", "Math.003", "Value"), ("Value#1", "Compare.003", "Result"), )),
            "Math.005": ("ShaderNodeMath", (804.86, -210.82), None, (("Value", "Math.002", "Value"), ("Value#1", "Math.004", "Value"), )),
            "Math.006": ("ShaderNodeMath", (30.31, -140.29), "Frame", (("Value", "Reroute.007", "Output"), ("Value#1", "Reroute.023", "Output"), )),
            "Math.007": ("ShaderNodeMath", (578.53, -179.99), "Frame.001", (("Value", "Math.012", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.008": ("ShaderNodeMath", (47.78, -303.16), "Frame.002", (("Value", "Reroute.013", "Output"), )),
            "Math.010": ("ShaderNodeMath", (581.41, -224.1), "Frame.001", (("Value", "Math.011", "Value"), ("Value#1", "Reroute.008", "Output"), )),
            "Math.011": ("ShaderNodeMath", (355.07, -340.98), "Frame.001", (("Value", "Reroute.016", "Output"), )),
            "Math.012": ("ShaderNodeMath", (361.06, -296.41), "Frame.001", (("Value", "Reroute.017", "Output"), )),
            "Math.015": ("ShaderNodeMath", (-655.16, 35.46), None, (("Value", "Group Input", "Current Point Count k"), )),
            "Points": ("GeometryNodePoints", (176.93, -145.18), "Frame", (("Count", "Math.006", "Value"), )),
            "Reroute": ("NodeReroute", (212.81, -216.09), "Frame.001", (("Input", "Reroute.010", "Output"), )),
            "Reroute.001": ("NodeReroute", (1475.6, -8.24), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.002": ("NodeReroute", (1478.81, 15.83), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.003": ("NodeReroute", (253.0, -184.89), "Frame.001", (("Input", "Reroute.005", "Output"), )),
            "Reroute.004": ("NodeReroute", (295.82, -7.48), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.005": ("NodeReroute", (-426.68, 23.88), None, (("Input", "Math.015", "Value"), )),
            "Reroute.006": ("NodeReroute", (542.23, -89.32), "Frame.001", (("Input", "Group.002", "Index V"), )),
            "Reroute.007": ("NodeReroute", (1088.25, 15.35), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.008": ("NodeReroute", (539.77, -126.72), "Frame.001", (("Input", "Group.002", "Index U"), )),
            "Reroute.009": ("NodeReroute", (292.65, -347.85), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.010": ("NodeReroute", (-459.44, -4.33), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.011": ("NodeReroute", (50.67, -162.14), "Frame.002", (("Input", "Reroute.022", "Output"), )),
            "Reroute.012": ("NodeReroute", (-658.97, -4.49), None, (("Input", "Group Input", "Current Point Count k"), )),
            "Reroute.013": ("NodeReroute", (35.21, -144.06), "Frame.002", (("Input", "Reroute.021", "Output"), )),
            "Reroute.015": ("NodeReroute", (132.12, -164.8), "Frame.002", (("Input", "Reroute.011", "Output"), )),
            "Reroute.016": ("NodeReroute", (218.35, -347.79), "Frame.001", (("Input", "Reroute", "Output"), )),
            "Reroute.017": ("NodeReroute", (252.21, -301.59), "Frame.001", (("Input", "Reroute.003", "Output"), )),
            "Reroute.018": ("NodeReroute", (327.03, -277.77), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.021": ("NodeReroute", (632.01, -58.56), "Frame.001", (("Input", "Reroute.006", "Output"), )),
            "Reroute.022": ("NodeReroute", (637.9, -96.35), "Frame.001", (("Input", "Reroute.008", "Output"), )),
            "Reroute.023": ("NodeReroute", (1090.43, -11.39), None, (("Input", "Reroute.004", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (341.85, -30.13), "Frame", (("Geometry", "Points", "Points"), ("Index", "Index", "Index"), ("Value", "Math", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (1804.57, -102.85), None, (("False", "Math", "Value"), ("Switch", "Group Input", "Sample Index"), ("True", "Sample Index", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (2122.95, 328.58), None, ()),
        }