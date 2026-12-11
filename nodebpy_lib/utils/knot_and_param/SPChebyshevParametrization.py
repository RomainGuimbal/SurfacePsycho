import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPChebyshevParametrization(CustomGeometryGroup):
    _name = "SP - Chebyshev Parametrization"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_chebyshev_parametrization", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        value = tree.outputs.float("Value")

        domain_size = g.DomainSize(input).props(width=105.73, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        index = g.Index()
        math_1 = (index.o.index * math.pi / (domain_size.o.point_count - 1).props(hide=True)).cos().props(hide=True)
        sample_index = g.SampleIndex.point.float(input, ((1.0 - math_1) / 2.0).min(1.0).props(label="Clamp slight overshoot", width=181.62), index)

        sample_index >> value