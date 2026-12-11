from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInterpolateWireIntern import SPInterpolateWireIntern
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPatchInfo import SPPatchInfo
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPProjectOnBezierPatch import SPProjectOnBezierPatch
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPIsAlreadyMeshed import SPIsAlreadyMeshed
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPTrimBezierSurfaceFromProjectedWires(CustomGeometryGroup):
    _name = "SP - Trim Bezier Surface from Projected Wires"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 280, "node_tool_idname": "geometry.sp_trim_bezier_surface_from_projected_wires", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", description="FlatPatch or Closed Curve", optional_label=True)
        tolerance = tree.inputs.integer("Tolerance", -6, description="Tolerance exponent (10^n m)")
        samples = tree.inputs.integer("Samples", 32, description="Samples per segment", min_value=2)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        degree = tree.inputs.integer("Degree", 3, min_value=1, structure_type="SINGLE", force_non_field=True)
        keep_existing_contour = tree.inputs.boolean("Keep Existing Contour", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_pass_trough = SPPassTrough(All=geometry).props(width=236.83)
        with g.Frame("Target (Cutter)"):
            object_info = g.ObjectInfo(object=target, transform_space="RELATIVE")
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.SeparateComponents(object_info.o.geometry).props(width=100.0).o.mesh}).props(width=301.51)
        reroute = g.Reroute(input=iterations).props(width=19.0)
        reroute_1 = g.Reroute(input=degree).props(width=19.0)
        reroute_2 = g.Reroute(input=tolerance).props(width=19.0)
        reroute_3 = g.Reroute(input=samples).props(width=19.0)
        reroute_4 = g.Reroute(input=object_info.o.scale).props(width=19.0)
        for_each = g.ForEachGeometryElementZone.instance(geometry=sp_rebuild_contour_control_geom)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        integer = for_each.generated_items.integer(name="Integer")
        geometry_001 = for_each.generated_items.geometry(name="Geometry.001")
        realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)
        with g.Frame():
            sp_prepare_wire = SPPrepareWire(Wire=realize_instances, **{"Auto Close": True}).props(width=259.48)
            for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(count=sp_prepare_wire.o.segment_count, radius=0.0).props(hide=True))
            integer_1 = for_each_1.main_items.integer(name="Integer")
            geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
            sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=for_each_1.index).props(width=230.0)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Fallback Resolution": (reroute_3.o.output - 1).props(hide=True), "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed}).props(width=210.0)
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Info": sp_segment_info}).props(width=232.56)
        separate_matrix = g.SeparateMatrix(object_info.o.transform)
        combine_xyz = g.CombineXYZ(x=separate_matrix.o.column_3_row_1, y=separate_matrix.o.column_3_row_2, z=separate_matrix.o.column_3_row_3)
        reroute_5 = g.Reroute(input=combine_xyz.o.vector).props(width=19.0)
        with g.Frame("Self, initial guess (the cutted patch)"):
            sp_patch_info = SPPatchInfo(**{"Control Geom": geometry}).props(width=172.72)
            integer_math = (g.Integer(16).o.integer + 1).props(hide=True)
            reroute_6 = g.Reroute(input=sp_patch_info.o.u_count).props(width=19.0)
            reroute_7 = g.Reroute(input=sp_patch_info.o.control_grid).props(width=19.0)
            reroute_8 = g.Reroute(input=sp_patch_info.o.v_count).props(width=19.0)
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_7, "U Count": reroute_6, "V Count": reroute_8, "UV Space Geometry": SPGridMesh(**{"U Count": integer_math, "V Count": integer_math}).props(width=224.88)}).props(width=278.81)
            reroute_9 = g.Reroute(input=g.Reroute(input=integer_math).props(width=19.0).o.output).props(width=19.0)
            raycast = g.Raycast.float(sp_evaluate_bezier_patch_loop, interpolation="Nearest", ray_direction=reroute_5).props(width=150.0)
            reroute_10 = g.Reroute(input=raycast.o.hit_position).props(width=19.0)
            sample_nearest = g.SampleNearest.point(sp_evaluate_bezier_patch_loop, raycast.o.is_hit.switch.vector(g.Position(), reroute_10))
            sample_nearest_surface = g.SampleNearestSurface.vector(sp_evaluate_bezier_patch_loop, SPGridUVMap(**{"U Count": reroute_9, "V Count": reroute_9}, Index=sample_nearest), sample_position=reroute_10).props(width=150.0)
        with g.Frame("Existing contour"):
            grid = g.Grid(vertices_x=2, vertices_y=2)
            reroute_11 = g.Reroute(input=sp_patch_info.o.trim_contour_cp).props(width=19.0)
            domain_size = g.DomainSize(reroute_11).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            store_named_attribute = (grid >> g.SetPosition(position=grid.o.uv_map) >> g.DeleteGeometry.only_faces(domain="FACE") >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
            switch = g.Compare.integer.equal(domain_size.o.point_count, 0).props(hide=True).o.result.switch.geometry(reroute_11, store_named_attribute)
        reroute_12 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        with g.Frame():
            sp_project_on_bezier_patch = SPProjectOnBezierPatch(**{"Control Geom": reroute_12, "U Count": reroute_14, "V Count": reroute_13, "To Project": sp_evaluate_segment}, Tolerence=reroute_2, Iterations=reroute, **{"Initial Guess": sample_nearest_surface.o.value, "Project Direction": reroute_5}).props(width=298.18)
            set_position = g.SetPosition(geometry=sp_evaluate_segment, position=sp_project_on_bezier_patch.o.uv_position).props(hide_inputs=["Offset"])
            attribute_statistic = g.AttributeStatistic.point.float(set_position, attribute=(~sp_project_on_bezier_patch.o.achieved_tolerence_uv_tol).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            attribute_statistic.o.sum >> integer_1.input
            set_position >> geometry_3.input
        for_each_1.output >> geometry_2.input
        integer_1.output >> integer.input
        geometry_3.output >> geometry_001.input
        with g.Frame():
            mesh_island = g.MeshIsland()
            store_named_attribute_1 = g.StoreNamedAttribute.point.boolean(geometry_001.output, g.VertexNeighbors().o.vertex_count < 2, "Endpoints", True).props(width=140.0)
            store_named_attribute_2 = g.StoreNamedAttribute.point.integer(store_named_attribute_1, name="Degree", value=reroute_1).props(width=140.0)
            sample_index = g.SampleIndex.point.integer(store_named_attribute_2, mesh_island.o.island_count).props(hide=True)
            sample_index_1 = g.SampleIndex.point.boolean(store_named_attribute_2, g.NamedAttribute.boolean("Endpoints").o.attribute)
            sp_interpolate_wire_intern = SPInterpolateWireIntern(Wire=store_named_attribute_2, **{"Segment Index": mesh_island.o.island_index, "Segment Count": sample_index}, Clamped=sample_index_1, **{"Closed Wire": True}).props(width=224.88)
        with g.Frame("Tolerence"):
            attribute_statistic_1 = g.AttributeStatistic.point.float(geometry_2.output, attribute=integer.output).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(float=attribute_statistic_1.o.sum, rounding_mode="FLOOR").props(hide=True)
            join_strings = g.JoinStrings((float_to_integer.o.integer.to_string(), g.String("sample did NOT achieved tolerence").props(width=305.47)), delimiter=" ").props(hide=True)
            _warning = g.Warning.warning(float_to_integer > 0, join_strings)
        _set_position_1 = g.SetPosition(geometry=geometry_001.output, offset=g.MeshIsland().o.island_index)
        store_named_attribute_3 = (keep_existing_contour.switch.geometry(sp_interpolate_wire_intern, g.JoinGeometry((switch, sp_interpolate_wire_intern))) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
        join_geometry = g.JoinGeometry((g.Reroute(input=sp_patch_info.o.control_grid).props(width=19.0), store_named_attribute_3))
        with g.Frame("Skip"):
            compare = g.Compare(a=reroute_4, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            boolean_math = (SPIsAlreadyMeshed(**{"Object Geometry": geometry}).props(width=215.63).o.value | compare).props(width=100.0, hide=True)
            boolean_math.switch.geometry(join_geometry, geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (600.11, -219.04), "Frame.004", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Set Position.001", "Geometry"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (30.12, -36.16), "Frame.005", (("Attribute", "For Each Geometry Element Output.001", "Integer"), ("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (409.08, -334.42), "Frame.004", (("Boolean", "Group.009", "Achieved Tolerence (UV tol)"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (309.61, -115.85), "Frame.001", (("Boolean", "Group.001", "Value"), ("Boolean#1", "Compare.003", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (69.77, -974.29), None, (("X", "Separate Matrix", "Column 3 Row 1"), ("Y", "Separate Matrix", "Column 3 Row 2"), ("Z", "Separate Matrix", "Column 3 Row 3"), )),
            "Compare": ("FunctionNodeCompare", (365.64, -38.47), "Frame.005", (("A", "Float to Integer.001", "Integer"), )),
            "Compare.001": ("FunctionNodeCompare", (546.15, -47.61), "Frame.006", (("A", "Domain Size", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (196.45, -243.99), "Frame.002", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.003": ("FunctionNodeCompare", (55.97, -169.27), "Frame.001", (("A", "Reroute.014", "Output"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (360.12, -193.03), "Frame.006", (("Geometry", "Set Position", "Geometry"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (376.35, -44.3), "Frame.006", (("Geometry", "Reroute.011", "Output"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (193.93, -127.42), "Frame.005", (("Float", "Attribute Statistic.001", "Sum"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (613.4, -298.78), "Frame.003", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (514.21, -1376.24), None, (("Geometry", "SP - Rebuild Wire", "Prepared Wires"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (937.39, -50.33), "Frame.004", (("Geometry", "Set Position.001", "Geometry"), ("Integer", "Attribute Statistic", "Sum"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (4148.32, -1287.61), None, (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Geometry.001", "For Each Geometry Element Output", "Geometry#1"), ("Integer", "For Each Geometry Element Output", "Integer"), )),
            "Frame": ("NodeFrame", (308.65, 433.62), None, ()),
            "Frame.001": ("NodeFrame", (6636.18, -273.67), None, ()),
            "Frame.002": ("NodeFrame", (4354.94, -709.41), None, ()),
            "Frame.003": ("NodeFrame", (904.76, -1192.24), None, ()),
            "Frame.004": ("NodeFrame", (2944.06, -1136.12), None, ()),
            "Frame.005": ("NodeFrame", (4482.53, -1190.08), None, ()),
            "Frame.006": ("NodeFrame", (4632.35, -263.61), None, ()),
            "Frame.007": ("NodeFrame", (-367.41, -1284.85), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (30.03, -203.98), "Frame.006", ()),
            "Group Input": ("NodeGroupInput", (-779.11, -684.42), None, ()),
            "Group Output": ("NodeGroupOutput", (7366.07, -463.57), None, (("Geometry", "Switch.003", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (30.19, -36.22), "Frame.001", (("Object Geometry", "Group Input.001", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (2100.04, -192.5), "Frame", (("Index", "Sample Nearest.001", "Index"), ("U Count", "Reroute.016", "Output"), ("V Count", "Reroute.016", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (30.12, -538.48), "Frame", (("Control Geom", "Group Input", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (1505.1, -71.55), "Frame.003", (("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Group.007": ("GeometryNodeGroup", (29.93, -163.93), "Frame.003", (("Wire", "Realize Instances", "Geometry"), )),
            "Group.009": ("GeometryNodeGroup", (30.12, -245.08), "Frame.004", (("Control Geom", "Reroute.002", "Output"), ("Initial Guess", "Sample Nearest Surface", "Value"), ("Iterations", "Reroute.006", "Output"), ("Project Direction", "Reroute.015", "Output"), ("To Project", "Group.006", "Meshed"), ("Tolerence", "Reroute.009", "Output"), ("U Count", "Reroute.007", "Output"), ("V Count", "Reroute", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (699.85, -93.31), "Frame", (("Control Grid", "Reroute.004", "Output"), ("U Count", "Reroute.003", "Output"), ("UV Space Geometry", "Group.016", "Mesh"), ("V Count", "Reroute.005", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (6982.92, -710.01), None, (("All", "Group Input.001", "Geometry"), )),
            "Group.016": ("GeometryNodeGroup", (407.34, -35.83), "Frame", (("U Count", "Integer Math", "Value"), ("V Count", "Integer Math", "Value"), )),
            "Group.021": ("GeometryNodeGroup", (1103.4, -160.3), "Frame.002", (("Clamped", "Sample Index.001", "Value"), ("Segment Count", "Sample Index", "Value"), ("Segment Index", "Mesh Island.002", "Island Index"), ("Wire", "Store Named Attribute.001", "Geometry"), )),
            "Integer": ("FunctionNodeInputInt", (32.96, -234.02), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (213.2, -232.79), "Frame", (("Value", "Integer", "Integer"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (834.09, -418.75), "Frame.003", (("Value", "Reroute.010", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (6715.36, -601.4), None, (("Geometry", "Reroute.012", "Output"), ("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (5991.08, -942.54), None, (("Geometry", "Group.021", "Wire"), ("Geometry", "Switch.004", "Output"), )),
            "Join Strings": ("GeometryNodeStringJoin", (651.07, -229.0), "Frame.005", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (4153.45, -1705.0), None, ()),
            "Mesh Island.002": ("GeometryNodeInputMeshIsland", (749.21, -315.0), "Frame.002", ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (735.85, -34.38), "Frame.002", ()),
            "Object Info.001": ("GeometryNodeObjectInfo", (29.99, -36.07), "Frame.007", (("Object", "Group Input", "Target"), )),
            "Points": ("GeometryNodePoints", (382.21, -405.15), "Frame.003", (("Count", "Group.007", "Segment Count"), )),
            "Position.001": ("GeometryNodeInputPosition", (1099.98, -90.07), "Frame", ()),
            "Raycast": ("GeometryNodeRaycast", (1097.05, -231.32), "Frame", (("Ray Direction", "Reroute.015", "Output"), ("Target Geometry", "Group.013", "Geometry"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (706.4, -1413.7), None, (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (2770.86, -947.19), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.001": ("NodeReroute", (383.03, -297.75), "Frame", (("Input", "Integer Math", "Value"), )),
            "Reroute.002": ("NodeReroute", (2770.86, -899.28), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.003": ("NodeReroute", (437.87, -492.89), "Frame", (("Input", "Group.003", "U Count"), )),
            "Reroute.004": ("NodeReroute", (442.94, -461.69), "Frame", (("Input", "Group.003", "Control Grid"), )),
            "Reroute.005": ("NodeReroute", (435.29, -514.37), "Frame", (("Input", "Group.003", "V Count"), )),
            "Reroute.006": ("NodeReroute", (2770.86, -995.11), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.007": ("NodeReroute", (2770.86, -923.23), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.008": ("NodeReroute", (2767.78, -1016.78), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.009": ("NodeReroute", (2770.86, -971.15), None, (("Input", "Group Input", "Tolerance"), )),
            "Reroute.010": ("NodeReroute", (1474.84, -903.79), None, (("Input", "Group Input", "Samples"), )),
            "Reroute.011": ("NodeReroute", (189.09, -118.7), "Frame.006", (("Input", "Group.003", "Trim Contour CP"), )),
            "Reroute.012": ("NodeReroute", (5614.28, -200.64), None, (("Input", "Group.003", "Control Grid"), )),
            "Reroute.013": ("NodeReroute", (1599.85, -434.46), "Frame", (("Input", "Raycast", "Hit Position"), )),
            "Reroute.014": ("NodeReroute", (64.27, -633.18), None, (("Input", "Object Info.001", "Scale"), )),
            "Reroute.015": ("NodeReroute", (906.34, -1004.88), None, (("Input", "Combine XYZ", "Vector"), )),
            "Reroute.016": ("NodeReroute", (2008.05, -412.74), "Frame", (("Input", "Reroute.001", "Output"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (820.97, -79.81), "Frame.003", (("Closed Wire", "Group.007", "Is Closed"), ("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Group.007", "Segment Count"), ("Segment index", "Group.007", "Segment Index"), ("Wire", "Group.007", "Wire"), )),
            "SP - Rebuild Wire": ("GeometryNodeGroup", (426.76, -113.4), "Frame.007", (("Target meshed Curve", "Separate Components", "Mesh"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (1177.51, -30.23), "Frame.003", (("Clamped", "Group.007", "Clamped"), ("Fallback Resolution", "Integer Math.002", "Value"), ("On Closed Wire", "Group.007", "Is Closed"), ("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Count", "Group.007", "Segment Count"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (907.64, -276.91), "Frame.002", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Value", "Mesh Island.002", "Island Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (921.07, -30.16), "Frame.002", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Nearest Surface": ("GeometryNodeSampleNearestSurface", (2289.22, -373.31), "Frame", (("Mesh", "Group.013", "Geometry"), ("Sample Position", "Reroute.013", "Output"), ("Value", "Group.002", "UV Map"), )),
            "Sample Nearest.001": ("GeometryNodeSampleNearest", (1905.12, -239.95), "Frame", (("Geometry", "Group.013", "Geometry"), ("Sample Position", "Switch", "Output"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (242.23, -117.79), "Frame.007", (("Geometry", "Object Info.001", "Geometry"), )),
            "Separate Matrix": ("FunctionNodeSeparateMatrix", (-140.11, -925.39), None, (("Matrix", "Object Info.001", "Transform"), )),
            "Set Position": ("GeometryNodeSetPosition", (203.62, -175.89), "Frame.006", (("Geometry", "Grid", "Mesh"), ("Position", "Grid", "UV Map"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (399.29, -178.4), "Frame.004", (("Geometry", "Group.006", "Meshed"), ("Position", "Group.009", "UV Position"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (4421.16, -1673.05), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry.001"), ("Offset", "Mesh Island.001", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (393.75, -109.71), "Frame.002", (("Geometry", "For Each Geometry Element Output.001", "Geometry.001"), ("Selection", "Compare.002", "Result"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (561.05, -177.66), "Frame.002", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Reroute.008", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (521.53, -190.89), "Frame.006", (("Geometry", "Delete Geometry", "Geometry"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (6448.73, -695.51), None, (("Geometry", "Switch.002", "Output"), )),
            "String": ("FunctionNodeInputString", (242.8, -328.36), "Frame.005", ()),
            "Switch": ("GeometryNodeSwitch", (1659.24, -231.37), "Frame", (("False", "Position.001", "Position"), ("Switch", "Raycast", "Is Hit"), ("True", "Reroute.013", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (6221.11, -799.45), None, (("False", "Group.021", "Wire"), ("Switch", "Group Input.001", "Keep Existing Contour"), ("True", "Join Geometry.001", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (452.21, -81.06), "Frame.001", (("False", "Join Geometry", "Geometry"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Group Input.001", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (751.78, -36.11), "Frame.006", (("False", "Reroute.011", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Value to String": ("FunctionNodeValueToString", (365.99, -199.15), "Frame.005", (("Value", "Float to Integer.001", "Integer"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.16, -227.62), "Frame.002", ()),
            "Warning": ("GeometryNodeWarning", (809.33, -148.53), "Frame.005", (("Message", "Join Strings", "String"), ("Show", "Compare", "Result"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (5944.0, -644.53),
                "parent": None,
                "links": [
                    ("Geometry", "Group.001", "Object Geometry"),
                    ("Geometry", "Group.014", "All"),
                    ("Geometry", "Switch.003", "True"),
                    ("Keep Existing Contour", "Switch.002", "Switch"),
                ],
            },
        ]