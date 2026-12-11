import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.wire_font.ULetterWire import ULetterWire
from nodebpy_lib.utils.wire_font.VLetterWire import VLetterWire


class SPUVSpaceViewer(CustomGeometryGroup):
    _name = "SP - UV Space Viewer"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_uv_space_boundaries", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        enable = tree.inputs.boolean("Enable", False, structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.geometry("Output")

        with g.Frame("Corners"):
            mesh_line = g.MeshLine(count=2, start_location=(-0.02, 0.0, 0.0), offset=(-0.05, 0.0, 0.0))
            transform_geometry = g.TransformGeometry(geometry=mesh_line, rotation=(0.0, 0.0, math.pi / 2)).props(width=140.0, hide=True)
            join_geometry = g.JoinGeometry((mesh_line, transform_geometry))
            transform_geometry_1 = g.TransformGeometry(geometry=join_geometry, translation=(1.0, 0.0, 0.0), rotation=(0.0, 0.0, math.pi / 2)).props(width=140.0, hide=True)
            transform_geometry_2 = g.TransformGeometry(geometry=join_geometry, translation=(1.0, 1.0, 0.0), rotation=(0.0, 0.0, math.pi)).props(width=140.0, hide=True)
            transform_geometry_3 = g.TransformGeometry(geometry=join_geometry, translation=(0.0, 1.0, 0.0), rotation=(0.0, 0.0, -math.pi / 2)).props(width=140.0, hide=True)
            join_geometry_1 = g.JoinGeometry((join_geometry, transform_geometry_1, transform_geometry_2, transform_geometry_3))
        transform_geometry_4 = (VLetterWire().props(width=160.0) >> g.TransformGeometry(translation=(-0.07, 0.5, 0.0))).props(width=140.0)
        transform_geometry_5 = (ULetterWire().props(width=160.0) >> g.TransformGeometry(translation=(0.5, -0.07, 0.0))).props(width=140.0)
        (
            enable.switch.geometry(true=g.JoinGeometry((transform_geometry_4, transform_geometry_5, join_geometry_1)))
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-393.35, 786.74), None, ()),
            "Group": ("GeometryNodeGroup", (430.47, 240.96), None, ()),
            "Group Input": ("NodeGroupInput", (-492.18, 389.52), None, ()),
            "Group Output": ("NodeGroupOutput", (1466.37, 388.94), None, (("Output", "Switch.003", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (434.69, 329.45), None, ()),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (962.47, 291.85), None, (("Geometry", "Join Geometry.004", "Geometry"), ("Geometry", "Transform Geometry", "Geometry"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (476.9, -133.28), "Frame", (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Transform Geometry.003", "Geometry"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (882.91, -116.94), "Frame", (("Geometry", "Join Geometry.003", "Geometry"), ("Geometry", "Transform Geometry.006", "Geometry"), ("Geometry", "Transform Geometry.007", "Geometry"), ("Geometry", "Transform Geometry.008", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (30.25, -36.14), "Frame", ()),
            "Switch.003": ("GeometryNodeSwitch", (1185.4, 432.99), None, (("Switch", "Group Input", "Enable"), ("True", "Join Geometry.002", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (661.94, 304.26), None, (("Geometry", "Group.001", "Geometry"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (661.33, -43.33), None, (("Geometry", "Group", "Geometry"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (251.61, -220.01), "Frame", (("Geometry", "Mesh Line", "Mesh"), )),
            "Transform Geometry.006": ("GeometryNodeTransform", (663.09, -137.08), "Frame", (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Transform Geometry.007": ("GeometryNodeTransform", (658.63, -183.47), "Frame", (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Transform Geometry.008": ("GeometryNodeTransform", (661.31, -236.1), "Frame", (("Geometry", "Join Geometry.003", "Geometry"), )),
        }