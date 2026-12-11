import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.utils.math_utils.SPCurveNormalFromDerivatives import SPCurveNormalFromDerivatives


class SPSegmentCorrectedNormals(CustomGeometryGroup):
    _name = "SP - Segment Corrected Normals"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        parameter_support = tree.inputs.geometry("Parameter Support")
        parameter = tree.inputs.float("Parameter", 0.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        segment_info = tree.inputs.bundle("Segment Info")
        axis = tree.inputs.vector("Axis", (0.0, 0.0, 1.0), description="Axis to rotate around", min_value=-1.0, max_value=1.0)
        is_flatpatch = tree.inputs.boolean("Is FlatPatch", False)
        offset_angle = tree.inputs.float("Offset Angle", 0.0, description="Angle to rotate the input vector by", subtype="ANGLE")
        normal = tree.outputs.vector("Normal")

        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": segment_cp, "Parameter Support": parameter_support}, Parameter=parameter, **{"Segment Info": segment_info}).props(width=180.0)
        compare = g.Compare(a=sp_segment_derivatives.o.acceleration, b=(0.0, 0.0, 0.0), epsilon=0.001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
        compare_1 = g.Compare(a=sp_segment_derivatives.o.jerk, b=(0.0, 0.0, 0.0), epsilon=0.001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
        boolean_math = compare.o.result & compare_1
        compare_2 = g.Compare(a=sp_segment_derivatives.o.velocity, b=(0.0, 0.0, 0.0), epsilon=0.000001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
        boolean_math_1 = compare_2.o.result & compare
        compare_3 = g.Compare(a=sp_segment_derivatives.o.snap, b=(0.0, 0.0, 0.0), epsilon=0.1, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
        integer_math = g.IntegerMath(value=g.IntegerMath(value=compare_2, value_001=boolean_math_1), value_001=boolean_math_1 & compare_1)
        index_switch = g.IndexSwitch.vector(integer_math, (sp_segment_derivatives.o.velocity, sp_segment_derivatives.o.acceleration, sp_segment_derivatives.o.jerk, sp_segment_derivatives.o.snap))
        integer_math_1 = g.IntegerMath(value=g.IntegerMath(value=compare, value_001=boolean_math), value_001=boolean_math & compare_3)
        index_switch_1 = g.IndexSwitch.vector(integer_math_1, (sp_segment_derivatives.o.acceleration, ((0.0, 0.0, 0.0) - sp_segment_derivatives.o.jerk).props(hide=True), sp_segment_derivatives.o.snap, (0.0, 0.0, 0.0)))
        with g.Frame("segment normal"):
            reroute = g.Reroute(input=index_switch.o.output).props(width=19.0)
            sp_curve_normal_from_derivatives = SPCurveNormalFromDerivatives(Velocity=reroute, Acceleration=index_switch_1).props(width=206.05)
            switch = is_flatpatch.switch.vector(sp_curve_normal_from_derivatives, g.VectorRotate(vector=reroute, axis=axis, angle=math.pi / 2))
        _combine_xyz = g.CombineXYZ(x=reroute.o.output.y, y=reroute.o.output.x)
        vector_math = g.VectorRotate(vector=switch, axis=reroute, angle=offset_angle).o.vector.normalize().props(hide=True)
        (0.0, 0.0, 0.0) - vector_math >> normal
        viewer = g.Viewer()
        viewer.items.geometry(segment_cp, "Segment CP")
        viewer.items.float(sp_segment_derivatives.o.snap.length(), "Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-34.42, 1027.82), None, (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (155.65, 971.57), None, (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (35.06, 623.4), None, (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (231.59, 514.56), None, (("Boolean", "Boolean Math.004", "Boolean"), ("Boolean#1", "Compare.005", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1434.99, -379.76), None, (("X", "Separate XYZ", "Y"), ("Y", "Separate XYZ", "X"), )),
            "Compare.002": ("FunctionNodeCompare", (-240.64, 892.72), None, (("A", "SP - Segment Derivatives.001", "Acceleration"), )),
            "Compare.003": ("FunctionNodeCompare", (-241.68, 622.45), None, (("A", "SP - Segment Derivatives.001", "Jerk"), )),
            "Compare.004": ("FunctionNodeCompare", (-240.64, 1166.27), None, (("A", "SP - Segment Derivatives.001", "Velocity"), )),
            "Compare.005": ("FunctionNodeCompare", (-244.61, 348.95), None, (("A", "SP - Segment Derivatives.001", "Snap"), )),
            "Frame.002": ("NodeFrame", (1298.56, 244.34), None, ()),
            "Group Input": ("NodeGroupInput", (-824.45, 72.07), None, ()),
            "Group Output": ("NodeGroupOutput", (2298.98, 80.35), None, (("Normal", "Vector Math.008", "Vector"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (903.29, 533.45), None, (("0", "SP - Segment Derivatives.001", "Velocity"), ("1", "SP - Segment Derivatives.001", "Acceleration"), ("2", "SP - Segment Derivatives.001", "Jerk"), ("3", "SP - Segment Derivatives.001", "Snap"), ("Index", "Integer Math.001", "Value"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (893.74, 298.12), None, (("0", "SP - Segment Derivatives.001", "Acceleration"), ("1", "Vector Math.011", "Vector"), ("2", "SP - Segment Derivatives.001", "Snap"), ("Index", "Integer Math.004", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (162.36, 1119.53), None, (("Value", "Compare.004", "Result"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (333.34, 1055.07), None, (("Value", "Integer Math", "Value"), ("Value#1", "Boolean Math.002", "Boolean"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (212.76, 706.89), None, (("Value", "Compare.002", "Result"), ("Value#1", "Boolean Math.004", "Boolean"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (409.29, 598.06), None, (("Value", "Integer Math.003", "Value"), ("Value#1", "Boolean Math.005", "Boolean"), )),
            "Reroute.001": ("NodeReroute", (35.21, -41.06), "Frame.002", (("Input", "Index Switch", "Output"), )),
            "SP - Segment Derivatives": ("GeometryNodeGroup", (103.49, -143.48), "Frame.002", (("Acceleration", "Index Switch.001", "Output"), ("Velocity", "Reroute.001", "Output"), )),
            "SP - Segment Derivatives.001": ("GeometryNodeGroup", (-565.07, 272.39), None, (("Control Geom", "Group Input", "Segment CP"), ("Parameter", "Group Input", "Parameter"), ("Parameter Support", "Group Input", "Parameter Support"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (1234.93, -397.05), None, (("Vector", "Reroute.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (363.49, -183.48), "Frame.002", (("False", "SP - Segment Derivatives", "Normal"), ("Switch", "Group Input", "Is FlatPatch"), ("True", "Vector Rotate.002", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-154.99, 64.95), None, (("Vector", "SP - Segment Derivatives.001", "Snap"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (2083.0, 53.52), None, (("Vector", "Vector Rotate.001", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (2083.0, 13.52), None, (("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (730.66, 181.49), None, (("Vector#1", "SP - Segment Derivatives.001", "Jerk"), )),
            "Vector Rotate.001": ("ShaderNodeVectorRotate", (1923.0, 93.52), None, (("Angle", "Group Input", "Offset Angle"), ("Axis", "Reroute.001", "Output"), ("Vector", "Switch.001", "Output"), )),
            "Vector Rotate.002": ("ShaderNodeVectorRotate", (96.01, -306.46), "Frame.002", (("Axis", "Group Input", "Axis"), ("Vector", "Reroute.001", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (68.04, 132.73), None, (("Segment CP", "Group Input", "Segment CP"), ("Value", "Vector Math", "Value"), )),
        }