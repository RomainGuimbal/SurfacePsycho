from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPUVVectorToSurfaceVector(CustomGeometryGroup):
    _name = "SP - UV Vector to Surface Vector"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        uv_vector = tree.inputs.vector("UV Vector", (0.0, 0.0), dimensions=2)
        su = tree.inputs.vector("Su", (0.0, 0.0, 0.0), hide_value=True)
        sv = tree.inputs.vector("Sv", (0.0, 0.0, 0.0), hide_value=True)
        vector = tree.outputs.vector("Vector")

        math_1 = ((uv_vector.x * su.x).props(hide=True) + (uv_vector.y * sv.x).props(hide=True)).props(hide=True)
        math_2 = ((uv_vector.x * su.y).props(hide=True) + (uv_vector.y * sv.y).props(hide=True)).props(hide=True)
        math_3 = ((uv_vector.x * su.z).props(hide=True) + (uv_vector.y * sv.z).props(hide=True)).props(hide=True)
        combine_xyz = g.CombineXYZ(x=math_1, y=math_2, z=math_3)

        combine_xyz >> vector