from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom


class SPCopyFlatPatchAsTrimContour(CustomGeometryGroup):
    _name = "SP - Copy Flat Patch as Trim Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_copy_flat_patch_as_trim_contour", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        flat_patch = tree.inputs.object("Flat Patch", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        realize_instances = (
            SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(flat_patch).o.geometry}).props(width=295.0)
            >> g.RealizeInstances()
        )
        project_point = g.Position().o.position.project_point(g.ObjectInfo(g.SelfObject()).o.transform)
        attribute_statistic = g.AttributeStatistic.point.vector(realize_instances, attribute=project_point).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Max", "Range", "Standard Deviation", "Variance"])
        set_position = g.SetPosition(geometry=realize_instances, position=project_point, offset=((0.0, 0.0, 0.0) - attribute_statistic.o.min).props(hide=True))
        store_named_attribute = g.StoreNamedAttribute.point.boolean(set_position, name="Trim Contour", value=True).props(width=140.0)
        join_geometry = g.JoinGeometry((g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute).o.inverted, store_named_attribute))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (498.23, -150.92), None, (("Attribute", "Project Point", "Vector"), ("Geometry", "Realize Instances", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (-53.91, -50.31), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-421.3, 53.81), None, ()),
            "Group Output": ("NodeGroupOutput", (1451.23, 28.11), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1278.81, 24.4), None, (("Geometry", "Separate Geometry", "Inverted"), ("Geometry", "Store Named Attribute", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (848.34, 189.3), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (-254.37, -99.35), None, (("Object", "Group Input", "Flat Patch"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (141.6, -370.57), None, (("Object", "Self Object", "Self Object"), )),
            "Position": ("GeometryNodeInputPosition", (138.55, -311.55), None, ()),
            "Project Point": ("FunctionNodeProjectPoint", (326.0, -315.26), None, (("Transform", "Object Info.001", "Transform"), ("Vector", "Position", "Position"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (299.08, -79.11), None, (("Geometry", "Group", "Prepared Wires"), )),
            "Self Object": ("GeometryNodeSelfObject", (-55.75, -506.1), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1034.98, 130.22), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (912.31, -76.14), None, (("Geometry", "Realize Instances", "Geometry"), ("Offset", "Vector Math", "Vector"), ("Position", "Project Point", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1090.18, -61.96), None, (("Geometry", "Set Position", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (659.32, -162.57), None, (("Vector#1", "Attribute Statistic", "Min"), )),
        }