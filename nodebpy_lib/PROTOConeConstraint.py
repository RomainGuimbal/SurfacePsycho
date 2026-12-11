from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPConeFrom2Faces import SPConeFrom2Faces
from nodebpy_lib.SPEvaluateCone import SPEvaluateCone
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class PROTOConeConstraint(CustomGeometryGroup):
    _name = "PROTO cone constraint"
    _tree_properties = {"default_group_node_width": 170, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_cone_from_2_faces = SPConeFrom2Faces(Geometry=geometry).props(width=220.0)
        sp_grid_mesh = SPGridMesh(**{"U Count": 3, "Min U": sp_cone_from_2_faces.o.start_angle, "Max U": sp_cone_from_2_faces.o.end_angle, "Shade Smooth": False})
        (
            SPEvaluateCone(**{"Control Geom": sp_cone_from_2_faces.o.cone_cv_s, "UV Space Geom": sp_grid_mesh}).props(width=191.73)
            >> g.RemoveNamedAttribute(name="custom_normal")
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (915.2, 1.24), None, (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (-128.15, -31.94), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (408.82, 4.04), None, (("Control Geom", "Group.002", "Cone CV's"), ("UV Space Geom", "SP - Grid Mesh", "Mesh"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (639.01, 4.51), None, (("Geometry", "Group.006", "Geometry"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (186.45, -124.85), None, (("Max U", "Group.002", "End Angle"), ("Min U", "Group.002", "Start Angle"), )),
        }