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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Cube": ("GeometryNodeMeshCube", (29.96, -35.81), "Frame.003", ()),
            "Frame": ("NodeFrame", (-154.59, 345.74), None, ()),
            "Frame.001": ("NodeFrame", (-154.59, 1181.15), None, ()),
            "Frame.002": ("NodeFrame", (-154.59, 765.04), None, ()),
            "Frame.003": ("NodeFrame", (296.47, -307.02), None, ()),
            "Group": ("GeometryNodeGroup", (30.24, -45.23), "Frame.002", ()),
            "Group Input": ("NodeGroupInput", (-278.04, -164.57), None, ()),
            "Group Output": ("NodeGroupOutput", (1459.85, -88.23), None, (("Geometry", "Transform Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (30.24, -60.71), "Frame", ()),
            "Group.002": ("GeometryNodeGroup", (30.24, -75.88), "Frame.001", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (735.67, -48.97), None, (("Geometry", "Cube", "Mesh"), ("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Mesh Line.001", "Mesh"), ("Geometry", "Mesh Line.002", "Mesh"), ("Geometry", "Transform Geometry.002", "Geometry"), ("Geometry", "Transform Geometry.003", "Geometry"), ("Geometry", "Transform Geometry.004", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (408.36, -129.55), None, ()),
            "Mesh Line.001": ("GeometryNodeMeshLine", (408.36, -29.01), None, ()),
            "Mesh Line.002": ("GeometryNodeMeshLine", (408.36, -79.28), None, ()),
            "Transform Geometry": ("GeometryNodeTransform", (1269.85, -66.87), None, (("Geometry", "Transform Geometry.001", "Geometry"), ("Transform", "Group Input", "Transform"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (961.75, -42.89), None, (("Geometry", "Join Geometry", "Geometry"), ("Scale", "Group Input", "View Scale"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (228.31, -35.86), "Frame.002", (("Geometry", "Group", "Geometry"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (228.31, -36.0), "Frame", (("Geometry", "Group.001", "Geometry"), )),
            "Transform Geometry.004": ("GeometryNodeTransform", (228.31, -35.85), "Frame.001", (("Geometry", "Group.002", "Geometry"), )),
        }