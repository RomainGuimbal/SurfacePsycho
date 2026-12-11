from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPCurveNormalFromDerivatives import SPCurveNormalFromDerivatives


class SPRotationMinimizingFrame(CustomGeometryGroup):
    _name = "SP - Rotation Minimizing Frame"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        support = tree.inputs.geometry("Support")
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True)
        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0), hide_value=True)
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0), hide_value=True)
        twist = tree.inputs.float("Twist", 0.0, subtype="ANGLE")
        support_1 = tree.outputs.geometry("Support")
        matrix = tree.outputs.matrix("Matrix")

        domain_size = g.DomainSize(support).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = domain_size.o.point_count - 1
        position_1 = g.Position()
        with g.Frame("Init"):
            reroute = g.Reroute(input=velocity).props(width=19.0)
            sp_curve_normal_from_derivatives = SPCurveNormalFromDerivatives(Velocity=reroute, Acceleration=acceleration).props(width=249.61)
            set_position = g.SetPosition(geometry=support, position=position).props(hide_inputs=["Selection", "Offset"])
            sample_index = g.SampleIndex.point.vector(set_position, sp_curve_normal_from_derivatives).props(hide=True)
            reroute_1 = g.Reroute(input=sample_index.o.value).props(label="N", width=19.0)
            reroute_2 = g.Reroute(input=reroute.o.output.normalize()).props(label="T", width=19.0)
        with g.Frame("Double reflection method"):
            edge_vertices = g.EdgeVertices().props(hide_outputs=["Vertex Index 1", "Vertex Index 2"])
            capture = g.CaptureAttribute.point(geometry=set_position)
            output = capture.items.vector(reroute_2, "Output")
            vector = capture.items.vector((edge_vertices.o.position_1 - edge_vertices.o.position_2).props(label="v1", hide=True), "Vector")
            repeat_zone = g.RepeatZone(integer_math)
            geometry = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
            n = repeat_zone.items.vector(reroute_1, "N")
            ni = repeat_zone.items.vector(reroute_1, "Ni")
            reroute_3 = g.Reroute(input=output.output).props(width=19.0)
            reroute_4 = g.Reroute(input=repeat_zone.iteration).props(width=19.0)
            compare = g.Compare.integer.equal((reroute_4.o.output + 1).props(width=100.0, hide=True), g.Index().props(width=100.0, hide=True)).props(width=100.0, hide=True)
            reroute_5 = g.Reroute(input=g.SampleIndex.point.vector(geometry.current, reroute_3, reroute_4).props(hide=True).o.value).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.vector(geometry.current, vector.output, reroute_4).props(hide=True)
            sample_index_2 = g.SampleIndex.point.vector(geometry.current, reroute_3, (repeat_zone.iteration - 1).props(width=100.0, hide=True)).props(hide=True)
            reroute_6 = g.Reroute(input=sample_index_2.o.value.reflect(sample_index_1).props(hide=True)).props(label="tL", width=19.0)
            reroute_7 = g.Reroute(input=n.current.reflect(sample_index_1).props(hide=True)).props(label="rL", width=19.0)
            vector_math = reroute_7.o.output.reflect((reroute_5.o.output - reroute_6).props(label="v2", hide=True)).props(hide=True)
            reroute_8 = g.Reroute(input=vector_math).props(label="N_i+1", width=19.0)
            capture_1 = g.CaptureAttribute.point(geometry=geometry.current)
            vector_1 = capture_1.items.vector(compare.o.result.switch.vector(ni.current, reroute_8).props(hide=True), "Vector")
            capture_1.o.geometry >> geometry.next
            g.Reroute(input=reroute_8.o.output).props(width=19.0) >> n.next
            vector_1.output >> ni.next
        reroute_9 = g.Reroute(input=reroute_3.o.output).props(label="Ti", width=19.0)
        with g.Frame("Twist"):
            vector_rotate = g.VectorRotate(vector=ni.result, axis=reroute_9, angle=twist).props(hide=True)
        vector_math_1 = reroute_9.o.output.cross(vector_rotate).props(width=118.61, hide=True)
        with g.Frame("RMF"):
            combine_matrix = g.CombineMatrix(column_1_row_1=vector_math_1.x, column_1_row_2=vector_math_1.y, column_1_row_3=vector_math_1.z, column_2_row_1=vector_rotate.o.vector.x, column_2_row_2=vector_rotate.o.vector.y, column_2_row_3=vector_rotate.o.vector.z, column_3_row_1=reroute_9.o.output.x, column_3_row_2=reroute_9.o.output.y, column_3_row_3=reroute_9.o.output.z, column_4_row_1=position_1.o.position.x, column_4_row_2=position_1.o.position.y, column_4_row_3=position_1.o.position.z)

        geometry.result >> support_1
        combine_matrix >> matrix

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (209.39, -198.52), "Frame.007", (("Geometry", "Set Position.004", "Geometry"), ("Output", "Reroute.008", "Output"), ("Vector", "Vector Math.004", "Vector"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1802.96, -77.78), "Frame.007", (("Geometry", "Repeat Input", "Geometry"), ("Vector", "Switch.001", "Output"), )),
            "Combine Matrix.001": ("FunctionNodeCombineMatrix", (206.33, -36.1), "Frame.009", (("Column 1 Row 1", "Separate XYZ.005", "X"), ("Column 1 Row 2", "Separate XYZ.005", "Y"), ("Column 1 Row 3", "Separate XYZ.005", "Z"), ("Column 2 Row 1", "Separate XYZ.006", "X"), ("Column 2 Row 2", "Separate XYZ.006", "Y"), ("Column 2 Row 3", "Separate XYZ.006", "Z"), ("Column 3 Row 1", "Separate XYZ.007", "X"), ("Column 3 Row 2", "Separate XYZ.007", "Y"), ("Column 3 Row 3", "Separate XYZ.007", "Z"), ("Column 4 Row 1", "Separate XYZ.004", "X"), ("Column 4 Row 2", "Separate XYZ.004", "Y"), ("Column 4 Row 3", "Separate XYZ.004", "Z"), )),
            "Compare": ("FunctionNodeCompare", (1451.15, -85.31), "Frame.007", (("A", "Integer Math.003", "Value"), ("B", "Index", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-1718.61, -340.75), None, (("Geometry", "Group Input", "Support"), )),
            "Edge Vertices.001": ("GeometryNodeInputMeshEdgeVertices", (30.37, -347.72), "Frame.007", ()),
            "Frame.004": ("NodeFrame", (1195.94, -24.53), None, ()),
            "Frame.006": ("NodeFrame", (-1744.32, 150.92), None, ()),
            "Frame.007": ("NodeFrame", (-1031.29, 118.62), None, ()),
            "Frame.009": ("NodeFrame", (1568.12, 92.15), None, ()),
            "Group Input": ("NodeGroupInput", (-1974.5, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2068.46, 235.52), None, (("Matrix", "Combine Matrix.001", "Matrix"), ("Support", "Repeat Output", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (1329.75, -101.72), "Frame.007", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1551.83, -335.11), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (580.0, -221.73), "Frame.007", (("Value", "Repeat Input", "Iteration"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1098.59, -82.2), "Frame.007", (("Value", "Reroute.029", "Output"), )),
            "Position.006": ("GeometryNodeInputPosition", (1363.81, -186.98), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (402.16, -56.23), "Frame.007", (("Geometry", "Capture Attribute", "Geometry"), ("Iterations", "Integer Math", "Value"), ("N", "Reroute.009", "Output"), ("Ni", "Reroute.009", "Output"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1993.91, -104.22), "Frame.007", (("Geometry", "Capture Attribute.001", "Geometry"), ("N", "Reroute.017", "Output"), ("Ni", "Capture Attribute.001", "Vector"), )),
            "Reroute.008": ("NodeReroute", (548.79, -244.86), "Frame.006", (("Input", "Vector Math.003", "Vector"), )),
            "Reroute.009": ("NodeReroute", (548.79, -278.86), "Frame.006", (("Input", "Sample Index.006", "Value"), )),
            "Reroute.013": ("NodeReroute", (35.21, -229.53), "Frame.006", (("Input", "Group Input", "Velocity"), )),
            "Reroute.017": ("NodeReroute", (1951.33, -275.58), "Frame.007", (("Input", "Reroute.019", "Output"), )),
            "Reroute.019": ("NodeReroute", (1566.67, -277.74), "Frame.007", (("Input", "Vector Math.022", "Vector"), )),
            "Reroute.020": ("NodeReroute", (1116.07, -273.13), "Frame.007", (("Input", "Vector Math.021", "Vector"), )),
            "Reroute.021": ("NodeReroute", (1118.82, -315.91), "Frame.007", (("Input", "Vector Math.020", "Vector"), )),
            "Reroute.022": ("NodeReroute", (673.45, -296.01), "Frame.007", (("Input", "Capture Attribute", "Output"), )),
            "Reroute.027": ("NodeReroute", (1120.58, -216.03), "Frame.007", (("Input", "Sample Index.007", "Value"), )),
            "Reroute.029": ("NodeReroute", (719.16, -87.13), "Frame.007", (("Input", "Repeat Input", "Iteration"), )),
            "Reroute.030": ("NodeReroute", (1168.95, -170.96), None, (("Input", "Reroute.022", "Output"), )),
            "SP - Derivatives at Segment Parameters.003": ("GeometryNodeGroup", (80.48, -270.0), "Frame.006", (("Acceleration", "Group Input", "Acceleration"), ("Velocity", "Reroute.013", "Output"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (365.19, -298.2), "Frame.006", (("Geometry", "Set Position.004", "Geometry"), ("Value", "SP - Derivatives at Segment Parameters.003", "Normal"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (752.66, -200.77), "Frame.007", (("Geometry", "Repeat Input", "Geometry"), ("Index", "Reroute.029", "Output"), ("Value", "Reroute.022", "Output"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (752.66, -312.17), "Frame.007", (("Geometry", "Repeat Input", "Geometry"), ("Index", "Reroute.029", "Output"), ("Value", "Capture Attribute", "Vector"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (752.66, -254.91), "Frame.007", (("Geometry", "Repeat Input", "Geometry"), ("Index", "Integer Math.001", "Value"), ("Value", "Reroute.022", "Output"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (31.3, -192.99), "Frame.009", (("Vector", "Position.006", "Position"), )),
            "Separate XYZ.005": ("ShaderNodeSeparateXYZ", (32.37, -48.41), "Frame.009", (("Vector", "Vector Math.012", "Vector"), )),
            "Separate XYZ.006": ("ShaderNodeSeparateXYZ", (31.8, -97.78), "Frame.009", (("Vector", "Vector Rotate", "Vector"), )),
            "Separate XYZ.007": ("ShaderNodeSeparateXYZ", (30.44, -146.15), "Frame.009", (("Vector", "Reroute.030", "Output"), )),
            "Set Position.004": ("GeometryNodeSetPosition", (120.93, -36.15), "Frame.006", (("Geometry", "Group Input", "Support"), ("Position", "Group Input", "Position"), )),
            "Switch.001": ("GeometryNodeSwitch", (1627.02, -181.55), "Frame.007", (("False", "Repeat Input", "Ni"), ("Switch", "Compare", "Result"), ("True", "Reroute.019", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (118.97, -128.19), "Frame.006", (("Vector", "Reroute.013", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (201.3, -380.2), "Frame.007", (("Vector", "Edge Vertices.001", "Position 1"), ("Vector#1", "Edge Vertices.001", "Position 2"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (1413.99, 42.3), None, (("Vector", "Reroute.030", "Output"), ("Vector#1", "Vector Rotate", "Vector"), )),
            "Vector Math.018": ("ShaderNodeVectorMath", (1159.0, -299.39), "Frame.007", (("Vector", "Reroute.027", "Output"), ("Vector#1", "Reroute.021", "Output"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (938.85, -306.18), "Frame.007", (("Vector", "Sample Index.009", "Value"), ("Vector#1", "Sample Index.008", "Value"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (937.05, -264.73), "Frame.007", (("Vector", "Repeat Input", "N"), ("Vector#1", "Sample Index.008", "Value"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (1322.62, -267.76), "Frame.007", (("Vector", "Reroute.020", "Output"), ("Vector#1", "Vector Math.018", "Vector"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (30.43, -50.28), "Frame.004", (("Angle", "Group Input", "Twist"), ("Axis", "Reroute.030", "Output"), ("Vector", "Repeat Output", "Ni"), )),
        }