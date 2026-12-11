import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPFoleyParametrization(CustomGeometryGroup):
    _name = "SP - Foley Parametrization"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_foley_parametrization_todo", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        value = tree.outputs.float("Value")

        with g.Frame("Q"):
            position = g.Position()
            vector_math = (position.o.position - position.o.position.point.mean().props(hide=True)).props(hide=True)
            with g.Frame("Covariance matrix"):
                reroute = g.Reroute(input=vector_math).props(width=19.0)
                field_average = (reroute.o.output * reroute.o.output.x).props(hide=True).point.mean().props(hide=True, hide_outputs=["Median"])
                field_average_1 = (reroute.o.output * reroute.o.output.y).props(hide=True).point.mean().props(hide=True, hide_outputs=["Median"])
                field_average_2 = (reroute.o.output * reroute.o.output.z).props(hide=True).point.mean().props(hide=True, hide_outputs=["Median"])
                combine_matrix = g.CombineMatrix(column_1_row_1=field_average.x, column_1_row_2=field_average.y, column_1_row_3=field_average.z, column_2_row_1=field_average_1.x, column_2_row_2=field_average_1.y, column_2_row_3=field_average_1.z, column_3_row_1=field_average_2.x, column_3_row_2=field_average_2.y, column_3_row_3=field_average_2.z)
            sample_index = g.SampleIndex.point.matrix(input, combine_matrix)
            compare = g.Compare.float.equal(sample_index.o.value.determinant(), 0.0, 0.0000000001).props(hide=True)
            switch = compare.o.result.switch.matrix(sample_index.o.value.invert(), g.CombineTransform().props(hide_inputs=["Translation", "Rotation", "Scale"]))
        index = g.Index().props(hide=True)
        integer_math = (index.o.index - 1).props(hide=True)
        integer_math_1 = (index.o.index + 1).props(width=136.88, hide=True)
        _math_1 = g.Math.arccosine()
        reroute_1 = g.Reroute(input=integer_math_1).props(width=19.0)
        reroute_2 = g.Reroute(input=input).props(width=19.0)
        reroute_3 = g.Reroute(input=integer_math).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=switch).props(width=19.0)
        with g.Frame("Nielsen Metric"):
            edge_vertices = g.EdgeVertices().props(label="t(i+1)-ti", hide_outputs=["Vertex Index 1", "Vertex Index 2"])
            vector_math_1 = (edge_vertices.o.position_1 - edge_vertices.o.position_2).props(width=100.0, hide=True)
            vector_math_2 = vector_math_1.transform(reroute_5).dot(vector_math_1)
            reroute_6 = g.Reroute(input=vector_math_2.sqrt().props(hide=True)).props(label="di", width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output.edge.at(reroute_3).props(hide=True)).props(label="di-1", width=19.0)
        reroute_8 = g.Reroute(input=reroute_6.o.output).props(label="di", width=19.0)
        with g.Frame("teta on points"):
            with g.Frame("Nielsen Metric for points arround corner (squared)"):
                position_1 = g.Position()
                vector_math_3 = (position_1.o.position.point.at(integer_math).props(hide=True) - position_1.o.position.point.at(integer_math_1).props(hide=True)).props(width=100.0, hide=True)
                vector_math_4 = vector_math_3.transform(reroute_5).dot(vector_math_3)
            reroute_9 = g.Reroute(input=vector_math_4).props(width=19.0)
            with g.Frame("d²i + d²i-1 - M"):
                reroute_10 = g.Reroute(input=vector_math_2).props(label="d²i", width=19.0)
                reroute_11 = g.Reroute(input=reroute_10.o.output.edge.at(reroute_3).props(hide=True)).props(label="d²i-1", width=19.0)
                math_2 = (g.Reroute(input=reroute_10.o.output).props(width=19.0).o.output + reroute_11).props(width=100.0, hide=True)
                math_3 = (math_2 - reroute_9).props(width=100.0, hide=True)
            with g.Frame("/2.di.di-1"):
                math_4 = (reroute_7.o.output * reroute_8).props(width=100.0, hide=True)
                math_5 = (math_3 / (math_4 + math_4).props(label="*2", width=100.0, hide=True)).props(width=100.0, hide=True)
            math_6 = math.pi - math_5.acos()
        reroute_12 = g.Reroute(input=reroute_6.o.output.edge.at(reroute_1).props(hide=True)).props(label="di+1", width=19.0)
        with g.Frame():
            reroute_13 = g.Reroute(input=math_6.min(math.pi / 2).props(label="têta")).props(label="têta i", width=19.0)
            reroute_14 = g.Reroute(input=reroute_13.o.output.edge.at(reroute_1)).props(label="têta i+1", width=19.0)
            reroute_15 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
        _reroute_16 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        with g.Frame("delta ti"):
            reroute_18 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            reroute_20 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            reroute_21 = g.Reroute(input=g.Reroute(input=reroute_20.o.output).props(width=19.0).o.output).props(width=19.0)
            math_7 = ((reroute_18.o.output * reroute_17).props(hide=True) / (reroute_20.o.output + reroute_18).props(hide=True)).props(hide=True)
            math_8 = ((reroute_19.o.output * reroute_15).props(hide=True) / (reroute_19.o.output + reroute_20).props(hide=True)).props(hide=True)
            math_9 = (1.0 + ((math_8 + math_7).props(hide=True) * 1.5).props(label="3/2", hide=True)).props(hide=True)
            sample_index_1 = g.SampleIndex.edge.float(reroute_4, (reroute_21.o.output * math_9).props(hide=True), g.Index())
        accumulate_field = g.AccumulateField.point.float(sample_index_1)
        _sample_index_2 = (
            g.Reroute(input=reroute_2.o.output).props(width=19.0)
            >> g.SampleIndex.edge.float(value=math_6, index=g.Index())
        )
        sample_index_3 = g.SampleIndex.point.float(reroute_4, (accumulate_field.o.trailing / accumulate_field.o.total).props(hide=True), g.Index())
        (
            sample_index_3.o.value.point.evaluate().min(1.0).props(label="Clip slight overshoot", width=173.22)
            >> value
        )
        _points = g.Points(count=g.DomainSize(input).props(hide_outputs=["Face Count", "Face Corner Count"]).o.point_count, position=g.CombineXYZ(sample_index_3), radius=0.01)