from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInterpolateContour import SPInterpolateContour
from nodebpy_lib.SPNearestPointOnBezierPatch import SPNearestPointOnBezierPatch
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPNearestCurveOnBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Nearest Curve on Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 270, "node_tool_idname": "geometry.sp_nearest_curve_on_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve_cvs = tree.inputs.geometry("Curve CVs")
        geo_info = tree.inputs.bundle("Geo Info")
        samples = tree.inputs.integer("Samples", 32, min_value=2, subtype="")
        degree = tree.inputs.integer("Degree", 3, min_value=1, max_value=10, structure_type="SINGLE", force_non_field=True)
        tolerence = tree.inputs.integer("Tolerence", -6, structure_type="SINGLE", force_non_field=True)
        max_iterations = tree.inputs.integer("Max Iterations", 12, min_value=1)
        initial_patch_resolution = tree.inputs.integer("Initial Patch Resolution", 16, description="Number of vertices in the X direction", min_value=2, max_value=1000)
        n_3d_curve = tree.outputs.geometry("3D Curve")
        uv_curve = tree.outputs.geometry("UV Curve")

        with g.Frame():
            separate_bundle = g.SeparateBundle(geo_info)
            grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
            separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
            v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
            with g.Frame():
                reroute = g.Reroute(input=(initial_patch_resolution + 1).props(width=100.0, hide=True)).props(width=9.5)
                grid_1 = g.Grid(vertices_x=reroute, vertices_y=reroute)
                reroute_1 = g.Reroute(input=reroute.o.output).props(width=9.5)
                sample_nearest = (
                    SPEvaluateBezierPatchLoop(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Space Geometry": grid_1 >> g.SetPosition(position=g.CombineXYZ(x=grid_1.o.uv_map.y, y=grid_1.o.uv_map.x))}).props(width=224.88)
                    >> g.SampleNearest.point()
                )
                sp_grid_uv_map = SPGridUVMap(**{"U Count": reroute_1, "V Count": reroute_1}, Index=sample_nearest)
        separate_components = g.SeparateComponents(curve_cvs).props(width=140.0, hide_outputs=["Curve", "Grease Pencil", "Point Cloud", "Volume", "Instances"])
        with g.Frame():
            sp_prepare_wire = SPPrepareWire(Wire=separate_components.o.mesh).props(width=259.48)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire.o.segment_count))
            geometry = for_each.generated_items.geometry(name="Geometry")
            geometry_001 = for_each.generated_items.geometry(name="Geometry.001")
            sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=for_each.index).props(width=230.0)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Fallback Resolution": (samples - 1).props(hide=True), "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed}).props(width=210.0)
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Info": sp_segment_info}).props(width=232.56)
        with g.Frame():
            reroute_2 = g.Reroute(input=degree).props(width=9.5)
            reroute_3 = g.Reroute(input=v_count.output).props(width=9.5)
            reroute_4 = g.Reroute(input=grid.output).props(width=9.5)
            reroute_5 = g.Reroute(input=u_count.output).props(width=9.5)
            sp_nearest_point_on_bezier_patch = SPNearestPointOnBezierPatch(**{"Control Grid": reroute_4, "U Count": reroute_5, "V Count": reroute_3, "To Project": sp_evaluate_segment}, Tolerence=g.Reroute(input=tolerence).props(width=9.5), Iterations=g.Reroute(input=max_iterations).props(width=9.5), **{"Initial Guess": sp_grid_uv_map}).props(width=298.18)
            set_position = g.SetPosition(geometry=sp_evaluate_segment, position=sp_nearest_point_on_bezier_patch.o.uv_position).props(hide_inputs=["Offset"])
            attribute_statistic = g.AttributeStatistic.point.float(set_position, attribute=(~sp_nearest_point_on_bezier_patch.o.achieved_tolerence_uv_tol).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(attribute_statistic.o.sum).props(hide=True)
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_4, "U Count": reroute_5, "V Count": reroute_3, "UV Space Geometry": set_position}).props(width=284.17)
            sp_evaluate_bezier_patch_loop >> geometry.input
            set_position >> geometry_001.input
            join_strings = g.JoinStrings((float_to_integer.o.integer.to_string(), g.String("sample did NOT achieved tolerence").props(width=305.47)), delimiter=" ").props(hide=True)
            _warning = g.Warning.warning(float_to_integer > 0, join_strings)
        reroute_6 = g.Reroute(input=reroute_2.o.output).props(width=9.5)
        with g.Frame():
            compare = g.VertexNeighbors().o.vertex_count < 2
            store_named_attribute = (g.StoreNamedAttribute.point.boolean(geometry.output, compare, "Endpoints", True).props(width=140.0) >> g.MergeByDistance(selection=compare, distance=0.00001) >> g.StoreNamedAttribute.point.integer(name="Degree", value=reroute_6)).props(width=140.0)
            (
                SPInterpolateContour(**{"Contour Control Points": store_named_attribute}).props(width=224.88)
                >> n_3d_curve
            )
            store_named_attribute_1 = (g.StoreNamedAttribute.point.boolean(geometry_001.output, compare, "Endpoints", True).props(width=140.0) >> g.MergeByDistance(selection=compare, distance=0.00001) >> g.StoreNamedAttribute.point.integer(name="Degree", value=reroute_6)).props(width=140.0)
            (
                SPInterpolateContour(**{"Contour Control Points": store_named_attribute_1}).props(width=224.88)
                >> uv_curve
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (790.39, -396.37), "Frame.004", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Set Position.001", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (599.35, -511.75), "Frame.004", (("Boolean", "Group.008", "Achieved Tolerence (UV tol)"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (563.93, -117.69), "Frame", (("X", "Separate XYZ", "Y"), ("Y", "Separate XYZ", "X"), )),
            "Compare": ("FunctionNodeCompare", (1184.59, -335.37), "Frame.004", (("A", "Float to Integer", "Integer"), )),
            "Compare.001": ("FunctionNodeCompare", (196.95, -168.49), "Frame.002", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (959.43, -435.29), "Frame.004", (("Float", "Attribute Statistic", "Sum"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (619.84, -324.13), "Frame.003", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1830.62, -187.95), "Frame.004", (("Geometry", "Group.011", "Geometry"), ("Geometry.001", "Set Position.001", "Geometry"), )),
            "Frame": ("NodeFrame", (30.18, -30.18), "Frame.001", ()),
            "Frame.001": ("NodeFrame", (-945.53, 814.12), None, ()),
            "Frame.002": ("NodeFrame", (4600.06, -155.24), None, ()),
            "Frame.003": ("NodeFrame", (397.59, -359.59), None, ()),
            "Frame.004": ("NodeFrame", (2348.88, 9.94), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (198.6, -68.02), "Frame", (("Vertices X", "Reroute.006", "Output"), ("Vertices Y", "Reroute.006", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1306.34, 108.41), None, ()),
            "Group Output": ("NodeGroupOutput", (6037.42, -601.94), None, (("3D Curve", "Group.013", "Sampled Contour"), ("UV Curve", "Group.014", "Sampled Contour"), )),
            "Group.001": ("GeometryNodeGroup", (1384.64, -49.9), "Frame", (("Index", "Sample Nearest", "Index"), ("U Count", "Reroute.004", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1477.5, -130.94), "Frame.003", (("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Group.006": ("GeometryNodeGroup", (29.94, -253.91), "Frame.003", (("Wire", "Separate Components", "Mesh"), )),
            "Group.008": ("GeometryNodeGroup", (223.42, -347.36), "Frame.004", (("Control Grid", "Reroute.001", "Output"), ("Initial Guess", "Group.001", "UV Map"), ("Iterations", "Reroute.002", "Output"), ("To Project", "Group.005", "Meshed"), ("Tolerence", "Reroute.008", "Output"), ("U Count", "Reroute.007", "Output"), ("V Count", "Reroute", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (866.07, -49.69), "Frame.004", (("Control Grid", "Reroute.001", "Output"), ("U Count", "Reroute.007", "Output"), ("UV Space Geometry", "Set Position.001", "Geometry"), ("V Count", "Reroute", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (958.11, -62.87), "Frame", (("Control Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("UV Space Geometry", "Set Position", "Geometry"), ("V Count", "Separate Bundle", "V Count"), )),
            "Group.013": ("GeometryNodeGroup", (987.68, -167.36), "Frame.002", (("Contour Control Points", "Store Named Attribute.001", "Geometry"), )),
            "Group.014": ("GeometryNodeGroup", (991.1, -348.84), "Frame.002", (("Contour Control Points", "Store Named Attribute.002", "Geometry"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (508.26, -65.18), "Frame.003", (("Value", "Group Input", "Samples"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.55, -209.88), "Frame", (("Value", "Group Input", "Initial Patch Resolution"), )),
            "Join Strings": ("GeometryNodeStringJoin", (1470.02, -525.9), "Frame.004", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (609.25, -168.5), "Frame.002", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (608.0, -346.49), "Frame.002", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Points": ("GeometryNodePoints", (439.16, -325.94), "Frame.003", (("Count", "Group.006", "Segment Count"), )),
            "Reroute": ("NodeReroute", (42.19, -214.8), "Frame.004", (("Input", "Separate Bundle", "V Count"), )),
            "Reroute.001": ("NodeReroute", (42.66, -169.08), "Frame.004", (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.002": ("NodeReroute", (47.54, -369.15), "Frame.004", (("Input", "Group Input", "Max Iterations"), )),
            "Reroute.003": ("NodeReroute", (35.21, -323.81), "Frame.004", (("Input", "Group Input", "Degree"), )),
            "Reroute.004": ("NodeReroute", (1328.2, -254.67), "Frame", (("Input", "Reroute.006", "Output"), )),
            "Reroute.006": ("NodeReroute", (164.12, -245.64), "Frame", (("Input", "Integer Math.004", "Value"), )),
            "Reroute.007": ("NodeReroute", (42.19, -193.68), "Frame.004", (("Input", "Separate Bundle", "U Count"), )),
            "Reroute.008": ("NodeReroute", (47.54, -348.03), "Frame.004", (("Input", "Group Input", "Tolerence"), )),
            "Reroute.009": ("NodeReroute", (5219.99, -789.52), None, (("Input", "Reroute.003", "Output"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (807.75, -106.2), "Frame.003", (("Closed Wire", "Group.006", "Is Closed"), ("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Group.006", "Segment Count"), ("Segment index", "Group.006", "Segment Index"), ("Wire", "Group.006", "Wire"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (1119.11, -50.06), "Frame.003", (("Clamped", "Group.006", "Clamped"), ("Fallback Resolution", "Integer Math", "Value"), ("On Closed Wire", "Group.006", "Is Closed"), ("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Count", "Group.006", "Segment Count"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (1218.77, -89.59), "Frame", (("Geometry", "Group.012", "Geometry"), )),
            "Separate Bundle": ("NodeSeparateBundle", (637.37, -516.53), "Frame.001", (("Bundle", "Group Input", "Geo Info"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (117.73, -687.56), None, (("Geometry", "Group Input", "Curve CVs"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (387.24, -123.95), "Frame", (("Vector", "Grid", "UV Map"), )),
            "Set Position": ("GeometryNodeSetPosition", (745.6, -56.68), "Frame", (("Geometry", "Grid", "Mesh"), ("Position", "Combine XYZ.001", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (589.56, -355.73), "Frame.004", (("Geometry", "Group.005", "Meshed"), ("Position", "Group.008", "UV Position"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (401.25, -49.96), "Frame.002", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Selection", "Compare.001", "Result"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (802.34, -158.05), "Frame.002", (("Geometry", "Merge by Distance", "Geometry"), ("Value", "Reroute.009", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (801.09, -336.04), "Frame.002", (("Geometry", "Merge by Distance.001", "Geometry"), ("Value", "Reroute.009", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (396.24, -338.25), "Frame.002", (("Geometry", "For Each Geometry Element Output", "Geometry.001"), ("Selection", "Compare.001", "Result"), )),
            "String": ("FunctionNodeInputString", (1061.75, -668.08), "Frame.004", ()),
            "Value to String": ("FunctionNodeValueToString", (1184.94, -496.05), "Frame.004", (("Value", "Float to Integer", "Integer"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.67, -152.11), "Frame.002", ()),
            "Warning": ("GeometryNodeWarning", (1628.27, -445.43), "Frame.004", (("Message", "Join Strings", "String"), ("Show", "Compare", "Result"), )),
        }