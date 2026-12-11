from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPEvaluateBezierSegmentList(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier Segment [List]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_evaluate_bezier_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry")
        resolution = tree.inputs.integer("Resolution", 0, subtype="")
        use_custom_evaluation_points = tree.inputs.boolean("Use Custom Evaluation Points", False, structure_type="SINGLE", force_non_field=True)
        custom_evaluation_points = tree.inputs.float("Custom Evaluation Points", 0.0)
        meshed_bezier_segment = tree.outputs.geometry("Meshed Bezier Segment")

        domain_size = g.DomainSize(control_geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = (resolution + 1).props(hide=True)
        reroute = g.Reroute(input=resolution).props(width=19.0)
        reroute_1 = g.Reroute(input=custom_evaluation_points).props(width=19.0)
        reroute_2 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        reroute_3 = g.Reroute(input=use_custom_evaluation_points).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=integer_math).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Weigths"):
            sp_get_weight = SPGetWeight(Geometry=control_geometry)
        with g.Frame():
            integer_math_1 = (g.Index().o.index + 1).props(hide=True)
            reroute_8 = g.Reroute(input=control_geometry).props(width=19.0)
            field_to_list = g.FieldToList(count=(reroute.o.output + 1).props(hide=True), items={"Output": reroute_1})
            reroute_9 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            integer_math_2 = (g.Index().props(width=100.0, hide=True).o.index // reroute_9).props(hide=True)
            reroute_10 = g.Reroute(input=g.Reroute(input=reroute_9.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            integer_math_3 = (g.Index().props(width=100.0, hide=True).o.index % reroute_11).props(hide=True)
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            integer_math_4 = (integer_math * reroute_12).props(hide=True)
            reroute_13 = g.Reroute(input=sp_get_weight.o.weights).props(width=19.0)
            reroute_14 = g.Reroute(input=sp_get_weight.o.exists).props(width=19.0)
            with g.Frame("CVs"):
                position = g.Position()
                switch = reroute_14.o.output.switch.vector(position, (position.o.position * reroute_13).props(hide=True)).props(width=100.0, hide=True)
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            switch_1 = reroute_3.o.output.switch.float(integer_math_2 / resolution, field_to_list.o.output[integer_math_2])
            reroute_16 = g.Reroute(input=g.FieldToList(count=integer_math_4, items={"Output": switch_1}).o.output).props(width=19.0)
            field_to_list_1 = g.FieldToList(count=integer_math_4, items={"Value": g.SampleIndex.point.vector(reroute_8, switch, integer_math_3).props(hide=True), "Value.001": g.SampleIndex.point.float(reroute_8, reroute_13, integer_math_3).props(hide=True)})
            repeat_zone = g.RepeatZone((reroute_12.o.output - 1).props(hide=True))
            result = repeat_zone.items.vector(field_to_list_1.o.value, "Result")
            weight = repeat_zone.items.float(field_to_list_1.o.value_001, "Weight")
            field_to_list_2 = g.FieldToList(count=integer_math_4, items={"Value": result.current[integer_math_1], "Value.001": weight.current[integer_math_1]})
            (
                g.Mix.vector(reroute_16, result.current, field_to_list_2.o.value, clamp_factor=False).o.result_vector
                >> result.next
            )
            (
                g.Mix.float(reroute_16, weight.current, field_to_list_2.o.value_001, clamp_factor=False)
                >> weight.next
            )
            with g.Frame():
                with g.Frame():
                    switch_2 = reroute_15.o.output.switch.vector(result.result, (result.result / weight.result).props(hide=True))
                get_list_item = switch_2[(g.Index().o.index * reroute_10).props(hide=True)]
            set_position = g.SetPosition(geometry=g.MeshLine(g.Reroute(input=integer_math).props(width=19.0)).props(hide=True), position=get_list_item).props(hide=True)
        reroute_17 = g.Reroute(input=g.Reroute(input=sp_get_weight.o.weights).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Bezier with native nurbs evaluator"):
            with g.Frame("Postion not matching CP"):
                with g.Frame("Position length not matching CP"):
                    delete_geometry = g.DeleteGeometry.point(control_geometry, g.Index() >= reroute_2)
                set_position_1 = g.SetPosition(geometry=delete_geometry, position=g.Position())
            curve_to_mesh = (((set_position_1 >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="Endpoints")).props(width=170.0, warning_propagation="NONE") >> g.MeshToCurve() >> g.SetSplineType.nurbs() >> g.SetSplineResolution(resolution=reroute_4)).props(width=140.0) >> g.SetNURBSOrder(order=reroute_5) >> g.SetNURBSWeight(weight=reroute_17) >> g.CurveToMesh()).props(hide=True)
        switch_3 = reroute_3.o.output.switch.geometry(curve_to_mesh, set_position)
        with g.Frame("Single CP case (for intersections ?)"):
            sample_index = g.SampleIndex.point.vector(delete_geometry, g.Position()).props(hide=True)
            (
                g.Compare.integer.equal(reroute_6, 1).o.result.switch.geometry(switch_3, g.MeshLine.end_points(reroute_7, sample_index, sample_index))
                >> meshed_bezier_segment
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (187.6, -97.98), "Frame.007", (("A", "Index.005", "Index"), ("B", "Reroute.006", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (369.58, -85.21), "Frame.009", (("A", "Reroute.021", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1884.2, -78.56), "Frame.003", (("Curve", "Set NURBS Weight", "Curves"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (380.84, -36.25), "Frame.007", (("Geometry", "Group Input", "Control Geometry"), ("Selection", "Compare", "Result"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-1191.97, -900.93), None, (("Geometry", "Group Input", "Control Geometry"), )),
            "Field to List": ("GeometryNodeFieldToList", (451.85, -152.82), "Frame.005", (("Count", "Integer Math.004", "Value"), ("Value", "Sample Index", "Value"), ("Value.001", "Sample Index.002", "Value"), )),
            "Field to List.001": ("GeometryNodeFieldToList", (1109.0, -194.47), "Frame.005", (("Count", "Integer Math.004", "Value"), ("Value", "Get List Item", "Value"), ("Value.001", "Get List Item.001", "Value"), )),
            "Field to List.003": ("GeometryNodeFieldToList", (203.34, -232.71), "Frame", (("Count", "Integer Math.007", "Value"), ("Output", "Reroute.005", "Output"), )),
            "Field to List.004": ("GeometryNodeFieldToList", (727.67, -116.1), "Frame", (("Count", "Integer Math.004", "Value"), ("Output", "Switch", "Output"), )),
            "Frame": ("NodeFrame", (686.65, -596.14), "Frame.010", ()),
            "Frame.001": ("NodeFrame", (30.18, -30.18), "Frame.004", ()),
            "Frame.002": ("NodeFrame", (-1262.12, -609.85), None, ()),
            "Frame.003": ("NodeFrame", (-311.29, -1078.87), None, ()),
            "Frame.004": ("NodeFrame", (2306.12, -127.11), "Frame.010", ()),
            "Frame.005": ("NodeFrame", (551.75, -67.29), "Frame.010", ()),
            "Frame.007": ("NodeFrame", (30.18, -175.24), "Frame.008", ()),
            "Frame.008": ("NodeFrame", (30.18, -36.04), "Frame.003", ()),
            "Frame.009": ("NodeFrame", (2514.18, -1060.91), None, ()),
            "Frame.010": ("NodeFrame", (-805.24, 319.82), None, ()),
            "Frame.011": ("NodeFrame", (30.18, -432.76), "Frame.010", ()),
            "Get List Item": ("GeometryNodeListGetItem", (929.97, -150.39), "Frame.005", (("Index", "Integer Math.002", "Value"), ("List", "Repeat Input", "Result"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (925.97, -290.47), "Frame.005", (("Index", "Integer Math.002", "Value"), ("List", "Repeat Input", "Weight"), )),
            "Get List Item.002": ("GeometryNodeListGetItem", (546.85, -81.52), "Frame.004", (("Index", "Integer Math.001", "Value"), ("List", "Switch.001", "Output"), )),
            "Get List Item.003": ("GeometryNodeListGetItem", (370.41, -202.12), "Frame", (("Index", "Integer Math", "Value"), ("List", "Field to List.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2074.62, -870.1), None, ()),
            "Group Output": ("NodeGroupOutput", (3434.6, -1048.25), None, (("Meshed Bezier Segment", "Switch.007", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (201.99, -112.28), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (552.42, -325.98), "Frame.005", ()),
            "Index.003": ("GeometryNodeInputIndex", (113.42, -311.97), "Frame.005", ()),
            "Index.004": ("GeometryNodeInputIndex", (136.64, -268.19), "Frame.004", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.1, -128.52), "Frame.007", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (196.16, -153.68), "Frame", (("Value", "Index", "Index"), ("Value#1", "Reroute.019", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (303.54, -296.76), "Frame.004", (("Value", "Index.004", "Index"), ("Value#1", "Reroute.007", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (732.82, -344.02), "Frame.005", (("Value", "Index.001", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-1267.86, -211.91), None, (("Value", "Group Input", "Resolution"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (275.2, -147.0), "Frame.005", (("Value", "Integer Math.003", "Value"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (275.54, -108.33), "Frame.005", (("Value", "Reroute", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (79.05, -351.46), "Frame.005", (("Value", "Index.003", "Index"), ("Value#1", "Reroute.018", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (30.31, -258.47), "Frame", (("Value", "Reroute.002", "Output"), )),
            "Math.004": ("ShaderNodeMath", (381.25, -36.12), "Frame", (("Value", "Integer Math", "Value"), ("Value#1", "Group Input", "Resolution"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (2884.57, -39.41), "Frame.010", (("Count", "Reroute.017", "Output"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (363.54, -251.18), "Frame.009", (("Count", "Reroute.023", "Output"), ("Offset", "Sample Index.003", "Value"), ("Start Location", "Sample Index.003", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1032.34, -52.96), "Frame.003", (("Mesh", "Remove Named Attribute", "Geometry"), )),
            "Mix": ("ShaderNodeMix", (1326.17, -30.21), "Frame.005", (("A#1", "Repeat Input", "Result"), ("B#1", "Field to List.001", "Value"), ("Factor", "Reroute.001", "Output"), )),
            "Mix.001": ("ShaderNodeMix", (1328.81, -244.99), "Frame.005", (("A", "Repeat Input", "Weight"), ("B", "Field to List.001", "Value.001"), ("Factor", "Reroute.001", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (29.96, -36.37), "Frame.011", ()),
            "Position.001": ("GeometryNodeInputPosition", (402.81, -75.88), "Frame.008", ()),
            "Position.002": ("GeometryNodeInputPosition", (30.17, -390.05), "Frame.009", ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (847.09, -60.8), "Frame.003", (("Geometry", "Set Position.001", "Geometry"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (715.95, -76.79), "Frame.005", (("Iterations", "Integer Math.005", "Value"), ("Result", "Field to List", "Value"), ("Weight", "Field to List", "Value.001"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1541.63, -141.41), "Frame.005", (("Result", "Mix", "Result#1"), ("Weight", "Mix.001", "Result"), )),
            "Reroute": ("NodeReroute", (229.9, -140.65), "Frame.005", (("Input", "Reroute.018", "Output"), )),
            "Reroute.001": ("NodeReroute", (1823.25, -474.18), "Frame.010", (("Input", "Field to List.004", "Output"), )),
            "Reroute.002": ("NodeReroute", (-426.35, -932.61), None, (("Input", "Group Input", "Resolution"), )),
            "Reroute.003": ("NodeReroute", (116.56, -958.59), "Frame.010", (("Input", "SP - Get Weight", "Weights"), )),
            "Reroute.004": ("NodeReroute", (231.0, -405.78), "Frame.005", (("Input", "Group Input", "Control Geometry"), )),
            "Reroute.005": ("NodeReroute", (-919.03, -980.02), None, (("Input", "Group Input", "Custom Evaluation Points"), )),
            "Reroute.006": ("NodeReroute", (-743.64, -907.48), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.007": ("NodeReroute", (2137.42, -697.86), "Frame.010", (("Input", "Reroute.013", "Output"), )),
            "Reroute.008": ("NodeReroute", (898.64, -998.79), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.009": ("NodeReroute", (228.01, -960.42), None, (("Input", "Group Input", "Use Custom Evaluation Points"), )),
            "Reroute.010": ("NodeReroute", (1780.92, -989.54), "Frame.010", (("Input", "Reroute.014", "Output"), )),
            "Reroute.011": ("NodeReroute", (-772.77, -1011.68), None, (("Input", "Integer Math.003", "Value"), )),
            "Reroute.012": ("NodeReroute", (768.87, -942.8), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.013": ("NodeReroute", (808.55, -703.38), "Frame.010", (("Input", "Reroute.019", "Output"), )),
            "Reroute.014": ("NodeReroute", (132.03, -999.7), "Frame.010", (("Input", "SP - Get Weight", "Exists"), )),
            "Reroute.017": ("NodeReroute", (443.97, -41.41), "Frame.010", (("Input", "Integer Math.003", "Value"), )),
            "Reroute.018": ("NodeReroute", (35.21, -206.84), "Frame.005", (("Input", "Reroute.019", "Output"), )),
            "Reroute.019": ("NodeReroute", (596.55, -703.38), "Frame.010", (("Input", "Reroute.006", "Output"), )),
            "Reroute.020": ("NodeReroute", (-840.56, -982.14), None, (("Input", "SP - Get Weight", "Weights"), )),
            "Reroute.021": ("NodeReroute", (2239.29, -909.24), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.022": ("NodeReroute", (1274.49, -908.41), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.023": ("NodeReroute", (1975.46, -1025.22), None, (("Input", "Reroute.011", "Output"), )),
            "SP - Get Weight": ("GeometryNodeGroup", (30.06, -35.88), "Frame.002", (("Geometry", "Group Input", "Control Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (279.14, -327.0), "Frame.005", (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Switch.002", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (280.05, -379.67), "Frame.005", (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Reroute.003", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (194.22, -359.86), "Frame.009", (("Geometry", "Delete Geometry", "Geometry"), ("Value", "Position.002", "Position"), )),
            "Set NURBS Order": ("GeometryNodeSetNURBSOrder", (1543.52, -44.49), "Frame.003", (("Curves", "Set Spline Resolution", "Curve"), ("Order", "Reroute.022", "Output"), )),
            "Set NURBS Weight": ("GeometryNodeSetNURBSWeight", (1714.93, -44.49), "Frame.003", (("Curves", "Set NURBS Order", "Curves"), ("Weight", "Reroute.008", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (3075.66, -95.43), "Frame.010", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Get List Item.002", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (648.62, -35.94), "Frame.008", (("Geometry", "Delete Geometry", "Geometry"), ("Position", "Position.001", "Position"), )),
            "Set Spline Resolution": ("GeometryNodeSetSplineResolution", (1372.12, -44.49), "Frame.003", (("Curve", "Set Spline Type", "Curve"), ("Resolution", "Reroute.012", "Output"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (1200.72, -44.49), "Frame.003", (("Curve", "Mesh to Curve", "Curve"), )),
            "Switch": ("GeometryNodeSwitch", (559.94, -119.24), "Frame", (("False", "Math.004", "Value"), ("Switch", "Reroute.009", "Output"), ("True", "Get List Item.003", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (252.88, -30.03), "Frame.001", (("False", "Repeat Output", "Result"), ("Switch", "Reroute.010", "Output"), ("True", "Vector Math.002", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (278.78, -88.99), "Frame.011", (("False", "Position", "Position"), ("Switch", "Reroute.014", "Output"), ("True", "Vector Math.001", "Vector"), )),
            "Switch.004": ("GeometryNodeSwitch", (2589.01, -891.53), None, (("False", "Curve to Mesh", "Mesh"), ("Switch", "Reroute.009", "Output"), ("True", "Set Position", "Geometry"), )),
            "Switch.007": ("GeometryNodeSwitch", (636.86, -35.84), "Frame.009", (("False", "Switch.004", "Output"), ("Switch", "Compare.002", "Result"), ("True", "Mesh Line.001", "Mesh"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (240.91, -39.99), "Frame.011", (("Scale", "Reroute.003", "Output"), ("Vector", "Position", "Position"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (30.12, -145.84), "Frame.001", (("Vector", "Repeat Output", "Result"), ("Vector#1", "Repeat Output", "Weight"), )),
        }