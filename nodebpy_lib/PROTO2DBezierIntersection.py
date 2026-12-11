from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierClippingIntern import SPBezierClippingIntern
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom


class PROTO2DBezierIntersection(CustomGeometryGroup):
    _name = "PROTO 2D bezier Intersection"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.proto_2d_bezier_intersection", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object")
        tolerence = tree.inputs.float("Tolerence", 0.0, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            realize_instances = (SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(object).o.geometry}).props(width=255.57) >> g.RealizeInstances()).props(hide=True)
            domain_size = g.DomainSize(realize_instances).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            curve_to_mesh = ((g.TransformGeometry(geometry=realize_instances, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        position = g.Position()
        with g.Frame():
            reroute = g.Reroute(input=geometry).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            curve_to_mesh_1 = ((g.TransformGeometry(geometry=reroute, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        reroute_1 = g.Reroute(input=domain_size.o.edge_count).props(width=19.0)
        reroute_2 = g.Reroute(input=domain_size_1.o.edge_count).props(width=19.0)
        reroute_3 = g.Reroute(input=tolerence).props(width=19.0)
        repeat_zone = g.RepeatZone(10)
        self_curve = repeat_zone.items.geometry(curve_to_mesh_1, "Self Curve")
        target_curve = repeat_zone.items.geometry(curve_to_mesh, "Target Curve")
        no_intersection = repeat_zone.items.boolean(name="No intersection")
        converged = repeat_zone.items.boolean(name="Converged")
        parameter_length = repeat_zone.items.float(1.0, "parameter length")
        a = repeat_zone.items.float(name="a")
        b = repeat_zone.items.float(1.0, "b")
        reroute_4 = g.Reroute(input=(no_intersection.current | converged.current).props(hide=True)).props(width=19.0)
        reroute_5 = g.Reroute(input=converged.current).props(width=19.0)
        reroute_6 = g.Reroute(input=self_curve.current).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=target_curve.current).props(width=19.0)
        sp_bezier_clipping_intern = SPBezierClippingIntern(**{"To Clip": reroute_8, "Which Clips": reroute_6})
        sp_bezier_clipping_intern_1 = SPBezierClippingIntern(**{"To Clip": reroute_7, "Which Clips": sp_bezier_clipping_intern})
        boolean_math = (sp_bezier_clipping_intern_1.o.no_intersection | (sp_bezier_clipping_intern.o.no_intersection | no_intersection.current).props(hide=True)).props(hide=True)
        math_1 = ((sp_bezier_clipping_intern_1.o.max - sp_bezier_clipping_intern_1.o.min).props(hide=True) * parameter_length.current).props(hide=True)
        math_2 = ((sp_bezier_clipping_intern_1.o.min * parameter_length.current).props(hide=True) + a.current).props(hide=True)
        math_3 = ((sp_bezier_clipping_intern_1.o.max - 1.0).props(hide=True) * parameter_length.current).props(hide=True)
        reroute_9 = g.Reroute(input=g.Reroute(input=boolean_math).props(width=19.0).o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        switch = reroute_4.o.output.switch.geometry(g.Reroute(input=sp_bezier_clipping_intern.o.clipped).props(width=19.0), g.Reroute(input=reroute_8.o.output).props(width=19.0))
        switch_1 = g.Reroute(input=sp_bezier_clipping_intern.o.no_intersection).props(width=19.0).o.output.switch.geometry(sp_bezier_clipping_intern_1, reroute_10)
        switch_2 = reroute_4.o.output.switch.geometry(g.Reroute(input=switch_1).props(width=19.0), reroute_10)
        with g.Frame("Tolerence"):
            position_1 = g.Position()
            reroute_11 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=switch).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_12, position_1).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute_12, position_1, g.Reroute(input=reroute_1.o.output).props(width=19.0)).props(hide=True)
            reroute_13 = g.Reroute(input=switch_2).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.vector(reroute_13, position_1).props(hide=True)
            sample_index_3 = g.SampleIndex.point.vector(reroute_13, position_1, g.Reroute(input=reroute_2.o.output).props(width=19.0)).props(hide=True)
            boolean_math_1 = ((sample_index_2.o.value.distance(sample_index_3).props(hide=True) <= reroute_11) & (sample_index.o.value.distance(sample_index_1).props(hide=True) <= reroute_11)).props(width=100.0, hide=True)
            _boolean_math_2 = (boolean_math_1 & False).props(width=100.0, hide=True)
            boolean_math_3 = ((sample_index_2.o.value.distance(sample_index).props(hide=True) <= reroute_11) & (sample_index_3.o.value.distance(sample_index_1).props(hide=True) <= reroute_11)).props(width=100.0, hide=True)
            boolean_math_4 = (reroute_5.o.output | boolean_math_3).props(width=100.0, hide=True)
        switch_2 >> self_curve.next
        switch >> target_curve.next
        reroute_9 >> no_intersection.next
        boolean_math_4 >> converged.next
        math_1 >> parameter_length.next
        math_2 >> a.next
        (b.current + math_3).props(hide=True) >> b.next
        attribute_statistic = g.AttributeStatistic.point.vector(self_curve.result, attribute=position).props(hide_inputs=["Selection"], hide_outputs=["Median", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        attribute_statistic_1 = g.AttributeStatistic.point.vector(target_curve.result, attribute=position).props(hide_inputs=["Selection"], hide_outputs=["Median", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        join_geometry = g.JoinGeometry((g.Points(position=attribute_statistic.o.mean, radius=0.03), g.Points(position=attribute_statistic_1.o.mean, radius=0.03)))
        switch_3 = converged.result.switch.geometry(g.JoinGeometry((self_curve.result, target_curve.result)), join_geometry)
        join_geometry_1 = g.JoinGeometry((no_intersection.result.switch.geometry(switch_3), SPCurveMeshing(Geometry=geometry, Resolution=212, **{"Auto Knot Method": ""})))

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.004": ("GeometryNodeAttributeStatistic", (3317.63, 235.9), None, (("Attribute", "Position.003", "Position"), ("Geometry", "Repeat Output", "Self Curve"), )),
            "Attribute Statistic.005": ("GeometryNodeAttributeStatistic", (3319.05, 63.96), None, (("Attribute", "Position.003", "Position"), ("Geometry", "Repeat Output", "Target Curve"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (1219.37, -366.45), None, (("Boolean", "Group.002", "No Intersection"), ("Boolean#1", "Repeat Input", "No intersection"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1519.76, -354.78), None, (("Boolean", "Group.003", "No Intersection"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1010.4, -238.36), None, (("Boolean", "Repeat Input", "No intersection"), ("Boolean#1", "Repeat Input", "Converged"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (688.28, -204.27), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (680.71, -39.97), "Frame.001", (("Boolean", "Reroute.010", "Output"), ("Boolean#1", "Boolean Math.005", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (686.23, -531.52), "Frame.001", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (877.02, -431.82), "Frame.001", (("Boolean", "Boolean Math.003", "Boolean"), )),
            "Compare.002": ("FunctionNodeCompare", (508.69, -75.3), "Frame.001", (("A", "Vector Math", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (511.95, -240.9), "Frame.001", (("A", "Vector Math.001", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (506.64, -402.54), "Frame.001", (("A", "Vector Math.002", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (509.9, -568.15), "Frame.001", (("A", "Vector Math.003", "Value"), ("B", "Reroute.001", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (114.1, -176.95), "Frame.010", (("Curve", "Mesh to Curve", "Curve"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (551.32, -225.87), "Frame.003", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (108.83, -227.16), "Frame.010", (("Geometry", "Reroute.018", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (547.81, -284.57), "Frame.003", (("Geometry", "Realize Instances", "Geometry"), )),
            "Frame.001": ("NodeFrame", (2086.34, -349.06), None, ()),
            "Frame.003": ("NodeFrame", (-248.82, -186.68), None, ()),
            "Frame.010": ("NodeFrame", (144.76, 187.88), None, ()),
            "Group Input": ("NodeGroupInput", (-585.88, -268.82), None, ()),
            "Group Output": ("NodeGroupOutput", (4591.47, -297.29), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (943.5, 183.76), None, (("To Clip", "Reroute.014", "Output"), ("Which Clips", "Reroute.013", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1249.19, 58.24), None, (("To Clip", "Reroute.012", "Output"), ("Which Clips", "Group.002", "Clipped"), )),
            "Group.005": ("GeometryNodeGroup", (189.79, -101.09), "Frame.003", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (4178.6, -418.39), None, (("Geometry", "Group Input.001", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3780.22, 35.4), None, (("Geometry", "Points.002", "Points"), ("Geometry", "Points.003", "Points"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (4390.48, -299.68), None, (("Geometry", "Group.007", "Geometry"), ("Geometry", "Switch.001", "Output"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (3376.48, -187.71), None, (("Geometry", "Repeat Output", "Self Curve"), ("Geometry", "Repeat Output", "Target Curve"), )),
            "Math": ("ShaderNodeMath", (1548.82, -135.71), None, (("Value", "Math.003", "Value"), ("Value#1", "Repeat Input", "parameter length"), )),
            "Math.001": ("ShaderNodeMath", (1648.4, -304.61), None, (("Value", "Math.004", "Value"), ("Value#1", "Repeat Input", "a"), )),
            "Math.003": ("ShaderNodeMath", (1546.41, -91.58), None, (("Value", "Group.003", "Max"), ("Value#1", "Group.003", "Min"), )),
            "Math.004": ("ShaderNodeMath", (1640.67, -263.28), None, (("Value", "Group.003", "Min"), ("Value#1", "Repeat Input", "parameter length"), )),
            "Math.005": ("ShaderNodeMath", (1877.6, -463.28), None, (("Value", "Repeat Input", "b"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (1438.22, -508.79), None, (("Value", "Math.007", "Value"), ("Value#1", "Repeat Input", "parameter length"), )),
            "Math.007": ("ShaderNodeMath", (1435.04, -464.97), None, (("Value", "Group.003", "Max"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (114.1, -122.75), "Frame.010", (("Mesh", "Transform Geometry.004", "Geometry"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (551.32, -175.23), "Frame.003", (("Mesh", "Transform Geometry.005", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (30.13, -100.75), "Frame.003", (("Object", "Group Input", "Object"), )),
            "Points.002": ("GeometryNodePoints", (3572.04, 144.76), None, (("Position", "Attribute Statistic.004", "Mean"), )),
            "Points.003": ("GeometryNodePoints", (3563.73, -13.57), None, (("Position", "Attribute Statistic.005", "Mean"), )),
            "Position": ("GeometryNodeInputPosition", (136.16, -190.3), "Frame.001", ()),
            "Position.003": ("GeometryNodeInputPosition", (3130.45, 55.68), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (552.45, -64.41), "Frame.003", (("Geometry", "Group.005", "Prepared Wires"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (596.25, -129.37), None, (("Self Curve", "Curve to Mesh", "Mesh"), ("Target Curve", "Curve to Mesh.001", "Mesh"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (2936.77, -182.08), None, (("Converged", "Boolean Math.004", "Boolean"), ("No intersection", "Reroute", "Output"), ("Self Curve", "Switch", "Output"), ("Target Curve", "Switch.002", "Output"), ("a", "Math.001", "Value"), ("b", "Math.005", "Value"), ("parameter length", "Math", "Value"), )),
            "Reroute": ("NodeReroute", (2184.13, -268.62), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (357.38, -261.68), "Frame.001", (("Input", "Reroute.021", "Output"), )),
            "Reroute.002": ("NodeReroute", (2027.16, -365.4), None, (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.004": ("NodeReroute", (85.66, -85.93), "Frame.001", (("Input", "Switch", "Output"), )),
            "Reroute.008": ("NodeReroute", (1855.58, -237.94), None, (("Input", "Boolean Math.002", "Boolean"), )),
            "Reroute.009": ("NodeReroute", (106.82, -307.09), "Frame.001", (("Input", "Switch.002", "Output"), )),
            "Reroute.010": ("NodeReroute", (1213.32, -413.89), None, (("Input", "Repeat Input", "Converged"), )),
            "Reroute.011": ("NodeReroute", (1807.72, -210.41), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.012": ("NodeReroute", (1201.36, -188.11), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.013": ("NodeReroute", (818.5, -188.66), None, (("Input", "Repeat Input", "Self Curve"), )),
            "Reroute.014": ("NodeReroute", (774.24, -210.96), None, (("Input", "Repeat Input", "Target Curve"), )),
            "Reroute.016": ("NodeReroute", (1656.34, 136.98), None, (("Input", "Group.002", "Clipped"), )),
            "Reroute.017": ("NodeReroute", (1754.41, 92.84), None, (("Input", "Switch.003", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -203.62), "Frame.010", (("Input", "Group Input", "Geometry"), )),
            "Reroute.019": ("NodeReroute", (690.99, -726.29), None, (("Input", "Domain Size.001", "Edge Count"), )),
            "Reroute.020": ("NodeReroute", (710.59, -694.03), None, (("Input", "Domain Size", "Edge Count"), )),
            "Reroute.021": ("NodeReroute", (-244.0, -614.93), None, (("Input", "Group Input", "Tolerence"), )),
            "Reroute.022": ("NodeReroute", (35.21, -371.52), "Frame.001", (("Input", "Reroute.019", "Output"), )),
            "Reroute.023": ("NodeReroute", (38.04, -344.56), "Frame.001", (("Input", "Reroute.020", "Output"), )),
            "Reroute.025": ("NodeReroute", (1432.69, -187.74), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.026": ("NodeReroute", (1421.31, 117.83), None, (("Input", "Group.002", "No Intersection"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (146.87, -80.6), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (146.87, -130.29), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Index", "Reroute.023", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (146.87, -299.6), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (146.87, -346.51), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Index", "Reroute.022", "Output"), ("Value", "Position", "Position"), )),
            "Switch": ("GeometryNodeSwitch", (1873.69, -57.65), None, (("False", "Reroute.017", "Output"), ("Switch", "Reroute.008", "Output"), ("True", "Reroute.025", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (4171.34, -213.8), None, (("False", "Switch.004", "Output"), ("Switch", "Repeat Output", "No intersection"), )),
            "Switch.002": ("GeometryNodeSwitch", (1875.31, -203.69), None, (("False", "Reroute.016", "Output"), ("Switch", "Reroute.008", "Output"), ("True", "Reroute.011", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (1501.16, 127.45), None, (("False", "Group.003", "Clipped"), ("Switch", "Reroute.026", "Output"), ("True", "Reroute.025", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (3972.43, -259.95), None, (("False", "Join Geometry.002", "Geometry"), ("Switch", "Repeat Output", "Converged"), ("True", "Join Geometry", "Geometry"), )),
            "Transform Geometry.004": ("GeometryNodeTransform", (114.1, -69.16), "Frame.010", (("Geometry", "Reroute.018", "Output"), )),
            "Transform Geometry.005": ("GeometryNodeTransform", (551.32, -126.05), "Frame.003", (("Geometry", "Realize Instances", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (344.53, -99.89), "Frame.001", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (343.66, -317.77), "Frame.001", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (342.49, -427.14), "Frame.001", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.002", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (341.61, -645.02), "Frame.001", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (3953.71, -455.55),
                "parent": None,
                "links": [
                    ("Geometry", "Group.007", "Geometry"),
                ],
            },
        ]