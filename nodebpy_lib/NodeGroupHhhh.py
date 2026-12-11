from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSampleBezierSegmentPointCountTimes import SPSampleBezierSegmentPointCountTimes
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class NodeGroupHhhh(CustomGeometryGroup):
    _name = "NodeGroup hhhh"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.boolean("Input", False)
        input_1 = tree.inputs.geometry("Input")
        input_2 = tree.inputs.integer("Input", 0)
        input_3 = tree.inputs.boolean("Input", False)
        input_4 = tree.inputs.geometry("Input")
        input_5 = tree.inputs.integer("Input", 0)
        input_6 = tree.inputs.boolean("Input", False)
        input_7 = tree.inputs.geometry("Input")
        input_8 = tree.inputs.integer("Input", 0)
        geometry = tree.outputs.geometry("Geometry")
        u_count = tree.outputs.integer("U Count")
        v_count = tree.outputs.integer("V Count")

        position = g.Position()
        reroute = g.Reroute(input=input_5).props(width=19.0)
        reroute_1 = g.Reroute(input=input_8).props(width=19.0)
        reroute_2 = g.Reroute(input=input_2).props(width=19.0)
        with g.Frame("Highest curve p count"):
            integer_math = reroute_2.o.output.max(reroute).max(reroute_1.o.output.max(0)).max(g.IntegerMath.maximum().o.value.max(g.IntegerMath.maximum()))
        sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=g.Reroute(input=input_4).props(width=19.0), Iterations=(integer_math - reroute).props(hide=True))
        sp_raise_degree_bezier_segment_1 = SPRaiseDegreeBezierSegment(Geometry=g.Reroute(input=input_7).props(width=19.0), Iterations=(integer_math - reroute_1).props(hide=True))
        reroute_3 = g.Reroute(input=integer_math).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_3}, Index=g.Index())
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        sp_raise_degree_bezier_segment_2 = SPRaiseDegreeBezierSegment(Geometry=g.Reroute(input=input_1).props(width=19.0), Iterations=(integer_math - reroute_2).props(hide=True))
        sample_index = (
            SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment_2).props(width=300.0)
            >> g.SampleIndex.point.vector(value=position, index=reroute_5)
        )
        sample_index_1 = (
            SPSampleBezierSegmentPointCountTimes(Geometry=sp_raise_degree_bezier_segment).props(width=300.0)
            >> g.SampleIndex.point.vector(value=position, index=reroute_5)
        )
        sample_index_2 = (
            SPSampleBezierSegmentPointCountTimes(Geometry=SPSwitchCurveDirection(Geometry=sp_raise_degree_bezier_segment_1)).props(width=300.0)
            >> g.SampleIndex.point.vector(value=position, index=reroute_5)
        )
        index_switch = g.IndexSwitch.vector(sp_grid_coordinates.o.index_v, (g.Reroute(input=sample_index.o.value).props(width=19.0), g.Reroute(input=sample_index_1.o.value).props(width=19.0), g.Reroute(input=sample_index_2.o.value).props(width=19.0))).props(width=136.29)
        switch = g.Reroute(input=input_3).props(width=19.0).o.output.switch.integer(g.Reroute(input=input).props(width=19.0).o.output.switch.integer(true=1), 2)
        reroute_6 = g.Reroute(input=g.Reroute(input=input_6).props(width=19.0).o.output.switch.integer(switch, 3)).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        (
            SPGridMesh(**{"U Count": reroute_4, "V Count": reroute_7})
            >> g.SetPosition(position=index_switch)
            >> geometry
        )

        reroute_4 >> u_count
        reroute_7 >> v_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.002": ("NodeFrame", (-1504.06, -131.26), None, ()),
            "Group Input": ("NodeGroupInput", (-2163.8, 292.17), None, ()),
            "Group Output": ("NodeGroupOutput", (2030.16, -153.31), None, (("Geometry", "Set Position.001", "Geometry"), ("U Count", "Reroute.002", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (501.21, -333.76), None, (("Index", "Index", "Index"), ("U Count", "Reroute", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (211.5, 388.77), None, (("Geometry", "Group.012", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (211.5, 233.89), None, (("Geometry", "Group.013", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (211.5, 79.02), None, (("Geometry", "SP - Switch Curve Direction", "Geometry"), )),
            "Group.012": ("GeometryNodeGroup", (-279.89, 379.35), None, (("Geometry", "Reroute.012", "Output"), ("Iterations", "Integer Math.007", "Value"), )),
            "Group.013": ("GeometryNodeGroup", (-279.89, 225.34), None, (("Geometry", "Reroute.009", "Output"), ("Iterations", "Integer Math.015", "Value"), )),
            "Group.014": ("GeometryNodeGroup", (-279.89, 71.33), None, (("Geometry", "Reroute.008", "Output"), ("Iterations", "Integer Math.016", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (314.82, -546.12), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1224.78, 405.18), None, (("0", "Reroute.036", "Output"), ("1", "Reroute.035", "Output"), ("2", "Reroute.033", "Output"), ("Index", "Group.006", "Index V"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (-474.55, 279.75), None, (("Value", "Integer Math.014", "Value"), ("Value#1", "Reroute.011", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (39.48, -35.97), "Frame.002", (("Value", "Reroute.011", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (206.76, -107.27), "Frame.002", (("Value", "Integer Math.008", "Value"), ("Value#1", "Integer Math.010", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (37.08, -198.6), "Frame.002", (("Value", "Reroute.010", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (35.2, -365.08), "Frame.002", ()),
            "Integer Math.012": ("FunctionNodeIntegerMath", (30.27, -527.71), "Frame.002", ()),
            "Integer Math.013": ("FunctionNodeIntegerMath", (204.44, -415.13), "Frame.002", (("Value", "Integer Math.011", "Value"), ("Value#1", "Integer Math.012", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (362.38, -264.02), "Frame.002", (("Value", "Integer Math.009", "Value"), ("Value#1", "Integer Math.013", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (-474.55, 125.55), None, (("Value", "Integer Math.014", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (-474.55, -28.65), None, (("Value", "Integer Math.014", "Value"), ("Value#1", "Reroute.010", "Output"), )),
            "Position.002": ("GeometryNodeInputPosition", (424.0, -97.3), None, ()),
            "Reroute": ("NodeReroute", (323.01, -301.87), None, (("Input", "Integer Math.014", "Value"), )),
            "Reroute.001": ("NodeReroute", (1283.39, -254.46), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.002": ("NodeReroute", (1283.39, -219.46), None, (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (635.87, -216.33), None, (("Input", "Group.006", "Index U"), )),
            "Reroute.004": ("NodeReroute", (328.47, -419.81), None, (("Input", "Switch.007", "Output"), )),
            "Reroute.005": ("NodeReroute", (-1879.41, 92.48), None, (("Input", "Group Input", "Input#5"), )),
            "Reroute.006": ("NodeReroute", (-1874.24, 158.0), None, (("Input", "Group Input", "Input#3"), )),
            "Reroute.007": ("NodeReroute", (-1880.35, -18.02), None, (("Input", "Group Input", "Input#6"), )),
            "Reroute.008": ("NodeReroute", (-1880.35, -48.79), None, (("Input", "Group Input", "Input#7"), )),
            "Reroute.009": ("NodeReroute", (-1879.41, 121.53), None, (("Input", "Group Input", "Input#4"), )),
            "Reroute.010": ("NodeReroute", (-1880.35, -77.0), None, (("Input", "Group Input", "Input#8"), )),
            "Reroute.011": ("NodeReroute", (-1870.25, 253.01), None, (("Input", "Group Input", "Input#2"), )),
            "Reroute.012": ("NodeReroute", (-1870.07, 290.8), None, (("Input", "Group Input", "Input#1"), )),
            "Reroute.013": ("NodeReroute", (-1868.2, 337.16), None, (("Input", "Group Input", "Input"), )),
            "Reroute.033": ("NodeReroute", (949.67, 183.06), None, (("Input", "Sample Index.002", "Value"), )),
            "Reroute.035": ("NodeReroute", (949.67, 225.31), None, (("Input", "Sample Index.001", "Value"), )),
            "Reroute.036": ("NodeReroute", (949.67, 261.76), None, (("Input", "Sample Index", "Value"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (1433.0, 46.74), None, (("U Count", "Reroute.002", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "SP - Switch Curve Direction": ("GeometryNodeGroup", (-29.39, 52.28), None, (("Geometry", "Group.014", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (741.5, 511.58), None, (("Geometry", "Group.007", "Geometry"), ("Index", "Reroute.003", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (737.55, 287.11), None, (("Geometry", "Group.008", "Geometry"), ("Index", "Reroute.003", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (738.36, 59.16), None, (("Geometry", "Group.010", "Geometry"), ("Index", "Reroute.003", "Output"), ("Value", "Position.002", "Position"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1651.73, 185.4), None, (("Geometry", "SP - Grid Mesh", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (-1594.65, 658.97), None, (("Switch", "Reroute.013", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (-1410.37, 561.33), None, (("False", "Switch.005", "Output"), ("Switch", "Reroute.006", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (-1237.71, 453.03), None, (("False", "Switch.006", "Output"), ("Switch", "Reroute.007", "Output"), )),
        }