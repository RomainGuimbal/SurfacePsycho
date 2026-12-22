from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSolveSmallSystem(CustomGeometryGroup):
    _name = "SP - Solve Small System"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        matrix = tree.inputs.geometry("Matrix")
        rhs = tree.inputs.geometry("RHS")
        matrix_size = tree.inputs.integer("Matrix Size", 4, min_value=1)
        regularization = tree.inputs.float("Regularization", 0.000001)
        solution = tree.outputs.geometry("Solution")
        invertible = tree.outputs.boolean("Invertible")
        matrix_out = tree.outputs.geometry("Matrix Out")

        with g.Frame("Input: Regularize Diagonal"):
            with g.Frame("Diagonal mask"):
                index = g.Index()
                compare = g.Compare.integer.equal((index.o.index // matrix_size).props(hide=True), g.IntegerMath.modulo(index, matrix_size).props(hide=True)).props(hide=True)
            math_1 = (g.NamedAttribute.float("a").o.attribute + compare.o.result.switch.float(true=regularization)).props(hide=True)
            store_named_attribute = g.StoreNamedAttribute.point.float(matrix, name="a", value=math_1)
        with g.Frame("Repeat: Read Attributes"):
            named_attribute = g.NamedAttribute.float("a")
            named_attribute_1 = g.NamedAttribute.vector("b")
        with g.Frame("Repeat: Pivot Selection"):
            index_1 = g.Index()
            integer_math = index_1.o.index // matrix_size
            integer_math_1 = g.IntegerMath.modulo(index_1, matrix_size)
            repeat_zone = g.RepeatZone(matrix_size)
            invertible_1 = repeat_zone.items.boolean(name="Invertible")
            matrix_1 = repeat_zone.items.geometry(store_named_attribute, "Matrix")
            rhs_1 = repeat_zone.items.geometry(rhs, "RHS")
            sample_index = g.SampleIndex.point.float(matrix_1.current, named_attribute.o.attribute, repeat_zone.iteration * matrix_size + repeat_zone.iteration)
            compare_1 = abs(sample_index.o.value).props(hide=True) > 0.000000000001
            switch = compare_1.switch.float(1.0, sample_index)
        with g.Frame("Repeat: RHS Elimination"):
            sample_index_1 = g.SampleIndex.point.vector(rhs_1.current, named_attribute_1.o.attribute, repeat_zone.iteration)
            sample_index_2 = g.SampleIndex.point.float(matrix_1.current, named_attribute.o.attribute, (repeat_zone.iteration + (matrix_size * g.Index()).props(hide=True)).props(hide=True))
            vector_math = sample_index_1.o.value * (1.0 / switch)
            switch_1 = g.Compare.integer.equal(g.Index(), repeat_zone.iteration).o.result.switch.vector(named_attribute_1.o.attribute - vector_math * sample_index_2, vector_math)
            store_named_attribute_1 = g.StoreNamedAttribute.point.vector(rhs_1.current, name="b", value=switch_1)
        with g.Frame("Repeat: Matrix Elimination"):
            sample_index_3 = g.SampleIndex.point.float(matrix_1.current, named_attribute.o.attribute, integer_math * matrix_size + repeat_zone.iteration).props(hide=True)
            sample_index_4 = g.SampleIndex.point.float(matrix_1.current, named_attribute.o.attribute, repeat_zone.iteration * matrix_size + integer_math_1).props(hide=True)
            math_2 = sample_index_4.o.value / switch
            math_3 = (named_attribute.o.attribute - (sample_index_3.o.value * math_2).props(hide=True)).props(hide=True)
            switch_2 = g.Compare.integer.equal(integer_math, repeat_zone.iteration).o.result.switch.float(math_3, math_2).props(hide=True)
            store_named_attribute_2 = g.StoreNamedAttribute.point.float(matrix_1.current, name="a", value=switch_2)
        with g.Frame("Repeat: Invertibility Status"):
            (invertible_1.current & compare_1) >> invertible_1.next
            store_named_attribute_2 >> matrix_1.next
            store_named_attribute_1 >> rhs_1.next
        viewer = g.Viewer()
        viewer.items.geometry(rhs_1.result, "RHS")

        rhs_1.result >> solution
        invertible_1.result >> invertible
        matrix_1.result >> matrix_out