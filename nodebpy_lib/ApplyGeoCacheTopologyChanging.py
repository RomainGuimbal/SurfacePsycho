from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ApplyGeoCacheTopologyChanging(CustomGeometryGroup):
    _name = "Apply Geo Cache - Topology Changing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        new_geometry = tree.inputs.geometry("New Geometry")
        cached_geometry = tree.inputs.geometry("Cached Geometry")
        sim_attributes = tree.inputs.string("Sim Attributes", "", description="List of attribute names (not) to transfer. A wildcard (*) at the end is allowed", optional_label=True)
        point_id = tree.inputs.integer("Point ID", 0, hide_value=True, default_input="INDEX")
        edge_id = tree.inputs.integer("Edge ID", 0, hide_value=True, default_input="INDEX")
        face_id = tree.inputs.integer("Face ID", 0, hide_value=True, default_input="INDEX")
        corner_id = tree.inputs.integer("Corner ID", 0, hide_value=True, default_input="INDEX")
        curve_id = tree.inputs.integer("Curve ID", 0, hide_value=True, default_input="INDEX")
        instance_id = tree.inputs.integer("Instance ID", 0, hide_value=True, default_input="INDEX")
        mixed_geometry = tree.outputs.geometry("Mixed Geometry")

        get_geometry_bundle = (
            (cached_geometry >> g.TransferAttributes(target_point_id=point_id, target_edge_id=edge_id, target_face_id=face_id, target_corner_id=corner_id, target_curve_id=curve_id, target_instance_id=instance_id, source=new_geometry, source_point_id=point_id, source_edge_id=edge_id, source_face_id=face_id, source_corner_id=corner_id, source_curve_id=curve_id, source_instance_id=instance_id, attribute_names=sim_attributes, exclude_names=True)).props(width=140.0, warning_propagation="ERRORS_AND_WARNINGS")
            >> g.GetGeometryBundle(remove=True)
        )
        join_bundle = g.JoinBundle((new_geometry.bundle(), get_geometry_bundle.o.bundle)).props(warning_propagation="NONE")
        get_geometry_bundle.o.geometry.set_bundle(join_bundle) >> mixed_geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Get Geometry Bundle": ("GeometryNodeGetGeometryBundle", (380.0, 380.0), None, (("Geometry", "Group Input.001", "New Geometry"), )),
            "Get Geometry Bundle.001": ("GeometryNodeGetGeometryBundle", (380.0, 260.0), None, (("Geometry", "Transfer Attributes", "Target"), )),
            "Group Input.001": ("NodeGroupInput", (-20.0, 280.0), None, ()),
            "Group Output": ("NodeGroupOutput", (960.0, 240.0), None, (("Mixed Geometry", "Set Geometry Bundle", "Geometry"), )),
            "Join Bundle": ("NodeJoinBundle", (580.0, 200.0), None, (("Bundle", "Get Geometry Bundle", "Bundle"), ("Bundle", "Get Geometry Bundle.001", "Bundle"), )),
            "Set Geometry Bundle": ("GeometryNodeSetGeometryBundle", (760.0, 260.0), None, (("Bundle", "Join Bundle", "Bundle"), ("Geometry", "Get Geometry Bundle.001", "Geometry"), )),
            "Transfer Attributes": ("GeometryNodeTransferAttributes", (200.0, 220.0), None, (("Attribute Names", "Group Input.001", "Sim Attributes"), ("Source", "Group Input.001", "New Geometry"), ("Source Corner ID", "Group Input.003", "Corner ID"), ("Source Curve ID", "Group Input.003", "Curve ID"), ("Source Edge ID", "Group Input.003", "Edge ID"), ("Source Face ID", "Group Input.003", "Face ID"), ("Source Instance ID", "Group Input.003", "Instance ID"), ("Source Point ID", "Group Input.003", "Point ID"), ("Target", "Group Input.001", "Cached Geometry"), ("Target Corner ID", "Group Input.002", "Corner ID"), ("Target Curve ID", "Group Input.002", "Curve ID"), ("Target Edge ID", "Group Input.002", "Edge ID"), ("Target Face ID", "Group Input.002", "Face ID"), ("Target Instance ID", "Group Input.002", "Instance ID"), ("Target Point ID", "Group Input.002", "Point ID"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.002",
                "location": (-20.0, 160.0),
                "parent": None,
                "links": [
                    ("Corner ID", "Transfer Attributes", "Target Corner ID"),
                    ("Curve ID", "Transfer Attributes", "Target Curve ID"),
                    ("Edge ID", "Transfer Attributes", "Target Edge ID"),
                    ("Face ID", "Transfer Attributes", "Target Face ID"),
                    ("Instance ID", "Transfer Attributes", "Target Instance ID"),
                    ("Point ID", "Transfer Attributes", "Target Point ID"),
                ],
            },
            {
                "name": "Group Input.003",
                "location": (-20.0, -20.0),
                "parent": None,
                "links": [
                    ("Corner ID", "Transfer Attributes", "Source Corner ID"),
                    ("Curve ID", "Transfer Attributes", "Source Curve ID"),
                    ("Edge ID", "Transfer Attributes", "Source Edge ID"),
                    ("Face ID", "Transfer Attributes", "Source Face ID"),
                    ("Instance ID", "Transfer Attributes", "Source Instance ID"),
                    ("Point ID", "Transfer Attributes", "Source Point ID"),
                ],
            },
        ]