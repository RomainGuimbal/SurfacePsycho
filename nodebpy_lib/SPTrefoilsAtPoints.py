import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPTrefoilsAtPoints(CustomGeometryGroup):
    _name = "SP - Trefoils at points"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_trefoils_at_points", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        max_principal_direction = tree.inputs.vector("Max Principal Direction", (0.0, 0.0, 0.0), hide_value=True)
        min_principal_direction = tree.inputs.vector("Min Principal Direction", (0.0, 0.0, 0.0), hide_value=True)
        max_curvature = tree.inputs.float("Max Curvature", 0.0)
        min_curvature = tree.inputs.float("Min Curvature", 0.0)
        scale = tree.inputs.float("Scale", 1.0, min_value=0.0, max_value=10_000.0)
        resolution = tree.inputs.integer("Resolution", 32, min_value=4)
        geometry = tree.outputs.geometry("Geometry")

        index = g.Index()
        math_1 = scale / 2.0
        reroute = g.Reroute(input=resolution).props(width=19.0)
        integer_math = index.o.index // reroute
        reroute_1 = g.Reroute(input=points).props(width=19.0)
        reroute_2 = g.Reroute(input=index.o.index % reroute / reroute * math.tau).props(label="theta", width=19.0)
        math_2 = reroute_2.o.output.cos().props(hide=True)
        math_3 = reroute_2.o.output.sin().props(hide=True)
        sample_index = g.SampleIndex.point.float(reroute_1, (max_curvature * math_1).props(hide=True), integer_math)
        sample_index_1 = g.SampleIndex.point.float(reroute_1, (min_curvature * math_1).props(hide=True), integer_math)
        math_4 = ((sample_index.o.value * (math_2 * math_2).props(hide=True)).props(hide=True) + (sample_index_1.o.value * (math_3 * math_3).props(hide=True)).props(hide=True)).props(hide=True)
        output = g.Reroute(input=normal).props(width=19.0).o.output
        position = g.Position().o.position
        vector_math = g.Reroute(input=max_principal_direction).props(width=19.0).o.output.normalize().props(hide=True)
        vector_math_1 = g.Reroute(input=min_principal_direction).props(width=19.0).o.output.normalize().props(hide=True)
        combine_matrix = g.CombineMatrix(column_1_row_1=vector_math.x, column_1_row_2=vector_math.y, column_1_row_3=vector_math.z, column_2_row_1=vector_math_1.x, column_2_row_2=vector_math_1.y, column_2_row_3=vector_math_1.z, column_3_row_1=output.x, column_3_row_2=output.y, column_3_row_3=output.z, column_4_row_1=position.x, column_4_row_2=position.y, column_4_row_3=position.z)
        vector_rotate = g.VectorRotate(vector=g.VectorMath.scale((1.0, 0.0, 0.0), math_4).o.vector, angle=reroute_2)
        transform_point = vector_rotate.o.vector.transform(g.SampleIndex.point.matrix(reroute_1, combine_matrix, integer_math))
        set_position = (
            g.InstanceOnPoints(points=reroute_1, instance=g.SetSplineType.catmull_rom(g.CurveCircle(resolution=reroute, radius=0.0)))
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.SetPosition(position=transform_point)
        )
        viewer = g.Viewer()
        viewer.items.geometry(set_position, "Geometry")
        viewer.items.float(name="Value")

        set_position >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (-932.71, -609.51), None, (("Column 1 Row 1", "Separate XYZ", "X"), ("Column 1 Row 2", "Separate XYZ", "Y"), ("Column 1 Row 3", "Separate XYZ", "Z"), ("Column 2 Row 1", "Separate XYZ.001", "X"), ("Column 2 Row 2", "Separate XYZ.001", "Y"), ("Column 2 Row 3", "Separate XYZ.001", "Z"), ("Column 3 Row 1", "Separate XYZ.002", "X"), ("Column 3 Row 2", "Separate XYZ.002", "Y"), ("Column 3 Row 3", "Separate XYZ.002", "Z"), ("Column 4 Row 1", "Separate XYZ.003", "X"), ("Column 4 Row 2", "Separate XYZ.003", "Y"), ("Column 4 Row 3", "Separate XYZ.003", "Z"), )),
            "Curve Circle": ("GeometryNodeCurvePrimitiveCircle", (-1052.69, 722.59), None, (("Resolution", "Reroute.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1993.72, -454.18), None, ()),
            "Group Output": ("NodeGroupOutput", (1630.22, 32.4), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-1132.85, -492.36), None, ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (-633.28, 717.29), None, (("Instance", "Set Spline Type", "Curve"), ("Points", "Reroute.016", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-935.23, -434.0), None, (("Value", "Index", "Index"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-633.15, -13.45), None, (("Value", "Index", "Index"), ("Value#1", "Reroute.001", "Output"), )),
            "Math": ("ShaderNodeMath", (-976.64, -31.68), None, (("Value", "Group Input", "Max Curvature"), ("Value#1", "Math.011", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-977.43, -75.06), None, (("Value", "Group Input", "Min Curvature"), ("Value#1", "Math.011", "Value"), )),
            "Math.002": ("ShaderNodeMath", (61.54, 323.49), None, (("Value", "Sample Index", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-441.89, -90.43), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.004": ("ShaderNodeMath", (-250.83, -121.06), None, (("Value", "Math.003", "Value"), )),
            "Math.005": ("ShaderNodeMath", (62.74, 246.52), None, (("Value", "Reroute.018", "Output"), )),
            "Math.006": ("ShaderNodeMath", (56.54, 284.98), None, (("Value", "Math.005", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.007": ("ShaderNodeMath", (295.17, 173.64), None, (("Value", "Math.002", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.008": ("ShaderNodeMath", (64.91, 82.57), None, (("Value", "Sample Index.001", "Value"), ("Value#1", "Math.010", "Value"), )),
            "Math.009": ("ShaderNodeMath", (64.09, 6.28), None, (("Value", "Reroute.018", "Output"), )),
            "Math.010": ("ShaderNodeMath", (59.92, 44.07), None, (("Value", "Math.009", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.011": ("ShaderNodeMath", (-1607.97, -486.68), None, (("Value", "Group Input", "Scale"), )),
            "Position": ("GeometryNodeInputPosition", (-1328.73, -1080.33), None, ()),
            "Realize Instances.002": ("GeometryNodeRealizeInstances", (-464.16, 668.89), None, (("Geometry", "Instance on Points", "Instances"), )),
            "Reroute.001": ("NodeReroute", (-1346.91, -535.8), None, (("Input", "Group Input", "Resolution"), )),
            "Reroute.010": ("NodeReroute", (-1430.67, -782.65), None, (("Input", "Group Input", "Max Principal Direction"), )),
            "Reroute.011": ("NodeReroute", (-1437.12, -794.66), None, (("Input", "Group Input", "Min Principal Direction"), )),
            "Reroute.014": ("NodeReroute", (-1414.84, -717.84), None, (("Input", "Group Input", "Normal"), )),
            "Reroute.016": ("NodeReroute", (-689.15, 595.13), None, (("Input", "Group Input", "Points"), )),
            "Reroute.018": ("NodeReroute", (-63.88, -154.25), None, (("Input", "Math.004", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-631.1, 416.99), None, (("Geometry", "Reroute.016", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Math", "Value"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-635.6, 205.69), None, (("Geometry", "Reroute.016", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Math.001", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-652.78, -285.87), None, (("Geometry", "Reroute.016", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Combine Matrix", "Matrix"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-1105.2, -597.49), None, (("Vector", "Vector Math.002", "Vector"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (-1105.68, -733.74), None, (("Vector", "Vector Math.003", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (-1107.14, -874.54), None, (("Vector", "Reroute.014", "Output"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (-1106.64, -1014.56), None, (("Vector", "Position", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (1245.7, 97.02), None, (("Geometry", "Realize Instances.002", "Geometry"), ("Position", "Transform Point", "Vector"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (-882.81, 741.12), None, (("Curve", "Curve Circle", "Curve"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (989.23, -84.57), None, (("Transform", "Sample Index.004", "Value"), ("Vector", "Vector Rotate", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (458.61, 170.94), None, (("Scale", "Math.007", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-1312.75, -773.96), None, (("Vector", "Reroute.010", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-1320.13, -834.5), None, (("Vector", "Reroute.011", "Output"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (692.15, 65.03), None, (("Angle", "Reroute.018", "Output"), ("Vector", "Vector Math.001", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (1329.29, 421.0), None, (("Geometry", "Set Position", "Geometry"), )),
        }