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