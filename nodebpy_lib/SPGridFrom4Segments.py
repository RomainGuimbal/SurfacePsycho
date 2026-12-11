from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPGridFrom4Segments(CustomGeometryGroup):
    _name = "SP - Grid from 4 Segments"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        side_0 = tree.inputs.geometry("Side 0")
        side_1 = tree.inputs.geometry("Side 1")
        side_2 = tree.inputs.geometry("Side 2")
        side_3 = tree.inputs.geometry("Side 3")
        grid = tree.outputs.geometry("Grid")
        u_count = tree.outputs.integer("U Count")
        v_count = tree.outputs.integer("V Count")

        position = g.Position()
        position_1 = g.Position()
        with g.Frame():
            reroute = g.Reroute(input=side_0).props(width=19.0)
            domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_1 = g.Reroute(input=side_2).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = domain_size.o.point_count.max(domain_size_1.o.point_count)
            sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=reroute, Iterations=integer_math - domain_size.o.point_count)
            sp_raise_degree_bezier_segment_1 = SPRaiseDegreeBezierSegment(Geometry=reroute_1, Iterations=integer_math - domain_size_1.o.point_count)
        reroute_2 = g.Reroute(input=integer_math).props(width=19.0)
        with g.Frame():
            reroute_3 = g.Reroute(input=side_1).props(width=19.0)
            domain_size_2 = g.DomainSize(reroute_3).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_4 = g.Reroute(input=side_3).props(width=19.0)
            domain_size_3 = g.DomainSize(reroute_4).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math_1 = domain_size_2.o.point_count.max(domain_size_3.o.point_count)
            sp_raise_degree_bezier_segment_2 = SPRaiseDegreeBezierSegment(Geometry=reroute_3, Iterations=integer_math_1 - domain_size_2.o.point_count)
            sp_raise_degree_bezier_segment_3 = SPRaiseDegreeBezierSegment(Geometry=reroute_4, Iterations=integer_math_1 - domain_size_3.o.point_count)
        reroute_5 = g.Reroute(input=integer_math_1).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_2})
        with g.Frame():
            compare = g.Compare.integer.not_equal(sp_grid_coordinates.o.index_v, 0)
            boolean_math = g.Compare.integer.equal(sp_grid_coordinates.o.index_u, 0).o.result & compare
            boolean_math_1 = g.Compare.integer.equal(sp_grid_coordinates.o.index_v, reroute_5.o.output - 1).o.result | boolean_math
            boolean_math_2 = compare.o.result | g.Compare.integer.equal(sp_grid_coordinates.o.index_u, reroute_2.o.output - 1)
            integer_math_2 = g.IntegerMath(value=g.IntegerMath(value=boolean_math_2, value_001=boolean_math_1), value_001=boolean_math)
        sample_index = (
            sp_raise_degree_bezier_segment
            >> g.SampleIndex.point.vector(value=position, index=sp_grid_coordinates.o.index_u)
        )
        sample_index_1 = (
            sp_raise_degree_bezier_segment_1
            >> g.SampleIndex.point.vector(value=position, index=reroute_2.o.output - 1 - sp_grid_coordinates.o.index_u)
        )
        sample_index_2 = (
            sp_raise_degree_bezier_segment_2
            >> g.SampleIndex.point.vector(value=position_1, index=sp_grid_coordinates.o.index_v)
        )
        sample_index_3 = (
            sp_raise_degree_bezier_segment_3
            >> g.SampleIndex.point.vector(value=position_1, index=reroute_5.o.output - 1 - sp_grid_coordinates.o.index_v)
        )
        index_switch = g.IndexSwitch.vector(integer_math_2, (sample_index, sample_index_2, sample_index_1, sample_index_3))
        set_position = (
            SPGridMesh(**{"U Count": reroute_2, "V Count": reroute_5}).props(width=180.0)
            >> g.SetPosition(position=index_switch)
        )
        viewer = g.Viewer()
        viewer.items.geometry(set_position, "Geometry")
        viewer.items.integer(g.Index(), "Index")

        set_position >> grid
        reroute_2 >> u_count
        reroute_5 >> v_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (392.34, -430.57), "Frame.002", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (404.5, -30.36), "Frame.002", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (543.6, -283.26), "Frame.002", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Compare.002": ("FunctionNodeCompare", (194.87, -41.56), "Frame.002", (("A", "SP - Grid Coordinates", "Index V"), )),
            "Compare.003": ("FunctionNodeCompare", (194.87, -363.89), "Frame.002", (("A", "SP - Grid Coordinates", "Index V"), ("B", "Integer Math.004", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (194.87, -525.06), "Frame.002", (("A", "SP - Grid Coordinates", "Index U"), )),
            "Compare.005": ("FunctionNodeCompare", (194.87, -202.72), "Frame.002", (("A", "SP - Grid Coordinates", "Index U"), ("B", "Integer Math.006", "Value"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (45.48, -106.35), "Frame", (("Geometry", "Reroute.006", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (62.74, -370.08), "Frame", (("Geometry", "Reroute.007", "Output"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (45.42, -106.41), "Frame.001", (("Geometry", "Reroute.008", "Output"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (62.68, -370.14), "Frame.001", (("Geometry", "Reroute.009", "Output"), )),
            "Frame": ("NodeFrame", (-1574.99, -227.12), None, ()),
            "Frame.001": ("NodeFrame", (-1568.34, -791.47), None, ()),
            "Frame.002": ("NodeFrame", (-140.29, 909.0), None, ()),
            "Group Input": ("NodeGroupInput", (-1971.62, -80.37), None, ()),
            "Group Output": ("NodeGroupOutput", (2012.11, 624.87), None, (("Grid", "Set Position", "Geometry"), ("U Count", "Reroute", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-243.47, 1181.11), None, (("U Count", "Reroute", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (518.81, -30.27), "Frame", (("Geometry", "Reroute.006", "Output"), ("Iterations", "Integer Math.008", "Value"), )),
            "Group.005": ("GeometryNodeGroup", (518.81, -361.54), "Frame", (("Geometry", "Reroute.007", "Output"), ("Iterations", "Integer Math.009", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (504.31, -30.34), "Frame.001", (("Geometry", "Reroute.008", "Output"), ("Iterations", "Integer Math.011", "Value"), )),
            "Group.007": ("GeometryNodeGroup", (504.31, -362.98), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Iterations", "Integer Math.012", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (430.84, -1008.01), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1199.77, 297.38), None, (("0", "Sample Index", "Value"), ("1", "Sample Index.002", "Value"), ("2", "Sample Index.001", "Value"), ("3", "Sample Index.003", "Value"), ("Index", "Integer Math.005", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (559.92, -616.96), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "SP - Grid Coordinates", "Index V"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (400.54, -610.85), None, (("Value", "Reroute.001", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (544.19, -130.07), None, (("Value", "Integer Math.013", "Value"), ("Value#1", "SP - Grid Coordinates", "Index U"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (722.39, -150.54), "Frame.002", (("Value", "Boolean Math.001", "Boolean"), ("Value#1", "Boolean Math.002", "Boolean"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.42, -439.51), "Frame.002", (("Value", "Reroute.001", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (898.23, -221.42), "Frame.002", (("Value", "Integer Math.003", "Value"), ("Value#1", "Boolean Math", "Boolean"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.42, -303.16), "Frame.002", (("Value", "Reroute", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (274.36, -233.42), "Frame", (("Value", "Domain Size.001", "Point Count"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (277.49, -94.1), "Frame", (("Value", "Integer Math.007", "Value"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (272.01, -366.48), "Frame", (("Value", "Integer Math.007", "Value"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (274.3, -233.48), "Frame.001", (("Value", "Domain Size.003", "Point Count"), ("Value#1", "Domain Size.004", "Point Count"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (277.43, -94.16), "Frame.001", (("Value", "Integer Math.010", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (271.95, -366.54), "Frame.001", (("Value", "Integer Math.010", "Value"), ("Value#1", "Domain Size.004", "Point Count"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (352.34, -115.22), None, (("Value", "Reroute", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (541.78, -48.57), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (560.68, -535.47), None, ()),
            "Reroute": ("NodeReroute", (-869.06, -83.38), None, (("Input", "Integer Math.007", "Value"), )),
            "Reroute.001": ("NodeReroute", (-863.67, -108.51), None, (("Input", "Integer Math.010", "Value"), )),
            "Reroute.006": ("NodeReroute", (35.21, -87.82), "Frame", (("Input", "Group Input", "Side 0"), )),
            "Reroute.007": ("NodeReroute", (48.64, -391.93), "Frame", (("Input", "Group Input", "Side 2"), )),
            "Reroute.008": ("NodeReroute", (35.21, -90.98), "Frame.001", (("Input", "Group Input", "Side 1"), )),
            "Reroute.009": ("NodeReroute", (42.24, -392.85), "Frame.001", (("Input", "Group Input", "Side 3"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (-544.11, 132.3), None, (("U Count", "Reroute", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (805.2, 106.09), None, (("Geometry", "Group.004", "Geometry"), ("Index", "SP - Grid Coordinates", "Index U"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (804.24, -106.83), None, (("Geometry", "Group.005", "Geometry"), ("Index", "Integer Math.002", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (795.39, -331.93), None, (("Geometry", "Group.006", "Geometry"), ("Index", "SP - Grid Coordinates", "Index V"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (794.43, -544.85), None, (("Geometry", "Group.007", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Position.001", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (1456.36, 885.9), None, (("Geometry", "Group.003", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (1617.59, 1008.0), None, (("Geometry", "Set Position", "Geometry"), ("Index", "Index", "Index"), )),
        }