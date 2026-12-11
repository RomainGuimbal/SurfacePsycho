from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.utils.math_utils.DistanceFromPlane import DistanceFromPlane
from nodebpy_lib.utils.math_utils.ProjectPointOnAxisPlane import ProjectPointOnAxisPlane
from nodebpy_lib.utils.math_utils.SPMirrorPoint import SPMirrorPoint


class SPMirrorUnifiedCurveIntern(CustomGeometryGroup):
    _name = "SP - Mirror Unified Curve [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_mirror_unified_curve_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        axis = tree.inputs.integer("Axis", 0, min_value=0, max_value=2)
        hard_split = tree.inputs.boolean("Hard Split", False)
        merge_distance = tree.inputs.float("Merge distance", 0.001, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        clipping = tree.inputs.boolean("Clipping", False)
        flip = tree.inputs.boolean("Flip", False)
        object_matrix = tree.inputs.matrix("Object Matrix", hide_value=True)
        mirror_plane_normal = tree.inputs.vector("Mirror Plane Normal", (0.0, 0.0, 0.0), hide_value=True)
        mirror_plane_point = tree.inputs.vector("Mirror Plane Point", (0.0, 0.0, 0.0), hide_value=True, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(axis, ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))).props(label="Axis Selector", hide=True)
        mesh_island = g.MeshIsland()
        position = g.Position()
        project_point_on_axis_plane = ProjectPointOnAxisPlane(**{"Object Matrix": object_matrix}, Axis=axis, Point=position).props(width=293.36)
        distance_from_plane = DistanceFromPlane(Point=position, **{"Plane Normal": mirror_plane_normal, "Plane Point": mirror_plane_point}).props(width=293.36)
        compare = distance_from_plane.o.distance < merge_distance
        with g.Frame("Clippping"):
            compare_1 = distance_from_plane.o.signed_distance < 0.0
            boolean_math = flip.switch.boolean(compare_1, (~compare_1).props(hide=True)).props(hide=True) & clipping
        reroute = g.Reroute(input=compare).props(width=19.0)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(g.SampleIndex.point.integer(input, mesh_island.o.island_count)))
        geometry_1 = for_each.generated_items.geometry(name="Geometry")
        value = for_each.generated_items.integer(name="Value")
        separate_geometry = g.SeparateGeometry.point(input, g.Compare.integer.equal(mesh_island.o.island_index, for_each.index))
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=180.0)
        capture = g.CaptureAttribute.point(geometry=sp_prepare_wire)
        degree = capture.items.integer(g.NamedAttribute.integer("Degree").o.attribute, "Degree")
        index = capture.items.integer(g.Index(), "Index")
        sp_mirror_point = SPMirrorPoint(Point=position, **{"Plane Normal": index_switch.o.output.rotate(object_matrix.rotation), "Plane Origin": mirror_plane_point}).props(width=294.53)
        sort_elements = (
            capture.o.geometry
            >> g.SortElements.point(sort_weight=(0.0 - sp_prepare_wire.o.is_endpoint).props(hide=True))
        )
        sample_index = g.SampleIndex.point.integer(sort_elements, degree.output, (g.Index().o.index - 1) % sp_prepare_wire.o.segment_count)
        capture_1 = g.CaptureAttribute.point(geometry=input)
        boolean = capture_1.items.boolean(boolean_math, "Boolean")
        separate_geometry_1 = (
            capture_1.o.geometry
            >> g.SetPosition(selection=boolean_math, position=project_point_on_axis_plane)
            >> g.SeparateGeometry.edge(selection=compare.point.evaluate())
        )
        capture_2 = g.CaptureAttribute.point(geometry=sort_elements)
        value_1 = capture_2.items.integer((g.Index() >= sp_prepare_wire.o.segment_count).switch.integer(sample_index), "Value")
        sample_index_1 = (
            capture_2.o.geometry
            >> g.SortElements.point(group_id=index.output)
            >> g.SampleIndex.point.integer(value=value_1.output, index=g.Index())
        )
        sp_prepare_wire >> geometry_1.input
        sample_index_1 >> value.input
        sample_index_2 = g.SampleIndex.point.integer(geometry_1.output, value.output, g.Index())
        store_named_attribute = g.StoreNamedAttribute.point.integer(g.SetPosition(geometry=separate_geometry_1.o.inverted, position=sp_mirror_point), name="Degree", value=sample_index_2).props(width=140.0, mute=True)
        store_named_attribute_1 = g.StoreNamedAttribute.point.integer(separate_geometry_1.o.inverted, name="Degree", value=sample_index_2).props(width=140.0, mute=True)
        (
            ((g.JoinGeometry((store_named_attribute_1, store_named_attribute)).props(hide=True) >> g.MergeByDistance(selection=reroute, distance=merge_distance * 2.0) >> g.StoreNamedAttribute.point.boolean(selection=(boolean.output & hard_split).props(hide=True), name="Endpoints", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=(reroute.o.output & (~hard_split).props(hide=True)).props(hide=True), name="Endpoints")).props(width=140.0)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (574.91, -137.55), "Frame", (("Boolean", "Switch", "Output"), ("Boolean#1", "Group Input", "Clipping"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (198.89, -159.06), "Frame", (("Boolean", "Compare.001", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1555.87, -229.04), None, (("Boolean", "Reroute.002", "Output"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1545.72, -269.73), None, (("Boolean", "Group Input", "Hard Split"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (1544.98, -317.13), None, (("Boolean", "Capture Attribute", "Boolean"), ("Boolean#1", "Group Input", "Hard Split"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-158.82, 32.21), None, (("Boolean", "Boolean Math", "Boolean"), ("Geometry", "Group Input", "Input"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (-673.18, 876.26), None, (("Degree", "Named Attribute", "Attribute"), ("Geometry", "Group", "Wire"), ("Index", "Index.001", "Index"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (217.79, 833.36), None, (("Geometry", "Sort Elements", "Geometry"), ("Value", "Switch.001", "Output"), )),
            "Compare": ("FunctionNodeCompare", (-96.25, -457.79), None, (("A", "Group.002", "Distance"), ("B", "Group Input", "Merge distance"), )),
            "Compare.001": ("FunctionNodeCompare", (30.37, -35.99), "Frame", (("A", "Group.002", "Signed Distance"), )),
            "Compare.002": ("FunctionNodeCompare", (-1513.79, 634.19), None, (("A", "Mesh Island", "Island Index"), ("B", "For Each Geometry Element Input", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (-129.03, 549.43), None, (("A", "Index.003", "Index"), ("B", "Group", "Segment Count"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (76.21, -450.68), None, (("Value", "Compare", "Result"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-1680.15, 728.09), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (891.18, 649.33), None, (("Geometry", "Group", "Wire"), ("Value", "Sample Index.004", "Value"), )),
            "Frame": ("NodeFrame", (-957.18, -85.2), None, ()),
            "Group": ("GeometryNodeGroup", (-1154.63, 700.89), None, (("Wire", "Separate Geometry.001", "Selection"), )),
            "Group Input": ("NodeGroupInput", (-2161.02, 56.04), None, ()),
            "Group Output": ("NodeGroupOutput", (2362.75, -132.99), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-1336.74, -497.77), None, (("Axis", "Group Input", "Axis"), ("Object Matrix", "Group Input", "Object Matrix"), ("Point", "Position.001", "Position"), )),
            "Group.002": ("GeometryNodeGroup", (-1336.74, -304.72), None, (("Plane Normal", "Group Input", "Mirror Plane Normal"), ("Plane Point", "Group Input", "Mirror Plane Point"), ("Point", "Position.001", "Position"), )),
            "Group.005": ("GeometryNodeGroup", (-1336.74, -665.66), None, (("Plane Normal", "Rotate Vector", "Vector"), ("Plane Origin", "Group Input", "Mirror Plane Point"), ("Point", "Position.001", "Position"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (-1643.99, -682.85), None, (("Index", "Group Input", "Axis"), )),
            "Index.001": ("GeometryNodeInputIndex", (-899.79, 767.12), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (1013.66, 438.01), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (-291.69, 487.75), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (448.92, 623.53), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (-734.85, 533.26), None, ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-568.13, 575.02), None, (("Value", "Index.005", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-394.46, 616.59), None, (("Value", "Integer Math.002", "Value"), ("Value#1", "Group", "Segment Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1210.99, 41.7), None, (("Geometry", "Store Named Attribute.002", "Geometry"), ("Geometry", "Store Named Attribute.003", "Geometry"), )),
            "Math": ("ShaderNodeMath", (1227.58, -8.49), None, (("Value", "Group Input", "Merge distance"), )),
            "Math.001": ("ShaderNodeMath", (-672.21, 666.18), None, (("Value#1", "Group", "Is Endpoint"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1482.38, 2.96), None, (("Distance", "Math", "Value"), ("Geometry", "Join Geometry", "Geometry"), ("Selection", "Reroute.002", "Output"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-2101.09, 434.13), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-899.87, 894.17), None, ()),
            "Points": ("GeometryNodePoints", (-1874.47, 880.29), None, (("Count", "Sample Index", "Value"), )),
            "Position.001": ("GeometryNodeInputPosition", (-1627.82, -517.05), None, ()),
            "Reroute.002": ("NodeReroute", (1401.66, -131.82), None, (("Input", "Compare", "Result"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (-1652.32, -736.59), None, (("Rotation", "Separate Transform", "Rotation"), ("Vector", "Index Switch", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1873.02, 673.2), None, (("Geometry", "Group Input", "Input"), ("Value", "Mesh Island", "Island Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-147.95, 779.81), None, (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math.004", "Value"), ("Value", "Capture Attribute.001", "Degree"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (1193.95, 581.3), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Index", "Index.002", "Index"), ("Value", "For Each Geometry Element Output", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (654.07, 826.74), None, (("Geometry", "Sort Elements.001", "Geometry"), ("Index", "Index.004", "Index"), ("Value", "Capture Attribute.002", "Value"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (348.0, 98.13), None, (("Geometry", "Set Position.001", "Geometry"), ("Selection", "Evaluate on Domain", "Value"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-1326.94, 583.22), None, (("Geometry", "Group Input", "Input"), ("Selection", "Compare.002", "Result"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (-1828.77, -680.37), None, (("Transform", "Group Input", "Object Matrix"), )),
            "Set Position": ("GeometryNodeSetPosition", (589.63, 28.54), None, (("Geometry", "Separate Geometry", "Inverted"), ("Position", "Group.005", "Result"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (19.13, 34.5), None, (("Geometry", "Capture Attribute", "Geometry"), ("Position", "Group.001", "Vector"), ("Selection", "Boolean Math", "Boolean"), )),
            "Sort Elements": ("GeometryNodeSortElements", (-366.22, 847.06), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Sort Weight", "Math.001", "Value"), )),
            "Sort Elements.001": ("GeometryNodeSortElements", (435.12, 817.43), None, (("Geometry", "Capture Attribute.002", "Geometry"), ("Group ID", "Capture Attribute.001", "Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2029.34, -106.92), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Boolean Math.002", "Boolean"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1839.26, -32.62), None, (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Boolean Math.004", "Boolean"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (905.82, 77.45), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Sample Index.003", "Value"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (901.78, 289.5), None, (("Geometry", "Separate Geometry", "Inverted"), ("Value", "Sample Index.003", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (398.19, -171.27), "Frame", (("False", "Compare.001", "Result"), ("Switch", "Group Input", "Flip"), ("True", "Boolean Math.001", "Boolean"), )),
            "Switch.001": ("GeometryNodeSwitch", (57.23, 681.64), None, (("False", "Sample Index.001", "Value"), ("Switch", "Compare.004", "Result"), )),
        }