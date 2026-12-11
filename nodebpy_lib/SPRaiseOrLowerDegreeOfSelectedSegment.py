from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRaiseOrLowerCurveDegree import SPRaiseOrLowerCurveDegree


class SPRaiseOrLowerDegreeOfSelectedSegment(CustomGeometryGroup):
    _name = "SP - Raise or Lower Degree of Selected Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_raise_or_lower_degree_of_selected_segment", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        iterations = tree.inputs.integer("Iterations", 1, min_value=-15, max_value=15)
        method = tree.inputs.menu("Method", "Fast", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.edge(geometry, g.Selection().o.boolean)
        capture = g.CaptureAttribute.point(geometry=separate_geometry.o.inverted)
        boolean = capture.items.boolean(g.NamedAttribute.boolean("Endpoints").o.attribute, "Boolean")
        sp_raise_or_lower_curve_degree = SPRaiseOrLowerCurveDegree(Geometry=separate_geometry.o.selection, Iterations=iterations, Method=method).props(width=185.9)
        capture_1 = g.CaptureAttribute.point(geometry=sp_raise_or_lower_curve_degree)
        boolean_1 = capture_1.items.boolean(True, "Boolean")
        compare = g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1)
        capture_2 = g.CaptureAttribute.point(geometry=g.JoinGeometry((capture.o.geometry, capture_1.o.geometry)))
        boolean_2 = capture_2.items.boolean(boolean.output | compare, "Boolean")
        (
            (capture_2.o.geometry >> g.MergeByDistance(selection=compare, distance=0.01) >> g.MeshToCurve() >> g.CurveToMesh() >> g.StoreNamedAttribute.point.boolean(selection=boolean_2.output, name="Endpoints", value=True)).props(width=140.0)
            >> g.SetSelection.point(selection=boolean_1.output)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (293.19, -136.49), None, (("Boolean", "Capture Attribute.001", "Boolean"), ("Boolean#1", "Compare", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (655.63, 67.08), None, (("Boolean", "Boolean Math", "Boolean"), ("Geometry", "Join Geometry.001", "Geometry"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (66.97, -111.38), None, (("Boolean", "Named Attribute", "Attribute"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (238.39, 77.33), None, (("Geometry", "Group", "Geometry"), )),
            "Compare": ("FunctionNodeCompare", (-91.37, -422.33), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1262.18, 78.44), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group": ("GeometryNodeGroup", (14.41, 54.78), None, (("Geometry", "Separate Geometry", "Selection"), ("Iterations", "Group Input", "Iterations"), ("Method", "Group Input", "Method"), )),
            "Group Input": ("NodeGroupInput", (-450.87, 0.69), None, ()),
            "Group Output": ("NodeGroupOutput", (1872.36, -33.35), None, (("Geometry", "Set Selection", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (425.46, -21.28), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Geometry", "Capture Attribute.002", "Geometry"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (923.16, 112.1), None, (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1090.28, 77.06), None, (("Mesh", "Merge by Distance", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-274.32, -273.2), None, ()),
            "Selection": ("GeometryNodeToolSelection", (-448.78, -200.41), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-216.56, -66.22), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Selection", "Boolean"), )),
            "Set Selection": ("GeometryNodeToolSetSelection", (1696.28, -164.39), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Capture Attribute.002", "Boolean"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1481.93, -26.93), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Selection", "Capture Attribute", "Boolean"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (-280.56, -492.45), None, ()),
        }