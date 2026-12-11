from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInitialGuessPatchPatchIntersection import SPInitialGuessPatchPatchIntersection
from nodebpy_lib.SPNearestIntersectionOfBezierPatches import SPNearestIntersectionOfBezierPatches


class SPSamplePatchPatchIntersectionIntern(CustomGeometryGroup):
    _name = "SP - Sample Patch-Patch Intersection [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 280, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence = tree.inputs.integer("Tolerence", -6, structure_type="SINGLE", force_non_field=True)
        patch_1 = tree.inputs.bundle("Patch 1")
        patch_2 = tree.inputs.bundle("Patch 2")
        initial_guess_resolution = tree.inputs.integer("Initial Guess Resolution", 16, min_value=0)
        distance_count = tree.inputs.boolean("Distance/Count", False)
        distance = tree.inputs.float("Distance", 0.0, subtype="DISTANCE")
        count = tree.inputs.integer("Count", 16, min_value=1, max_value=100000, structure_type="SINGLE", force_non_field=True)
        uv_intersection_patch_1 = tree.outputs.geometry("UV Intersection Patch 1")
        uv_intersection_patch_2 = tree.outputs.geometry("UV Intersection Patch 2")
        n_3d_intersection = tree.outputs.geometry("3D Intersection")

        reroute = g.Reroute(input=distance_count).props(width=19.0)
        reroute_1 = g.Reroute(input=patch_1).props(width=19.0)
        reroute_2 = g.Reroute(input=patch_2).props(width=19.0)
        sp_initial_guess_patch_patch_intersection = SPInitialGuessPatchPatchIntersection(**{"Patch 1": reroute_1, "Patch 2": reroute_2}, Resolution=initial_guess_resolution).props(width=260.0)
        reroute_3 = g.Reroute(input=sp_initial_guess_patch_patch_intersection.o.initial_guess_uv_2).props(width=19.0)
        reroute_4 = g.Reroute(input=sp_initial_guess_patch_patch_intersection.o.initial_guess_uv_1).props(width=19.0)
        _reroute_5 = g.Reroute().props(label="Be Careful they are curves", width=19.0)
        reroute_6 = g.Reroute(input=distance).props(width=19.0)
        with g.Frame():
            mesh_boolean = g.MeshBoolean(mesh_2=(sp_initial_guess_patch_patch_intersection.o[0], sp_initial_guess_patch_patch_intersection.o[1]), hole_tolerant=True, operation="UNION", solver="EXACT")
            separate_geometry = (
                mesh_boolean
                >> g.SeparateGeometry.edge(selection=mesh_boolean.o.intersecting_edges)
            )
            with g.Frame():
                edge_vertices = g.EdgeVertices()
                attribute_statistic = g.AttributeStatistic.edge.float(separate_geometry.o.selection, attribute=edge_vertices.o.position_1.distance(edge_vertices.o.position_2))
                switch = reroute.o.output.switch.float(reroute_6, attribute_statistic.o.max / 2.0)
            merge_by_distance = g.MergeByDistance(geometry=separate_geometry.o.selection, distance=switch)
        separate_bundle = g.SeparateBundle(reroute_1)
        grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        separate_bundle_1 = g.SeparateBundle(reroute_2)
        grid_1 = separate_bundle_1.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
        u_count_1 = separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
        v_count_1 = separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
        with g.Frame():
            mesh_to_curve = g.MeshToCurve(merge_by_distance)
            switch_1 = reroute.o.output.switch.geometry(g.ResampleCurve(curve=mesh_to_curve, length=reroute_6, mode="Length"), g.ResampleCurve(curve=mesh_to_curve, count=count, length=0.02))
            curve_to_mesh = g.CurveToMesh(switch_1)
            reroute_7 = g.Reroute(input=switch_1).props(width=19.0)
        sp_nearest_intersection_of_bezier_patches = SPNearestIntersectionOfBezierPatches(**{"To Project": curve_to_mesh}, Tolerence=tolerence, Iterations=iterations, **{"Initial Guess 1": reroute_4, "Initial Guess 2": reroute_3}, _named_links=[("Control Geom", g.Reroute(input=grid.output).props(width=19.0)), ("U Count", g.Reroute(input=u_count.output).props(width=19.0)), ("V Count", g.Reroute(input=v_count.output).props(width=19.0)), ("Control Geom", g.Reroute(input=grid_1.output).props(width=19.0)), ("U Count", g.Reroute(input=u_count_1.output).props(width=19.0)), ("V Count", g.Reroute(input=v_count_1.output).props(width=19.0))]).props(width=298.18)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        with g.Frame():
            boolean_math = (~sp_nearest_intersection_of_bezier_patches.o.achieved_tolerence_uv_tol).props(width=100.0, hide=True)
            attribute_statistic_1 = g.AttributeStatistic.point.float(reroute_8, attribute=boolean_math).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(float=attribute_statistic_1.o.sum, rounding_mode="FLOOR").props(width=100.0, hide=True)
            join_strings = g.JoinStrings((float_to_integer.o.integer.to_string(), g.String("sample did NOT achieved tolerence").props(width=305.47)), delimiter=" ").props(hide=True)
            _warning = g.Warning.warning(float_to_integer > 0, join_strings)
        set_position = g.SetPosition(geometry=reroute_8, position=sp_nearest_intersection_of_bezier_patches.o._3d_position)
        set_position_1 = g.SetPosition(geometry=reroute_8, position=sp_nearest_intersection_of_bezier_patches.o[0])
        set_position_2 = g.SetPosition(geometry=reroute_8, position=sp_nearest_intersection_of_bezier_patches.o[1])

        set_position_1 >> uv_intersection_patch_1
        set_position_2 >> uv_intersection_patch_2
        set_position >> n_3d_intersection

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (368.44, -30.27), "Frame.001", (("Attribute", "Vector Math", "Value"), ("Geometry", "Separate Geometry.008", "Selection"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (164.77, -140.62), "Frame.004", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Reroute.018", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (30.27, -259.91), "Frame.004", (("Boolean", "Group.008", "Achieved Tolerence (UV tol)"), )),
            "Compare.002": ("FunctionNodeCompare", (469.6, -30.32), "Frame.004", (("A", "Float to Integer.001", "Integer"), )),
            "Curve to Mesh.003": ("GeometryNodeCurveToMesh", (554.57, -30.04), "Frame.006", (("Curve", "Switch.002", "Output"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (29.94, -169.21), "Frame.001", ()),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (339.95, -191.59), "Frame.004", (("Float", "Attribute Statistic.001", "Sum"), )),
            "Frame.001": ("NodeFrame", (406.06, -58.65), "Frame.005", ()),
            "Frame.004": ("NodeFrame", (1383.88, -506.12), None, ()),
            "Frame.005": ("NodeFrame", (-1530.53, 400.12), None, ()),
            "Frame.006": ("NodeFrame", (93.18, 248.29), None, ()),
            "Group": ("GeometryNodeGroup", (-1991.37, 608.68), None, (("Patch 1", "Reroute.008", "Output"), ("Patch 2", "Reroute.009", "Output"), ("Resolution", "Group Input", "Initial Guess Resolution"), )),
            "Group Input": ("NodeGroupInput", (-2474.73, -281.63), None, ()),
            "Group Output": ("NodeGroupOutput", (1831.07, 3.44), None, (("3D Intersection", "Set Position.003", "Geometry"), ("UV Intersection Patch 1", "Set Position.004", "Geometry"), ("UV Intersection Patch 2", "Set Position.005", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (982.82, 19.92), None, (("Control Geom", "Reroute.006", "Output"), ("Control Geom#1", "Reroute.007", "Output"), ("Initial Guess 1", "Reroute.010", "Output"), ("Initial Guess 2", "Reroute.001", "Output"), ("Iterations", "Group Input", "Iterations"), ("To Project", "Curve to Mesh.003", "Mesh"), ("Tolerence", "Group Input", "Tolerence"), ("U Count", "Reroute.005", "Output"), ("U Count#1", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), ("V Count#1", "Reroute", "Output"), )),
            "Join Strings": ("GeometryNodeStringJoin", (654.45, -227.59), "Frame.004", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Math": ("ShaderNodeMath", (530.22, -74.08), "Frame.001", (("Value", "Attribute Statistic", "Max"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1367.2, -69.61), "Frame.005", (("Distance", "Switch.004", "Output"), ("Geometry", "Separate Geometry.008", "Selection"), )),
            "Mesh Boolean": ("GeometryNodeMeshBoolean", (29.96, -49.99), "Frame.005", (("Mesh", "Group", "Selection"), ("Mesh", "Group", "Selection#1"), )),
            "Mesh to Curve.007": ("GeometryNodeMeshToCurve", (30.32, -117.51), "Frame.006", (("Mesh", "Merge by Distance", "Geometry"), )),
            "Reroute": ("NodeReroute", (-1736.01, -236.51), None, (("Input", "Separate Bundle.001", "V Count"), )),
            "Reroute.001": ("NodeReroute", (534.28, 492.74), None, (("Input", "Group", "Initial Guess UV 2"), )),
            "Reroute.002": ("NodeReroute", (-823.68, -418.74), None, (("Input", "Group Input", "Distance/Count"), )),
            "Reroute.003": ("NodeReroute", (-1736.01, -214.06), None, (("Input", "Separate Bundle.001", "U Count"), )),
            "Reroute.004": ("NodeReroute", (-1736.01, -169.15), None, (("Input", "Separate Bundle", "V Count"), )),
            "Reroute.005": ("NodeReroute", (-1736.01, -146.69), None, (("Input", "Separate Bundle", "U Count"), )),
            "Reroute.006": ("NodeReroute", (-1736.01, -124.24), None, (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.007": ("NodeReroute", (-1736.01, -191.6), None, (("Input", "Separate Bundle.001", "Grid"), )),
            "Reroute.008": ("NodeReroute", (-2185.81, 10.11), None, (("Input", "Group Input", "Patch 1"), )),
            "Reroute.009": ("NodeReroute", (-2180.79, -36.95), None, (("Input", "Group Input", "Patch 2"), )),
            "Reroute.010": ("NodeReroute", (563.9, 510.44), None, (("Input", "Group", "Initial Guess UV 1"), )),
            "Reroute.012": ("NodeReroute", (1853.17, 78.7), None, ()),
            "Reroute.016": ("NodeReroute", (-576.75, -101.28), None, (("Input", "Group Input", "Distance"), )),
            "Reroute.018": ("NodeReroute", (1331.21, 51.65), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.019": ("NodeReroute", (547.52, -187.58), "Frame.006", (("Input", "Switch.002", "Output"), )),
            "Resample Curve.003": ("GeometryNodeResampleCurve", (213.83, -59.94), "Frame.006", (("Curve", "Mesh to Curve.007", "Curve"), ("Length", "Reroute.016", "Output"), )),
            "Resample Curve.004": ("GeometryNodeResampleCurve", (216.6, -195.1), "Frame.006", (("Count", "Group Input", "Count"), ("Curve", "Mesh to Curve.007", "Curve"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1969.75, 283.87), None, (("Bundle", "Reroute.008", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-1973.39, -2.58), None, (("Bundle", "Reroute.009", "Output"), )),
            "Separate Geometry.008": ("GeometryNodeSeparateGeometry", (207.83, -72.25), "Frame.005", (("Geometry", "Mesh Boolean", "Mesh"), ("Selection", "Mesh Boolean", "Intersecting Edges"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (1585.43, -198.4), None, (("Geometry", "Reroute.018", "Output"), ("Position", "Group.008", "3D Position"), )),
            "Set Position.004": ("GeometryNodeSetPosition", (1585.43, 175.25), None, (("Geometry", "Reroute.018", "Output"), ("Position", "Group.008", "UV Position"), )),
            "Set Position.005": ("GeometryNodeSetPosition", (1585.43, -11.83), None, (("Geometry", "Reroute.018", "Output"), ("Position", "Group.008", "UV Position#1"), )),
            "String": ("FunctionNodeInputString", (256.58, -342.11), "Frame.004", ()),
            "Switch.002": ("GeometryNodeSwitch", (385.74, -73.83), "Frame.006", (("False", "Resample Curve.003", "Curve"), ("Switch", "Reroute.002", "Output"), ("True", "Resample Curve.004", "Curve"), )),
            "Switch.004": ("GeometryNodeSwitch", (739.89, -63.2), "Frame.001", (("False", "Reroute.016", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Math", "Value"), )),
            "Value to String": ("FunctionNodeValueToString", (469.94, -191.0), "Frame.004", (("Value", "Float to Integer.001", "Integer"), )),
            "Vector Math": ("ShaderNodeVectorMath", (199.83, -194.97), "Frame.001", (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
            "Warning": ("GeometryNodeWarning", (812.7, -147.13), "Frame.004", (("Message", "Join Strings", "String"), ("Show", "Compare.002", "Result"), )),
        }