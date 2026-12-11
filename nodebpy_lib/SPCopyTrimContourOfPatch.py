from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom


class SPCopyTrimContourOfPatch(CustomGeometryGroup):
    _name = "SP - Copy Trim Contour of Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_copy_trim_contour_of_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        store_named_attribute = (SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(target).o.geometry, "Keep Position Global": True}).props(width=295.0) >> g.RealizeInstances() >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
        join_geometry = g.JoinGeometry((g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute).o.inverted, store_named_attribute))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1118.46, -18.61), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (923.76, -69.49), None, (("Geometry", "Separate Geometry", "Inverted"), ("Geometry", "Store Named Attribute", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-332.94, -154.77), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (-7.23, -180.81), None, (("Object", "Group Input", "Target"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (528.65, -229.86), None, (("Geometry", "SP - Rebuild Contour Control Geom", "Prepared Wires"), )),
            "SP - Rebuild Contour Control Geom": ("GeometryNodeGroup", (210.53, -187.71), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-12.05, 5.05), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (702.45, -131.37), None, (("Geometry", "Realize Instances", "Geometry"), )),
        }