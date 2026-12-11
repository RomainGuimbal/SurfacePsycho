import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.wire_font.XLetterWire import XLetterWire
from nodebpy_lib.utils.wire_font.YLetterWire import YLetterWire
from nodebpy_lib.utils.wire_font.ZLetterWire import ZLetterWire


class SPTransformMatrixViewer(CustomGeometryGroup):
    _name = "SP - Transform Matrix Viewer"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        transform = tree.inputs.matrix("Transform")
        view_scale = tree.inputs.float("View Scale", 0.1, min_value=0.0, max_value=100.0)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("Face orientation indicates direct or indirect"):
            cube = g.Cube((0.1, 0.1, 0.1))
        with g.Frame("Y"):
            transform_geometry = (
                YLetterWire().props(width=160.0)
                >> g.TransformGeometry(translation=(0.02, 1.1, -0.02), rotation=(math.pi / 4, 0.0, math.pi / 4))
            )
        with g.Frame("Z"):
            transform_geometry_1 = (
                ZLetterWire().props(width=160.0)
                >> g.TransformGeometry(translation=(0.0, 0.0, 1.1), rotation=(math.pi / 2, 0.0, 3 * math.pi / 4))
            )
        with g.Frame("X"):
            transform_geometry_2 = (
                XLetterWire().props(width=160.0)
                >> g.TransformGeometry(translation=(1.1, 0.02, -0.02), rotation=(math.pi / 4, 0.0, math.pi))
            )
        (
            ((g.JoinGeometry((transform_geometry_1, g.MeshLine(2).props(hide=True), g.MeshLine(count=2, offset=(0.0, 1.0, 0.0)).props(hide=True), g.MeshLine(count=2, offset=(1.0, 0.0, 0.0)).props(hide=True), transform_geometry, transform_geometry_2, cube)) >> g.TransformGeometry(scale=view_scale)).props(width=140.0) >> g.TransformGeometry(transform=transform, mode="Matrix")).props(width=140.0)
            >> geometry
        )