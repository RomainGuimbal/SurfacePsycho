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