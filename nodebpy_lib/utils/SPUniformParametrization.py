from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPUniformParametrization(CustomGeometryGroup):
    _name = "SP - Uniform Parametrization"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_uniform_parametrization", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        value = tree.outputs.float("Value")

        index = g.Index()
        reroute = g.Reroute(input=input).props(width=19.0)
        domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sample_index = g.SampleIndex.point.float(reroute, (index.o.index / (domain_size.o.point_count - 1).props(hide=True)).props(hide=True), index).props(hide=True)

        sample_index >> value