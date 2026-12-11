import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot
from nodebpy_lib.utils.math_utils.SPAngleBetween2DVectors import SPAngleBetween2DVectors


class SPArcToNURBS(CustomGeometryGroup):
    _name = "SP - Arc to NURBS"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_nurbs_circle", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cvs = tree.inputs.geometry("CVs", description="Points to modify the positions of")
        input = tree.inputs.matrix("Input")
        as_beziers = tree.inputs.boolean("As Beziers", False, structure_type="SINGLE", force_non_field=True)
        cvs_1 = tree.outputs.geometry("CVs")

        position = g.Position()
        transform_geometry = g.TransformGeometry(geometry=cvs, transform=input.invert(), mode="Matrix").props(width=140.0)
        sample_index = g.SampleIndex.point.vector(transform_geometry, position, 2)
        sample_index_1 = g.SampleIndex.point.vector(transform_geometry, position, 1)
        vector = g.Vector((1.0, 0.0, 0.0)).props(label="P0")
        with g.Frame("Sweep angle"):
            reroute = g.Reroute(input=sample_index.o.value).props(width=19.0)
            reroute_1 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            with g.Frame("Which half plane"):
                output = g.Reroute(input=reroute.o.output).props(width=19.0).o.output
                output_1 = g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output
                compare = (output_1.x - 1.0) * output.y < output_1.y * (output.x - 1.0)
            reroute_2 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(width=19.0)
            switch = compare.switch.float(6.28319, -math.tau)
            sp_angle_between_2d_vectors = SPAngleBetween2DVectors(_named_links=[("Vector", g.Reroute(input=vector.o.vector).props(width=19.0)), ("Vector", reroute)]).props(width=220.0)
            reroute_3 = g.Reroute(input=sp_angle_between_2d_vectors.o.angle).props(width=19.0)
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            compare_1 = g.CombineXYZ(y=-1.0).o.vector.dot(reroute_2) < 0.0
            vector_math = g.CombineXYZ(x=reroute.o.output.y, y=(0.0 - reroute.o.output.x).props(hide=True)).o.vector.dot(reroute_2)
            compare_2 = vector_math > 0.0
            switch_1 = (reroute_3 < 0.0).switch.boolean((compare_1 & compare_2).props(width=110.72), (~(compare_1 | compare_2).props(width=110.72)).props(width=100.0, hide=True))
            switch_2 = switch_1.switch.float((reroute_4.o.output + switch).props(hide=True) % switch, reroute_4)
            math_1 = abs(switch_2)
        reroute_5 = g.Reroute(input=g.Reroute(input=compare).props(width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=math_1).props(width=19.0)
        with g.Frame("90° Arcs count"):
            float_to_integer = g.FloatToInteger(float=(reroute_7.o.output / (math.pi / 2)).props(hide=True), rounding_mode="FLOOR")
        with g.Frame("90° arcs"):
            index_switch = g.IndexSwitch.vector(g.Index(), ((1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0), (-1.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (-1.0, -1.0, 0.0), (0.0, -1.0, 0.0)))
            switch_3 = g.Switch.float(g.Index().props(hide=True).o.index % 2, 1.0, g.Math.inverse_square_root(2.0))
            store_named_attribute = (g.MeshLine(count=float_to_integer.o.integer * 2 + 1, offset=(0.0, 0.0, 0.0)) >> g.SetPosition(position=index_switch) >> g.StoreNamedAttribute.point.float(name="Weight", value=switch_3)).props(width=140.0)
            transform_geometry_1 = g.TransformGeometry(geometry=store_named_attribute, scale=(1.0, -1.0, 1.0)).props(width=140.0, hide=True)
            switch_4 = reroute_6.o.output.switch.geometry(store_named_attribute, transform_geometry_1)
        with g.Frame("Offest"):
            math_2 = (float_to_integer.o.integer * (math.pi / 2)).props(hide=True)
            switch_5 = reroute_5.o.output.switch.float(math_2, (0.0 - math_2).props(hide=True)).props(hide=True)
            vector_rotate = g.VectorRotate.axis_angle(sample_index, angle=switch_5, invert=True).props(label="P2")
        vector_math_1 = vector_rotate.o.vector.mul_add((0.5, 0.5, 0.0), (0.5, 0.0, 0.0)).props(label="M", hide=True)
        reroute_8 = g.Reroute(input=vector_math_1).props(width=19.0)
        with g.Frame():
            reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=(reroute_9.o.output.y / reroute_9.o.output.dot(vector)).props(hide=True)).props(label="Tan theta", width=19.0)
        vector_math_2 = vector_math_1.normalize().props(hide=True)
        vector_math_3 = g.Reroute(input=vector_math_2).props(label="S", width=19.0).o.output.distance(g.Reroute(input=vector_math_1).props(label="M", width=19.0))
        vector_math_4 = reroute_8.o.output.mul_add((-1.0, 1.0, 0.0), (1.0, 0.0, 0.0)).props(hide=True).length().props(hide=True)
        math_3 = (vector_math_4 * reroute_10).props(width=110.03, hide=True)
        switch_6 = reroute_6.o.output.switch.float(math_3, (0.0 - math_3).props(hide=True)).props(hide=True)
        reroute_11 = g.Reroute(input=(vector_math_3 / switch_6).props(hide=True)).props(label="s", width=19.0)
        with g.Frame("Weight"):
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            math_4 = (reroute_12.o.output / (1.0 - reroute_12).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            switch_7 = g.Compare.integer.equal(g.Index().props(width=100.0, hide=True), 1).o.result.switch.float(1.0, math_4)
        vector_math_5 = (vector_math_2 * (switch_6 + (1.0 - vector_math_3).props(hide=True)).props(hide=True)).props(label="P1")
        transform_geometry_2 = ((g.MeshLine(count=3, offset=(0.0, 0.0, 0.0)).props(hide=True) >> g.SetPosition(position=g.IndexSwitch.vector(g.Index(), (vector, vector_math_5, vector_rotate))) >> g.StoreNamedAttribute.point.float(name="Weight", value=switch_7)).props(width=140.0) >> g.TransformGeometry(rotation=g.CombineXYZ(z=switch_5).props(hide=True))).props(width=140.0, hide_inputs=["Mode", "Translation", "Scale", "Transform"])
        merge_by_distance = g.MergeByDistance(geometry=g.JoinGeometry((switch_4, transform_geometry_2)), distance=0.00001)
        with g.Frame("Knot"):
            index = g.Index()
            reroute_13 = g.Reroute(input=g.Reroute(input=float_to_integer.o.integer).props(width=19.0).o.output).props(width=19.0)
            integer_math = reroute_13.o.output + 1
            boolean_math = g.Compare.integer.equal(index, 0).o.result | g.Compare.integer.equal(index, integer_math)
            reroute_14 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            switch_8 = (index >= integer_math).switch.float(math.pi / 2 * g.Index(), math.pi / 2 * reroute_13 + (reroute_14.o.output % (math.pi / 2)).props(hide=True))
            math_5 = switch_8 / g.Reroute(input=reroute_14.o.output % math.tau).props(label="Knot range", width=19.0)
            reroute_15 = g.Reroute(input=merge_by_distance.o.geometry).props(width=19.0)
            sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": reroute_15, "Knot support": reroute_15, "Unique Knot": math_5}, Multiplicity=(index > integer_math).switch.integer(boolean_math.switch.integer(2, 3))).props(width=175.0)
        with g.Frame():
            boolean_math_1 = g.BooleanMath.l_not(g.Index().props(hide=True).o.index % 2).props(width=100.0, hide=True)
            store_named_attribute_1 = g.StoreNamedAttribute.point.boolean(merge_by_distance, boolean_math_1, "Endpoints", True).props(width=140.0)
        (
            (((as_beziers.switch.geometry(sp_store_segment_knot, store_named_attribute_1) >> g.TransformGeometry(transform=input, mode="Matrix")).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Type", value=1)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Degree", value=2)).props(width=140.0)
            >> cvs_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (890.06, -127.21), "Frame.006", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1463.36, -239.25), "Frame.001", (("Boolean", "Boolean Math.006", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (392.98, -108.87), "Frame.008", (("Boolean", "Integer Math.003", "Value"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (1345.98, -75.94), "Frame.001", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (1341.12, -209.81), "Frame.001", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1480.52, -29.28), None, (("Z", "Switch.009", "Output"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (763.6, -36.08), "Frame.001", ()),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (762.48, -226.8), "Frame.001", (("X", "Separate XYZ.002", "Y"), ("Y", "Math.016", "Value"), )),
            "Compare": ("FunctionNodeCompare", (704.06, -63.04), "Frame.006", (("A", "Index", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (707.74, -222.02), "Frame.006", (("A", "Index", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (989.85, -311.84), "Frame.006", (("A", "Index", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (154.51, -36.02), "Frame.004", (("A", "Index.006", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (758.06, -429.61), "Frame.006", (("A", "Index", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (1133.81, -58.46), "Frame.001", (("A", "Vector Math.009", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (1128.93, -227.63), "Frame.001", (("A", "Vector Math.010", "Value"), )),
            "Compare.009": ("FunctionNodeCompare", (917.8, -464.32), "Frame.001", (("A", "Reroute.013", "Output"), )),
            "Compare.012": ("FunctionNodeCompare", (683.14, -98.14), "Frame.005", (("A", "Math.021", "Value"), ("B", "Math.025", "Value"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (196.2, -35.95), "Frame.002", (("Float", "Math.004", "Value"), )),
            "Frame": ("NodeFrame", (140.48, 844.41), None, ()),
            "Frame.001": ("NodeFrame", (-3650.79, -280.55), None, ()),
            "Frame.002": ("NodeFrame", (-1303.41, -472.73), None, ()),
            "Frame.003": ("NodeFrame", (235.06, -303.85), None, ()),
            "Frame.004": ("NodeFrame", (1517.29, 917.51), None, ()),
            "Frame.005": ("NodeFrame", (196.42, -639.0), "Frame.001", ()),
            "Frame.006": ("NodeFrame", (2072.26, -860.26), None, ()),
            "Frame.007": ("NodeFrame", (-1005.88, 277.45), None, ()),
            "Frame.008": ("NodeFrame", (2885.29, 369.53), None, ()),
            "Group Input": ("NodeGroupInput", (-4468.25, -68.4), None, ()),
            "Group Output": ("NodeGroupOutput", (4935.22, 67.16), None, (("CVs", "Store Named Attribute.003", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (520.44, -161.59), "Frame.006", ()),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1493.72, 237.93), None, (("0", "Vector", "Vector"), ("1", "Vector Math.002", "Vector"), ("2", "Vector Rotate", "Vector"), ("Index", "Index.002", "Index"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (219.47, -343.68), "Frame.003", (("Index", "Index.003", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (367.7, -549.89), "Frame.003", ()),
            "Index.002": ("GeometryNodeInputIndex", (1140.96, 293.27), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (30.01, -384.97), "Frame.003", ()),
            "Index.004": ("GeometryNodeInputIndex", (324.28, -540.3), "Frame.006", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.44, -131.19), "Frame.008", ()),
            "Index.006": ("GeometryNodeInputIndex", (29.94, -135.1), "Frame.004", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (188.8, -170.03), "Frame.003", (("Value", "Float to Integer", "Integer"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (351.03, -167.53), "Frame.003", (("Value", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (535.09, -485.99), "Frame.003", (("Value", "Index.001", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (197.83, -67.29), "Frame.008", (("Value", "Index.005", "Index"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (508.3, -241.91), "Frame.006", (("Value", "Reroute.001", "Output"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (-4262.3, -27.91), None, (("Matrix", "Group Input", "Input"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (2543.84, -2.24), None, (("Geometry", "Switch.010", "Output"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (1198.21, 713.59), None, (("Value", "Vector Math.004", "Value"), ("Value#1", "Switch.006", "Output"), )),
            "Math.001": ("ShaderNodeMath", (29.98, -420.39), "Frame.007", (("Value", "Float to Integer", "Integer"), )),
            "Math.002": ("ShaderNodeMath", (1015.0, 508.44), None, (("Value", "Switch.006", "Output"), ("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1011.72, 472.36), None, (("Value#1", "Vector Math.004", "Value"), )),
            "Math.004": ("ShaderNodeMath", (30.18, -83.64), "Frame.002", (("Value", "Reroute.009", "Output"), )),
            "Math.005": ("ShaderNodeMath", (1126.9, -635.05), "Frame.006", (("Value", "Switch.003", "Output"), ("Value#1", "Reroute.008", "Output"), )),
            "Math.006": ("ShaderNodeMath", (1979.45, -317.23), "Frame.001", (("Value", "Switch.005", "Output"), )),
            "Math.007": ("ShaderNodeMath", (1364.12, -480.54), "Frame.001", (("Value", "Reroute.018", "Output"), ("Value#1", "Switch.011", "Output"), )),
            "Math.008": ("ShaderNodeMath", (748.81, -742.18), "Frame.006", (("Value", "Math.019", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.009": ("ShaderNodeMath", (502.53, -835.49), "Frame.006", (("Value", "Reroute.021", "Output"), )),
            "Math.010": ("ShaderNodeMath", (242.44, -116.37), "Frame", (("Value", "Separate XYZ.001", "Y"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.011": ("ShaderNodeMath", (563.24, -648.76), "Frame.003", ()),
            "Math.012": ("ShaderNodeMath", (427.53, -420.62), "Frame.007", (("Value#1", "Math.001", "Value"), )),
            "Math.013": ("ShaderNodeMath", (321.36, -279.51), "Frame.005", (("Value", "Separate XYZ.003", "X"), )),
            "Math.014": ("ShaderNodeMath", (713.7, -925.18), "Frame.006", (("Value", "Reroute.021", "Output"), )),
            "Math.015": ("ShaderNodeMath", (940.0, 740.0), None, (("Value#1", "Math.018", "Value"), )),
            "Math.016": ("ShaderNodeMath", (599.49, -308.79), "Frame.001", (("Value#1", "Separate XYZ.002", "X"), )),
            "Math.017": ("ShaderNodeMath", (540.35, -485.48), "Frame.006", (("Value#1", "Index.004", "Index"), )),
            "Math.018": ("ShaderNodeMath", (710.52, 854.75), None, (("Value", "Vector Math.006", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.019": ("ShaderNodeMath", (510.02, -653.67), "Frame.006", (("Value#1", "Reroute.001", "Output"), )),
            "Math.021": ("ShaderNodeMath", (517.65, -56.42), "Frame.005", (("Value", "Math.027", "Value"), ("Value#1", "Separate XYZ.003", "Y"), )),
            "Math.022": ("ShaderNodeMath", (190.49, -203.94), "Frame.004", (("Value", "Reroute", "Output"), ("Value#1", "Math.023", "Value"), )),
            "Math.023": ("ShaderNodeMath", (68.78, -221.67), "Frame.004", (("Value#1", "Reroute", "Output"), )),
            "Math.024": ("ShaderNodeMath", (1547.27, -457.67), "Frame.001", (("Value", "Math.007", "Value"), ("Value#1", "Switch.011", "Output"), )),
            "Math.025": ("ShaderNodeMath", (517.45, -229.34), "Frame.005", (("Value", "Separate XYZ.004", "Y"), ("Value#1", "Math.013", "Value"), )),
            "Math.027": ("ShaderNodeMath", (331.35, -36.01), "Frame.005", (("Value", "Separate XYZ.004", "X"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2726.93, -23.95), None, (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (509.18, -129.36), "Frame.003", (("Count", "Integer Math.001", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (1500.8, 299.15), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (-4140.68, -266.86), None, ()),
            "Reroute": ("NodeReroute", (39.01, -205.82), "Frame.004", (("Input", "Reroute.016", "Output"), )),
            "Reroute.001": ("NodeReroute", (329.08, -356.8), "Frame.006", (("Input", "Reroute.019", "Output"), )),
            "Reroute.002": ("NodeReroute", (70.76, 692.59), None, (("Input", "Vector Math.008", "Vector"), )),
            "Reroute.003": ("NodeReroute", (1423.34, -95.62), "Frame.006", (("Input", "Merge by Distance", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (35.21, -152.76), "Frame", (("Input", "Reroute.002", "Output"), )),
            "Reroute.005": ("NodeReroute", (381.09, 390.23), None, (("Input", "Vector Math.008", "Vector"), )),
            "Reroute.006": ("NodeReroute", (422.97, -125.51), "Frame", (("Input", "Math.010", "Value"), )),
            "Reroute.007": ("NodeReroute", (-1082.26, -1047.52), None, (("Input", "Compare.012", "Result"), )),
            "Reroute.008": ("NodeReroute", (1029.17, -958.74), "Frame.006", (("Input", "Math.014", "Value"), )),
            "Reroute.009": ("NodeReroute", (-1487.72, -633.53), None, (("Input", "Math.006", "Value"), )),
            "Reroute.010": ("NodeReroute", (35.57, -410.65), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.011": ("NodeReroute", (798.59, -188.17), "Frame.001", (("Input", "Reroute.012", "Output"), )),
            "Reroute.012": ("NodeReroute", (341.29, -200.87), "Frame.001", (("Input", "Reroute.024", "Output"), )),
            "Reroute.013": ("NodeReroute", (879.57, -449.38), "Frame.001", (("Input", "SP - Angle between 2D vectors", "Angle"), )),
            "Reroute.014": ("NodeReroute", (381.09, 415.4), None, (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.016": ("NodeReroute", (1427.37, 714.12), None, (("Input", "Math", "Value"), )),
            "Reroute.017": ("NodeReroute", (35.21, -100.01), "Frame.005", (("Input", "Reroute.024", "Output"), )),
            "Reroute.018": ("NodeReroute", (1310.71, -446.56), "Frame.001", (("Input", "Reroute.013", "Output"), )),
            "Reroute.019": ("NodeReroute", (50.91, -866.59), "Frame.006", (("Input", "Float to Integer", "Integer"), )),
            "Reroute.020": ("NodeReroute", (35.21, -134.01), "Frame.005", (("Input", "Reroute.023", "Output"), )),
            "Reroute.021": ("NodeReroute", (35.21, -954.05), "Frame.006", (("Input", "Reroute.009", "Output"), )),
            "Reroute.022": ("NodeReroute", (-747.11, -411.51), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.023": ("NodeReroute", (35.21, -369.09), "Frame.001", (("Input", "Sample Index.002", "Value"), )),
            "Reroute.024": ("NodeReroute", (45.28, -336.62), "Frame.001", (("Input", "Sample Index.003", "Value"), )),
            "Reroute.025": ("NodeReroute", (55.35, -304.14), "Frame.001", (("Input", "Vector", "Vector"), )),
            "SP - Angle between 2D vectors": ("GeometryNodeGroup", (396.06, -417.28), "Frame.001", (("Vector", "Reroute.025", "Output"), ("Vector#1", "Reroute.023", "Output"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (1527.25, -35.99), "Frame.006", (("Knot support", "Reroute.003", "Output"), ("Multiplicity", "Switch.002", "Output"), ("Segment CP", "Reroute.003", "Output"), ("Unique Knot", "Math.005", "Value"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-3873.66, -181.37), None, (("Geometry", "Transform Geometry.002", "Geometry"), ("Value", "Position.002", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-3866.85, 83.64), None, (("Geometry", "Transform Geometry.002", "Geometry"), ("Value", "Position.002", "Position"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (73.2, -30.26), "Frame", (("Vector", "Reroute.004", "Output"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (418.92, -234.43), "Frame.001", (("Vector", "Reroute.023", "Output"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (126.32, -215.88), "Frame.005", (("Vector", "Reroute.020", "Output"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (129.96, -86.06), "Frame.005", (("Vector", "Reroute.017", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (721.59, -345.77), "Frame.003", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch.002", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1687.78, 255.34), None, (("Geometry", "Mesh Line.001", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (554.36, -30.16), "Frame.008", (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Boolean Math.003", "Boolean"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (4602.73, 99.69), None, (("Geometry", "Transform Geometry", "Geometry"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (4768.47, 104.76), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1987.37, 438.53), None, (("Geometry", "Set Position.001", "Geometry"), ("Value", "Switch.007", "Output"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (914.9, -322.82), "Frame.003", (("Geometry", "Set Position", "Geometry"), ("Value", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (730.71, -552.29), "Frame.003", (("Switch", "Integer Math.002", "Value"), ("True", "Math.011", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (1057.74, -117.53), "Frame.006", (("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.002": ("GeometryNodeSwitch", (1266.33, -219.32), "Frame.006", (("False", "Switch.001", "Output"), ("Switch", "Compare.002", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (907.61, -548.28), "Frame.006", (("False", "Math.017", "Value"), ("Switch", "Compare.005", "Result"), ("True", "Math.008", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (4092.64, -191.84), None, (("False", "SP - Store Segment Knot", "Segment CP"), ("Switch", "Group Input", "As Beziers"), ("True", "Store Named Attribute", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (1799.51, -309.98), "Frame.001", (("False", "Math.024", "Value"), ("Switch", "Switch.008", "Output"), ("True", "Reroute.018", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (940.0, 780.0), None, (("False", "Math.018", "Value"), ("Switch", "Reroute.010", "Output"), ("True", "Math.015", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (316.87, -91.71), "Frame.004", (("Switch", "Compare.004", "Result"), ("True", "Math.022", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (1600.35, -114.15), "Frame.001", (("False", "Boolean Math.005", "Boolean"), ("Switch", "Compare.009", "Result"), ("True", "Boolean Math.002", "Boolean"), )),
            "Switch.009": ("GeometryNodeSwitch", (429.58, -377.92), "Frame.007", (("False", "Math.001", "Value"), ("Switch", "Reroute.022", "Output"), ("True", "Math.012", "Value"), )),
            "Switch.010": ("GeometryNodeSwitch", (1404.94, -36.15), "Frame.003", (("False", "Store Named Attribute.006", "Geometry"), ("Switch", "Reroute.010", "Output"), ("True", "Transform Geometry.003", "Geometry"), )),
            "Switch.011": ("GeometryNodeSwitch", (1124.75, -543.73), "Frame.001", (("Switch", "Compare.012", "Result"), )),
            "Transform Geometry": ("GeometryNodeTransform", (4397.85, 36.89), None, (("Geometry", "Switch.004", "Output"), ("Transform", "Group Input", "Input"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (2195.37, 315.41), None, (("Geometry", "Store Named Attribute.005", "Geometry"), ("Rotation", "Combine XYZ", "Vector"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (-4098.06, -2.1), None, (("Geometry", "Group Input", "CVs"), ("Transform", "Invert Matrix", "Matrix"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (1404.94, -216.15), "Frame.003", (("Geometry", "Store Named Attribute.006", "Geometry"), )),
            "Vector": ("FunctionNodeInputVector", (-3855.01, 306.14), None, ()),
            "Vector Math.001": ("ShaderNodeVectorMath", (127.07, 525.21), None, (("Vector", "Vector Math.008", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1194.75, 637.53), None, (("Scale", "Math.002", "Value"), ("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (73.38, -132.09), "Frame", (("Vector", "Reroute.004", "Output"), ("Vector#1", "Vector", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (428.55, 496.93), None, (("Vector", "Reroute.014", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (137.0, 907.82), None, (("Vector", "Reroute.002", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (308.61, 913.56), None, (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (-172.04, 456.88), None, (("Vector", "Vector Rotate", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (954.71, -59.06), "Frame.001", (("Vector", "Combine XYZ.002", "Vector"), ("Vector#1", "Reroute.011", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (940.78, -228.79), "Frame.001", (("Vector", "Combine XYZ.003", "Vector"), ("Vector#1", "Reroute.011", "Output"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (605.0, -35.96), "Frame.007", (("Angle", "Switch.009", "Output"), ("Vector", "Sample Index.002", "Value"), )),
        }