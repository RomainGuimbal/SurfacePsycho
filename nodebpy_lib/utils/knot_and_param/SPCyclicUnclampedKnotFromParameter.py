from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCyclicUnclampedKnotFromParameter(CustomGeometryGroup):
    _name = "SP - Cyclic Unclamped Knot from Parameter"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_cyclic_unclamped_knot_from_parameter", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        parameter = tree.inputs.float("Parameter", 0.0)
        virtual_point_count = tree.inputs.integer("Virtual Point Count", 1)
        degree = tree.inputs.integer("Degree", 0)
        knot = tree.outputs.float("Knot")

        index = g.Index()
        integer_math = index.o.index % virtual_point_count
        math_1 = (parameter.point.at((integer_math + 1).props(hide=True)) - parameter.point.at(integer_math)).props(hide=True)
        evaluate_at_index = math_1.point.at((index.o.index + (degree + 4)) % virtual_point_count).props(width=134.48, hide=True)
        evaluate_at_index.point.leading() >> knot
        viewer = g.Viewer()
        viewer.items.geometry(g.MeshLine(), "Mesh")
        viewer.items.float(evaluate_at_index, "Value")