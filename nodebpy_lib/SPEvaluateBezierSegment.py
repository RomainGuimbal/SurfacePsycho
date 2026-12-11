from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPEvaluateBezierSegment(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_evaluate_bezier_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry")
        cp_count = tree.inputs.integer("CP Count", 0, description="Optional", min_value=0, structure_type="SINGLE", force_non_field=True)
        resolution = tree.inputs.integer("Resolution", 0, subtype="")
        use_custom_evaluation_points = tree.inputs.boolean("Use Custom Evaluation Points", False, structure_type="SINGLE", force_non_field=True)
        custom_evaluation_points = tree.inputs.float("Custom Evaluation Points", 0.0)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), default_input="POSITION")
        meshed_bezier_segment = tree.outputs.geometry("Meshed Bezier Segment")
        value = tree.outputs.vector("Value")

        with g.Frame():
            domain_size = g.DomainSize(control_geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            switch = (cp_count <= 0).props(hide=True).switch.integer(cp_count, domain_size.o.point_count).props(hide=True)
        index = g.Index()
        integer_math = resolution + 1
        with g.Frame("Weigths"):
            reroute = g.Reroute(input=position).props(width=19.0)
            sp_get_weight = SPGetWeight(Geometry=control_geometry)
            switch_1 = sp_get_weight.o.exists.switch.vector(reroute, (reroute.o.output * sp_get_weight.o.weights).props(hide=True)).props(width=100.0, hide=True)
        reroute_1 = g.Reroute(input=switch).props(width=19.0)
        with g.Frame("Spline parameter"):
            reroute_2 = g.Reroute(input=g.Reroute(input=resolution).props(width=19.0).o.output).props(width=19.0)
            integer_math_1 = (g.Index().props(width=100.0, hide=True).o.index // reroute_1).props(hide=True)
            evaluate_at_index = g.Reroute(input=custom_evaluation_points).props(width=19.0).o.output.point.at(integer_math_1)
            math_1 = integer_math_1 / reroute_2
        with g.Frame():
            integer_math_2 = (g.Index().o.index + 1).props(hide=True)
            reroute_3 = g.Reroute(input=control_geometry).props(width=19.0)
            reroute_4 = g.Reroute(input=use_custom_evaluation_points).props(width=19.0)
            integer_math_3 = (g.Index().props(width=100.0, hide=True).o.index % switch).props(hide=True)
            reroute_5 = g.Reroute(input=switch).props(width=19.0)
            sample_index = g.SampleIndex.point.float(reroute_3, sp_get_weight.o.weights, integer_math_3).props(hide=True)
            switch_2 = reroute_4.o.output.switch.float(math_1, evaluate_at_index)
            repeat_zone = g.RepeatZone((reroute_5.o.output - 1).props(hide=True))
            geometry = repeat_zone.items.geometry(g.Points(count=(integer_math * reroute_5).props(hide=True), radius=0.0).props(hide=True), "Geometry")
            result = repeat_zone.items.vector(g.SampleIndex.point.vector(reroute_3, switch_1, integer_math_3).props(hide=True), "Result")
            weight = repeat_zone.items.float(sample_index, "Weight")
            mix = g.Mix.vector(switch_2, result.current, result.current.point.at(integer_math_2), clamp_factor=False)
            mix_1 = g.Mix.float(switch_2, weight.current, weight.current.point.at(integer_math_2), clamp_factor=False)
            capture = g.CaptureAttribute.point(geometry=geometry.current)
            value_1 = capture.items.vector(mix.o.result_vector, "Value")
            result_1 = capture.items.float(mix_1.o.result_float, "Result")
            capture.o.geometry >> geometry.next
            value_1.output >> result.next
            result_1.output >> weight.next
        reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        with g.Frame():
            with g.Frame():
                switch_3 = sp_get_weight.o.exists.switch.vector(result.result, result.result / weight.result)
            sample_index_1 = g.SampleIndex.point.vector(geometry.result, switch_3, (g.Index().o.index * reroute_7).props(hide=True))
        with g.Frame("Bezier with native nurbs evaluator"):
            with g.Frame("Postion not matching CP"):
                with g.Frame("Position length not matching CP"):
                    delete_geometry = g.DeleteGeometry.point(control_geometry, g.Index() >= reroute_1)
                reroute_8 = g.Reroute(input=reroute.o.output).props(width=19.0)
                set_position = g.SetPosition(geometry=delete_geometry, position=reroute_8)
            _reroute_9 = g.Reroute().props(label="All this mess will be replaced by lists/a custom node", width=19.0)
            reroute_10 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.vector(delete_geometry, reroute_8)
            curve_to_mesh = (
                ((set_position >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="Endpoints")).props(width=170.0, warning_propagation="NONE") >> g.MeshToCurve() >> g.SetSplineType.nurbs() >> g.SetSplineResolution(resolution=g.Reroute(input=resolution).props(width=19.0))).props(width=140.0)
                >> g.SetNURBSOrder(order=reroute_10)
                >> g.SetNURBSWeight(weight=g.Reroute(input=sp_get_weight.o.weights).props(width=19.0))
                >> g.CurveToMesh()
            )
            switch_4 = g.Compare.integer.equal(reroute_10, 1).o.result.switch.geometry(curve_to_mesh, g.MeshLine.end_points(integer_math, sample_index_2, sample_index_2))
        set_position_1 = g.SetPosition(geometry=g.MeshLine(integer_math).props(hide=True), position=sample_index_1).props(hide=True)
        switch_5 = reroute_6.o.output.switch.geometry(switch_4, set_position_1)
        switch_6 = reroute_6.o.output.switch.vector(g.SampleIndex.point.vector(switch_4, g.Position(), index).props(hide=True), g.SampleIndex.point.vector(geometry.result, sample_index_1, index).props(hide=True))
        sample_index_3 = g.SampleIndex.point.vector(switch_5, switch_6, g.Index())

        switch_5 >> meshed_bezier_segment
        sample_index_3 >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1254.08, -75.3), "Frame.005", (("Geometry", "Repeat Input", "Geometry"), ("Result", "Mix.001", "Result"), ("Value", "Mix", "Result#1"), )),
            "Compare": ("FunctionNodeCompare", (187.51, -97.6), "Frame.007", (("A", "Index.005", "Index"), ("B", "Reroute.006", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.36, -74.74), "Frame.006", (("A", "Group Input", "CP Count"), )),
            "Compare.002": ("FunctionNodeCompare", (665.17, -64.51), "Frame.009", (("A", "Reroute.015", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1886.24, -44.63), "Frame.003", (("Curve", "Set NURBS Weight", "Curves"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (380.75, -35.86), "Frame.007", (("Geometry", "Group Input", "Control Geometry"), ("Selection", "Compare", "Result"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (34.2, -34.32), "Frame.006", (("Geometry", "Group Input", "Control Geometry"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (877.52, -253.33), "Frame.005", (("Index", "Integer Math.002", "Value"), ("Value", "Repeat Input", "Result"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (256.73, -191.95), "Frame", (("Index", "Integer Math", "Value"), ("Value", "Reroute.005", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (877.38, -432.49), "Frame.005", (("Index", "Integer Math.002", "Value"), ("Value", "Repeat Input", "Weight"), )),
            "Frame": ("NodeFrame", (-669.38, -756.49), None, ()),
            "Frame.001": ("NodeFrame", (30.18, -54.53), "Frame.004", ()),
            "Frame.002": ("NodeFrame", (-848.65, -500.74), None, ()),
            "Frame.003": ("NodeFrame", (-100.59, -592.87), None, ()),
            "Frame.004": ("NodeFrame", (1152.53, -73.06), None, ()),
            "Frame.005": ("NodeFrame", (-558.0, 346.76), None, ()),
            "Frame.006": ("NodeFrame", (-911.65, 58.55), None, ()),
            "Frame.007": ("NodeFrame", (30.18, -175.76), "Frame.008", ()),
            "Frame.008": ("NodeFrame", (30.18, -36.04), "Frame.003", ()),
            "Frame.009": ("NodeFrame", (910.59, -199.62), "Frame.003", ()),
            "Group Input": ("NodeGroupInput", (-1373.26, -200.29), None, ()),
            "Group Output": ("NodeGroupOutput", (3080.34, 58.43), None, (("Meshed Bezier Segment", "Switch.004", "Output"), ("Value", "Sample Index.006", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (80.33, -96.31), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (510.76, -385.73), "Frame.005", ()),
            "Index.002": ("GeometryNodeInputIndex", (2113.24, -193.09), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (64.78, -446.47), "Frame.005", ()),
            "Index.004": ("GeometryNodeInputIndex", (75.23, -302.66), "Frame.004", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.01, -128.13), "Frame.007", ()),
            "Index.006": ("GeometryNodeInputIndex", (2699.87, -250.57), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (74.5, -137.71), "Frame", (("Value", "Index", "Index"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (231.3, -361.77), "Frame.004", (("Value", "Index.004", "Index"), ("Value#1", "Reroute.007", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (691.15, -403.77), "Frame.005", (("Value", "Index.001", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-781.47, 369.23), None, (("Value", "Group Input", "Resolution"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (275.26, -120.03), "Frame.005", (("Value", "Integer Math.003", "Value"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (275.6, -81.36), "Frame.005", (("Value", "Reroute", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.41, -485.96), "Frame.005", (("Value", "Index.003", "Index"), ("Value#1", "Switch.005", "Output"), )),
            "Math.004": ("ShaderNodeMath", (258.81, -35.95), "Frame", (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.002", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (2085.52, 323.1), None, (("Count", "Integer Math.003", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (273.35, -124.98), "Frame.009", (("Count", "Integer Math.003", "Value"), ("Offset", "Sample Index.003", "Value"), ("Start Location", "Sample Index.003", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1032.25, -53.1), "Frame.003", (("Mesh", "Remove Named Attribute", "Geometry"), )),
            "Mix": ("ShaderNodeMix", (1059.18, -151.17), "Frame.005", (("A#1", "Repeat Input", "Result"), ("B#1", "Evaluate at Index", "Value"), ("Factor", "Switch", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (1061.82, -365.95), "Frame.005", (("A", "Repeat Input", "Weight"), ("B", "Evaluate at Index.002", "Value"), ("Factor", "Switch", "Output"), )),
            "Points": ("GeometryNodePoints", (276.91, -162.74), "Frame.005", (("Count", "Integer Math.004", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (2116.15, -249.73), None, ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (847.01, -60.95), "Frame.003", (("Geometry", "Set Position.001", "Geometry"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (465.58, -50.44), "Frame.005", (("Geometry", "Points", "Points"), ("Iterations", "Integer Math.005", "Value"), ("Result", "Sample Index", "Value"), ("Weight", "Sample Index.002", "Value"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1447.83, -97.02), "Frame.005", (("Geometry", "Capture Attribute", "Geometry"), ("Result", "Capture Attribute", "Value"), ("Weight", "Capture Attribute", "Result"), )),
            "Reroute": ("NodeReroute", (197.47, -124.51), "Frame.005", (("Input", "Switch.005", "Output"), )),
            "Reroute.001": ("NodeReroute", (54.2, -206.54), "Frame", (("Input", "Group Input", "Resolution"), )),
            "Reroute.002": ("NodeReroute", (208.8, -214.34), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.003": ("NodeReroute", (143.01, -59.21), "Frame.002", (("Input", "Group Input", "Position"), )),
            "Reroute.004": ("NodeReroute", (231.06, -378.81), "Frame.005", (("Input", "Group Input", "Control Geometry"), )),
            "Reroute.005": ("NodeReroute", (35.21, -263.48), "Frame", (("Input", "Group Input", "Custom Evaluation Points"), )),
            "Reroute.006": ("NodeReroute", (-602.7, -444.7), None, (("Input", "Switch.005", "Output"), )),
            "Reroute.007": ("NodeReroute", (1093.69, -456.91), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.008": ("NodeReroute", (1030.25, -216.93), "Frame.003", (("Input", "SP - Get Weight", "Weights"), )),
            "Reroute.009": ("NodeReroute", (834.31, -667.33), "Frame.005", (("Input", "Group Input", "Use Custom Evaluation Points"), )),
            "Reroute.012": ("NodeReroute", (1031.37, -187.94), "Frame.003", (("Input", "Group Input", "Resolution"), )),
            "Reroute.013": ("NodeReroute", (2562.91, 84.14), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.014": ("NodeReroute", (511.62, -102.98), "Frame.008", (("Input", "Reroute.003", "Output"), )),
            "Reroute.015": ("NodeReroute", (566.27, -123.76), "Frame.009", (("Input", "Reroute.007", "Output"), )),
            "Reroute.016": ("NodeReroute", (980.34, -237.69), "Frame.009", ()),
            "SP - Get Weight": ("GeometryNodeGroup", (30.19, -78.98), "Frame.002", (("Geometry", "Group Input", "Control Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (279.2, -300.03), "Frame.005", (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Switch.002", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (568.4, -30.03), "Frame.004", (("Geometry", "Repeat Output", "Geometry"), ("Index", "Integer Math.001", "Value"), ("Value", "Switch.001", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (280.11, -352.7), "Frame.005", (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "SP - Get Weight", "Weights"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (30.43, -142.92), "Frame.009", (("Geometry", "Delete Geometry", "Geometry"), ("Value", "Reroute.014", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (2315.47, -153.16), None, (("Geometry", "Repeat Output", "Geometry"), ("Index", "Index.002", "Index"), ("Value", "Sample Index.001", "Value"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (2383.09, -274.06), None, (("Geometry", "Switch.007", "Output"), ("Index", "Index.002", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (2878.47, -19.58), None, (("Geometry", "Switch.004", "Output"), ("Index", "Index.006", "Index"), ("Value", "Switch.006", "Output"), )),
            "Set NURBS Order": ("GeometryNodeSetNURBSOrder", (1543.44, -44.63), "Frame.003", (("Curves", "Set Spline Resolution", "Curve"), ("Order", "Reroute.015", "Output"), )),
            "Set NURBS Weight": ("GeometryNodeSetNURBSWeight", (1714.84, -44.63), "Frame.003", (("Curves", "Set NURBS Order", "Curves"), ("Weight", "Reroute.008", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (2276.62, 267.08), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Sample Index.001", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (648.53, -36.08), "Frame.008", (("Geometry", "Delete Geometry", "Geometry"), ("Position", "Reroute.014", "Output"), )),
            "Set Spline Resolution": ("GeometryNodeSetSplineResolution", (1372.03, -44.63), "Frame.003", (("Curve", "Set Spline Type", "Curve"), ("Resolution", "Reroute.012", "Output"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (1200.63, -44.63), "Frame.003", (("Curve", "Mesh to Curve", "Curve"), )),
            "Switch": ("GeometryNodeSwitch", (875.66, -606.17), "Frame.005", (("False", "Math.004", "Value"), ("Switch", "Reroute.009", "Output"), ("True", "Evaluate at Index.001", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (261.38, -45.08), "Frame.001", (("False", "Repeat Output", "Result"), ("Switch", "SP - Get Weight", "Exists"), ("True", "Vector Math.002", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (370.06, -44.84), "Frame.002", (("False", "Reroute.003", "Output"), ("Switch", "SP - Get Weight", "Exists"), ("True", "Vector Math.001", "Vector"), )),
            "Switch.004": ("GeometryNodeSwitch", (2659.33, 256.06), None, (("False", "Switch.007", "Output"), ("Switch", "Reroute.013", "Output"), ("True", "Set Position", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (30.62, -119.98), "Frame.006", (("False", "Group Input", "CP Count"), ("Switch", "Compare.001", "Result"), ("True", "Domain Size", "Point Count"), )),
            "Switch.006": ("GeometryNodeSwitch", (2702.16, -97.97), None, (("False", "Sample Index.005", "Value"), ("Switch", "Reroute.013", "Output"), ("True", "Sample Index.004", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (1207.95, -36.2), "Frame.009", (("False", "Curve to Mesh", "Mesh"), ("Switch", "Compare.002", "Result"), ("True", "Mesh Line.001", "Mesh"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (197.36, -47.29), "Frame.002", (("Scale", "SP - Get Weight", "Weights"), ("Vector", "Reroute.003", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (30.2, -30.25), "Frame.001", (("Vector", "Repeat Output", "Result"), ("Vector#1", "Repeat Output", "Weight"), )),
        }