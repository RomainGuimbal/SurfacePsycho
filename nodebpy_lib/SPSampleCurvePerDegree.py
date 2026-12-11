from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSampleContour import SPSampleContour


class SPSampleCurvePerDegree(CustomGeometryGroup):
    _name = "SP - Sample Curve Per Degree"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_sample_curve_per_degree", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        sampled_curve = tree.inputs.object("Sampled Curve")
        fallback_resolution = tree.inputs.integer("Fallback Resolution", 8, description="For segments without a degree", min_value=3)
        method = tree.inputs.menu("Method", "Centripetal", optional_label=True)
        as_poly_curve = tree.inputs.boolean("As Poly Curve", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(method, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3, "Foley": 4})
        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(sampled_curve).o.geometry}).props(width=295.62)
        merge_by_distance = (
            (SPSampleContour(Wires=sp_rebuild_contour_control_geom, **{"Fallback Resolution": fallback_resolution, "Parametrisation Method": menu_switch.o.output}).props(width=200.0) >> g.StoreNamedAttribute.point.float(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1).o.result | as_poly_curve, name="Endpoints", value=1.0)).props(width=140.0)
            >> g.MergeByDistance(distance=0.00001)
        )
        join_geometry = g.JoinGeometry((merge_by_distance, geometry))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (575.65, -175.38), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "As Poly Curve"), )),
            "Compare": ("FunctionNodeCompare", (383.46, -167.66), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Group Input": ("NodeGroupInput", (-511.23, -61.33), None, ()),
            "Group Output": ("NodeGroupOutput", (1413.2, -94.09), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (340.78, 64.56), None, (("Fallback Resolution", "Group Input", "Fallback Resolution"), ("Parametrisation Method", "Menu Switch.001", "Output"), ("Wires", "Group.014", "Prepared Wires"), )),
            "Group.014": ("GeometryNodeGroup", (-58.73, 165.66), None, (("Target meshed Curve", "Object Info.001", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1163.96, -66.38), None, (("Geometry", "Group Input", "Geometry"), ("Geometry", "Merge by Distance", "Geometry"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-51.03, -232.05), None, (("Menu", "Group Input", "Method"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (917.48, 133.14), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (-230.62, 169.17), None, (("Object", "Group Input", "Sampled Curve"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (766.32, 137.22), None, (("Geometry", "Group.001", "Sampled Contour"), ("Selection", "Boolean Math", "Boolean"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (220.17, -164.86), None, ()),
        }