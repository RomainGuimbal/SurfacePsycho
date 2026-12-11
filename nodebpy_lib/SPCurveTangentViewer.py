from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDPROTOCurveNormal import OLDPROTOCurveNormal


class SPCurveTangentViewer(CustomGeometryGroup):
    _name = "SP - Curve Tangent (viewer)"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_curve_tangent_viewer_", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        _outer_curve = tree.inputs.boolean("Outer Curve", True, structure_type="SINGLE", force_non_field=True)
        _compress = tree.inputs.boolean("Compress", False, structure_type="SINGLE", force_non_field=True)
        avoid_sharp_twist = tree.inputs.boolean("Avoid sharp twist", False)
        invert = tree.inputs.boolean("Invert", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        old_proto_curve_normal = OLDPROTOCurveNormal(Geometry=geometry, **{"Avoid sharp twist": avoid_sharp_twist}, Invert=invert).props(width=299.55)
        mesh_to_curve = (
            old_proto_curve_normal
            >> g.ExtrudeMesh.vertices(offset=old_proto_curve_normal.o.tangent, offset_scale=0.11000001)
            >> g.MeshToCurve()
        )
        join_geometry = g.JoinGeometry((geometry, g.Reroute(input=mesh_to_curve.o.curve).props(width=19.0)))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (5228.03, -53.06), None, (("Mesh", "Group.001", "Geometry"), ("Offset", "Group.001", "Tangent"), )),
            "Group Input": ("NodeGroupInput", (4623.86, 132.85), None, ()),
            "Group Output": ("NodeGroupOutput", (5838.5, 48.84), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (4891.53, -7.15), None, (("Avoid sharp twist", "Group Input", "Avoid sharp twist"), ("Geometry", "Group Input", "Geometry"), ("Invert", "Group Input", "Invert"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5653.28, 53.43), None, (("Geometry", "Group Input", "Geometry"), ("Geometry", "Reroute", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (5405.75, -55.42), None, (("Mesh", "Extrude Mesh", "Mesh"), )),
            "Reroute": ("NodeReroute", (5557.15, -35.86), None, (("Input", "Mesh to Curve", "Curve"), )),
        }