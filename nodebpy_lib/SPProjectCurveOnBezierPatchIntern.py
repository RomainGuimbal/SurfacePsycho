from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInterpolateWireIntern import SPInterpolateWireIntern
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPProjectOnBezierPatch import SPProjectOnBezierPatch
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPProjectCurveOnBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Project Curve on Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 270, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve_cvs = tree.inputs.geometry("Curve CVs", description="Geometry to split into separate components")
        patch_geom_info = tree.inputs.bundle("Patch Geom Info")
        samples = tree.inputs.integer("Samples", 16, min_value=0)
        degree = tree.inputs.integer("Degree", 0, min_value=1, max_value=128)
        tolerence = tree.inputs.integer("Tolerence", -5, min_value=-10, max_value=10)
        max_iterations = tree.inputs.integer("Max Iterations", 12, min_value=0)
        initial_patch_resolution = tree.inputs.integer("Initial Patch Resolution", 12, min_value=0)
        project_direction = tree.inputs.vector("Project Direction", (0.0, 0.0, -1.0))
        n_3d_curve = tree.outputs.geometry("3D Curve")
        uv_curve = tree.outputs.geometry("UV Curve")

        with g.Frame():
            separate_components = g.SeparateComponents(curve_cvs).props(width=140.0, hide_outputs=["Curve", "Grease Pencil", "Point Cloud", "Volume", "Instances"])
            sp_prepare_wire = SPPrepareWire(Wire=separate_components.o.mesh).props(width=259.48)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire.o.segment_count).props(hide=True))
            integer = for_each.main_items.integer(name="Integer")
            n_3d_curve_1 = for_each.generated_items.geometry(name="3D Curve")
            uv_curve_1 = for_each.generated_items.geometry(name="UV Curve")
            sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=for_each.index).props(width=230.0)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Fallback Resolution": (samples - 1).props(hide=True), "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed}).props(width=210.0)
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Info": sp_segment_info}).props(width=232.56)
        _named_attribute = g.NamedAttribute.boolean("Endpoints")
        reroute = g.Reroute(input=project_direction).props(width=9.5)
        separate_bundle = g.SeparateBundle(patch_geom_info)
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
            integer_math = (initial_patch_resolution + 1).props(width=100.0, hide=True)
            named_attribute_1 = g.NamedAttribute.vector("UVMap")
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Space Geometry": SPGridMesh(**{"U Count": integer_math, "V Count": integer_math}).props(width=224.88)}).props(width=278.81)
            raycast = g.Raycast.vector(sp_evaluate_bezier_patch_loop, named_attribute_1.o.attribute, ray_direction=reroute).props(width=150.0)
            sample_nearest_surface = g.SampleNearestSurface.vector(sp_evaluate_bezier_patch_loop, named_attribute_1.o.attribute).props(width=150.0)
            switch = raycast.o.is_hit.switch.vector(sample_nearest_surface.o.value, raycast.o.attribute)
        with g.Frame():
            reroute_1 = g.Reroute(input=degree).props(width=9.5)
            reroute_2 = g.Reroute(input=v_count.output).props(width=9.5)
            reroute_3 = g.Reroute(input=grid.output).props(width=9.5)
            reroute_4 = g.Reroute(input=u_count.output).props(width=9.5)
            sp_project_on_bezier_patch = SPProjectOnBezierPatch(**{"Control Geom": reroute_3, "U Count": reroute_4, "V Count": reroute_2, "To Project": sp_evaluate_segment}, Tolerence=g.Reroute(input=tolerence).props(width=9.5), Iterations=g.Reroute(input=max_iterations).props(width=9.5), **{"Initial Guess": switch, "Project Direction": g.Reroute(input=reroute.o.output).props(width=9.5)}).props(width=298.18)
            set_position = g.SetPosition(geometry=sp_evaluate_segment, position=sp_project_on_bezier_patch.o.uv_position).props(hide_inputs=["Offset"])
            attribute_statistic = g.AttributeStatistic.point.float(set_position, attribute=(~sp_project_on_bezier_patch.o.achieved_tolerence_uv_tol).props(hide=True)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            sp_evaluate_bezier_patch_loop_1 = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_3, "U Count": reroute_4, "V Count": reroute_2, "UV Space Geometry": set_position}).props(width=284.17)
            attribute_statistic.o.sum >> integer.input
            sp_evaluate_bezier_patch_loop_1 >> n_3d_curve_1.input
            set_position >> uv_curve_1.input
        with g.Frame():
            mesh_island = g.MeshIsland()
            mesh_island_1 = g.MeshIsland()
            reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=9.5)
            store_named_attribute = (((g.MeshToCurve(n_3d_curve_1.output).props(hide=True) >> g.CurveToMesh()).props(hide=True) >> g.StoreNamedAttribute.point.boolean(selection=g.VertexNeighbors().o.vertex_count < 2, name="Endpoints", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Degree", value=reroute_5)).props(width=140.0)
            sample_index = g.SampleIndex.point.integer(store_named_attribute, mesh_island_1.o.island_count).props(hide=True)
            (
                SPInterpolateWireIntern(Wire=store_named_attribute, **{"Segment Index": mesh_island_1.o.island_index, "Segment Count": sample_index}).props(width=224.88)
                >> n_3d_curve
            )
            store_named_attribute_1 = (((g.MeshToCurve(uv_curve_1.output).props(hide=True) >> g.CurveToMesh()).props(hide=True) >> g.StoreNamedAttribute.point.boolean(selection=g.VertexNeighbors().o.vertex_count < 2, name="Endpoints", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Degree", value=reroute_5)).props(width=140.0)
            sample_index_1 = g.SampleIndex.point.integer(store_named_attribute_1, mesh_island.o.island_count).props(hide=True)
            (
                SPInterpolateWireIntern(Wire=store_named_attribute_1, **{"Segment Index": mesh_island.o.island_index, "Segment Count": sample_index_1}).props(width=224.88)
                >> uv_curve
            )
        with g.Frame("Tolerence"):
            attribute_statistic_1 = (for_each.output >> g.AttributeStatistic.point.float(attribute=integer.output)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            float_to_integer = g.FloatToInteger(attribute_statistic_1.o.sum).props(hide=True)
            join_strings = g.JoinStrings((float_to_integer.o.integer.to_string(), g.String("sample did NOT achieved tolerence").props(width=305.47)), delimiter=" ").props(hide=True)
            _warning = g.Warning.warning(float_to_integer > 0, join_strings)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (851.53, -329.78), "Frame.004", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Set Position.001", "Geometry"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (30.69, -119.26), "Frame.005", (("Attribute", "For Each Geometry Element Output", "Integer"), ("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (625.3, -421.35), "Frame.004", (("Boolean", "Group.009", "Achieved Tolerence (UV tol)"), )),
            "Compare": ("FunctionNodeCompare", (364.86, -36.47), "Frame.005", (("A", "Float to Integer.001", "Integer"), )),
            "Compare.002": ("FunctionNodeCompare", (216.61, -148.64), "Frame.002", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.003": ("FunctionNodeCompare", (196.04, -603.65), "Frame.002", (("A", "Vertex Neighbors.001", "Vertex Count"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (218.42, -97.56), "Frame.002", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Curve to Mesh.002": ("GeometryNodeCurveToMesh", (197.85, -552.57), "Frame.002", (("Curve", "Mesh to Curve.002", "Curve"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (188.63, -153.71), "Frame.005", (("Float", "Attribute Statistic.001", "Sum"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (769.45, -50.77), "Frame.003", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1154.66, -155.11), "Frame.004", (("3D Curve", "Group.016", "Geometry"), ("Integer", "Attribute Statistic", "Sum"), ("UV Curve", "Set Position.001", "Geometry"), )),
            "Frame.001": ("NodeFrame", (-2088.53, 577.47), None, ()),
            "Frame.002": ("NodeFrame", (743.82, 179.47), None, ()),
            "Frame.003": ("NodeFrame", (-2607.35, -254.65), None, ()),
            "Frame.004": ("NodeFrame", (-737.36, -43.94), None, ()),
            "Frame.005": ("NodeFrame", (925.94, -712.55), None, ()),
            "Group Input": ("NodeGroupInput", (-3285.59, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2423.2, -154.66), None, (("3D Curve", "Group.021", "Wire"), ("UV Curve", "Group.018", "Wire"), )),
            "Group.006": ("GeometryNodeGroup", (1526.64, -91.64), "Frame.003", (("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Group.007": ("GeometryNodeGroup", (224.04, -194.19), "Frame.003", (("Wire", "Separate Components", "Mesh"), )),
            "Group.009": ("GeometryNodeGroup", (249.37, -256.96), "Frame.004", (("Control Geom", "Reroute.002", "Output"), ("Initial Guess", "Switch.001", "Output"), ("Iterations", "Reroute.006", "Output"), ("Project Direction", "Reroute.010", "Output"), ("To Project", "Group.006", "Meshed"), ("Tolerence", "Reroute.008", "Output"), ("U Count", "Reroute.007", "Output"), ("V Count", "Reroute", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (406.3, -52.95), "Frame.001", (("Control Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("UV Space Geometry", "Group.020", "Mesh"), ("V Count", "Separate Bundle", "V Count"), )),
            "Group.016": ("GeometryNodeGroup", (811.9, -30.16), "Frame.004", (("Control Grid", "Reroute.002", "Output"), ("U Count", "Reroute.007", "Output"), ("UV Space Geometry", "Set Position.001", "Geometry"), ("V Count", "Reroute", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (1048.47, -529.77), "Frame.002", (("Segment Count", "Sample Index.001", "Value"), ("Segment Index", "Mesh Island", "Island Index"), ("Wire", "Store Named Attribute.002", "Geometry"), )),
            "Group.020": ("GeometryNodeGroup", (151.56, -50.49), "Frame.001", (("U Count", "Integer Math.004", "Value"), ("V Count", "Integer Math.004", "Value"), )),
            "Group.021": ("GeometryNodeGroup", (1048.47, -142.64), "Frame.002", (("Segment Count", "Sample Index", "Value"), ("Segment Index", "Mesh Island.001", "Island Index"), ("Wire", "Store Named Attribute.001", "Geometry"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1086.5, -424.43), "Frame.003", (("Value", "Group Input", "Samples"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (29.76, -136.89), "Frame.001", (("Value", "Group Input", "Initial Patch Resolution"), )),
            "Join Strings": ("GeometryNodeStringJoin", (642.46, -251.8), "Frame.005", (("Strings", "String", "String"), ("Strings", "Value to String", "String"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (619.14, -747.34), "Frame.002", ()),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (637.13, -292.52), "Frame.002", ()),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (221.11, -49.86), "Frame.002", (("Mesh", "For Each Geometry Element Output", "3D Curve"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (200.54, -504.86), "Frame.002", (("Mesh", "For Each Geometry Element Output", "UV Curve"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1802.75, 379.85), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (492.68, -283.28), "Frame.001", ()),
            "Points": ("GeometryNodePoints", (579.25, -190.41), "Frame.003", (("Count", "Group.007", "Segment Count"), )),
            "Raycast.001": ("GeometryNodeRaycast", (728.42, -88.27), "Frame.001", (("Attribute", "Named Attribute.001", "Attribute"), ("Ray Direction", "Reroute.011", "Output"), ("Target Geometry", "Group.014", "Geometry"), )),
            "Reroute": ("NodeReroute", (76.92, -142.42), "Frame.004", (("Input", "Separate Bundle", "V Count"), )),
            "Reroute.002": ("NodeReroute", (97.78, -103.47), "Frame.004", (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.006": ("NodeReroute", (45.64, -200.85), "Frame.004", (("Input", "Group Input", "Max Iterations"), )),
            "Reroute.007": ("NodeReroute", (87.35, -122.95), "Frame.004", (("Input", "Separate Bundle", "U Count"), )),
            "Reroute.008": ("NodeReroute", (56.06, -181.38), "Frame.004", (("Input", "Group Input", "Tolerence"), )),
            "Reroute.009": ("NodeReroute", (66.49, -161.9), "Frame.004", (("Input", "Group Input", "Degree"), )),
            "Reroute.010": ("NodeReroute", (35.21, -220.33), "Frame.004", (("Input", "Reroute.011", "Output"), )),
            "Reroute.011": ("NodeReroute", (-1749.66, -228.34), None, (("Input", "Group Input", "Project Direction"), )),
            "Reroute.012": ("NodeReroute", (351.32, -442.79), "Frame.002", (("Input", "Reroute.009", "Output"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (1001.84, -162.38), "Frame.003", (("Closed Wire", "Group.007", "Is Closed"), ("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Group.007", "Segment Count"), ("Segment index", "Group.007", "Segment Index"), ("Wire", "Group.007", "Wire"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (1291.48, -107.45), "Frame.003", (("Clamped", "Group.007", "Clamped"), ("Fallback Resolution", "Integer Math.002", "Value"), ("On Closed Wire", "Group.007", "Is Closed"), ("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Count", "Group.007", "Segment Count"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (852.71, -259.26), "Frame.002", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Value", "Mesh Island.001", "Island Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (840.04, -685.66), "Frame.002", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Mesh Island", "Island Count"), )),
            "Sample Nearest Surface.001": ("GeometryNodeSampleNearestSurface", (736.28, -402.42), "Frame.001", (("Mesh", "Group.014", "Geometry"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-2559.5, 20.12), None, (("Bundle", "Group Input", "Patch Geom Info"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (29.74, -227.59), "Frame.003", (("Geometry", "Group Input", "Curve CVs"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (615.51, -265.33), "Frame.004", (("Geometry", "Group.006", "Meshed"), ("Position", "Group.009", "UV Position"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (420.91, -30.11), "Frame.002", (("Geometry", "Curve to Mesh.001", "Mesh"), ("Selection", "Compare.002", "Result"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (635.57, -108.8), "Frame.002", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Reroute.012", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (615.0, -563.81), "Frame.002", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Value", "Reroute.012", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (400.35, -485.12), "Frame.002", (("Geometry", "Curve to Mesh.002", "Mesh"), ("Selection", "Compare.003", "Result"), )),
            "String": ("FunctionNodeInputString", (234.19, -351.17), "Frame.005", ()),
            "Switch.001": ("GeometryNodeSwitch", (1075.86, -259.91), "Frame.001", (("False", "Sample Nearest Surface.001", "Value"), ("Switch", "Raycast.001", "Is Hit"), ("True", "Raycast.001", "Attribute"), )),
            "Value to String": ("FunctionNodeValueToString", (365.21, -197.15), "Frame.005", (("Value", "Float to Integer.001", "Integer"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (50.33, -132.27), "Frame.002", ()),
            "Vertex Neighbors.001": ("GeometryNodeInputMeshVertexNeighbors", (29.76, -587.28), "Frame.002", ()),
            "Warning": ("GeometryNodeWarning", (800.71, -171.33), "Frame.005", (("Message", "Join Strings", "String"), ("Show", "Compare", "Result"), )),
        }