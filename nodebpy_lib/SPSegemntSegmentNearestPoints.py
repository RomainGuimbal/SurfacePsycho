from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Argmin import Argmin
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentSegmentNearestPointsSolve import SPSegmentSegmentNearestPointsSolve
from nodebpy_lib.utils.attribute_utils.SPSetSegmentResolution import SPSetSegmentResolution


class SPSegemntSegmentNearestPoints(CustomGeometryGroup):
    _name = "SP -  Segemnt-Segment Nearest Points"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment_info = tree.inputs.bundle("Segment Info")
        geometry_1 = tree.inputs.geometry("Geometry")
        segment_info_1 = tree.inputs.bundle("Segment Info")
        iterations = tree.inputs.integer("Iterations", 25, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0)
        factor_guess_1 = tree.outputs.float("Factor Guess 1")
        factor_guess_2 = tree.outputs.float("Factor Guess 2")

        with g.Frame("Initial Guess"):
            index = g.Index()
            integer = g.Integer(32)
            sp_set_segment_resolution = SPSetSegmentResolution(**{"Segment Info": segment_info_1}, Resolution=integer).props(width=180.0)
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": geometry_1, "Segment Info": sp_set_segment_resolution}).props(width=203.97)
            sp_set_segment_resolution_1 = SPSetSegmentResolution(**{"Segment Info": segment_info}, Resolution=integer).props(width=180.0)
            sp_evaluate_segment_1 = SPEvaluateSegment(**{"Segment CP": geometry, "Segment Info": sp_set_segment_resolution_1}).props(width=203.97)
            integer_math = (integer.o.integer + 1).props(hide=True)
            position = g.Position()
            reroute = g.Reroute(input=integer.o.integer).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(sp_evaluate_segment, position, index).props(hide=True)
            reroute_1 = g.Reroute(input=g.Reroute(input=sample_index.o.value).props(width=19.0).o.output).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.vector(sp_evaluate_segment_1, position, index).props(hide=True)
            reroute_2 = g.Reroute(input=g.Reroute(input=sample_index_1.o.value).props(width=19.0).o.output).props(width=19.0)
            evaluate_at_index = reroute_2.o.output.point.at(g.SampleNearest.point(sp_evaluate_segment_1, sample_index).props(hide=True)).props(hide=True)
            evaluate_at_index_1 = reroute_1.o.output.point.at(g.SampleNearest.point(sp_evaluate_segment, sample_index_1).props(hide=True)).props(hide=True)
            argmin = Argmin(Geometry=sp_evaluate_segment, Attribute=evaluate_at_index.distance(reroute_1).props(hide=True), **{"Point Count": integer_math})
            math_1 = argmin.o.argmin / reroute
            argmin_1 = Argmin(Geometry=sp_evaluate_segment_1, Attribute=evaluate_at_index_1.distance(reroute_2).props(hide=True), **{"Point Count": integer_math})
            math_2 = argmin_1.o.argmin / reroute
        sp_segment_segment_nearest_points_solve = SPSegmentSegmentNearestPointsSolve(**{"Geometry 1": geometry, "Initial Guess 1": math_2, "Segment Info 1": SPSetSegmentResolution(**{"Segment Info": segment_info}).props(width=180.0), "Geometry 2": geometry_1, "Initial Guess 2": math_1, "Segment Info 2": SPSetSegmentResolution(**{"Segment Info": segment_info_1}).props(width=180.0)}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent, "Sample Support": g.MeshLine(count=1, offset=(0.0, 0.0, 0.0)).props(hide=True)}).props(width=280.0)

        sp_segment_segment_nearest_points_solve >> factor_guess_1
        sp_segment_segment_nearest_points_solve.o.factor_guess_2 >> factor_guess_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Argmin": ("GeometryNodeGroup", (1681.59, -355.7), "Frame", (("Attribute", "Vector Math", "Value"), ("Geometry", "Group.002", "Meshed"), ("Point Count", "Integer Math", "Value"), )),
            "Argmin.001": ("GeometryNodeGroup", (1690.27, -158.1), "Frame", (("Attribute", "Vector Math.001", "Value"), ("Geometry", "Group.005", "Meshed"), ("Point Count", "Integer Math", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1383.96, -287.6), "Frame", (("Index", "Sample Nearest", "Index"), ("Value", "Reroute.002", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1383.96, -437.63), "Frame", (("Index", "Sample Nearest.001", "Index"), ("Value", "Reroute.007", "Output"), )),
            "Frame": ("NodeFrame", (-1084.24, 151.45), None, ()),
            "Group": ("GeometryNodeGroup", (1091.83, 533.78), None, (("Geometry 1", "Group Input", "Geometry"), ("Geometry 2", "Group Input", "Geometry#1"), ("Initial Guess 1", "Math.001", "Value"), ("Initial Guess 2", "Math", "Value"), ("Iterations", "Group Input", "Iterations"), ("Sample Support", "Mesh Line", "Mesh"), ("Segment Info 1", "Group.008", "Bundle"), ("Segment Info 2", "Group.007", "Bundle"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group Input": ("NodeGroupInput", (-1346.65, 365.16), None, ()),
            "Group Output": ("NodeGroupOutput", (1492.01, 461.58), None, (("Factor Guess 1", "Group", "Factor Guess 1"), ("Factor Guess 2", "Group", "Factor Guess 2"), )),
            "Group.002": ("GeometryNodeGroup", (538.9, -440.77), "Frame", (("Segment CP", "Group Input", "Geometry#1"), ("Segment Info", "Group.004", "Bundle"), )),
            "Group.004": ("GeometryNodeGroup", (305.79, -541.59), "Frame", (("Resolution", "Integer", "Integer"), ("Segment Info", "Group Input", "Segment Info#1"), )),
            "Group.005": ("GeometryNodeGroup", (539.74, -193.48), "Frame", (("Segment CP", "Group Input", "Geometry"), ("Segment Info", "Group.006", "Bundle"), )),
            "Group.006": ("GeometryNodeGroup", (309.96, -350.61), "Frame", (("Resolution", "Integer", "Integer"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group.007": ("GeometryNodeGroup", (191.63, 600.66), None, (("Segment Info", "Group Input", "Segment Info#1"), )),
            "Group.008": ("GeometryNodeGroup", (191.63, 743.35), None, (("Segment Info", "Group Input", "Segment Info"), )),
            "Index.001": ("GeometryNodeInputIndex", (775.05, -411.67), "Frame", ()),
            "Integer": ("FunctionNodeInputInt", (30.25, -663.15), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1423.92, -661.75), "Frame", (("Value", "Integer", "Integer"), )),
            "Math": ("ShaderNodeMath", (1923.17, -440.8), "Frame", (("Value", "Argmin", "Argmin"), ("Value#1", "Reroute.005", "Output"), )),
            "Math.001": ("ShaderNodeMath", (1940.28, -35.9), "Frame", (("Value", "Argmin.001", "Argmin"), ("Value#1", "Reroute.005", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (720.16, 454.42), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (773.6, -346.8), "Frame", ()),
            "Reroute.002": ("NodeReroute", (1282.44, -466.46), "Frame", (("Input", "Reroute.008", "Output"), )),
            "Reroute.005": ("NodeReroute", (1786.1, -712.78), "Frame", (("Input", "Integer", "Integer"), )),
            "Reroute.007": ("NodeReroute", (1288.34, -366.84), "Frame", (("Input", "Reroute.009", "Output"), )),
            "Reroute.008": ("NodeReroute", (1188.9, -353.02), "Frame", (("Input", "Sample Index.003", "Value"), )),
            "Reroute.009": ("NodeReroute", (1198.75, -475.6), "Frame", (("Input", "Sample Index.002", "Value"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (985.15, -473.55), "Frame", (("Geometry", "Group.002", "Meshed"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (982.91, -333.99), "Frame", (("Geometry", "Group.005", "Meshed"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (1165.48, -295.36), "Frame", (("Geometry", "Group.005", "Meshed"), ("Sample Position", "Sample Index.002", "Value"), )),
            "Sample Nearest.001": ("GeometryNodeSampleNearest", (1162.89, -523.7), "Frame", (("Geometry", "Group.002", "Meshed"), ("Sample Position", "Sample Index.003", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1383.96, -324.87), "Frame", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Reroute.007", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1383.96, -476.03), "Frame", (("Vector", "Evaluate at Index.001", "Value"), ("Vector#1", "Reroute.002", "Output"), )),
        }