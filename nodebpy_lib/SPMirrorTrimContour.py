from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.utils.math_utils.DistanceFromPlane import DistanceFromPlane
from nodebpy_lib.utils.math_utils.ProjectPointOnAxisPlane import ProjectPointOnAxisPlane
from nodebpy_lib.utils.math_utils.SPMirrorPoint import SPMirrorPoint


class SPMirrorTrimContour(CustomGeometryGroup):
    _name = "SP - Mirror Trim Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_mirror_trim_contour", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        axis = tree.inputs.integer("Axis", 0, min_value=0, max_value=1)
        u = tree.inputs.float("U", 0.5)
        v = tree.inputs.float("V", 0.5)
        angle = tree.inputs.float("Angle", 0.0, subtype="ANGLE")
        hard_split = tree.inputs.boolean("Hard Split", False)
        merge_distance = tree.inputs.float("Merge distance", 0.001, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        clipping = tree.inputs.boolean("Clipping", True)
        flip = tree.inputs.boolean("Flip", False)
        geometry_1 = tree.outputs.geometry("Geometry")
        with tree.panel("Mirror Plane", reuse=False):
            pass

        with g.Frame("Mirror plane"):
            combine_xyz = g.CombineXYZ(z=angle)
            combine_transform = g.CombineTransform(translation=g.CombineXYZ(x=u, y=v), rotation=combine_xyz)
            rotate_vector = g.IndexSwitch.vector(axis, ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0))).o.output.rotate(combine_xyz)
        index_switch = g.IndexSwitch.vector(axis, ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))).props(label="Axis Selector", hide=True)
        position = g.Position()
        project_point_on_axis_plane = ProjectPointOnAxisPlane(**{"Object Matrix": combine_transform}, Axis=axis, Point=position).props(width=293.36)
        reroute = g.Reroute(input=merge_distance).props(width=19.0)
        reroute_1 = g.Reroute(input=hard_split).props(width=19.0)
        reroute_2 = g.Reroute(input=flip).props(width=19.0)
        reroute_3 = g.Reroute(input=clipping).props(width=19.0)
        reroute_4 = g.Reroute(input=geometry).props(width=19.0)
        with g.Frame("WIP Attribute recover"):
            mesh_island = g.MeshIsland()
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(g.SampleIndex.point.integer(reroute_4, mesh_island.o.island_count)))
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            value = for_each.generated_items.integer(name="Value")
            separate_geometry = g.SeparateGeometry.point(reroute_4, g.Compare.integer.equal(mesh_island.o.island_index, for_each.index))
            sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=180.0)
            capture = g.CaptureAttribute.point(geometry=sp_prepare_wire)
            degree = capture.items.integer(g.NamedAttribute.integer("Degree").o.attribute, "Degree")
            index = capture.items.integer(g.Index(), "Index")
            sort_elements = (
                capture.o.geometry
                >> g.SortElements.point(sort_weight=(0.0 - sp_prepare_wire.o.is_endpoint).props(hide=True))
            )
            sample_index = g.SampleIndex.point.integer(sort_elements, degree.output, (g.Index().o.index - 1) % sp_prepare_wire.o.segment_count)
            capture_1 = g.CaptureAttribute.point(geometry=sort_elements)
            value_1 = capture_1.items.integer((g.Index() >= sp_prepare_wire.o.segment_count).switch.integer(sample_index), "Value")
            sample_index_1 = (
                capture_1.o.geometry
                >> g.SortElements.point(group_id=index.output)
                >> g.SampleIndex.point.integer(value=value_1.output, index=g.Index())
            )
            sp_prepare_wire >> geometry_2.input
            sample_index_1 >> value.input
            sample_index_2 = g.SampleIndex.point.integer(geometry_2.output, value.output, g.Index())
        distance_from_plane = DistanceFromPlane(Point=position, **{"Plane Normal": rotate_vector, "Plane Point": combine_transform.o.transform.translation}).props(width=293.36)
        reroute_5 = g.Reroute(input=distance_from_plane.o.signed_distance).props(width=19.0)
        with g.Frame("Clippping"):
            compare = reroute_5 < 0.0
            boolean_math = reroute_2.o.output.switch.boolean(compare, (~compare).props(hide=True)).props(hide=True) & reroute_3
        compare_1 = g.Reroute(input=distance_from_plane.o.distance).props(width=19.0) < merge_distance
        reroute_6 = g.Reroute(input=compare_1).props(width=19.0)
        sp_mirror_point = SPMirrorPoint(Point=position, **{"Plane Normal": index_switch.o.output.rotate(combine_transform.o.transform.rotation), "Plane Origin": combine_transform.o.transform.translation}).props(width=294.53)
        reroute_7 = g.Reroute(input=boolean_math).props(width=19.0)
        capture_2 = g.CaptureAttribute.point(geometry=reroute_4)
        boolean = capture_2.items.boolean(reroute_7, "Boolean")
        separate_geometry_1 = (
            (capture_2.o.geometry >> g.SetPosition(selection=reroute_7, position=project_point_on_axis_plane)).props(hide_inputs=["Offset"])
            >> g.SeparateGeometry.edge(selection=g.Reroute(input=compare_1.point.evaluate()).props(width=19.0))
        )
        set_position = g.SetPosition(geometry=separate_geometry_1.o.inverted, position=sp_mirror_point).props(hide_inputs=["Selection", "Offset"])
        with g.Frame("Attributes"):
            reroute_8 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.integer(set_position, name="Degree", value=sample_index_2).props(width=140.0, mute=True)
            store_named_attribute_1 = g.StoreNamedAttribute.point.integer(separate_geometry_1.o.inverted, name="Degree", value=sample_index_2).props(width=140.0, mute=True)
            (
                ((g.JoinGeometry((store_named_attribute_1, store_named_attribute)).props(hide=True) >> g.MergeByDistance(selection=reroute_10, distance=(reroute_8.o.output + reroute_8).props(hide=True)) >> g.StoreNamedAttribute.point.boolean(selection=(boolean.output & reroute_9).props(hide=True), name="Endpoints", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=(reroute_10.o.output & (~reroute_9.o.output).props(hide=True)).props(hide=True), name="Endpoints")).props(width=140.0)
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.005": ("FunctionNodeBooleanMath", (574.82, -137.35), "Frame.001", (("Boolean", "Switch.001", "Output"), ("Boolean#1", "Reroute.013", "Output"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (198.79, -158.87), "Frame.001", (("Boolean", "Compare.003", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (491.3, -590.45), "Frame.003", (("Boolean", "Reroute.003", "Output"), ("Boolean#1", "Boolean Math.008", "Boolean"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (481.15, -631.14), "Frame.003", (("Boolean", "Reroute.008", "Output"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (484.5, -666.96), "Frame.003", (("Boolean", "Capture Attribute.001", "Boolean"), ("Boolean#1", "Reroute.008", "Output"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (3218.65, -201.16), None, (("Boolean", "Reroute.006", "Output"), ("Geometry", "Reroute.014", "Output"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (1398.36, -54.14), "Frame.002", (("Degree", "Named Attribute", "Attribute"), ("Geometry", "Group.001", "Wire"), ("Index", "Index.001", "Index"), )),
            "Capture Attribute.003": ("GeometryNodeCaptureAttribute", (2289.32, -97.04), "Frame.002", (("Geometry", "Sort Elements", "Geometry"), ("Value", "Switch.002", "Output"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (287.39, -232.07), "Frame", (("Rotation", "Combine XYZ.002", "Vector"), ("Translation", "Combine XYZ.001", "Vector"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (30.32, -332.1), "Frame", (("X", "Group Input", "U"), ("Y", "Group Input", "V"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (35.56, -467.06), "Frame", (("Z", "Group Input", "Angle"), )),
            "Compare.002": ("FunctionNodeCompare", (2303.38, -778.29), None, (("A", "Reroute.004", "Output"), ("B", "Group Input", "Merge distance"), )),
            "Compare.003": ("FunctionNodeCompare", (30.27, -35.79), "Frame.001", (("A", "Reroute.001", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (557.75, -296.21), "Frame.002", (("A", "Mesh Island", "Island Index"), ("B", "For Each Geometry Element Input", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (1942.51, -380.97), "Frame.002", (("A", "Index.003", "Index"), ("B", "Group.001", "Segment Count"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (2470.04, -827.41), None, (("Value", "Compare.002", "Result"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (391.39, -202.31), "Frame.002", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2962.72, -281.07), "Frame.002", (("Geometry", "Group.001", "Wire"), ("Value", "Sample Index.004", "Value"), )),
            "Frame": ("NodeFrame", (-218.65, -424.02), None, ()),
            "Frame.001": ("NodeFrame", (2318.29, -480.14), None, ()),
            "Frame.002": ("NodeFrame", (1399.76, 671.86), None, ()),
            "Frame.003": ("NodeFrame", (5154.88, 100.09), None, ()),
            "Group Input": ("NodeGroupInput", (-531.48, 17.24), None, ()),
            "Group Output": ("NodeGroupOutput", (6736.11, -356.09), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (916.91, -229.51), "Frame.002", (("Wire", "Separate Geometry.002", "Selection"), )),
            "Group.004": ("GeometryNodeGroup", (919.24, -459.08), None, (("Axis", "Group Input", "Axis"), ("Object Matrix", "Combine Transform", "Transform"), ("Point", "Position.002", "Position"), )),
            "Group.006": ("GeometryNodeGroup", (919.24, -626.98), None, (("Plane Normal", "Rotate Vector.001", "Vector"), ("Plane Origin", "Separate Transform", "Translation"), ("Point", "Position.002", "Position"), )),
            "Group.007": ("GeometryNodeGroup", (925.52, -277.01), None, (("Plane Normal", "Rotate Vector", "Vector"), ("Plane Point", "Separate Transform", "Translation"), ("Point", "Position.002", "Position"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (30.28, -36.02), "Frame", (("Index", "Group Input", "Axis"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (333.44, -700.76), None, (("Index", "Group Input", "Axis"), )),
            "Index.001": ("GeometryNodeInputIndex", (1171.75, -163.28), "Frame.002", ()),
            "Index.002": ("GeometryNodeInputIndex", (3085.19, -492.39), "Frame.002", ()),
            "Index.003": ("GeometryNodeInputIndex", (1779.85, -442.65), "Frame.002", ()),
            "Index.004": ("GeometryNodeInputIndex", (2520.46, -306.87), "Frame.002", ()),
            "Index.005": ("GeometryNodeInputIndex", (1336.68, -397.14), "Frame.002", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1503.41, -355.38), "Frame.002", (("Value", "Index.005", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1677.08, -313.81), "Frame.002", (("Value", "Integer Math.002", "Value"), ("Value#1", "Group.001", "Segment Count"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (230.94, -198.62), "Frame.003", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "Math.001": ("ShaderNodeMath", (255.31, -460.42), "Frame.003", (("Value", "Reroute", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Math.002": ("ShaderNodeMath", (1399.33, -264.22), "Frame.002", (("Value#1", "Group.001", "Is Endpoint"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (527.75, -359.44), "Frame.003", (("Distance", "Math.001", "Value"), ("Geometry", "Join Geometry.001", "Geometry"), ("Selection", "Reroute.003", "Output"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (30.02, -447.66), "Frame.002", ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1171.67, -36.23), "Frame.002", ()),
            "Points": ("GeometryNodePoints", (197.07, -50.1), "Frame.002", (("Count", "Sample Index", "Value"), )),
            "Position.002": ("GeometryNodeInputPosition", (726.73, -291.04), None, ()),
            "Reroute": ("NodeReroute", (226.79, -465.8), "Frame.003", (("Input", "Reroute.007", "Output"), )),
            "Reroute.001": ("NodeReroute", (2190.89, -778.89), None, (("Input", "Group.007", "Signed Distance"), )),
            "Reroute.002": ("NodeReroute", (4507.52, -96.27), None, (("Input", "Group Input", "Merge distance"), )),
            "Reroute.003": ("NodeReroute", (440.1, -544.75), "Frame.003", (("Input", "Reroute.011", "Output"), )),
            "Reroute.004": ("NodeReroute", (2179.46, -796.58), None, (("Input", "Group.007", "Distance"), )),
            "Reroute.005": ("NodeReroute", (4514.72, -67.29), None, (("Input", "Group Input", "Hard Split"), )),
            "Reroute.006": ("NodeReroute", (3173.31, -383.1), None, (("Input", "Boolean Math.005", "Boolean"), )),
            "Reroute.007": ("NodeReroute", (36.72, -476.94), "Frame.003", (("Input", "Reroute.002", "Output"), )),
            "Reroute.008": ("NodeReroute", (420.84, -639.44), "Frame.003", (("Input", "Reroute.009", "Output"), )),
            "Reroute.009": ("NodeReroute", (45.54, -459.95), "Frame.003", (("Input", "Reroute.005", "Output"), )),
            "Reroute.010": ("NodeReroute", (3086.64, -909.14), None, (("Input", "Evaluate on Domain.001", "Value"), )),
            "Reroute.011": ("NodeReroute", (3242.11, -816.83), None, (("Input", "Compare.002", "Result"), )),
            "Reroute.012": ("NodeReroute", (2289.96, -255.45), None, (("Input", "Group Input", "Flip"), )),
            "Reroute.013": ("NodeReroute", (2301.63, -236.9), None, (("Input", "Group Input", "Clipping"), )),
            "Reroute.014": ("NodeReroute", (1052.57, 56.38), None, (("Input", "Group Input", "Geometry"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (288.86, -151.72), "Frame", (("Rotation", "Combine XYZ.002", "Vector"), ("Vector", "Index Switch", "Output"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (636.31, -696.42), None, (("Rotation", "Separate Transform", "Rotation"), ("Vector", "Index Switch.001", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (198.52, -257.19), "Frame.002", (("Geometry", "Reroute.014", "Output"), ("Value", "Mesh Island", "Island Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1923.58, -150.58), "Frame.002", (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math.004", "Value"), ("Value", "Capture Attribute.002", "Degree"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (3265.49, -349.1), "Frame.002", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Index", "Index.002", "Index"), ("Value", "For Each Geometry Element Output", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (2725.61, -103.66), "Frame.002", (("Geometry", "Sort Elements.001", "Geometry"), ("Index", "Index.004", "Index"), ("Value", "Capture Attribute.003", "Value"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (3462.33, -423.6), None, (("Geometry", "Set Position.003", "Geometry"), ("Selection", "Reroute.010", "Output"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (744.6, -347.18), "Frame.002", (("Geometry", "Reroute.014", "Output"), ("Selection", "Compare.004", "Result"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (336.47, -758.73), None, (("Transform", "Combine Transform", "Transform"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (3464.18, -577.74), None, (("Geometry", "Separate Geometry.001", "Inverted"), ("Position", "Group.006", "Result"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (3458.71, -315.6), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Position", "Group.004", "Vector"), ("Selection", "Reroute.006", "Output"), )),
            "Sort Elements": ("GeometryNodeSortElements", (1705.32, -83.34), "Frame.002", (("Geometry", "Capture Attribute.002", "Geometry"), ("Sort Weight", "Math.002", "Value"), )),
            "Sort Elements.001": ("GeometryNodeSortElements", (2506.66, -112.97), "Frame.002", (("Geometry", "Capture Attribute.003", "Geometry"), ("Group ID", "Capture Attribute.002", "Index"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (964.77, -468.33), "Frame.003", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Selection", "Boolean Math.007", "Boolean"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (774.69, -394.03), "Frame.003", (("Geometry", "Merge by Distance.001", "Geometry"), ("Selection", "Boolean Math.009", "Boolean"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (30.43, -220.33), "Frame.003", (("Geometry", "Set Position.002", "Geometry"), ("Value", "Sample Index.003", "Value"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (32.34, -36.02), "Frame.003", (("Geometry", "Separate Geometry.001", "Inverted"), ("Value", "Sample Index.003", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (398.09, -171.08), "Frame.001", (("False", "Compare.003", "Result"), ("Switch", "Reroute.012", "Output"), ("True", "Boolean Math.006", "Boolean"), )),
            "Switch.002": ("GeometryNodeSwitch", (2128.77, -248.76), "Frame.002", (("False", "Sample Index.001", "Value"), ("Switch", "Compare.005", "Result"), )),
        }