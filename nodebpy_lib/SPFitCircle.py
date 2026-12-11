from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.FlattenCP import FlattenCP
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.attribute_utils.SPSetSegmentType import SPSetSegmentType


class SPFitCircle(CustomGeometryGroup):
    _name = "SP - Fit Circle"
    _color_tag = "GEOMETRY"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh = tree.inputs.geometry("Mesh")
        is_3d = tree.inputs.boolean("Is 3D", False, structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=mesh).props(width=19.0)
        flatten_cp = FlattenCP(CP=reroute, Orient=True).props(hide=True)
        switch = is_3d.switch.geometry(reroute, flatten_cp.o.cp_flat)
        with g.Frame("Kåsa circle fit (linear version, low accuracy)"):
            reroute_1 = g.Reroute(input=switch).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_1, g.Position(), g.Index())
            math_1 = (sample_index.o.value.x * sample_index.o.value.y).props(width=100.0, hide=True)
            reroute_2 = g.Reroute(input=math_1).props(width=19.0)
            reroute_3 = g.Reroute(input=sample_index.o.value.x).props(width=19.0)
            reroute_4 = g.Reroute(input=math_1).props(width=19.0)
            reroute_5 = g.Reroute(input=sample_index.o.value.y).props(width=19.0)
            reroute_6 = g.Reroute(input=sample_index.o.value.x).props(width=19.0)
            reroute_7 = g.Reroute(input=sample_index.o.value.y).props(width=19.0)
            vector = (sample_index.o.value * sample_index).props(width=100.0, hide=True)
            math_2 = (vector.x + vector.y).props(width=100.0, hide=True)
            combine_xyz = g.CombineXYZ(x=(math_2 * sample_index.o.value.x).props(width=100.0, hide=True), y=(math_2 * sample_index.o.value.y).props(width=100.0, hide=True), z=math_2)
            accumulate_field = combine_xyz.o.vector.point.total().props(hide_inputs=["Group ID"], hide_outputs=["Leading", "Trailing"])
            reroute_8 = g.Reroute(input=vector.x).props(width=19.0)
            reroute_9 = g.Reroute(input=vector.y).props(width=19.0)
            with g.Frame("Sum"):
                accumulate_field_1 = g.CombineXYZ(x=reroute_6, y=reroute_7, z=1.0).props(width=100.0).o.vector.point.total().props(hide_inputs=["Group ID"], hide_outputs=["Leading", "Trailing"])
                accumulate_field_2 = g.CombineXYZ(x=reroute_8, y=reroute_2, z=reroute_3).props(width=100.0).o.vector.point.total().props(hide_inputs=["Group ID"], hide_outputs=["Leading", "Trailing"])
                accumulate_field_3 = g.CombineXYZ(x=reroute_4, y=reroute_9, z=reroute_5).props(width=100.0).o.vector.point.total().props(hide_inputs=["Group ID"], hide_outputs=["Leading", "Trailing"])
            combine_matrix = g.CombineMatrix(column_1_row_1=accumulate_field_2.x, column_1_row_2=accumulate_field_2.y, column_1_row_3=accumulate_field_2.z, column_2_row_1=accumulate_field_3.x, column_2_row_2=accumulate_field_3.y, column_2_row_3=accumulate_field_3.z, column_3_row_1=accumulate_field_1.x, column_3_row_2=accumulate_field_1.y, column_3_row_3=accumulate_field_1.z)
            transform_point = ((0.0, 0.0, 0.0) - accumulate_field).props(hide=True).transform(combine_matrix.o.matrix.invert())
            sample_index_1 = (
                g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(width=19.0)
                >> g.SampleIndex.point.vector(value=transform_point)
            )
            with g.Frame("Center"):
                combine_xyz_1 = g.CombineXYZ(x=sample_index_1.o.value.x / -2.0, y=sample_index_1.o.value.y / -2.0).props(label="Center")
            with g.Frame("Radius"):
                math_3 = ((sample_index_1.o.value.x * sample_index_1.o.value.x).props(label="D²", hide=True) + (sample_index_1.o.value.y * sample_index_1.o.value.y).props(label="E²", hide=True)).props(hide=True)
                math_4 = ((math_3 / 4.0).props(hide=True) - sample_index_1.o.value.z).props(hide=True).sqrt()
        with g.Frame("Full circle"):
            index_switch = g.IndexSwitch.vector(g.Index(), ((combine_xyz_1.o.vector + g.CombineXYZ(math_4).props(label="Center")).props(hide=True), combine_xyz_1, (combine_xyz_1.o.vector + g.CombineXYZ(y=math_4).props(label="Center")).props(hide=True)))
            set_position = g.SetPosition(geometry=g.MeshLine(count=3, offset=(0.0, 0.0, 0.0)).props(hide=True), position=index_switch).props(hide_inputs=["Selection", "Offset"])
            sp_set_segment_type = SPSetSegmentType(**{"Segment CP": set_position}, Type="Circle", **{"Several segments": True}).props(width=180.0)
        with g.Frame("Arc"):
            index = g.Index()
            position = g.Position()
            reroute_10 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            domain_size = g.DomainSize(reroute_10).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_11 = g.Reroute(input=combine_xyz_1.o.vector).props(width=19.0)
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=math_4).props(width=19.0)
            vector_math = position.o.position.point.mean() - reroute_11
            vector_math_1 = position.o.position.point.at() - reroute_11
            vector_math_2 = vector_math_1 * (reroute_13.o.output / vector_math_1.length()).props(hide=True) + reroute_12
            vector_math_3 = position.o.position.point.at((domain_size.o.point_count - 1).props(hide=True)) - reroute_11
            vector_math_4 = vector_math_3 * (reroute_13.o.output / vector_math_3.length()).props(hide=True) + reroute_12
            index_switch_1 = g.IndexSwitch.vector(index, (vector_math_2, vector_math * (reroute_13.o.output / vector_math.length()).props(hide=True) + reroute_12, vector_math_4))
            set_position_1 = g.SetPosition(geometry=g.MeshLine(count=3, offset=(0.0, 0.0, 0.0)).props(hide=True), position=g.SampleIndex.point.vector(reroute_10, index_switch_1, index)).props(hide_inputs=["Selection", "Offset"])
            sp_set_segment_type_1 = SPSetSegmentType(**{"Segment CP": set_position_1}, Type="Circle Arc", **{"Several segments": True}).props(width=180.0)
        switch_1 = g.SampleIndex.spline.boolean(g.MeshToCurve(mesh).props(hide=True), g.IsSplineCyclic()).o.value.switch.geometry(sp_set_segment_type_1, sp_set_segment_type)
        sp_orient_back = SPOrientBack(Input=switch_1, Orient=True, Offset=flatten_cp.o.offset, Normal=flatten_cp.o.normal).props(width=120.0)
        is_3d.switch.geometry(switch_1, sp_orient_back) >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.004": ("GeometryNodeAccumulateField", (161.51, -36.16), "Frame.002", (("Value", "Combine XYZ", "Vector"), )),
            "Accumulate Field.005": ("GeometryNodeAccumulateField", (161.51, -167.41), "Frame.002", (("Value", "Combine XYZ.001", "Vector"), )),
            "Accumulate Field.006": ("GeometryNodeAccumulateField", (161.51, -298.65), "Frame.002", (("Value", "Combine XYZ.002", "Vector"), )),
            "Accumulate Field.007": ("GeometryNodeAccumulateField", (1258.18, -229.76), "Frame", (("Value", "Combine XYZ.003", "Vector"), )),
            "Combine Matrix": ("FunctionNodeCombineMatrix", (1364.94, -414.24), "Frame", (("Column 1 Row 1", "Separate XYZ.002", "X"), ("Column 1 Row 2", "Separate XYZ.002", "Y"), ("Column 1 Row 3", "Separate XYZ.002", "Z"), ("Column 2 Row 1", "Separate XYZ.004", "X"), ("Column 2 Row 2", "Separate XYZ.004", "Y"), ("Column 2 Row 3", "Separate XYZ.004", "Z"), ("Column 3 Row 1", "Separate XYZ.005", "X"), ("Column 3 Row 2", "Separate XYZ.005", "Y"), ("Column 3 Row 3", "Separate XYZ.005", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (34.08, -39.17), "Frame.002", (("X", "Reroute.008", "Output"), ("Y", "Reroute.006", "Output"), ("Z", "Reroute.007", "Output"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (30.42, -164.44), "Frame.002", (("X", "Reroute.009", "Output"), ("Y", "Reroute.010", "Output"), ("Z", "Reroute.011", "Output"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (32.55, -293.81), "Frame.002", (("X", "Reroute.012", "Output"), ("Y", "Reroute.013", "Output"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (1089.23, -224.92), "Frame", (("X", "Math.004", "Value"), ("Y", "Math.006", "Value"), ("Z", "Math.003", "Value"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (217.49, -121.56), "Frame.004", (("X", "Math.005", "Value"), ("Y", "Math.007", "Value"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (30.24, -451.87), "Frame.005", (("X", "Math.013", "Value"), )),
            "Combine XYZ.006": ("ShaderNodeCombineXYZ", (30.24, -582.21), "Frame.005", (("Y", "Math.013", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (294.6, -1066.8), "Frame.001", (("Geometry", "Reroute.001", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (450.84, -831.63), "Frame.001", (("Value", "Position.002", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (477.86, -1007.75), "Frame.001", (("Index", "Integer Math", "Value"), ("Value", "Position.002", "Position"), )),
            "Field Average": ("GeometryNodeFieldAverage", (492.12, -561.05), "Frame.001", (("Value", "Position.002", "Position"), )),
            "Frame": ("NodeFrame", (-2501.47, 380.01), None, ()),
            "Frame.001": ("NodeFrame", (312.36, -331.08), None, ()),
            "Frame.002": ("NodeFrame", (851.82, -387.92), "Frame", ()),
            "Frame.003": ("NodeFrame", (2147.29, -473.37), "Frame", ()),
            "Frame.004": ("NodeFrame", (2302.94, -77.68), "Frame", ()),
            "Frame.005": ("NodeFrame", (328.76, 449.51), None, ()),
            "Group Input": ("NodeGroupInput", (-3974.99, 882.94), None, ()),
            "Group Output": ("NodeGroupOutput", (3082.41, 1058.29), None, (("Output", "Switch.002", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (753.41, -35.91), "Frame.005", (("Segment CP", "Set Position.001", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (2033.62, -75.89), "Frame.001", (("Segment CP", "Set Position.002", "Geometry"), )),
            "Group.012": ("GeometryNodeGroup", (-3158.98, 738.77), None, (("CP", "Reroute.017", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (284.9, -196.86), "Frame.005", (("0", "Vector Math.009", "Vector"), ("1", "Combine XYZ.004", "Vector"), ("2", "Vector Math.010", "Vector"), ("Index", "Index.002", "Index"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (1618.73, -457.35), "Frame.001", (("0", "Vector Math.004", "Vector"), ("1", "Vector Math.003", "Vector"), ("2", "Vector Math.011", "Vector"), ("Index", "Index.003", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (30.35, -660.54), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (75.2, -192.93), "Frame.005", ()),
            "Index.003": ("GeometryNodeInputIndex", (1416.26, -407.74), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (295.2, -1104.96), "Frame.001", (("Value", "Domain Size", "Point Count"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (1705.11, -445.22), "Frame", (("Matrix", "Combine Matrix", "Matrix"), )),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (-2956.41, 1298.4), None, ()),
            "Math": ("ShaderNodeMath", (1076.66, -583.72), "Frame.001", (("Value", "Reroute.003", "Output"), ("Value#1", "Vector Math.002", "Value"), )),
            "Math.001": ("ShaderNodeMath", (1015.53, -852.84), "Frame.001", (("Value", "Reroute.003", "Output"), ("Value#1", "Vector Math.005", "Value"), )),
            "Math.002": ("ShaderNodeMath", (606.49, -597.37), "Frame", (("Value", "Separate XYZ.003", "X"), ("Value#1", "Separate XYZ.003", "Y"), )),
            "Math.003": ("ShaderNodeMath", (755.91, -320.57), "Frame", (("Value", "Separate XYZ", "X"), ("Value#1", "Separate XYZ", "Y"), )),
            "Math.004": ("ShaderNodeMath", (956.76, -261.54), "Frame", (("Value", "Math.003", "Value"), ("Value#1", "Separate XYZ.003", "X"), )),
            "Math.005": ("ShaderNodeMath", (33.55, -35.95), "Frame.004", (("Value", "Separate XYZ.001", "X"), )),
            "Math.006": ("ShaderNodeMath", (952.88, -294.19), "Frame", (("Value", "Math.003", "Value"), ("Value#1", "Separate XYZ.003", "Y"), )),
            "Math.007": ("ShaderNodeMath", (30.12, -195.1), "Frame.004", (("Value", "Separate XYZ.001", "Y"), )),
            "Math.008": ("ShaderNodeMath", (30.92, -40.21), "Frame.003", (("Value", "Separate XYZ.001", "X"), ("Value#1", "Separate XYZ.001", "X"), )),
            "Math.009": ("ShaderNodeMath", (30.18, -78.77), "Frame.003", (("Value", "Separate XYZ.001", "Y"), ("Value#1", "Separate XYZ.001", "Y"), )),
            "Math.010": ("ShaderNodeMath", (206.17, -92.78), "Frame.003", (("Value", "Math.011", "Value"), )),
            "Math.011": ("ShaderNodeMath", (209.88, -59.41), "Frame.003", (("Value", "Math.008", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.012": ("ShaderNodeMath", (205.87, -128.73), "Frame.003", (("Value", "Math.010", "Value"), ("Value#1", "Separate XYZ.001", "Z"), )),
            "Math.013": ("ShaderNodeMath", (374.35, -53.47), "Frame.003", (("Value", "Math.012", "Value"), )),
            "Math.014": ("ShaderNodeMath", (1042.55, -1028.95), "Frame.001", (("Value", "Reroute.003", "Output"), ("Value#1", "Vector Math.012", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (378.14, -98.29), "Frame.005", ()),
            "Mesh Line.002": ("GeometryNodeMeshLine", (1658.35, -138.27), "Frame.001", ()),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (-2950.39, 1337.33), None, (("Mesh", "Group Input", "Mesh"), )),
            "Position.001": ("GeometryNodeInputPosition", (32.68, -600.59), "Frame", ()),
            "Position.002": ("GeometryNodeInputPosition", (154.49, -756.26), "Frame.001", ()),
            "Reroute": ("NodeReroute", (1312.95, -333.19), "Frame.001", (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (35.21, -689.47), "Frame.001", (("Input", "Reroute.004", "Output"), )),
            "Reroute.002": ("NodeReroute", (630.44, -166.95), "Frame.001", (("Input", "Combine XYZ.004", "Vector"), )),
            "Reroute.003": ("NodeReroute", (265.69, -416.53), "Frame.001", (("Input", "Math.013", "Value"), )),
            "Reroute.004": ("NodeReroute", (93.38, -41.06), "Frame", (("Input", "Switch.001", "Output"), )),
            "Reroute.005": ("NodeReroute", (1070.31, -61.65), "Frame", (("Input", "Reroute.004", "Output"), )),
            "Reroute.006": ("NodeReroute", (818.72, -539.52), "Frame", (("Input", "Math.002", "Value"), )),
            "Reroute.007": ("NodeReroute", (818.72, -560.03), "Frame", (("Input", "Separate XYZ.003", "X"), )),
            "Reroute.008": ("NodeReroute", (818.72, -519.01), "Frame", (("Input", "Separate XYZ", "X"), )),
            "Reroute.009": ("NodeReroute", (819.64, -587.5), "Frame", (("Input", "Math.002", "Value"), )),
            "Reroute.010": ("NodeReroute", (819.64, -611.18), "Frame", (("Input", "Separate XYZ", "Y"), )),
            "Reroute.011": ("NodeReroute", (819.64, -634.85), "Frame", (("Input", "Separate XYZ.003", "Y"), )),
            "Reroute.012": ("NodeReroute", (813.68, -663.43), "Frame", (("Input", "Separate XYZ.003", "X"), )),
            "Reroute.013": ("NodeReroute", (814.78, -681.24), "Frame", (("Input", "Separate XYZ.003", "Y"), )),
            "Reroute.015": ("NodeReroute", (1788.03, -82.58), "Frame", (("Input", "Reroute.005", "Output"), )),
            "Reroute.017": ("NodeReroute", (-3254.51, 661.12), None, (("Input", "Group Input", "Mesh"), )),
            "SP - Orient Back": ("GeometryNodeGroup", (2661.32, 1077.95), None, (("Input", "Switch", "Output"), ("Normal", "Group.012", "Normal"), ("Offset", "Group.012", "Offset"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-2723.06, 1406.78), None, (("Geometry", "Mesh to Curve.001", "Curve"), ("Value", "Is Spline Cyclic", "Cyclic"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (221.08, -491.64), "Frame", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1623.61, -246.7), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.003", "Index"), ("Value", "Index Switch.003", "Output"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1899.82, -246.27), "Frame", (("Geometry", "Reroute.015", "Output"), ("Value", "Transform Point", "Vector"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (464.43, -498.63), "Frame", (("Vector", "Vector Math.006", "Vector"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (2103.47, -245.82), "Frame", (("Vector", "Sample Index.006", "Value"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (331.95, -43.3), "Frame.002", (("Vector", "Accumulate Field.004", "Total"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (465.89, -586.35), "Frame", (("Vector", "Sample Index.004", "Value"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (331.95, -169.55), "Frame.002", (("Vector", "Accumulate Field.005", "Total"), )),
            "Separate XYZ.005": ("ShaderNodeSeparateXYZ", (331.95, -295.79), "Frame.002", (("Vector", "Accumulate Field.006", "Total"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (560.59, -83.11), "Frame.005", (("Geometry", "Mesh Line.001", "Mesh"), ("Position", "Index Switch.002", "Output"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1840.8, -123.08), "Frame.001", (("Geometry", "Mesh Line.002", "Mesh"), ("Position", "Sample Index.005", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (2412.53, 879.26), None, (("False", "Group.002", "Output"), ("Switch", "Sample Index.003", "Value"), ("True", "Group.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (-2827.54, 507.67), None, (("False", "Reroute.017", "Output"), ("Switch", "Group Input", "Is 3D"), ("True", "Group.012", "CP Flat"), )),
            "Switch.002": ("GeometryNodeSwitch", (2877.86, 932.63), None, (("False", "Switch", "Output"), ("Switch", "Group Input", "Is 3D"), ("True", "SP - Orient Back", "Output"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (1706.42, -364.11), "Frame", (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Vector Math.008", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (663.08, -517.11), "Frame.001", (("Vector", "Field Average", "Mean"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1242.22, -481.23), "Frame.001", (("Scale", "Math", "Value"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (850.48, -567.07), "Frame.001", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1419.04, -494.05), "Frame.001", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1419.04, -741.59), "Frame.001", (("Vector", "Vector Math.007", "Vector"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (850.48, -832.62), "Frame.001", (("Vector", "Vector Math.014", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (465.94, -461.42), "Frame", (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Sample Index.004", "Value"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1213.64, -772.83), "Frame.001", (("Scale", "Math.001", "Value"), ("Vector", "Vector Math.014", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (1438.62, -304.32), "Frame", (("Vector#1", "Accumulate Field.007", "Total"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (106.83, -275.02), "Frame.005", (("Vector", "Combine XYZ.004", "Vector"), ("Vector#1", "Combine XYZ.005", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (205.82, -471.1), "Frame.005", (("Vector", "Combine XYZ.004", "Vector"), ("Vector#1", "Combine XYZ.006", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (1410.82, -917.7), "Frame.001", (("Vector", "Vector Math.013", "Vector"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (842.27, -1008.74), "Frame.001", (("Vector", "Vector Math.015", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (1240.66, -948.94), "Frame.001", (("Scale", "Math.014", "Value"), ("Vector", "Vector Math.015", "Vector"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (663.08, -761.28), "Frame.001", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (654.86, -937.39), "Frame.001", (("Vector", "Evaluate at Index.001", "Value"), ("Vector#1", "Reroute.002", "Output"), )),
        }