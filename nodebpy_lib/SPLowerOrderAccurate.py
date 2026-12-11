from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLowerCurveOf1DegreeAccurate import SPLowerCurveOf1DegreeAccurate


class SPLowerOrderAccurate(CustomGeometryGroup):
    _name = "SP - Lower Order Accurate"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_lower_order_accurate", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        iterations = tree.inputs.integer("Iterations", 1, min_value=0, max_value=50, structure_type="SINGLE", force_non_field=True)
        point_count = tree.inputs.integer("Point Count", 0)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=iterations).props(width=19.0)
        with g.Frame():
            with g.Frame("Support"):
                points = g.Points(point_count * (point_count - 1))
            reroute_3 = g.Reroute(input=point_count).props(width=19.0)
            sample_index = (
                g.Reroute(input=reroute.o.output).props(width=19.0)
                >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())
            )
            repeat_zone = g.RepeatZone(reroute_2)
            geometry_2 = repeat_zone.items.geometry(points, "Geometry")
            value = repeat_zone.items.vector(sample_index, "Value")
            sp_lower_curve_of_1_degree_accurate = SPLowerCurveOf1DegreeAccurate(Value=value.current, **{"Point Count": (reroute_3.o.output - repeat_zone.iteration).props(hide=True)}).props(width=294.42)
            capture = g.CaptureAttribute.point(geometry=geometry_2.current)
            value_1 = capture.items.vector(sp_lower_curve_of_1_degree_accurate, "Value")
            capture.o.geometry >> geometry_2.next
            value_1.output >> value.next
            sample_index_1 = (
                geometry_2.result
                >> g.SampleIndex.point.vector(value=value.result, index=g.Index())
            )
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        switch = g.Compare.integer.equal(g.Index(), reroute_4.o.output - reroute_2 - 1).o.result.switch.vector(sample_index_1, g.Position().o.position.point.at(reroute_4.o.output - 1))
        set_position = g.SetPosition(geometry=reroute_1, selection=g.Compare.integer.not_equal(g.Index(), 0), position=switch)
        with g.Frame("Del Tail"):
            delete_geometry = g.DeleteGeometry.point(set_position, g.Index() >= point_count - reroute_2)
        with g.Frame("Skip"):
            compare = g.Compare.integer.equal(g.Reroute(input=reroute_2.o.output).props(width=19.0), 0).props(label="=0", hide=True)
            (
                compare.o.result.switch.geometry(delete_geometry, g.Reroute(input=reroute_1.o.output).props(width=19.0))
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1363.58, -98.95), "Frame.003", (("Geometry", "Repeat Input.001", "Geometry"), ("Value", "Group.003", "Value"), )),
            "Compare": ("FunctionNodeCompare", (1037.93, -635.93), None, (("A", "Index.004", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (218.89, -44.97), "Frame.001", (("A", "Index", "Index"), ("B", "Integer Math.001", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (803.22, -1021.35), None, (("A", "Index.001", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (97.42, -74.47), "Frame", (("A", "Reroute.005", "Output"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (398.35, -73.87), "Frame.001", (("Geometry", "Set Position.002", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (759.35, -1292.78), None, (("Index", "Integer Math.002", "Value"), ("Value", "Position", "Position"), )),
            "Frame": ("NodeFrame", (1833.95, -50.26), None, ()),
            "Frame.001": ("NodeFrame", (1209.18, -210.14), None, ()),
            "Frame.002": ("NodeFrame", (54.53, -30.18), "Frame.003", ()),
            "Frame.003": ("NodeFrame", (-1249.41, -497.61), None, ()),
            "Group Input.001": ("NodeGroupInput", (-1343.42, -73.25), None, ()),
            "Group Output.001": ("NodeGroupOutput", (2367.8, -134.1), None, (("Geometry", "Switch.004", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1043.01, -184.15), "Frame.003", (("Point Count", "Integer Math", "Value"), ("Value", "Repeat Input.001", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (30.43, -35.87), "Frame.001", ()),
            "Index.001": ("GeometryNodeInputIndex", (599.24, -1055.87), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (36.76, -433.58), "Frame.003", ()),
            "Index.003": ("GeometryNodeInputIndex", (1660.84, -338.15), "Frame.003", ()),
            "Index.004": ("GeometryNodeInputIndex", (872.72, -667.06), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (845.4, -93.21), "Frame.003", (("Value", "Reroute.006", "Output"), ("Value#1", "Repeat Input.001", "Iteration"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.17, -103.01), "Frame.001", (("Value", "Group Input.001", "Point Count"), ("Value#1", "Reroute.004", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (576.74, -1360.25), None, (("Value", "Reroute.007", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (185.3, -48.82), "Frame.002", (("Value", "Group Input.001", "Point Count"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.12, -51.03), "Frame.002", (("Value", "Group Input.001", "Point Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (441.43, -1129.26), None, (("Value", "Reroute.007", "Output"), ("Value#1", "Reroute.004", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (601.29, -1124.67), None, (("Value", "Integer Math.005", "Value"), )),
            "Points.001": ("GeometryNodePoints", (339.39, -36.06), "Frame.002", (("Count", "Integer Math.003", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (576.54, -1281.98), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (30.1, -372.58), "Frame.003", ()),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (615.82, -103.99), "Frame.003", (("Geometry", "Points.001", "Points"), ("Iterations", "Reroute.004", "Output"), ("Value", "Sample Index", "Value"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1593.91, -158.12), "Frame.003", (("Geometry", "Capture Attribute", "Geometry"), ("Value", "Capture Attribute", "Value"), )),
            "Reroute": ("NodeReroute", (167.54, -319.93), "Frame.003", (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (1027.83, -127.08), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.002": ("NodeReroute", (-1114.57, -114.61), None, (("Input", "Group Input.001", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (35.21, -89.87), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.004": ("NodeReroute", (-1068.85, -138.49), None, (("Input", "Group Input.001", "Iterations"), )),
            "Reroute.005": ("NodeReroute", (47.18, -123.82), "Frame", (("Input", "Reroute.004", "Output"), )),
            "Reroute.006": ("NodeReroute", (756.84, -91.01), "Frame.003", (("Input", "Group Input.001", "Point Count"), )),
            "Reroute.007": ("NodeReroute", (333.7, -1248.06), None, (("Input", "Reroute.006", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (233.64, -298.17), "Frame.003", (("Geometry", "Reroute", "Output"), ("Index", "Index.002", "Index"), ("Value", "Position.002", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1844.03, -115.63), "Frame.003", (("Geometry", "Repeat Output.001", "Geometry"), ("Index", "Index.003", "Index"), ("Value", "Repeat Output.001", "Value"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1254.49, -588.77), None, (("Geometry", "Reroute.001", "Output"), ("Position", "Switch", "Output"), ("Selection", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (1055.67, -847.13), None, (("False", "Sample Index.001", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Evaluate at Index", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (260.04, -36.23), "Frame", (("False", "Delete Geometry", "Geometry"), ("Switch", "Compare.003", "Result"), ("True", "Reroute.003", "Output"), )),
        }