import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOFitWireAdvanced import PROTOFitWireAdvanced
from nodebpy_lib.SPFitBezierPatchIntern import SPFitBezierPatchIntern
from nodebpy_lib.SPFitNURBSPatchIntern import SPFitNURBSPatchIntern
from nodebpy_lib.utils.SPLimitDegree import SPLimitDegree
from nodebpy_lib.utils.math_utils.SPAngleBetweenVectors import SPAngleBetweenVectors


class SPFitPatchIntern(CustomGeometryGroup):
    _name = "SP - Fit Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_fit_patch_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        menu = tree.inputs.menu("Menu", "Bezier", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        cp_count_u = tree.inputs.integer("CP Count U", 4, min_value=2, max_value=200, structure_type="SINGLE", force_non_field=True)
        cp_count_v = tree.inputs.integer("CP Count V", 4, min_value=2, max_value=200, structure_type="SINGLE", force_non_field=True)
        degree_u = tree.inputs.integer("Degree U", 3, min_value=1, max_value=100, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 3, min_value=1, max_value=100, structure_type="SINGLE", force_non_field=True)
        uv_rotation = tree.inputs.float("UV Rotation", 0.0, description="Angle to rotate the input vector by", subtype="ANGLE")
        contour_corner_angle = tree.inputs.float("Contour Corner Angle", math.tau / 3, min_value=0.0, max_value=math.pi, subtype="ANGLE")
        denoise = tree.inputs.boolean("Denoise", False)
        trim = tree.inputs.boolean("Trim", True, structure_type="SINGLE", force_non_field=True)
        use_uv_map = tree.inputs.boolean("Use UV Map", False, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Advanced"):
            clamped_u = tree.inputs.boolean("Clamped U", True)
            clamped_v = tree.inputs.boolean("Clamped V", True)
            cyclic_u = tree.inputs.boolean("Cyclic U", False)
            cyclic_v = tree.inputs.boolean("Cyclic V", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=cp_count_v).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=cp_count_u).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(name="Grid", structure_type="SINGLE")
        combine_bundle.items.integer(g.Reroute(input=degree_u).props(width=19.0), "Degree U", structure_type="SINGLE")
        combine_bundle.items.integer(g.Reroute(input=degree_v).props(width=19.0), "Degree V", structure_type="SINGLE")
        combine_bundle.items.integer(reroute_2, "U Count", structure_type="SINGLE")
        combine_bundle.items.integer(reroute, "V Count", structure_type="SINGLE")
        combine_bundle.items.boolean(clamped_u, "Clamped U", structure_type="SINGLE")
        combine_bundle.items.boolean(clamped_v, "Clamped V", structure_type="SINGLE")
        combine_bundle.items.boolean(cyclic_u, "Cyclic U", structure_type="SINGLE")
        combine_bundle.items.boolean(cyclic_v, "Cyclic V", structure_type="SINGLE")
        _integer_math = g.Reroute().props(width=19.0).o.output.min(g.IntegerMath.subtract(value_001=1).props(hide=True)).props(hide=True)
        _integer_math_1 = g.Reroute().props(width=19.0).o.output.min(0).props(hide=True)
        separate_bundle = g.SeparateBundle(SPLimitDegree(**{"Geom Info": combine_bundle.o.bundle}).props(width=150.0))
        separate_bundle.items.geometry("Grid", structure_type="SINGLE")
        degree_u_1 = separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        degree_v_1 = separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        separate_bundle.items.integer("U Count", structure_type="SINGLE")
        separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        reroute_4 = g.Reroute(input=degree_v_1.output).props(width=19.0)
        reroute_5 = g.Reroute(input=degree_u_1.output).props(width=19.0)
        separate_geometry = g.SeparateGeometry.edge(g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute).o.inverted, g.Compare.integer.equal(g.EdgeNeighbors(), 0))
        reroute_6 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        with g.Frame("Parametrization"):
            with g.Frame("UV Map"):
                evaluate_at_index = g.NamedAttribute.vector("UVMap").o.attribute.corner.at(g.CornersOfVertex().o.corner_index)
            _reroute_7 = g.Reroute().props(label="Side align to add", width=19.0)
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            with g.Frame("Auto Unwrap"):
                vector_rotate = g.VectorRotate(vector=g.UVUnwrap(margin=0.0, fill_holes=False), angle=uv_rotation)
                attribute_statistic = g.AttributeStatistic.point.vector(reroute_8, attribute=vector_rotate).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Range", "Standard Deviation", "Variance"])
                map_range = vector_rotate.o.vector.map_range(attribute_statistic.o.min, attribute_statistic.o.max, clamp=False)
            sample_index = (
                g.Reroute(input=reroute_8.o.output).props(width=19.0)
                >> g.SampleIndex.point.vector(value=use_uv_map.switch.vector(map_range, evaluate_at_index), index=g.Index().props(hide=True))
            )
        with g.Frame():
            domain_size = g.DomainSize(reroute_6).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            _warning = g.Warning(show=domain_size.o.point_count < reroute_2.o.output * reroute, message="Too many Control Points").props(width=173.72)
        reroute_9 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        with g.Frame():
            set_position = g.SetPosition(geometry=reroute_9, position=sample_index)
            with g.Frame("Contour"):
                separate_geometry_1 = (
                    set_position
                    >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1))
                )
            with g.Frame("Only keep loops"):
                curve_to_mesh = ((separate_geometry_1 >> g.MeshToCurve()).props(hide=True) >> g.SeparateGeometry.spline(selection=g.IsSplineCyclic()) >> g.CurveToMesh()).props(hide=True)
        with g.Frame(" ~30% longest edges"):
            edge_vertices = g.EdgeVertices()
            vector_math = edge_vertices.o.position_1.distance(edge_vertices.o.position_2)
            attribute_statistic_1 = g.AttributeStatistic.edge.float(curve_to_mesh, attribute=vector_math)
            compare = vector_math > attribute_statistic_1.o.mean + attribute_statistic_1.o.standard_deviation * 0.5
            compare_1 = g.EvaluateOnDomain.edge.float(compare).o.value.point.evaluate() > 0.0
        with g.Frame("Curve edges"):
            index = g.Index()
            position = g.Position()
            reroute_10 = g.Reroute(input=position.o.position).props(width=19.0)
            _reroute_11 = g.Reroute().props(label="Fails on multi contour", width=19.0)
            domain_size_1 = g.DomainSize(curve_to_mesh).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            evaluate_at_index_1 = position.o.position.point.at((index.o.index - 1).props(hide=True) % domain_size_1.o.point_count)
            evaluate_at_index_2 = position.o.position.point.at((index.o.index + 1).props(hide=True) % domain_size_1.o.point_count)
            sp_angle_between_vectors = SPAngleBetweenVectors(_named_links=[("Vector", (evaluate_at_index_1 - reroute_10).props(hide=True)), ("Vector", (evaluate_at_index_2 - reroute_10).props(hide=True))]).props(width=216.34)
        with g.Frame("Noise filter"):
            reroute_12 = g.Reroute(input=sp_angle_between_vectors.o.angle).props(width=19.0)
            with g.Frame("3 points rolling average"):
                index_1 = g.Index()
                domain_size_2 = g.DomainSize(curve_to_mesh).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                math_1 = reroute_12.o.output.point.at((index_1.o.index + 1) % domain_size_2.o.point_count) + reroute_12.o.output.point.at((index_1.o.index - 1) % domain_size_2.o.point_count)
                math_2 = (math_1 + reroute_12) / 3.0
            compare_2 = abs(math_2 - reroute_12) < 0.1
        sp_fit_bezier_patch_intern = SPFitBezierPatchIntern(Geometry=reroute_9, **{"U Parameter": sample_index.o.value.x, "V Parameter": sample_index.o.value.y}, _named_links=[("Input", reroute_3), ("Input", reroute_1)]).props(width=254.36)
        store_named_attribute = (SPFitNURBSPatchIntern(Samples=reroute_9, **{"U Parameter": sample_index.o.value.x, "V Parameter": sample_index.o.value.y, "Degree U": reroute_5, "Degree V": reroute_4, "U Count": reroute_3, "V Count": reroute_1}, Pivot=False).props(width=254.36) >> g.StoreNamedAttribute.point.integer(name="Degrees", value=g.IndexSwitch.integer(g.Index(), (reroute_5, reroute_4)))).props(width=140.0, hide=True)
        menu_switch = g.MenuSwitch.geometry(menu, {"Bezier": sp_fit_bezier_patch_intern, "NURBS": store_named_attribute})
        with g.Frame("Don't filter longest edges"):
            boolean_math = compare_2 | compare_1
        reroute_13 = g.Reroute(input=sp_angle_between_vectors < g.Reroute(input=contour_corner_angle).props(width=19.0)).props(width=19.0)
        switch = g.Reroute(input=denoise).props(width=19.0).o.output.switch.boolean(reroute_13, (boolean_math & reroute_13).props(hide=True))
        store_named_attribute_1 = g.StoreNamedAttribute.point.boolean(curve_to_mesh, name="Endpoints", value=switch).props(width=140.0)
        split_to_instances = g.SplitToInstances.point(store_named_attribute_1, group_id=g.MeshIsland().o.island_index)
        for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        proto_fit_wire_advanced = PROTOFitWireAdvanced(Geometry=g.RealizeInstances(for_each.input.o.element), Parametrization="Uniform", **{"Interpolate/Fit": True, "CP Count": 16}).props(width=300.04)
        proto_fit_wire_advanced >> geometry_2.input
        store_named_attribute_2 = g.StoreNamedAttribute.point.boolean(geometry_2.output, name="Trim Contour", value=True).props(width=140.0)
        switch_1 = g.Reroute(input=trim).props(width=19.0).o.output.switch.geometry(true=store_named_attribute_2)
        join_geometry = g.JoinGeometry((menu_switch, switch_1))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (375.76, -182.48), "Frame.011", (("Attribute", "Vector Rotate", "Vector"), ("Geometry", "Reroute.012", "Output"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (376.55, -36.1), "Frame.007", (("Attribute", "Vector Math.002", "Value"), ("Geometry", "Curve to Mesh", "Mesh"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (5666.55, -378.07), None, (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Reroute.016", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (30.26, -36.06), "Frame.008", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Combine Bundle": ("NodeCombineBundle", (683.18, -756.36), None, (("Clamped U", "Group Input", "Clamped U"), ("Clamped V", "Group Input", "Clamped V"), ("Cyclic U", "Group Input", "Cyclic U"), ("Cyclic V", "Group Input", "Cyclic V"), ("Degree U", "Reroute.013", "Output"), ("Degree V", "Reroute.011", "Output"), ("U Count", "Reroute.008", "Output"), ("V Count", "Reroute.007", "Output"), )),
            "Compare": ("FunctionNodeCompare", (207.1, -36.2), "Frame.003", (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.001": ("FunctionNodeCompare", (4236.38, -423.34), None, (("A", "SP - Angle between vetors", "Angle"), ("B", "Reroute.019", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (201.25, -30.07), "Frame.010", (("A", "Domain Size.001", "Point Count"), ("B", "Integer Math.004", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (-219.7, -331.41), None, (("A", "Edge Neighbors.001", "Face Count"), )),
            "Compare.004": ("FunctionNodeCompare", (1707.8, -266.06), "Frame.005", (("A", "Math.001", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (966.4, -162.06), "Frame.007", (("A", "Vector Math.002", "Value"), ("B", "Math.004", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (1465.94, -140.7), "Frame.007", (("A", "Evaluate on Domain.001", "Value"), )),
            "Corners of Vertex": ("GeometryNodeCornersOfVertex", (43.54, -35.89), "Frame.009", ()),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (390.56, -98.0), "Frame.004", (("Curve", "Separate Geometry.002", "Selection"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (34.21, -234.49), "Frame.001", (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (34.51, -32.93), "Frame.010", (("Geometry", "Reroute.014", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (44.07, -268.36), "Frame.006", (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (30.11, -68.51), "Frame.003", ()),
            "Edge Neighbors.001": ("GeometryNodeInputMeshEdgeNeighbors", (-388.82, -398.42), None, ()),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (30.31, -215.57), "Frame.007", ()),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (586.6, -191.27), "Frame.001", (("Index", "Integer Math.003", "Value"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (587.66, -35.99), "Frame.001", (("Index", "Integer Math.002", "Value"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (624.53, -35.93), "Frame.006", (("Index", "Integer Math.005", "Value"), ("Value", "Reroute.015", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (614.47, -175.93), "Frame.006", (("Index", "Integer Math.007", "Value"), ("Value", "Reroute.015", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (235.25, -164.9), "Frame.009", (("Index", "Corners of Vertex", "Corner Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (1136.99, -174.09), "Frame.007", (("Value", "Compare.005", "Result"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (1304.84, -163.56), "Frame.007", (("Value", "Evaluate on Domain", "Value"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (6477.83, -268.0), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (7275.23, -242.02), None, (("Geometry", "SP - Fit Wire", "Geometry"), )),
            "Frame": ("NodeFrame", (31.76, 455.36), None, ()),
            "Frame.001": ("NodeFrame", (2721.71, -125.44), None, ()),
            "Frame.002": ("NodeFrame", (1398.18, 126.56), None, ()),
            "Frame.003": ("NodeFrame", (30.18, -30.18), "Frame.002", ()),
            "Frame.004": ("NodeFrame", (612.0, -86.82), "Frame.002", ()),
            "Frame.005": ("NodeFrame", (3393.0, 431.01), None, ()),
            "Frame.006": ("NodeFrame", (30.18, -36.04), "Frame.005", ()),
            "Frame.007": ("NodeFrame", (3493.59, 861.92), None, ()),
            "Frame.008": ("NodeFrame", (5347.06, 535.27), None, ()),
            "Frame.009": ("NodeFrame", (199.59, -36.04), "Frame", ()),
            "Frame.010": ("NodeFrame", (588.71, -1051.41), None, ()),
            "Frame.011": ("NodeFrame", (30.18, -409.27), "Frame", ()),
            "Group Input": ("NodeGroupInput", (-647.66, -598.01), None, ()),
            "Group Output": ("NodeGroupOutput", (8292.0, -617.81), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.030": ("GeometryNodeGroup", (1463.45, -670.81), None, (("Degree U", "Reroute.005", "Output"), ("Degree V", "Reroute.004", "Output"), ("Samples", "Reroute.006", "Output"), ("U Count", "Reroute", "Output"), ("U Parameter", "Separate XYZ", "X"), ("V Count", "Reroute.001", "Output"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Group.031": ("GeometryNodeGroup", (1462.26, -444.46), None, (("Geometry", "Reroute.006", "Output"), ("Input", "Reroute", "Output"), ("Input#1", "Reroute.001", "Output"), ("U Parameter", "Separate XYZ", "X"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Index": ("GeometryNodeInputIndex", (811.29, -790.05), "Frame", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1531.47, -1036.22), None, (("0", "Reroute.005", "Output"), ("1", "Reroute.004", "Output"), ("Index", "Index.002", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (39.81, -84.0), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (1344.04, -1115.65), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (30.43, -186.04), "Frame.006", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (251.52, -215.18), "Frame.001", (("Value", "Index.001", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (242.78, -107.26), "Frame.001", (("Value", "Index.001", "Index"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (412.8, -70.96), "Frame.001", (("Value", "Integer Math.001", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (410.8, -212.19), "Frame.001", (("Value", "Integer Math", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.38, -147.1), "Frame.010", (("Value", "Reroute.008", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (421.02, -87.84), "Frame.006", (("Value", "Integer Math.006", "Value"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (260.02, -117.24), "Frame.006", (("Value", "Index.003", "Index"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (416.61, -230.6), "Frame.006", (("Value", "Integer Math.008", "Value"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (258.93, -255.58), "Frame.006", (("Value", "Index.003", "Index"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (6959.13, -536.92), None, (("Value", "Reroute.022", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (6759.41, -527.24), None, ()),
            "Integer Math.011": ("FunctionNodeIntegerMath", (6957.47, -501.58), None, (("Value", "Reroute.021", "Output"), ("Value#1", "Integer Math.010", "Value"), )),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (33.56, -140.08), "Frame.004", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (8037.55, -637.72), None, (("Geometry", "Menu Switch", "Output"), ("Geometry", "Switch.001", "Output"), )),
            "Map Range": ("ShaderNodeMapRange", (549.52, -36.15), "Frame.011", (("From Max#1", "Attribute Statistic", "Max"), ("From Min#1", "Attribute Statistic", "Min"), ("Vector", "Vector Rotate", "Vector"), )),
            "Math": ("ShaderNodeMath", (1379.99, -249.66), "Frame.005", (("Value", "Math.003", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.001": ("ShaderNodeMath", (1548.25, -239.15), "Frame.005", (("Value", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (803.0, -72.91), "Frame.006", (("Value", "Evaluate at Index.002", "Value"), ("Value#1", "Evaluate at Index.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1128.35, -126.94), "Frame.006", (("Value", "Math.005", "Value"), )),
            "Math.004": ("ShaderNodeMath", (781.48, -119.26), "Frame.007", (("Value", "Attribute Statistic.001", "Mean"), ("Value#1", "Math.006", "Value"), )),
            "Math.005": ("ShaderNodeMath", (965.75, -123.18), "Frame.006", (("Value", "Math.002", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.006": ("ShaderNodeMath", (599.22, -206.97), "Frame.007", (("Value", "Attribute Statistic.001", "Standard Deviation"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (2049.57, -570.29), None, (("Bezier", "Group.031", "Geometry"), ("Menu", "Group Input", "Menu"), ("NURBS", "Store Named Attribute.002", "Geometry"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (6083.96, -436.43), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (30.42, -40.33), "Frame.004", (("Mesh", "Separate Geometry", "Selection"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.35, -195.56), "Frame.009", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-387.11, -464.96), None, ()),
            "Position": ("GeometryNodeInputPosition", (29.96, -154.53), "Frame.001", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (6649.19, -257.19), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute": ("NodeReroute", (1360.82, -705.72), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.001": ("NodeReroute", (1358.95, -727.38), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.002": ("NodeReroute", (813.89, -171.93), "Frame.001", (("Input", "Position", "Position"), )),
            "Reroute.003": ("NodeReroute", (513.53, -44.72), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (1348.09, -772.0), None, (("Input", "Separate Bundle", "Degree V"), )),
            "Reroute.005": ("NodeReroute", (1353.67, -750.38), None, (("Input", "Separate Bundle", "Degree U"), )),
            "Reroute.006": ("NodeReroute", (1412.01, -551.64), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.007": ("NodeReroute", (217.46, -697.64), None, (("Input", "Group Input", "CP Count V"), )),
            "Reroute.008": ("NodeReroute", (226.27, -676.12), None, (("Input", "Group Input", "CP Count U"), )),
            "Reroute.009": ("NodeReroute", (7001.28, -1042.44), None, (("Input", "Group Input", "Trim"), )),
            "Reroute.010": ("NodeReroute", (938.74, -850.24), "Frame", (("Input", "Reroute.012", "Output"), )),
            "Reroute.011": ("NodeReroute", (211.31, -741.04), None, (("Input", "Group Input", "Degree V"), )),
            "Reroute.012": ("NodeReroute", (343.23, -849.26), "Frame", (("Input", "Reroute.014", "Output"), )),
            "Reroute.013": ("NodeReroute", (211.67, -719.3), None, (("Input", "Group Input", "Degree U"), )),
            "Reroute.014": ("NodeReroute", (295.09, -551.13), None, (("Input", "Separate Geometry.003", "Inverted"), )),
            "Reroute.015": ("NodeReroute", (614.21, -408.44), "Frame.005", (("Input", "SP - Angle between vetors", "Angle"), )),
            "Reroute.016": ("NodeReroute", (5566.98, -356.57), None, (("Input", "Compare.001", "Result"), )),
            "Reroute.018": ("NodeReroute", (3526.18, -833.82), None, (("Input", "Group Input", "Denoise"), )),
            "Reroute.019": ("NodeReroute", (3526.76, -805.48), None, (("Input", "Group Input", "Contour Corner Angle"), )),
            "Reroute.020": ("NodeReroute", (846.08, -303.94), "Frame", ()),
            "Reroute.021": ("NodeReroute", (6781.96, -463.1), None, ()),
            "Reroute.022": ("NodeReroute", (6781.96, -498.41), None, ()),
            "SP - Angle between vetors": ("GeometryNodeGroup", (1027.78, -90.14), "Frame.001", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "SP - Fit Wire": ("GeometryNodeGroup", (6846.68, -198.36), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "SP - Limit Degree": ("GeometryNodeGroup", (882.3, -883.92), None, (("Geom Info", "Combine Bundle", "Bundle"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (997.69, -659.06), "Frame", (("Geometry", "Reroute.010", "Output"), ("Index", "Index", "Index"), ("Value", "Switch.002", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1099.87, -751.97), None, (("Bundle", "SP - Limit Degree", "Geom Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (394.62, -106.79), "Frame.003", (("Geometry", "Set Position", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-218.3, -504.8), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (209.37, -36.17), "Frame.004", (("Geometry", "Mesh to Curve", "Curve"), ("Selection", "Is Spline Cyclic", "Cyclic"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (-31.98, -489.99), None, (("Geometry", "Separate Geometry.001", "Inverted"), ("Selection", "Compare.003", "Result"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (1159.54, -726.71), "Frame", (("Vector", "Sample Index", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (138.69, -344.58), "Frame.002", (("Geometry", "Reroute.006", "Output"), ("Position", "Sample Index", "Value"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (6294.19, -272.49), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (6062.64, 15.79), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Switch", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (7554.36, -289.45), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1791.67, -726.45), None, (("Geometry", "Group.030", "Grid"), ("Value", "Index Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (5864.58, -223.09), None, (("False", "Reroute.016", "Output"), ("Switch", "Reroute.018", "Output"), ("True", "Boolean Math", "Boolean"), )),
            "Switch.001": ("GeometryNodeSwitch", (7737.68, -511.41), None, (("Switch", "Reroute.009", "Output"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (812.32, -325.48), "Frame", (("False", "Map Range", "Vector"), ("Switch", "Group Input", "Use UV Map"), ("True", "Evaluate at Index.004", "Value"), )),
            "UV Unwrap": ("GeometryNodeUVUnwrap", (30.28, -85.67), "Frame.011", ()),
            "Vector Math": ("ShaderNodeVectorMath", (842.66, -94.8), "Frame.001", (("Vector", "Evaluate at Index.001", "Value"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (840.66, -226.03), "Frame.001", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (189.78, -209.08), "Frame.007", (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (192.85, -82.76), "Frame.011", (("Angle", "Group Input", "UV Rotation"), ("Vector", "UV Unwrap", "UV"), )),
            "Warning": ("GeometryNodeWarning", (366.54, -34.85), "Frame.010", (("Show", "Compare.002", "Result"), )),
        }