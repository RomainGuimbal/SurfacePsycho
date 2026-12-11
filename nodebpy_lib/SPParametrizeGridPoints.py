from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPParametrizeGridPoints(CustomGeometryGroup):
    _name = "SP - Parametrize Grid Points"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_parametrize_grid_points", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        grid = tree.inputs.geometry("Grid")
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        uv = tree.outputs.vector("UV")

        reroute = g.Reroute(input=grid).props(width=19.0)
        with g.Frame("U"):
            edge_vertices = g.EdgeVertices()
            reroute_1 = g.Reroute(input=u_count).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_1})
            integer_math = reroute_1.o.output - 1
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            compare = g.Compare.integer.equal(sp_grid_coordinates.o.index_u, (reroute_2.o.output - 1).props(hide=True))
            integer_math_1 = (sp_grid_coordinates.o.index_u + ((g.Index().o.index // reroute_2).props(hide=True) * integer_math).props(hide=True)).props(hide=True)
            accumulate_field = g.AccumulateField.edge.float(edge_vertices.o.position_1.distance(edge_vertices.o.position_2), SPGridCoordinates(**{"U Count": integer_math}).o.index_v)
            sample_index = g.SampleIndex.edge.float(reroute, accumulate_field.o.trailing / accumulate_field.o.total, integer_math_1)
            switch = compare.o.result.switch.float(sample_index, 1.0)
        with g.Frame("V"):
            edge_vertices_1 = g.EdgeVertices()
            reroute_3 = g.Reroute(input=v_count).props(width=19.0)
            integer_math_2 = reroute_3.o.output - 1
            sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": integer_math_2}, Index=g.Index().o.index - (u_count * v_count // 2 + 1))
            reroute_4 = g.Reroute(input=u_count).props(width=19.0)
            sp_grid_coordinates_2 = SPGridCoordinates(**{"U Count": reroute_4})
            compare_1 = g.Compare.integer.equal(sp_grid_coordinates_2.o.index_v, (reroute_3.o.output - 1).props(hide=True))
            integer_math_3 = sp_grid_coordinates_2.o.index_v + sp_grid_coordinates_2.o.index_u * integer_math_2 + (reroute_4.o.output - 1) * reroute_3
            accumulate_field_1 = g.AccumulateField.edge.float(edge_vertices_1.o.position_1.distance(edge_vertices_1.o.position_2), sp_grid_coordinates_1.o.index_v)
            sample_index_1 = g.SampleIndex.edge.float(reroute, accumulate_field_1.o.trailing / accumulate_field_1.o.total, integer_math_3)
            switch_1 = compare_1.o.result.switch.float(sample_index_1, 1.0)
        combine_xyz = g.CombineXYZ(x=switch, y=switch_1).props(hide_inputs=["Z"])

        combine_xyz >> uv

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (830.64, -36.06), "Frame.001", (("Group ID", "Group.004", "Index V"), ("Value", "Vector Math", "Value"), )),
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (1313.55, -35.85), "Frame.002", (("Group ID", "Group.006", "Index V"), ("Value", "Vector Math.001", "Value"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (3035.0, -39.88), None, (("X", "Switch", "Output"), ("Y", "Switch.001", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (1278.52, -372.96), "Frame.001", (("A", "Group.002", "Index U"), ("B", "Integer Math.003", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (1706.74, -332.76), "Frame.002", (("A", "Group.005", "Index V"), ("B", "Integer Math.007", "Value"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (507.64, -53.14), "Frame.001", ()),
            "Edge Vertices.001": ("GeometryNodeInputMeshEdgeVertices", (990.55, -52.93), "Frame.002", ()),
            "Frame.001": ("NodeFrame", (1200.34, 463.8), None, ()),
            "Frame.002": ("NodeFrame", (824.82, -154.55), None, ()),
            "Group Input": ("NodeGroupInput", (415.85, -78.67), None, ()),
            "Group Output": ("NodeGroupOutput", (3214.63, -52.15), None, (("UV", "Combine XYZ", "Vector"), )),
            "Group.002": ("GeometryNodeGroup", (272.45, -315.85), "Frame.001", (("U Count", "Reroute.008", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (279.64, -137.99), "Frame.001", (("U Count", "Integer Math", "Value"), )),
            "Group.005": ("GeometryNodeGroup", (792.56, -423.8), "Frame.002", (("U Count", "Reroute.015", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (792.26, -159.48), "Frame.002", (("Index", "Integer Math.012", "Value"), ("U Count", "Integer Math.019", "Value"), )),
            "Index.002": ("GeometryNodeInputIndex", (463.87, -232.79), "Frame.001", ()),
            "Index.004": ("GeometryNodeInputIndex", (345.1, -284.89), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (83.27, -244.36), "Frame.001", (("Value", "Reroute.008", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1044.47, -246.21), "Frame.001", (("Value", "Group.002", "Index U"), ("Value#1", "Integer Math.015", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1052.6, -498.31), "Frame.001", (("Value", "Reroute.006", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (183.13, -354.65), "Frame.002", (("Value", "Integer Math.022", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (338.1, -357.07), "Frame.002", (("Value", "Integer Math.004", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (1308.36, -250.92), "Frame.002", (("Value", "Group.005", "Index V"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (1704.96, -501.56), "Frame.002", (("Value", "Reroute.014", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1138.35, -241.58), "Frame.002", (("Value", "Group.005", "Index U"), ("Value#1", "Integer Math.019", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (1476.86, -238.9), "Frame.002", (("Value", "Integer Math.006", "Value"), ("Value#1", "Integer Math.020", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (573.58, -319.4), "Frame.002", (("Value", "Index.004", "Index"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (1104.12, -567.72), "Frame.002", (("Value", "Reroute.015", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (657.08, -252.47), "Frame.001", (("Value", "Index.002", "Index"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (847.48, -277.07), "Frame.001", (("Value", "Integer Math.014", "Value"), ("Value#1", "Integer Math", "Value"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (573.13, -161.18), "Frame.002", (("Value", "Reroute.014", "Output"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (1275.28, -574.86), "Frame.002", (("Value", "Integer Math.013", "Value"), ("Value#1", "Reroute.014", "Output"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (30.07, -355.07), "Frame.002", (("Value", "Group Input", "U Count"), ("Value#1", "Group Input", "V Count"), )),
            "Math.002": ("ShaderNodeMath", (1000.11, -46.42), "Frame.001", (("Value", "Accumulate Field", "Trailing"), ("Value#1", "Accumulate Field", "Total"), )),
            "Math.003": ("ShaderNodeMath", (1484.72, -52.93), "Frame.002", (("Value", "Accumulate Field.001", "Trailing"), ("Value#1", "Accumulate Field.001", "Total"), )),
            "Reroute": ("NodeReroute", (2347.47, -123.79), None, (("Input", "Group Input", "Grid"), )),
            "Reroute.006": ("NodeReroute", (560.66, -396.17), "Frame.001", (("Input", "Reroute.008", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -394.01), "Frame.001", (("Input", "Group Input", "U Count"), )),
            "Reroute.014": ("NodeReroute", (333.87, -560.34), "Frame.002", (("Input", "Group Input", "V Count"), )),
            "Reroute.015": ("NodeReroute", (332.18, -530.92), "Frame.002", (("Input", "Group Input", "U Count"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1283.39, -166.69), "Frame.001", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math.002", "Value"), ("Value", "Math.002", "Value"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1708.47, -119.66), "Frame.002", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Math.003", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (1458.22, -292.11), "Frame.001", (("False", "Sample Index.004", "Value"), ("Switch", "Compare.002", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (1885.55, -187.57), "Frame.002", (("False", "Sample Index.005", "Value"), ("Switch", "Compare.003", "Result"), )),
            "Vector Math": ("ShaderNodeVectorMath", (677.47, -48.76), "Frame.001", (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1160.38, -48.55), "Frame.002", (("Vector", "Edge Vertices.001", "Position 1"), ("Vector#1", "Edge Vertices.001", "Position 2"), )),
        }