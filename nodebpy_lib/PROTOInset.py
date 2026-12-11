from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOInset(CustomGeometryGroup):
    _name = "PROTO inset"
    _tree_properties = {"default_group_node_width": 120, "node_tool_idname": "geometry.geometry_nodes_015", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 0.010000026, min_value=0.0, subtype="DISTANCE")
        scale = tree.inputs.float("Scale", 1.26, min_value=0.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        named_attribute = g.NamedAttribute.float("radius")
        named_attribute_1 = g.NamedAttribute.float("radius")
        store_named_attribute = g.StoreNamedAttribute.point.boolean(g.CurveCircle(radius=radius), g.Compare.integer.equal(g.Index(), 0), "a", True).props(width=140.0)
        curve_to_mesh = (
            (geometry >> g.SplitEdges() >> g.ScaleElements.edge(scale=scale) >> g.MeshToCurve() >> g.SetCurveTilt(tilt=-2.050762)).props(mute=True)
            >> g.CurveToMesh(profile_curve=store_named_attribute, scale=named_attribute_1.o.exists.switch.float(1.0, named_attribute_1.o.attribute), fill_caps=True)
        )
        curve_to_mesh_1 = (
            g.SeparateGeometry.point(curve_to_mesh, g.NamedAttribute.boolean("a").o.attribute)
            >> g.MeshToCurve()
            >> g.CurveToMesh(profile_curve=g.CurveCircle(radius=0.0013), scale=named_attribute.o.exists.switch.float(1.0, named_attribute.o.attribute), fill_caps=True)
        )
        _join_geometry = g.JoinGeometry((curve_to_mesh, curve_to_mesh_1))

        curve_to_mesh >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-157.92, -240.83), None, (("A", "Index", "Index"), )),
            "Curve Circle": ("GeometryNodeCurvePrimitiveCircle", (-483.69, -157.09), None, (("Radius", "Group Input", "Radius"), )),
            "Curve Circle.001": ("GeometryNodeCurvePrimitiveCircle", (901.66, -131.93), None, ()),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (438.98, 2.99), None, (("Curve", "Set Curve Tilt", "Curve"), ("Profile Curve", "Store Named Attribute", "Geometry"), ("Scale", "Switch.001", "Output"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (1208.05, -33.83), None, (("Curve", "Mesh to Curve.001", "Curve"), ("Profile Curve", "Curve Circle.001", "Curve"), ("Scale", "Switch", "Output"), )),
            "Group Input": ("NodeGroupInput", (-550.93, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1584.96, 12.2), None, (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Index": ("GeometryNodeInputIndex", (-369.01, -313.22), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1427.75, 98.33), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Geometry", "Curve to Mesh.001", "Mesh"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (79.03, 29.86), None, (("Mesh", "Scale Elements", "Geometry"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (1023.76, -24.82), None, (("Mesh", "Separate Geometry", "Selection"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (551.99, -166.16), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (1183.05, -33.83), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (413.98, 2.99), None, ()),
            "Scale Elements": ("GeometryNodeScaleElements", (-115.27, 112.52), None, (("Geometry", "Split Edges", "Mesh"), ("Scale", "Group Input", "Scale"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (820.27, 24.31), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Curve Tilt": ("GeometryNodeSetCurveTilt", (259.26, 13.6), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Split Edges": ("GeometryNodeSplitEdges", (-280.83, 24.67), None, (("Mesh", "Group Input", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (97.66, -110.17), None, (("Geometry", "Curve Circle", "Curve"), ("Selection", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (1183.05, -33.83), None, (("Switch", "Named Attribute.001", "Exists"), ("True", "Named Attribute.001", "Attribute"), )),
            "Switch.001": ("GeometryNodeSwitch", (413.98, 2.99), None, (("Switch", "Named Attribute.002", "Exists"), ("True", "Named Attribute.002", "Attribute"), )),
        }