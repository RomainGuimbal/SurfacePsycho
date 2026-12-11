import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateCurveOrFlatPatch import SPInterpolateCurveOrFlatPatch
from nodebpy_lib.utils.math_utils.SPNearestPointOnLine import SPNearestPointOnLine


class SPInterpolationHelixOrSine(CustomGeometryGroup):
    _name = "SP - Interpolation Helix or Sine"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        count = tree.inputs.integer("Count", 16, description="Number of vertices on the line", min_value=1, max_value=10000, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 3, min_value=2, structure_type="SINGLE", force_non_field=True)
        sine_helix = tree.inputs.boolean("Sine/Helix", False, structure_type="SINGLE", force_non_field=True)
        phase = tree.inputs.float("Phase", 0.0, min_value=-math.pi, max_value=math.pi, subtype="ANGLE")
        segment = tree.outputs.geometry("Segment")

        position = g.Position()
        reroute = g.Reroute(input=count).props(width=19.0)
        with g.Frame():
            math_1 = (g.Index().o.index / (reroute.o.output - 1).props(width=128.05, hide=True)).props(label="t", width=100.0, hide=True)
        reroute_1 = g.Reroute(input=input).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute_1, position)
        sample_index_1 = g.SampleIndex.point.vector(reroute_1, position, 2)
        sample_index_2 = g.SampleIndex.point.vector(reroute_1, position, 1)
        with g.Frame():
            reroute_2 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            reroute_3 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
            vector_math = (sample_index_1.o.value - reroute_2).props(hide=True)
            sp_nearest_point_on_line = SPNearestPointOnLine(**{"Position to Project": reroute_3}, Point=reroute_2, Direction=vector_math)
            vector_math_1 = (sp_nearest_point_on_line.o.projected_position - reroute_3).props(hide=True).normalize().props(hide=True)
            vector_math_2 = vector_math.normalize().props(hide=True)
            vector = vector_math_2.cross(vector_math_1).props(hide=True)
            combine_matrix = g.CombineMatrix(column_1_row_1=vector_math_2.x, column_1_row_2=vector_math_2.y, column_1_row_3=vector_math_2.z, column_2_row_1=vector_math_1.x, column_2_row_2=vector_math_1.y, column_2_row_3=vector_math_1.z, column_3_row_1=vector.x, column_3_row_2=vector.y, column_3_row_3=vector.z)
            invert_matrix = combine_matrix.o.matrix.invert()
        with g.Frame():
            reroute_4 = g.Reroute(input=invert_matrix).props(width=19.0)
            transform_point = sample_index.o.value.transform(reroute_4)
            vector_math_3 = (sample_index_1.o.value.transform(reroute_4) - transform_point).props(hide=True)
            vector_math_4 = (sample_index_2.o.value.transform(reroute_4) - transform_point).props(hide=True)
        math_2 = (math_1 * vector_math_3.x).props(hide=True)
        with g.Frame("Skip"):
            mesh_line = g.MeshLine.end_points(2, sample_index, sample_index_1)
            boolean_math = g.Compare.float.equal(vector_math_4.x, 0.0, 0.0).o.result | g.Compare.float.equal(vector_math_4.y, 0.0, 0.0)
        reroute_5 = g.Reroute(input=(math_2 / (vector_math_4.x / (math.pi / 2))).props(hide=True) + phase).props(width=19.0)
        switch = g.Reroute(input=sine_helix).props(width=19.0).o.output.switch.float(true=(reroute_5.o.output.cos().props(hide=True) * vector_math_4.y).props(hide=True)).props(hide=True)
        combine_xyz = g.CombineXYZ(x=math_2, y=(reroute_5.o.output.sin().props(hide=True) * vector_math_4.y).props(hide=True), z=switch)
        store_named_attribute = (g.MeshLine(count=reroute, offset=(0.0, 0.0, 0.0)).props(hide=True) >> g.SetPosition(position=combine_xyz.o.vector.transform(combine_matrix)) >> g.StoreNamedAttribute.point.integer(name="Degree", value=degree)).props(width=140.0)
        (
            boolean_math.switch.geometry(SPInterpolateCurveOrFlatPatch(Geometry=store_named_attribute).props(width=183.17), mesh_line)
            >> segment
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (206.25, -101.12), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Combine Matrix": ("FunctionNodeCombineMatrix", (922.96, -256.49), "Frame.002", (("Column 1 Row 1", "Separate XYZ.003", "X"), ("Column 1 Row 2", "Separate XYZ.003", "Y"), ("Column 1 Row 3", "Separate XYZ.003", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.004", "X"), ("Column 3 Row 2", "Separate XYZ.004", "Y"), ("Column 3 Row 3", "Separate XYZ.004", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (3074.89, -715.14), None, (("X", "Math.004", "Value"), ("Y", "Math.002", "Value"), ("Z", "Switch", "Output"), )),
            "Compare": ("FunctionNodeCompare", (35.15, -36.29), "Frame", (("A", "Separate XYZ.001", "X"), )),
            "Compare.001": ("FunctionNodeCompare", (30.32, -214.28), "Frame", (("A", "Separate XYZ.001", "Y"), )),
            "Frame": ("NodeFrame", (2256.35, 577.62), None, ()),
            "Frame.002": ("NodeFrame", (-290.48, -826.62), None, ()),
            "Frame.003": ("NodeFrame", (913.82, -708.35), None, ()),
            "Frame.009": ("NodeFrame", (1377.53, -364.76), None, ()),
            "Group Input": ("NodeGroupInput", (-1609.53, -98.98), None, ()),
            "Group Output": ("NodeGroupOutput", (4418.9, -650.99), None, (("Segment", "Switch.004", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (321.82, -214.52), "Frame.002", (("Direction", "Vector Math", "Vector"), ("Point", "Reroute.005", "Output"), ("Position to Project", "Reroute.004", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (35.85, -29.98), "Frame.009", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (30.02, -99.89), "Frame.009", (("Value", "Reroute", "Output"), )),
            "Invert Matrix.001": ("FunctionNodeInvertMatrix", (917.07, -135.18), "Frame.002", (("Matrix", "Combine Matrix", "Matrix"), )),
            "Math": ("ShaderNodeMath", (2579.4, -770.21), None, (("Value", "Reroute.006", "Output"), )),
            "Math.001": ("ShaderNodeMath", (2001.24, -748.65), None, (("Value", "Math.004", "Value"), ("Value#1", "Math.007", "Value"), )),
            "Math.002": ("ShaderNodeMath", (2749.3, -805.65), None, (("Value", "Math", "Value"), ("Value#1", "Separate XYZ.001", "Y"), )),
            "Math.003": ("ShaderNodeMath", (218.8, -74.84), "Frame.009", (("Value", "Index", "Index"), ("Value#1", "Integer Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (1979.68, -555.65), None, (("Value", "Math.003", "Value"), ("Value#1", "Separate XYZ.005", "X"), )),
            "Math.005": ("ShaderNodeMath", (2573.72, -872.92), None, (("Value", "Reroute.006", "Output"), )),
            "Math.006": ("ShaderNodeMath", (2750.35, -885.19), None, (("Value", "Math.005", "Value"), ("Value#1", "Separate XYZ.001", "Y"), )),
            "Math.007": ("ShaderNodeMath", (1862.62, -875.12), None, (("Value", "Separate XYZ.001", "X"), )),
            "Math.008": ("ShaderNodeMath", (2272.02, -686.03), None, (("Value", "Math.001", "Value"), ("Value#1", "Group Input", "Phase"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (2638.11, -312.4), None, (("Count", "Reroute", "Output"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (200.91, -263.42), "Frame", (("Offset", "Sample Index.001", "Value"), ("Start Location", "Sample Index", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (-947.66, -606.26), None, ()),
            "Reroute": ("NodeReroute", (1350.26, -276.91), None, (("Input", "Group Input", "Count"), )),
            "Reroute.001": ("NodeReroute", (-816.18, -474.85), None, (("Input", "Group Input", "Input"), )),
            "Reroute.002": ("NodeReroute", (35.21, -198.42), "Frame.003", (("Input", "Invert Matrix.001", "Matrix"), )),
            "Reroute.003": ("NodeReroute", (2228.65, -330.47), None, (("Input", "Group Input", "Sine/Helix"), )),
            "Reroute.004": ("NodeReroute", (75.31, -318.33), "Frame.002", (("Input", "Sample Index.002", "Value"), )),
            "Reroute.005": ("NodeReroute", (35.21, -47.68), "Frame.002", (("Input", "Sample Index", "Value"), )),
            "Reroute.006": ("NodeReroute", (2505.32, -775.97), None, (("Input", "Math.008", "Value"), )),
            "SP - Interpolate Curve or FlatPatch": ("GeometryNodeGroup", (3910.54, -692.47), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-707.91, -266.88), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-706.52, -473.11), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-713.2, -704.31), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (1654.54, -770.3), None, (("Vector", "Vector Math.005", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (674.86, -441.2), "Frame.002", (("Vector", "Vector Math.006", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (675.02, -310.82), "Frame.002", (("Vector", "Vector Math.007", "Vector"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (690.18, -589.51), "Frame.002", (("Vector", "Vector Math.001", "Vector"), )),
            "Separate XYZ.005": ("ShaderNodeSeparateXYZ", (1654.94, -592.7), None, (("Vector", "Vector Math.004", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (3486.53, -677.49), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Transform Point", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3711.66, -681.53), None, (("Geometry", "Set Position.001", "Geometry"), ("Value", "Group Input", "Degree"), )),
            "Switch": ("GeometryNodeSwitch", (2911.4, -870.52), None, (("Switch", "Reroute.003", "Output"), ("True", "Math.006", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (4206.86, -512.75), None, (("False", "SP - Interpolate Curve or FlatPatch", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Mesh Line.001", "Mesh"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (3250.46, -932.47), None, (("Transform", "Combine Matrix", "Matrix"), ("Vector", "Combine XYZ", "Vector"), )),
            "Transform Point.004": ("FunctionNodeTransformPoint", (143.18, -30.39), "Frame.003", (("Transform", "Reroute.002", "Output"), ("Vector", "Sample Index", "Value"), )),
            "Transform Point.005": ("FunctionNodeTransformPoint", (143.18, -116.67), "Frame.003", (("Transform", "Reroute.002", "Output"), ("Vector", "Sample Index.001", "Value"), )),
            "Transform Point.006": ("FunctionNodeTransformPoint", (143.18, -202.95), "Frame.003", (("Transform", "Reroute.002", "Output"), ("Vector", "Sample Index.002", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (111.9, -34.36), "Frame.002", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (490.97, -662.52), "Frame.002", (("Vector", "Vector Math.007", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (312.15, -509.0), "Frame.002", (("Vector", "Group.003", "Projected Position"), ("Vector#1", "Reroute.004", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (374.69, -97.26), "Frame.003", (("Vector", "Transform Point.005", "Vector"), ("Vector#1", "Transform Point.004", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (370.59, -158.3), "Frame.003", (("Vector", "Transform Point.006", "Vector"), ("Vector#1", "Transform Point.004", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (311.3, -550.33), "Frame.002", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (284.42, -38.94), "Frame.002", (("Vector", "Vector Math", "Vector"), )),
        }