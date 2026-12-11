from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPWrapBasisMatrix(CustomGeometryGroup):
    _name = "SP - Wrap Basis Matrix "
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        virtual_cp_count = tree.inputs.integer("virtual cp count", 0)
        cp_count = tree.inputs.integer("cp count", 0)
        degree = tree.inputs.integer("Degree", 0)
        basis_support = tree.inputs.geometry("basis support")
        basis = tree.inputs.float("Basis", 0.0)
        cp_index = tree.outputs.integer("CP Index", description="Column of vertex (0,1,2,0,1,2...)")
        t_index = tree.outputs.integer("t Index", description="Row of vertex (0,0,0,1,1,1...)")
        basis_1 = tree.outputs.float("Basis")
        has_solution = tree.outputs.boolean("Has solution")

        with g.Frame():
            boolean_math = g.BooleanMath.nor((cp_count % 2).props(hide=True), (degree % 2).props(hide=True)).props(hide=True)
            boolean_math_1 = (~boolean_math.o.boolean).props(hide=True)
            _warning = g.Warning(show=boolean_math, message="No solution for even degree and even point count").props(width=336.0)
        reroute = g.Reroute(input=basis_support).props(width=19.0)
        reroute_1 = g.Reroute(input=degree).props(width=19.0)
        with g.Frame("Wrap grid"):
            reroute_2 = g.Reroute(input=virtual_cp_count).props(width=19.0)
            reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_2}).props(width=150.26)
            integer_math = ((sp_grid_coordinates.o.index_u - reroute_3) % reroute_2).props(hide=True)
            evaluate_at_index = g.Reroute(input=basis).props(width=19.0).o.output.point.at(integer_math + sp_grid_coordinates.o.index_v * reroute_2)
            switch = (sp_grid_coordinates.o.index_u < reroute_3).switch.float(true=evaluate_at_index)
        reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        g.Reroute(input=boolean_math_1).props(width=19.0) >> has_solution
        reroute_5 = g.Reroute(input=cp_count).props(width=19.0)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": cp_count, "n (col count)": virtual_cp_count}, Matrix=integer_math)
        sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": reroute_5}).props(width=150.26)
        math_1 = (basis + switch).props(hide=True)
        with g.Frame("crop grid"):
            (
                reroute
                >> g.SampleIndex.point.float(value=math_1, index=reroute_4.o.output * (g.Index().o.index // reroute_5) + g.Index())
                >> basis_1
            )
        _viewer = g.Viewer()

        sp_grid_coordinates_1 >> cp_index
        sp_grid_coordinates_1.o.index_v >> t_index

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (218.33, -121.91), "Frame.002", (("Boolean", "Integer Math.002", "Value"), ("Boolean#1", "Integer Math.009", "Value"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (409.05, -33.99), "Frame.002", (("Boolean", "Boolean Math", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (857.32, -35.93), "Frame.001", (("A", "SP - Grid Coordinates", "Index U"), ("B", "Reroute.002", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (850.56, -205.29), "Frame.001", (("Index", "Integer Math", "Value"), ("Value", "Reroute.004", "Output"), )),
            "Frame": ("NodeFrame", (486.53, -164.61), None, ()),
            "Frame.001": ("NodeFrame", (-829.89, -109.02), None, ()),
            "Frame.002": ("NodeFrame", (397.59, -630.21), None, ()),
            "Group Input": ("NodeGroupInput", (-1109.19, 53.5), None, ()),
            "Group Output": ("NodeGroupOutput", (1483.23, 32.46), None, (("Basis", "Sample Index", "Value"), ("CP Index", "SP - Grid Coordinates.002", "Index U"), ("Has solution", "Reroute.006", "Output"), ("t Index", "SP - Grid Coordinates.002", "Index V"), )),
            "Group.001": ("GeometryNodeGroup", (-106.38, 198.25), None, (("Matrix", "Integer Math.003", "Value"), ("m (row count)", "Group Input", "cp count"), ("n (col count)", "Group Input", "virtual cp count"), )),
            "Index.001": ("GeometryNodeInputIndex", (30.25, -215.41), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (376.6, -294.92), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (666.71, -202.95), "Frame.001", (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (332.17, -150.27), "Frame.001", (("Value", "SP - Grid Coordinates", "Index U"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (33.58, -101.63), "Frame.002", (("Value", "Group Input", "cp count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (489.99, -218.06), "Frame.001", (("Value", "Integer Math.001", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (331.58, -285.79), "Frame.001", (("Value", "SP - Grid Coordinates", "Index V"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (562.67, -184.08), "Frame", (("Value", "Integer Math.007", "Value"), ("Value#1", "Index.002", "Index"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (386.63, -152.34), "Frame", (("Value", "Reroute.003", "Output"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (199.78, -215.92), "Frame", (("Value", "Index.001", "Index"), ("Value#1", "Reroute.021", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (30.01, -139.46), "Frame.002", (("Value", "Group Input", "Degree"), )),
            "Math.004": ("ShaderNodeMath", (674.79, -59.9), None, (("Value", "Group Input", "Basis"), ("Value#1", "Switch.003", "Output"), )),
            "Reroute": ("NodeReroute", (812.87, -37.48), None, (("Input", "Group Input", "basis support"), )),
            "Reroute.001": ("NodeReroute", (35.21, -58.31), "Frame.001", (("Input", "Group Input", "virtual cp count"), )),
            "Reroute.002": ("NodeReroute", (274.55, -102.13), "Frame.001", (("Input", "Reroute.005", "Output"), )),
            "Reroute.003": ("NodeReroute", (422.0, 116.58), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -113.93), "Frame.001", (("Input", "Group Input", "Basis"), )),
            "Reroute.005": ("NodeReroute", (-786.27, 111.63), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.006": ("NodeReroute", (1410.13, -612.23), None, (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.021": ("NodeReroute", (320.75, 9.06), None, (("Input", "Group Input", "cp count"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (100.6, -154.91), "Frame.001", (("U Count", "Reroute.001", "Output"), )),
            "SP - Grid Coordinates.002": ("GeometryNodeGroup", (1026.96, 189.17), None, (("U Count", "Reroute.021", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (754.84, -35.89), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Math.004", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (1042.25, -115.43), "Frame.001", (("Switch", "Compare", "Result"), ("True", "Evaluate at Index", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (110.75, 299.09), None, ()),
            "Warning": ("GeometryNodeWarning", (409.37, -72.58), "Frame.002", (("Show", "Boolean Math", "Boolean"), )),
        }