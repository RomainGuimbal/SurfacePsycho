from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPNearestIntersectionOfBezierPatches import SPNearestIntersectionOfBezierPatches
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom


class SPIntersectBezierPatches(CustomGeometryGroup):
    _name = "SP - Intersect Bezier Patches"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_intersect_bezier_patches", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        surface_1 = tree.inputs.object("Surface 1", optional_label=True)
        surface_2 = tree.inputs.object("Surface 2", optional_label=True)
        degree = tree.inputs.integer("Degree", 3, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence = tree.inputs.integer("Tolerence", -6, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Sampling"):
            method = tree.inputs.menu("Method", "Distance", expanded=True, optional_label=True)
            distance = tree.inputs.float("Distance", 0.02, min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
            count = tree.inputs.integer("Count", 16, min_value=1, max_value=100000, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            boolean = g.Boolean(True)
            integer_math = g.Integer(16).o.integer + 1
            named_attribute = g.NamedAttribute.vector("UVMap")
            object_info = g.ObjectInfo(object=surface_2, transform_space="RELATIVE")
            object_info_1 = g.ObjectInfo(object=surface_1, transform_space="RELATIVE")
            sp_grid_mesh = SPGridMesh(**{"U Count": integer_math, "V Count": integer_math}).props(width=202.44)
            sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info_1.o.transform, "Meshed Patch": object_info_1.o.geometry}).props(width=315.0)
            sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": sp_rebuild_patch_control_geom, "U Count": sp_rebuild_patch_control_geom.o.u_count, "V Count": sp_rebuild_patch_control_geom.o.v_count, "UV Mesh": sp_grid_mesh})
            sp_rebuild_patch_control_geom_1 = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=315.0)
            sp_evaluate_bezier_patch_1 = SPEvaluateBezierPatch(**{"Control Grid": sp_rebuild_patch_control_geom_1, "U Count": sp_rebuild_patch_control_geom_1.o.u_count, "V Count": sp_rebuild_patch_control_geom_1.o.v_count, "UV Mesh": sp_grid_mesh})
            switch = boolean.o.boolean.switch.geometry(object_info_1.o.geometry, sp_evaluate_bezier_patch)
            bounding_box = g.BoundingBox(switch)
            capture = g.CaptureAttribute.point(geometry=switch)
            uv_map = capture.items.vector(named_attribute.o.attribute, "UV Map")
            switch_1 = boolean.o.boolean.switch.geometry(object_info.o.geometry, sp_evaluate_bezier_patch_1)
            bounding_box_1 = g.BoundingBox(switch_1)
            capture_1 = g.CaptureAttribute.point(geometry=switch_1)
            uv_map_1 = capture_1.items.vector(named_attribute.o.attribute, "UV Map")
            compare = (g.GeometryProximity(switch_1).o.distance < (bounding_box.o.max - bounding_box.o.min).props(hide=True).length() / 64.0).props(hide=True)
            reroute = g.Reroute(input=(capture.o.geometry >> g.SeparateGeometry.face(selection=compare)).o.selection).props(width=19.0)
            compare_1 = (g.GeometryProximity(switch).o.distance < (bounding_box_1.o.max - bounding_box_1.o.min).props(hide=True).length() / 64.0).props(hide=True)
            reroute_1 = g.Reroute(input=(capture_1.o.geometry >> g.SeparateGeometry.face(selection=compare_1)).o.selection).props(width=19.0)
        menu_switch = g.MenuSwitch.boolean(method, {"Distance": False, "Count": True})
        reroute_2 = g.Reroute(input=distance).props(width=19.0)
        with g.Frame():
            mesh_boolean = g.MeshBoolean(mesh_2=(reroute, reroute_1), hole_tolerant=True, operation="UNION", solver="EXACT")
            separate_geometry = (
                mesh_boolean
                >> g.SeparateGeometry.edge(selection=mesh_boolean.o.intersecting_edges)
            )
            with g.Frame():
                edge_vertices = g.EdgeVertices()
                attribute_statistic = g.AttributeStatistic.edge.float(separate_geometry.o.selection, attribute=edge_vertices.o.position_1.distance(edge_vertices.o.position_2))
                switch_2 = menu_switch.o.output.switch.float(reroute_2, attribute_statistic.o.max / 2.0)
            merge_by_distance = g.MergeByDistance(geometry=separate_geometry.o.selection, distance=switch_2)
        with g.Frame("Sample UV"):
            sample_nearest_surface = g.SampleNearestSurface.vector(reroute, uv_map.output).props(width=150.0)
            sample_nearest_surface_1 = g.SampleNearestSurface.vector(reroute_1, uv_map_1.output).props(width=150.0)
        with g.Frame():
            mesh_to_curve = g.MeshToCurve(merge_by_distance)
            switch_3 = menu_switch.o.output.switch.geometry(g.ResampleCurve(curve=mesh_to_curve, length=reroute_2, mode="Length"), g.ResampleCurve(curve=mesh_to_curve, count=count))
        sp_nearest_intersection_of_bezier_patches = SPNearestIntersectionOfBezierPatches(**{"To Project": switch_3}, Tolerence=tolerence, Iterations=iterations, **{"Initial Guess 1": sample_nearest_surface.o.value, "Initial Guess 2": sample_nearest_surface_1.o.value}, _named_links=[("Control Geom", g.Reroute(input=sp_rebuild_patch_control_geom.o.control_grid).props(width=19.0)), ("U Count", g.Reroute(input=sp_rebuild_patch_control_geom.o.u_count).props(width=19.0)), ("V Count", g.Reroute(input=sp_rebuild_patch_control_geom.o.v_count).props(width=19.0)), ("Control Geom", g.Reroute(input=sp_rebuild_patch_control_geom_1.o.control_grid).props(width=19.0)), ("U Count", g.Reroute(input=sp_rebuild_patch_control_geom_1.o.u_count).props(width=19.0)), ("V Count", g.Reroute(input=sp_rebuild_patch_control_geom_1.o.v_count).props(width=19.0))]).props(width=298.18)
        reroute_3 = g.Reroute(input=switch_3).props(width=19.0)
        with g.Frame("UV edges"):
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            set_position = g.SetPosition(geometry=reroute_4, position=sp_nearest_intersection_of_bezier_patches.o[0]).props(mute=True)
            mesh_to_curve_1 = g.MeshToCurve(set_position).props(mute=True)
            with g.Frame():
                reroute_5 = g.Reroute(input=mesh_to_curve_1.o.curve).props(width=19.0, mute=True)
                _domain_size = g.DomainSize(geometry=reroute_5, component="CURVE").props(hide=True, mute=True)
                for_each = g.ForEachGeometryElementZone.curve(geometry=reroute_5)
                geometry_2 = for_each.generated_items.geometry(name="Geometry")
                sp_interpolate_segment = SPInterpolateSegment(CP=g.CurveToMesh(for_each.input.o.element).props(mute=True), **{"Parametrization Method": 1}).props(width=305.84, mute=True)
                sp_curve_meshing = SPCurveMeshing(Geometry=sp_interpolate_segment, Resolution=51, **{"Control Polygon": True}, Combs=True).props(width=305.84, mute=True)
                sp_curve_meshing >> geometry_2.input
            set_position_1 = g.SetPosition(geometry=reroute_4, position=sp_nearest_intersection_of_bezier_patches.o[1]).props(mute=True)
            mesh_to_curve_2 = g.MeshToCurve(set_position_1).props(mute=True)
            with g.Frame():
                reroute_6 = g.Reroute(input=mesh_to_curve_2.o.curve).props(width=19.0, mute=True)
                _domain_size_1 = g.DomainSize(geometry=reroute_6, component="CURVE").props(hide=True, mute=True)
                for_each_1 = g.ForEachGeometryElementZone.curve(geometry=reroute_6)
                geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
                sp_interpolate_segment_1 = SPInterpolateSegment(CP=g.CurveToMesh(for_each_1.input.o.element).props(mute=True), **{"Parametrization Method": 1}).props(width=305.84, mute=True)
                sp_curve_meshing_1 = SPCurveMeshing(Geometry=sp_interpolate_segment_1, Resolution=51, **{"Control Polygon": True}, Combs=True).props(width=305.84, mute=True)
                sp_curve_meshing_1 >> geometry_3.input
            with g.Frame():
                grid = g.Grid(vertices_x=2, vertices_y=2).props(hide=True, mute=True)
                set_position_2 = (grid >> g.SetPosition(position=grid.o.uv_map)).props(hide=True, mute=True)
                transform_geometry = g.TransformGeometry(geometry=g.JoinGeometry((set_position_2, geometry_3.output)).props(mute=True), translation=(0.0, 1.2, 0.0)).props(width=140.0, mute=True)
                _join_geometry = g.JoinGeometry((g.JoinGeometry((geometry_2.output, set_position_2)).props(mute=True), transform_geometry)).props(mute=True)
        with g.Frame():
            boolean_math = (~sp_nearest_intersection_of_bezier_patches.o.achieved_tolerence_uv_tol).props(width=100.0, hide=True)
            attribute_statistic_1 = g.AttributeStatistic.point.float(reroute_3, attribute=boolean_math).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(float=attribute_statistic_1.o.sum, rounding_mode="FLOOR").props(width=100.0, hide=True)
            join_strings = g.JoinStrings((float_to_integer.o.integer.to_string(), g.String("sample did NOT achieved tolerence").props(width=305.47)), delimiter=" ").props(hide=True)
            _warning = g.Warning.warning(float_to_integer > 0, join_strings)
        with g.Frame():
            (
                (g.SetPosition(geometry=reroute_3, position=sp_nearest_intersection_of_bezier_patches.o._3d_position) >> g.StoreNamedAttribute.point.integer(name="Degree", value=degree)).props(width=140.0)
                >> g.CurveToMesh()
                >> geometry_1
            )
        viewer = g.Viewer()
        viewer.items.geometry(reroute_3, "Output")
        viewer.items.boolean(sp_nearest_intersection_of_bezier_patches.o.achieved_tolerence_uv_tol, "Achieved Tolerence (UV tol)")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (368.63, -30.1), "Frame.001", (("Attribute", "Vector Math", "Value"), ("Geometry", "Separate Geometry.008", "Selection"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (164.61, -140.73), "Frame.004", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Reroute.018", "Output"), )),
            "Boolean": ("FunctionNodeInputBool", (501.01, -46.4), "Frame.003", ()),
            "Boolean Math": ("FunctionNodeBooleanMath", (30.11, -260.02), "Frame.004", (("Boolean", "Group.008", "Achieved Tolerence (UV tol)"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (875.75, -30.3), "Frame.003", (("Geometry", "Switch", "Output"), )),
            "Bounding Box.001": ("GeometryNodeBoundBox", (874.77, -187.8), "Frame.003", (("Geometry", "Switch.001", "Output"), )),
            "Capture Attribute.006": ("GeometryNodeCaptureAttribute", (1611.46, -709.23), "Frame.003", (("Geometry", "Switch.001", "Output"), ("UV Map", "Named Attribute", "Attribute"), )),
            "Capture Attribute.007": ("GeometryNodeCaptureAttribute", (1602.2, -497.69), "Frame.003", (("Geometry", "Switch", "Output"), ("UV Map", "Named Attribute", "Attribute"), )),
            "Compare": ("FunctionNodeCompare", (1606.58, -646.67), "Frame.003", (("A", "Geometry Proximity", "Distance"), ("B", "Math.002", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (1599.58, -426.35), "Frame.003", (("A", "Geometry Proximity.001", "Distance"), ("B", "Math.001", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (469.44, -30.42), "Frame.004", (("A", "Float to Integer.001", "Integer"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (289.77, -70.14), "Frame.007", (("Curve", "For Each Geometry Element Input.001", "Element"), )),
            "Curve to Mesh.002": ("GeometryNodeCurveToMesh", (268.88, -76.13), "Frame.008", (("Curve", "For Each Geometry Element Input.002", "Element"), )),
            "Curve to Mesh.004": ("GeometryNodeCurveToMesh", (396.11, -80.6), "Frame.009", (("Curve", "Store Named Attribute.001", "Geometry"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (285.23, -238.11), "Frame.007", (("Geometry", "Reroute.001", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (256.62, -257.48), "Frame.008", (("Geometry", "Reroute.002", "Output"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (30.13, -169.04), "Frame.001", ()),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (339.79, -191.7), "Frame.004", (("Float", "Attribute Statistic.001", "Sum"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (113.59, -55.65), "Frame.007", (("Geometry", "Reroute.001", "Output"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (82.14, -60.84), "Frame.008", (("Geometry", "Reroute.002", "Output"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1164.36, -85.52), "Frame.007", (("Geometry", "Group.017", "Geometry"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (1113.06, -50.05), "Frame.008", (("Geometry", "Group.019", "Geometry"), )),
            "Frame": ("NodeFrame", (3461.13, 72.56), None, ()),
            "Frame.001": ("NodeFrame", (406.06, -39.18), "Frame.005", ()),
            "Frame.002": ("NodeFrame", (1942.04, -159.07), "Frame", ()),
            "Frame.003": ("NodeFrame", (-1697.29, 168.88), None, ()),
            "Frame.004": ("NodeFrame", (3223.06, -1285.94), None, ()),
            "Frame.005": ("NodeFrame", (453.71, -639.0), None, ()),
            "Frame.006": ("NodeFrame", (2077.94, -801.0), None, ()),
            "Frame.007": ("NodeFrame", (424.56, -36.04), "Frame", ()),
            "Frame.008": ("NodeFrame", (475.29, -379.62), "Frame", ()),
            "Frame.009": ("NodeFrame", (3385.59, -992.12), None, ()),
            "Frame.010": ("NodeFrame", (2179.06, -206.96), None, ()),
            "Geometry Proximity": ("GeometryNodeProximity", (1102.04, -624.64), "Frame.003", (("Geometry", "Switch", "Output"), )),
            "Geometry Proximity.001": ("GeometryNodeProximity", (1103.35, -394.71), "Frame.003", (("Geometry", "Switch.001", "Output"), )),
            "Grid.001": ("GeometryNodeMeshGrid", (80.44, -44.32), "Frame.002", ()),
            "Group Input": ("NodeGroupInput", (-2142.97, -1419.38), None, ()),
            "Group Output": ("NodeGroupOutput", (4636.82, -1061.21), None, (("Geometry", "Curve to Mesh.004", "Mesh"), )),
            "Group.008": ("GeometryNodeGroup", (2718.49, -1012.8), None, (("Control Geom", "Reroute.006", "Output"), ("Control Geom#1", "Reroute.007", "Output"), ("Initial Guess 1", "Sample Nearest Surface", "Value"), ("Initial Guess 2", "Sample Nearest Surface.001", "Value"), ("Iterations", "Group Input", "Iterations"), ("To Project", "Switch.002", "Output"), ("Tolerence", "Group Input", "Tolerence"), ("U Count", "Reroute.005", "Output"), ("U Count#1", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), ("V Count#1", "Reroute", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (487.1, -30.11), "Frame.007", (("CP", "Curve to Mesh.001", "Mesh"), )),
            "Group.017": ("GeometryNodeGroup", (832.59, -105.72), "Frame.007", (("Geometry", "Group.016", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (440.52, -42.86), "Frame.008", (("CP", "Curve to Mesh.002", "Mesh"), )),
            "Group.019": ("GeometryNodeGroup", (779.4, -42.83), "Frame.008", (("Geometry", "Group.018", "Output"), )),
            "Integer": ("FunctionNodeInputInt", (61.18, -183.12), "Frame.003", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (245.26, -173.07), "Frame.003", (("Value", "Integer", "Integer"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (398.78, -261.77), "Frame.002", (("Geometry", "Join Geometry.006", "Geometry"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Join Geometry.006": ("GeometryNodeJoinGeometry", (53.11, -224.07), "Frame.002", (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Geometry", "Set Position.005", "Geometry"), )),
            "Join Geometry.007": ("GeometryNodeJoinGeometry", (30.42, -353.47), "Frame.002", (("Geometry", "For Each Geometry Element Output.002", "Geometry#1"), ("Geometry", "Set Position.005", "Geometry"), )),
            "Join Strings": ("GeometryNodeStringJoin", (654.29, -227.7), "Frame.004", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (530.41, -73.91), "Frame.001", (("Value", "Attribute Statistic", "Max"), )),
            "Math.001": ("ShaderNodeMath", (1392.17, -85.32), "Frame.003", (("Value", "Vector Math.003", "Value"), )),
            "Math.002": ("ShaderNodeMath", (1395.67, -255.17), "Frame.003", (("Value", "Vector Math.005", "Value"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (1367.54, -1484.4), None, (("Menu", "Group Input", "Method"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1367.38, -49.97), "Frame.005", (("Distance", "Switch.004", "Output"), ("Geometry", "Separate Geometry.008", "Selection"), )),
            "Mesh Boolean": ("GeometryNodeMeshBoolean", (30.15, -30.35), "Frame.005", (("Mesh", "Reroute.008", "Output"), ("Mesh", "Reroute.009", "Output"), )),
            "Mesh to Curve.004": ("GeometryNodeMeshToCurve", (242.57, -279.09), "Frame", (("Mesh", "Set Position", "Geometry"), )),
            "Mesh to Curve.005": ("GeometryNodeMeshToCurve", (242.57, -480.5), "Frame", (("Mesh", "Set Position.002", "Geometry"), )),
            "Mesh to Curve.007": ("GeometryNodeMeshToCurve", (29.98, -87.69), "Frame.006", (("Mesh", "Merge by Distance", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1277.52, -854.48), "Frame.003", ()),
            "Object Info": ("GeometryNodeObjectInfo", (32.41, -702.48), "Frame.003", (("Object", "Group Input", "Surface 2"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (30.42, -477.55), "Frame.003", (("Object", "Group Input", "Surface 1"), )),
            "Reroute": ("NodeReroute", (-541.38, -1262.02), None, (("Input", "SP - Rebuild Patch Control Geom.001", "V Count"), )),
            "Reroute.001": ("NodeReroute", (35.21, -215.57), "Frame.007", (("Input", "Mesh to Curve.004", "Curve"), )),
            "Reroute.002": ("NodeReroute", (35.21, -243.05), "Frame.008", (("Input", "Mesh to Curve.005", "Curve"), )),
            "Reroute.003": ("NodeReroute", (-541.38, -1239.56), None, (("Input", "SP - Rebuild Patch Control Geom.001", "U Count"), )),
            "Reroute.004": ("NodeReroute", (-541.38, -1194.66), None, (("Input", "SP - Rebuild Patch Control Geom", "V Count"), )),
            "Reroute.005": ("NodeReroute", (-541.38, -1172.2), None, (("Input", "SP - Rebuild Patch Control Geom", "U Count"), )),
            "Reroute.006": ("NodeReroute", (-541.38, -1149.75), None, (("Input", "SP - Rebuild Patch Control Geom", "Control Grid"), )),
            "Reroute.007": ("NodeReroute", (-541.38, -1217.11), None, (("Input", "SP - Rebuild Patch Control Geom.001", "Control Grid"), )),
            "Reroute.008": ("NodeReroute", (2075.15, -534.32), "Frame.003", (("Input", "Separate Geometry.001", "Selection"), )),
            "Reroute.009": ("NodeReroute", (2084.08, -751.18), "Frame.003", (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.010": ("NodeReroute", (35.21, -478.38), "Frame", (("Input", "Reroute.018", "Output"), )),
            "Reroute.016": ("NodeReroute", (1407.68, -1120.76), None, (("Input", "Group Input", "Distance"), )),
            "Reroute.018": ("NodeReroute", (3233.42, -876.06), None, (("Input", "Switch.002", "Output"), )),
            "Resample Curve.003": ("GeometryNodeResampleCurve", (213.48, -30.12), "Frame.006", (("Curve", "Mesh to Curve.007", "Curve"), ("Length", "Reroute.016", "Output"), )),
            "Resample Curve.004": ("GeometryNodeResampleCurve", (216.26, -165.29), "Frame.006", (("Count", "Group Input", "Count"), ("Curve", "Mesh to Curve.007", "Curve"), )),
            "SP - Evaluate Bezier Patch": ("GeometryNodeGroup", (666.14, -535.5), "Frame.003", (("Control Grid", "SP - Rebuild Patch Control Geom", "Control Grid"), ("U Count", "SP - Rebuild Patch Control Geom", "U Count"), ("UV Mesh", "SP - Evaluate Bezier Patch.001", "Mesh"), ("V Count", "SP - Rebuild Patch Control Geom", "V Count"), )),
            "SP - Evaluate Bezier Patch.001": ("GeometryNodeGroup", (402.91, -140.41), "Frame.003", (("U Count", "Integer Math", "Value"), ("V Count", "Integer Math", "Value"), )),
            "SP - Evaluate Bezier Patch.002": ("GeometryNodeGroup", (656.95, -723.56), "Frame.003", (("Control Grid", "SP - Rebuild Patch Control Geom.001", "Control Grid"), ("U Count", "SP - Rebuild Patch Control Geom.001", "U Count"), ("UV Mesh", "SP - Evaluate Bezier Patch.001", "Mesh"), ("V Count", "SP - Rebuild Patch Control Geom.001", "V Count"), )),
            "SP - Rebuild Patch Control Geom": ("GeometryNodeGroup", (258.7, -411.82), "Frame.003", (("Meshed Patch", "Object Info.001", "Geometry"), ("Object Transform", "Object Info.001", "Transform"), )),
            "SP - Rebuild Patch Control Geom.001": ("GeometryNodeGroup", (262.01, -776.44), "Frame.003", (("Meshed Patch", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), )),
            "Sample Nearest Surface": ("GeometryNodeSampleNearestSurface", (30.02, -35.97), "Frame.010", (("Mesh", "Reroute.008", "Output"), ("Value", "Capture Attribute.007", "UV Map"), )),
            "Sample Nearest Surface.001": ("GeometryNodeSampleNearestSurface", (31.13, -265.1), "Frame.010", (("Mesh", "Reroute.009", "Output"), ("Value", "Capture Attribute.006", "UV Map"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1869.56, -652.49), "Frame.003", (("Geometry", "Capture Attribute.006", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1870.33, -469.06), "Frame.003", (("Geometry", "Capture Attribute.007", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.008": ("GeometryNodeSeparateGeometry", (208.02, -52.61), "Frame.005", (("Geometry", "Mesh Boolean", "Mesh"), ("Selection", "Mesh Boolean", "Intersecting Edges"), )),
            "Set Position": ("GeometryNodeSetPosition", (63.87, -279.24), "Frame", (("Geometry", "Reroute.010", "Output"), ("Position", "Group.008", "UV Position"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (65.31, -474.6), "Frame", (("Geometry", "Reroute.010", "Output"), ("Position", "Group.008", "UV Position#1"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (29.95, -30.3), "Frame.009", (("Geometry", "Reroute.018", "Output"), ("Position", "Group.008", "3D Position"), )),
            "Set Position.005": ("GeometryNodeSetPosition", (245.47, -51.1), "Frame.002", (("Geometry", "Grid.001", "Mesh"), ("Position", "Grid.001", "UV Map"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (225.67, -83.0), "Frame.009", (("Geometry", "Set Position.003", "Geometry"), ("Value", "Group Input", "Degree"), )),
            "String": ("FunctionNodeInputString", (256.42, -342.22), "Frame.004", ()),
            "Switch": ("GeometryNodeSwitch", (892.49, -518.78), "Frame.003", (("False", "Object Info.001", "Geometry"), ("Switch", "Boolean", "Boolean"), ("True", "SP - Evaluate Bezier Patch", "3D Mesh"), )),
            "Switch.001": ("GeometryNodeSwitch", (915.17, -709.76), "Frame.003", (("False", "Object Info", "Geometry"), ("Switch", "Boolean", "Boolean"), ("True", "SP - Evaluate Bezier Patch.002", "3D Mesh"), )),
            "Switch.002": ("GeometryNodeSwitch", (385.4, -44.01), "Frame.006", (("False", "Resample Curve.003", "Curve"), ("Switch", "Menu Switch.002", "Output"), ("True", "Resample Curve.004", "Curve"), )),
            "Switch.004": ("GeometryNodeSwitch", (740.08, -63.03), "Frame.001", (("False", "Reroute.016", "Output"), ("Switch", "Menu Switch.002", "Output"), ("True", "Math", "Value"), )),
            "Transform Geometry": ("GeometryNodeTransform", (215.95, -314.66), "Frame.002", (("Geometry", "Join Geometry.007", "Geometry"), )),
            "Value to String": ("FunctionNodeValueToString", (469.78, -191.1), "Frame.004", (("Value", "Float to Integer.001", "Integer"), )),
            "Vector Math": ("ShaderNodeVectorMath", (200.02, -194.8), "Frame.001", (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1058.81, -97.22), "Frame.003", (("Vector", "Bounding Box", "Max"), ("Vector#1", "Bounding Box", "Min"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1221.85, -76.89), "Frame.003", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1043.54, -294.59), "Frame.003", (("Vector", "Bounding Box.001", "Max"), ("Vector#1", "Bounding Box.001", "Min"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1225.35, -246.74), "Frame.003", (("Vector", "Vector Math.004", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (3260.77, -748.24), None, (("Achieved Tolerence (UV tol)", "Group.008", "Achieved Tolerence (UV tol)"), ("Output", "Reroute.018", "Output"), )),
            "Warning": ("GeometryNodeWarning", (812.54, -147.23), "Frame.004", (("Message", "Join Strings", "String"), ("Show", "Compare.002", "Result"), )),
        }