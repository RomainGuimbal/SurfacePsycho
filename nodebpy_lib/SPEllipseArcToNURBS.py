import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReprojectEllipseArcEndsIntern import SPReprojectEllipseArcEndsIntern
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot
from nodebpy_lib.utils.math_utils.SPAngleBetween2DVectors import SPAngleBetween2DVectors


class SPEllipseArcToNURBS(CustomGeometryGroup):
    _name = "SP - Ellipse Arc to NURBS"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_nurbs_circle", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP", description="Points to modify the positions of")
        input = tree.inputs.matrix("Input")
        as_beziers = tree.inputs.boolean("As Beziers", False, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        position = g.Position()
        transform_geometry = (SPReprojectEllipseArcEndsIntern(CP=cp).props(width=285.91) >> g.TransformGeometry(transform=input.invert(), mode="Matrix")).props(width=140.0)
        reroute = g.Reroute(input=g.SampleIndex.point.vector(transform_geometry, position, 4).o.value).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(transform_geometry, position, 1)
        sample_index_1 = g.SampleIndex.point.vector(transform_geometry, position)
        reroute_2 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        sp_angle_between_2d_vectors = SPAngleBetween2DVectors(_named_links=[("Vector", reroute_2), ("Vector", reroute_1)]).props(width=220.0)
        with g.Frame("90° Arcs count"):
            _math_1 = (sp_angle_between_2d_vectors.o.angle % math.tau / (math.pi / 2)).floor()
        math_2 = (sp_angle_between_2d_vectors.o.angle - (sp_angle_between_2d_vectors.o.angle % (math.pi / 2)).props(label="2 theta")).props(hide=True)
        _sp_angle_between_2d_vectors_1 = SPAngleBetween2DVectors(_named_links=[("Vector", reroute_2), ("Vector", reroute_1)]).props(width=220.0)
        vector = g.Vector((1.0, 0.0, 0.0)).props(label="P0")
        with g.Frame("Sweep angle"):
            reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_5 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            with g.Frame("Which half plane"):
                output = g.Reroute(input=reroute_4.o.output).props(width=19.0).o.output
                output_1 = g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output
                compare = (output_1.x - 1.0) * output.y < output_1.y * (output.x - 1.0)
            reroute_6 = g.Reroute(input=g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output).props(width=19.0)
            switch = compare.switch.float(6.28319, -math.tau)
            sp_angle_between_2d_vectors_2 = SPAngleBetween2DVectors(_named_links=[("Vector", g.Reroute(input=vector.o.vector).props(width=19.0)), ("Vector", reroute_4)]).props(width=220.0)
            reroute_7 = g.Reroute(input=sp_angle_between_2d_vectors_2.o.angle).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            compare_1 = g.CombineXYZ(y=-1.0).o.vector.dot(reroute_6) < 0.0
            vector_math = g.CombineXYZ(x=reroute_4.o.output.y, y=(0.0 - reroute_4.o.output.x).props(hide=True)).o.vector.dot(reroute_6)
            compare_2 = vector_math > 0.0
            switch_1 = (reroute_7 < 0.0).switch.boolean((compare_1 & compare_2).props(width=110.72), (~(compare_1 | compare_2).props(width=110.72)).props(width=100.0, hide=True))
            switch_2 = switch_1.switch.float((reroute_8.o.output + switch).props(hide=True) % switch, reroute_8)
            math_3 = abs(switch_2)
        reroute_9 = g.Reroute(input=g.Reroute(input=compare).props(width=19.0).o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=math_3).props(width=19.0)
        with g.Frame("90° Arcs count"):
            float_to_integer = g.FloatToInteger(float=(reroute_11.o.output / (math.pi / 2)).props(hide=True), rounding_mode="FLOOR")
        with g.Frame("90° arcs"):
            index_switch = g.IndexSwitch.vector(g.Index(), ((1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0), (-1.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (-1.0, -1.0, 0.0), (0.0, -1.0, 0.0)))
            switch_3 = g.Switch.float(g.Index().props(hide=True).o.index % 2, 1.0, g.Math.inverse_square_root(2.0))
            store_named_attribute = (g.MeshLine(count=float_to_integer.o.integer * 2 + 1, offset=(0.0, 0.0, 0.0)) >> g.SetPosition(position=index_switch) >> g.StoreNamedAttribute.point.float(name="Weight", value=switch_3)).props(width=140.0)
            transform_geometry_1 = g.TransformGeometry(geometry=store_named_attribute, scale=(1.0, -1.0, 1.0)).props(width=140.0, hide=True)
            switch_4 = reroute_10.o.output.switch.geometry(store_named_attribute, transform_geometry_1)
        with g.Frame("Offest"):
            math_4 = (float_to_integer.o.integer * (math.pi / 2)).props(hide=True)
            switch_5 = reroute_9.o.output.switch.float(math_4, (0.0 - math_4).props(hide=True)).props(hide=True)
            vector_rotate = g.VectorRotate.axis_angle(reroute, angle=switch_5, invert=True).props(label="P2")
        vector_rotate_1 = g.VectorRotate.axis_angle(reroute_1, angle=math_2, invert=True).props(label="P2")
        mix = g.Mix.vector(0.5, reroute_2, vector_rotate_1).props(label="M", hide=True)
        with g.Frame():
            reroute_12 = g.Reroute(input=mix.o.result_vector).props(width=19.0)
            math_5 = reroute_3.o.output.x * reroute_12.o.output.y - reroute_3.o.output.y * reroute_12.o.output.x
            reroute_13 = g.Reroute(input=(math_5 / reroute_12.o.output.dot(reroute_3)).props(hide=True)).props(label="Tan theta", width=19.0)
        vector_math_1 = mix.o.result_vector.normalize().props(hide=True)
        math_6 = (mix.o.result_vector.distance(reroute_3) * reroute_13).props(width=110.03, hide=True)
        vector_math_2 = g.Reroute(input=vector_math_1).props(label="S", width=19.0).o.output.distance(g.Reroute(input=mix.o.result_vector).props(label="M", width=19.0))
        reroute_14 = g.Reroute(input=(vector_math_2 / math_6).props(hide=True)).props(label="s", width=19.0)
        with g.Frame("Weight"):
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            math_7 = (reroute_15.o.output / (1.0 - reroute_15).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            switch_6 = g.Compare.integer.equal(g.Index().props(width=100.0, hide=True), 1).o.result.switch.float(1.0, math_7)
        vector_math_3 = (vector_math_1 * (math_6 + (1.0 - vector_math_2).props(hide=True)).props(hide=True)).props(label="P1")
        _store_named_attribute_1 = (g.MeshLine(count=3, offset=(0.0, 0.0, 0.0)).props(hide=True) >> g.SetPosition(position=g.IndexSwitch.vector(g.Index(), (reroute_2, vector_math_3, vector_rotate_1))) >> g.StoreNamedAttribute.point.float(name="Weight", value=switch_6)).props(width=140.0)
        reroute_16 = g.Reroute(input=g.Mix.vector(0.5, sample_index_1, vector_rotate).props(hide=True).o.result_vector).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        with g.Frame():
            reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
            reroute_19 = g.Reroute(input=(reroute_18.o.output.y / reroute_18.o.output.dot(vector)).props(hide=True)).props(label="Tan theta", width=19.0)
        vector_math_4 = reroute_16.o.output.normalize().props(hide=True)
        vector_math_5 = g.Reroute(input=vector_math_4).props(label="S", width=19.0).o.output.distance(g.Reroute(input=reroute_16.o.output).props(label="M", width=19.0))
        vector_math_6 = reroute_17.o.output.mul_add((-1.0, 1.0, 0.0), (1.0, 0.0, 0.0)).props(hide=True).length().props(hide=True)
        math_8 = (vector_math_6 * reroute_19).props(width=110.03, hide=True)
        switch_7 = reroute_10.o.output.switch.float(math_8, (0.0 - math_8).props(hide=True)).props(hide=True)
        reroute_20 = g.Reroute(input=(vector_math_5 / switch_7).props(hide=True)).props(label="s", width=19.0)
        with g.Frame("Weight"):
            reroute_21 = g.Reroute(input=reroute_20.o.output).props(width=19.0)
            math_9 = (reroute_21.o.output / (1.0 - reroute_21).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            switch_8 = g.Compare.integer.equal(g.Index().props(width=100.0, hide=True), 1).o.result.switch.float(1.0, math_9)
        vector_math_7 = (vector_math_4 * (switch_7 + (1.0 - vector_math_5).props(hide=True)).props(hide=True)).props(label="P1")
        transform_geometry_2 = ((g.MeshLine(count=3, offset=(0.0, 0.0, 0.0)).props(hide=True) >> g.SetPosition(position=g.IndexSwitch.vector(g.Index(), (vector, vector_math_7, vector_rotate))) >> g.StoreNamedAttribute.point.float(name="Weight", value=switch_8)).props(width=140.0) >> g.TransformGeometry(rotation=g.CombineXYZ(z=switch_5).props(hide=True))).props(width=140.0, hide_inputs=["Mode", "Translation", "Scale", "Transform"])
        merge_by_distance = g.MergeByDistance(geometry=g.JoinGeometry((switch_4, transform_geometry_2)), distance=0.00001)
        with g.Frame("Knot"):
            index = g.Index()
            reroute_22 = g.Reroute(input=g.Reroute(input=float_to_integer.o.integer).props(width=19.0).o.output).props(width=19.0)
            integer_math = reroute_22.o.output + 1
            boolean_math = g.Compare.integer.equal(index, 0).o.result | g.Compare.integer.equal(index, integer_math)
            reroute_23 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            switch_9 = (index >= integer_math).switch.float(math.pi / 2 * g.Index(), math.pi / 2 * reroute_22 + (reroute_23.o.output % (math.pi / 2)).props(hide=True))
            math_10 = switch_9 / g.Reroute(input=reroute_23.o.output % math.tau).props(label="Knot range", width=19.0)
            reroute_24 = g.Reroute(input=merge_by_distance.o.geometry).props(width=19.0)
            sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": reroute_24, "Knot support": reroute_24, "Unique Knot": math_10}, Multiplicity=(index > integer_math).switch.integer(boolean_math.switch.integer(2, 3))).props(width=175.0)
        with g.Frame():
            boolean_math_1 = g.BooleanMath.l_not(g.Index().props(hide=True).o.index % 2).props(width=100.0, hide=True)
            store_named_attribute_2 = g.StoreNamedAttribute.point.boolean(merge_by_distance, boolean_math_1, "Endpoints", True).props(width=140.0)
        store_named_attribute_3 = (((as_beziers.switch.geometry(sp_store_segment_knot, store_named_attribute_2) >> g.TransformGeometry(transform=input, mode="Matrix")).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Type", value=1)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Degree", value=2)).props(width=140.0)

        store_named_attribute_3 >> geometry
        store_named_attribute_3 >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (890.06, -127.16), "Frame.012", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1463.36, -239.19), "Frame.010", (("Boolean", "Boolean Math.006", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (392.82, -108.82), "Frame.014", (("Boolean", "Integer Math.007", "Value"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (1345.98, -75.89), "Frame.010", (("Boolean", "Compare.007", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (1341.12, -209.76), "Frame.010", (("Boolean", "Compare.007", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (1990.18, 2635.83), None, (("Z", "Switch.011", "Output"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (763.6, -36.03), "Frame.010", ()),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (762.48, -226.75), "Frame.010", (("X", "Separate XYZ.003", "Y"), ("Y", "Math.033", "Value"), )),
            "Compare": ("FunctionNodeCompare", (704.06, -62.99), "Frame.012", (("A", "Index", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (707.74, -221.97), "Frame.012", (("A", "Index", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (989.85, -311.79), "Frame.012", (("A", "Index", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (154.9, -36.23), "Frame.004", (("A", "Index.006", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (154.88, -35.97), "Frame.009", (("A", "Index.008", "Index"), )),
            "Compare.006": ("FunctionNodeCompare", (758.06, -429.56), "Frame.012", (("A", "Index", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (1133.81, -58.41), "Frame.010", (("A", "Vector Math.012", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (1128.93, -227.58), "Frame.010", (("A", "Vector Math.013", "Value"), )),
            "Compare.009": ("FunctionNodeCompare", (917.8, -464.27), "Frame.010", (("A", "Reroute.030", "Output"), )),
            "Compare.012": ("FunctionNodeCompare", (683.14, -98.09), "Frame.011", (("A", "Math.040", "Value"), ("B", "Math.041", "Value"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (196.04, -35.9), "Frame.007", (("Float", "Math.016", "Value"), )),
            "Frame": ("NodeFrame", (-429.93, 1169.47), None, ()),
            "Frame.002": ("NodeFrame", (-414.0, 140.86), None, ()),
            "Frame.004": ("NodeFrame", (1044.53, 927.56), None, ()),
            "Frame.006": ("NodeFrame", (650.14, 3509.47), None, ()),
            "Frame.007": ("NodeFrame", (-793.59, 2192.33), None, ()),
            "Frame.008": ("NodeFrame", (744.35, 2361.21), None, ()),
            "Frame.009": ("NodeFrame", (2026.59, 3582.56), None, ()),
            "Frame.010": ("NodeFrame", (-3141.13, 2384.51), None, ()),
            "Frame.011": ("NodeFrame", (196.42, -639.0), "Frame.010", ()),
            "Frame.012": ("NodeFrame", (2581.92, 1804.8), None, ()),
            "Frame.013": ("NodeFrame", (-496.59, 2942.51), None, ()),
            "Frame.014": ("NodeFrame", (3395.12, 3034.59), None, ()),
            "Group Input.001": ("NodeGroupInput", (-4401.09, 826.37), None, ()),
            "Group Output": ("NodeGroupOutput", (5667.47, 2009.43), None, (("Geometry", "Store Named Attribute.007", "Geometry"), )),
            "Group Output.001": ("NodeGroupOutput", (5444.88, 2732.27), None, (("Geometry", "Store Named Attribute.007", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (520.44, -161.53), "Frame.012", ()),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1358.35, 242.52), None, (("0", "Reroute.003", "Output"), ("1", "Vector Math.002", "Vector"), ("2", "Vector Rotate", "Vector"), ("Index", "Index.002", "Index"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (2003.38, 2903.04), None, (("0", "Vector", "Vector"), ("1", "Vector Math.006", "Vector"), ("2", "Vector Rotate.001", "Vector"), ("Index", "Index.005", "Index"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (219.84, -343.62), "Frame.008", (("Index", "Index.007", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (1005.59, 297.87), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (368.06, -549.84), "Frame.008", ()),
            "Index.005": ("GeometryNodeInputIndex", (1650.62, 2958.38), None, ()),
            "Index.006": ("GeometryNodeInputIndex", (30.33, -135.31), "Frame.004", ()),
            "Index.007": ("GeometryNodeInputIndex", (30.38, -384.92), "Frame.008", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.31, -135.05), "Frame.009", ()),
            "Index.009": ("GeometryNodeInputIndex", (324.28, -540.25), "Frame.012", ()),
            "Index.010": ("GeometryNodeInputIndex", (30.28, -131.14), "Frame.014", ()),
            "Integer Math.003": ("FunctionNodeIntegerMath", (189.16, -169.98), "Frame.008", (("Value", "Float to Integer", "Integer"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (351.39, -167.48), "Frame.008", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (535.45, -485.94), "Frame.008", (("Value", "Index.004", "Index"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (508.3, -241.86), "Frame.012", (("Value", "Reroute.012", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (197.67, -67.24), "Frame.014", (("Value", "Index.010", "Index"), )),
            "Invert Matrix.001": ("FunctionNodeInvertMatrix", (-4027.85, 2724.98), None, (("Matrix", "Group Input.001", "Input"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (3053.5, 2662.87), None, (("Geometry", "Switch.012", "Output"), ("Geometry", "Transform Geometry.005", "Geometry"), )),
            "Math": ("ShaderNodeMath", (660.94, 730.32), None, (("Value", "Vector Math.004", "Value"), ("Value#1", "Math.018", "Value"), )),
            "Math.002": ("ShaderNodeMath", (490.68, 592.35), None, (("Value", "Math.018", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (487.99, 556.13), None, (("Value#1", "Vector Math.004", "Value"), )),
            "Math.004": ("ShaderNodeMath", (196.63, -39.09), "Frame.002", (("Value", "Math.012", "Value"), )),
            "Math.005": ("ShaderNodeMath", (348.89, -58.22), "Frame.002", (("Value", "Math.004", "Value"), )),
            "Math.006": ("ShaderNodeMath", (-1325.03, 240.35), None, (("Value", "SP - Angle between 2D vectors", "Angle"), ("Value#1", "Math.013", "Value"), )),
            "Math.007": ("ShaderNodeMath", (299.02, -29.94), "Frame", (("Value", "Separate XYZ", "X"), ("Value#1", "Separate XYZ.002", "Y"), )),
            "Math.008": ("ShaderNodeMath", (503.86, -110.04), "Frame", (("Value", "Math.007", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.009": ("ShaderNodeMath", (297.6, -187.43), "Frame", (("Value", "Separate XYZ", "Y"), ("Value#1", "Separate XYZ.002", "X"), )),
            "Math.010": ("ShaderNodeMath", (242.44, -371.18), "Frame", (("Value", "Math.008", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.012": ("ShaderNodeMath", (30.09, -35.83), "Frame.002", (("Value", "SP - Angle between 2D vectors", "Angle"), )),
            "Math.013": ("ShaderNodeMath", (-1323.58, 402.89), None, (("Value", "SP - Angle between 2D vectors", "Angle"), )),
            "Math.014": ("ShaderNodeMath", (1524.66, 3173.54), None, (("Value", "Switch.009", "Output"), ("Value#1", "Math.017", "Value"), )),
            "Math.015": ("ShaderNodeMath", (1707.87, 3378.7), None, (("Value", "Vector Math.007", "Value"), ("Value#1", "Switch.009", "Output"), )),
            "Math.016": ("ShaderNodeMath", (30.01, -83.59), "Frame.007", (("Value", "Reroute.021", "Output"), )),
            "Math.017": ("ShaderNodeMath", (1521.38, 3137.47), None, (("Value#1", "Vector Math.007", "Value"), )),
            "Math.018": ("ShaderNodeMath", (396.28, 1053.21), None, (("Value", "Vector Math", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.019": ("ShaderNodeMath", (1220.18, 3519.86), None, (("Value", "Vector Math.010", "Value"), ("Value#1", "Reroute.009", "Output"), )),
            "Math.020": ("ShaderNodeMath", (242.44, -116.32), "Frame.006", (("Value", "Separate XYZ.001", "Y"), ("Value#1", "Vector Math.008", "Value"), )),
            "Math.021": ("ShaderNodeMath", (30.35, -420.34), "Frame.013", (("Value", "Float to Integer", "Integer"), )),
            "Math.022": ("ShaderNodeMath", (190.87, -204.16), "Frame.004", (("Value", "Reroute", "Output"), ("Value#1", "Math.023", "Value"), )),
            "Math.023": ("ShaderNodeMath", (69.17, -221.89), "Frame.004", (("Value#1", "Reroute", "Output"), )),
            "Math.024": ("ShaderNodeMath", (190.85, -203.89), "Frame.009", (("Value", "Reroute.002", "Output"), ("Value#1", "Math.025", "Value"), )),
            "Math.025": ("ShaderNodeMath", (69.15, -221.62), "Frame.009", (("Value#1", "Reroute.002", "Output"), )),
            "Math.026": ("ShaderNodeMath", (563.61, -648.71), "Frame.008", ()),
            "Math.027": ("ShaderNodeMath", (1126.9, -635.0), "Frame.012", (("Value", "Switch.004", "Output"), ("Value#1", "Reroute.013", "Output"), )),
            "Math.028": ("ShaderNodeMath", (540.35, -485.42), "Frame.012", (("Value#1", "Index.009", "Index"), )),
            "Math.029": ("ShaderNodeMath", (510.02, -653.62), "Frame.012", (("Value#1", "Reroute.012", "Output"), )),
            "Math.030": ("ShaderNodeMath", (748.8, -742.13), "Frame.012", (("Value", "Math.029", "Value"), ("Value#1", "Math.034", "Value"), )),
            "Math.031": ("ShaderNodeMath", (713.7, -925.13), "Frame.012", (("Value", "Reroute.032", "Output"), )),
            "Math.032": ("ShaderNodeMath", (1364.12, -480.48), "Frame.010", (("Value", "Reroute.029", "Output"), ("Value#1", "Switch.013", "Output"), )),
            "Math.033": ("ShaderNodeMath", (599.49, -308.74), "Frame.010", (("Value#1", "Separate XYZ.003", "X"), )),
            "Math.034": ("ShaderNodeMath", (502.53, -835.44), "Frame.012", (("Value", "Reroute.032", "Output"), )),
            "Math.035": ("ShaderNodeMath", (1979.45, -317.18), "Frame.010", (("Value", "Switch.006", "Output"), )),
            "Math.036": ("ShaderNodeMath", (1449.66, 3405.11), None, (("Value#1", "Math.019", "Value"), )),
            "Math.037": ("ShaderNodeMath", (427.9, -420.57), "Frame.013", (("Value#1", "Math.021", "Value"), )),
            "Math.038": ("ShaderNodeMath", (1547.27, -457.62), "Frame.010", (("Value", "Math.032", "Value"), ("Value#1", "Switch.013", "Output"), )),
            "Math.039": ("ShaderNodeMath", (321.36, -279.46), "Frame.011", (("Value", "Separate XYZ.004", "X"), )),
            "Math.040": ("ShaderNodeMath", (517.65, -56.37), "Frame.011", (("Value", "Math.042", "Value"), ("Value#1", "Separate XYZ.004", "Y"), )),
            "Math.041": ("ShaderNodeMath", (517.45, -229.29), "Frame.011", (("Value", "Separate XYZ.005", "Y"), ("Value#1", "Math.039", "Value"), )),
            "Math.042": ("ShaderNodeMath", (331.35, -35.96), "Frame.011", (("Value", "Separate XYZ.005", "X"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (3236.59, 2641.16), None, (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (1365.43, 303.74), None, ()),
            "Mesh Line.002": ("GeometryNodeMeshLine", (509.55, -129.31), "Frame.008", (("Count", "Integer Math.004", "Value"), )),
            "Mesh Line.003": ("GeometryNodeMeshLine", (2010.46, 2964.26), None, ()),
            "Mix": ("ShaderNodeMix", (-858.42, 554.79), None, (("A#1", "Reroute.003", "Output"), ("B#1", "Vector Rotate", "Vector"), )),
            "Mix.001": ("ShaderNodeMix", (325.77, 3145.8), None, (("A#1", "Sample Index.006", "Value"), ("B#1", "Vector Rotate.001", "Vector"), )),
            "Position.003": ("GeometryNodeInputPosition", (-3686.97, 2492.96), None, ()),
            "Reroute": ("NodeReroute", (39.4, -206.04), "Frame.004", (("Input", "Reroute.016", "Output"), )),
            "Reroute.001": ("NodeReroute", (-506.34, 638.35), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.002": ("NodeReroute", (39.38, -205.77), "Frame.009", (("Input", "Reroute.017", "Output"), )),
            "Reroute.003": ("NodeReroute", (-2791.82, 918.15), None, (("Input", "Sample Index.006", "Value"), )),
            "Reroute.004": ("NodeReroute", (35.21, -407.57), "Frame", (("Input", "Mix", "Result#1"), )),
            "Reroute.005": ("NodeReroute", (127.47, 469.57), None, (("Input", "Mix", "Result#1"), )),
            "Reroute.006": ("NodeReroute", (422.97, -380.32), "Frame", (("Input", "Math.010", "Value"), )),
            "Reroute.007": ("NodeReroute", (890.75, 3055.34), None, (("Input", "Reroute.034", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -152.7), "Frame.006", (("Input", "Reroute.010", "Output"), )),
            "Reroute.009": ("NodeReroute", (422.97, -125.46), "Frame.006", (("Input", "Math.020", "Value"), )),
            "Reroute.010": ("NodeReroute", (580.42, 3357.7), None, (("Input", "Reroute.034", "Output"), )),
            "Reroute.011": ("NodeReroute", (1423.34, -95.57), "Frame.012", (("Input", "Merge by Distance.001", "Geometry"), )),
            "Reroute.012": ("NodeReroute", (329.08, -356.75), "Frame.012", (("Input", "Reroute.031", "Output"), )),
            "Reroute.013": ("NodeReroute", (1029.17, -958.69), "Frame.012", (("Input", "Math.031", "Value"), )),
            "Reroute.014": ("NodeReroute", (127.47, 494.74), None, (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.015": ("NodeReroute", (890.75, 3080.51), None, (("Input", "Vector Math.005", "Vector"), )),
            "Reroute.016": ("NodeReroute", (861.33, 720.62), None, (("Input", "Math", "Value"), )),
            "Reroute.017": ("NodeReroute", (1937.03, 3379.23), None, (("Input", "Math.015", "Value"), )),
            "Reroute.018": ("NodeReroute", (307.22, -186.05), "Frame.010", (("Input", "Reroute.026", "Output"), )),
            "Reroute.020": ("NodeReroute", (798.59, -188.11), "Frame.010", (("Input", "Reroute.018", "Output"), )),
            "Reroute.021": ("NodeReroute", (-978.06, 2031.58), None, (("Input", "Math.035", "Value"), )),
            "Reroute.022": ("NodeReroute", (-572.6, 1617.59), None, (("Input", "Compare.012", "Result"), )),
            "Reroute.023": ("NodeReroute", (545.23, 2254.46), None, (("Input", "Reroute.033", "Output"), )),
            "Reroute.024": ("NodeReroute", (35.21, -99.96), "Frame.011", (("Input", "Reroute.026", "Output"), )),
            "Reroute.025": ("NodeReroute", (35.21, -369.04), "Frame.010", (("Input", "Reroute.038", "Output"), )),
            "Reroute.026": ("NodeReroute", (45.28, -336.57), "Frame.010", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.027": ("NodeReroute", (55.35, -304.09), "Frame.010", (("Input", "Vector", "Vector"), )),
            "Reroute.028": ("NodeReroute", (35.21, -133.96), "Frame.011", (("Input", "Reroute.025", "Output"), )),
            "Reroute.029": ("NodeReroute", (1310.71, -446.51), "Frame.010", (("Input", "Reroute.030", "Output"), )),
            "Reroute.030": ("NodeReroute", (879.57, -449.33), "Frame.010", (("Input", "SP - Angle between 2D vectors.002", "Angle"), )),
            "Reroute.031": ("NodeReroute", (50.91, -866.54), "Frame.012", (("Input", "Float to Integer", "Integer"), )),
            "Reroute.032": ("NodeReroute", (35.21, -954.0), "Frame.012", (("Input", "Reroute.021", "Output"), )),
            "Reroute.033": ("NodeReroute", (-237.45, 2253.6), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.034": ("NodeReroute", (514.97, 3129.96), None, (("Input", "Mix.001", "Result#1"), )),
            "Reroute.035": ("NodeReroute", (-2817.88, 767.37), None, (("Input", "Reroute.038", "Output"), )),
            "Reroute.038": ("NodeReroute", (-3257.07, 2527.78), None, (("Input", "Sample Index.004", "Value"), )),
            "SP - Angle between 2D vectors": ("GeometryNodeGroup", (-1612.27, 279.6), None, (("Vector", "Reroute.003", "Output"), ("Vector#1", "Reroute.035", "Output"), )),
            "SP - Angle between 2D vectors.001": ("GeometryNodeGroup", (-4118.4, 1072.35), None, (("CP", "Group Input.001", "CP"), )),
            "SP - Angle between 2D vectors.002": ("GeometryNodeGroup", (396.06, -417.23), "Frame.010", (("Vector", "Reroute.027", "Output"), ("Vector#1", "Reroute.025", "Output"), )),
            "SP - Angle between 2D vectors.003": ("GeometryNodeGroup", (-2293.24, 1135.17), None, (("Vector", "Reroute.003", "Output"), ("Vector#1", "Reroute.035", "Output"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (1527.25, -35.94), "Frame.012", (("Knot support", "Reroute.011", "Output"), ("Multiplicity", "Switch.003", "Output"), ("Segment CP", "Reroute.011", "Output"), ("Unique Knot", "Math.027", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-3419.95, 2578.45), None, (("Geometry", "Transform Geometry.002", "Geometry"), ("Value", "Position.003", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-3413.15, 2843.46), None, (("Geometry", "Transform Geometry.002", "Geometry"), ("Value", "Position.003", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (-3408.46, 3095.85), None, (("Geometry", "Transform Geometry.002", "Geometry"), ("Value", "Position.003", "Position"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (73.73, -96.79), "Frame", (("Vector", "Reroute.001", "Output"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (73.2, -30.21), "Frame.006", (("Vector", "Reroute.008", "Output"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (74.62, -235.89), "Frame", (("Vector", "Reroute.004", "Output"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (418.92, -234.38), "Frame.010", (("Vector", "Reroute.025", "Output"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (126.32, -215.83), "Frame.011", (("Vector", "Reroute.028", "Output"), )),
            "Separate XYZ.005": ("ShaderNodeSeparateXYZ", (129.96, -86.01), "Frame.011", (("Vector", "Reroute.024", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1552.41, 259.94), None, (("Geometry", "Mesh Line.001", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (721.96, -345.72), "Frame.008", (("Geometry", "Mesh Line.002", "Mesh"), ("Position", "Index Switch.004", "Output"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (2197.44, 2920.45), None, (("Geometry", "Mesh Line.003", "Mesh"), ("Position", "Index Switch.003", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (554.2, -30.11), "Frame.014", (("Geometry", "Merge by Distance.001", "Geometry"), ("Selection", "Boolean Math.003", "Boolean"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (5112.39, 2764.8), None, (("Geometry", "Transform Geometry.003", "Geometry"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1852.0, 443.12), None, (("Geometry", "Set Position.001", "Geometry"), ("Value", "Switch.007", "Output"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (5278.13, 2769.88), None, (("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (2497.03, 3103.64), None, (("Geometry", "Set Position.003", "Geometry"), ("Value", "Switch.008", "Output"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (915.26, -322.77), "Frame.008", (("Geometry", "Set Position.002", "Geometry"), ("Value", "Switch.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (731.07, -552.24), "Frame.008", (("Switch", "Integer Math.005", "Value"), ("True", "Math.026", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (1057.74, -117.48), "Frame.012", (("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.003": ("GeometryNodeSwitch", (1266.33, -219.27), "Frame.012", (("False", "Switch.002", "Output"), ("Switch", "Compare.002", "Result"), )),
            "Switch.004": ("GeometryNodeSwitch", (907.61, -548.23), "Frame.012", (("False", "Math.028", "Value"), ("Switch", "Compare.006", "Result"), ("True", "Math.030", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (4602.3, 2473.27), None, (("False", "SP - Store Segment Knot", "Segment CP"), ("Switch", "Group Input.001", "As Beziers"), ("True", "Store Named Attribute.002", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (1799.51, -309.93), "Frame.010", (("False", "Math.038", "Value"), ("Switch", "Switch.010", "Output"), ("True", "Reroute.029", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (317.25, -91.92), "Frame.004", (("Switch", "Compare.004", "Result"), ("True", "Math.022", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (317.23, -91.66), "Frame.009", (("Switch", "Compare.005", "Result"), ("True", "Math.024", "Value"), )),
            "Switch.009": ("GeometryNodeSwitch", (1449.66, 3445.11), None, (("False", "Math.019", "Value"), ("Switch", "Reroute.023", "Output"), ("True", "Math.036", "Value"), )),
            "Switch.010": ("GeometryNodeSwitch", (1600.35, -114.1), "Frame.010", (("False", "Boolean Math.005", "Boolean"), ("Switch", "Compare.009", "Result"), ("True", "Boolean Math.002", "Boolean"), )),
            "Switch.011": ("GeometryNodeSwitch", (429.94, -377.87), "Frame.013", (("False", "Math.021", "Value"), ("Switch", "Reroute.033", "Output"), ("True", "Math.037", "Value"), )),
            "Switch.012": ("GeometryNodeSwitch", (1405.31, -36.1), "Frame.008", (("False", "Store Named Attribute.009", "Geometry"), ("Switch", "Reroute.023", "Output"), ("True", "Transform Geometry.006", "Geometry"), )),
            "Switch.013": ("GeometryNodeSwitch", (1124.75, -543.68), "Frame.010", (("Switch", "Compare.012", "Result"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (-3782.29, 2787.47), None, (("Geometry", "SP - Angle between 2D vectors.001", "CP"), ("Transform", "Invert Matrix.001", "Matrix"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (4907.51, 2702.0), None, (("Geometry", "Switch.005", "Output"), ("Transform", "Group Input.001", "Input"), )),
            "Transform Geometry.005": ("GeometryNodeTransform", (2705.03, 2980.52), None, (("Geometry", "Store Named Attribute.008", "Geometry"), ("Rotation", "Combine XYZ.001", "Vector"), )),
            "Transform Geometry.006": ("GeometryNodeTransform", (1405.31, -216.1), "Frame.008", (("Geometry", "Store Named Attribute.009", "Geometry"), )),
            "Vector": ("FunctionNodeInputVector", (-3408.46, 3210.9), None, ()),
            "Vector Math": ("ShaderNodeVectorMath", (-338.31, 1346.38), None, (("Vector", "Mix", "Result#1"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-443.34, 595.46), None, (("Vector", "Mix", "Result#1"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (662.09, 695.78), None, (("Scale", "Math.002", "Value"), ("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (73.38, -386.9), "Frame", (("Vector", "Reroute.004", "Output"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (174.93, 576.26), None, (("Vector", "Reroute.014", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (636.73, 3190.32), None, (("Vector", "Reroute.034", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (1704.41, 3302.64), None, (("Scale", "Math.014", "Value"), ("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (938.21, 3162.04), None, (("Vector", "Reroute.015", "Output"), ("Vector#1", "Reroute.007", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (73.38, -132.04), "Frame.006", (("Vector", "Reroute.008", "Output"), ("Vector#1", "Vector", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (646.66, 3572.93), None, (("Vector", "Reroute.010", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (818.27, 3578.67), None, (("Vector", "Vector Math.009", "Vector"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (954.71, -59.01), "Frame.010", (("Vector", "Combine XYZ.002", "Vector"), ("Vector#1", "Reroute.020", "Output"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (940.78, -228.74), "Frame.010", (("Vector", "Combine XYZ.003", "Vector"), ("Vector#1", "Reroute.020", "Output"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (-1144.26, 518.0), None, (("Angle", "Math.006", "Value"), ("Vector", "Reroute.035", "Output"), )),
            "Vector Rotate.001": ("ShaderNodeVectorRotate", (605.37, -35.91), "Frame.013", (("Angle", "Switch.011", "Output"), ("Vector", "Reroute.038", "Output"), )),
        }