from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDLowerCurveOf1OrderAccurate import OLDLowerCurveOf1OrderAccurate
from nodebpy_lib.SPLowerDegreeBezierSegmentMinimalIntern import SPLowerDegreeBezierSegmentMinimalIntern
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPLowerOrderBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Lower Order Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_lower_order_bezier_patch_intern_", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        u_v = tree.inputs.boolean("U|V", False)
        iterations = tree.inputs.integer("Iterations", 0, min_value=0, max_value=50)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True, default_input="POSITION")
        geometry_1 = tree.outputs.geometry("Geometry")
        u_count_1 = tree.outputs.integer("U Count")
        v_count_1 = tree.outputs.integer("V Count")

        reroute = g.Reroute(input=u_v).props(width=19.0)
        reroute_1 = g.Reroute(input=u_count).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_1}, Index=g.Index())
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=v_count).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        switch = reroute.o.output.switch.integer(reroute_1, reroute_3)
        switch_1 = reroute.o.output.switch.integer(sp_grid_coordinates.o.index_v, sp_grid_coordinates.o.index_u)
        for_each = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.point(geometry, group_id=switch_1).o.instances)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)
        with g.Frame("Clamp"):
            integer_math = (u_v.switch.integer(u_count, v_count) - 2).min(iterations).props(width=121.87)
        with g.Frame("TO REPLACE"):
            reroute_5 = g.Reroute(input=switch).props(width=19.0)
            reroute_6 = g.Reroute(input=realize_instances.o.geometry).props(width=19.0)
            reroute_7 = g.Reroute(input=integer_math).props(width=19.0)
            with g.Frame():
                repeat_zone = g.RepeatZone(reroute_7)
                geometry_3 = repeat_zone.items.geometry(reroute_6, "Geometry")
                value = repeat_zone.items.vector(g.SampleIndex.point.vector(reroute_6, g.Position(), g.Index()).props(width=153.51), "Value")
                old_lower_curve_of_1_order_accurate = OLDLowerCurveOf1OrderAccurate(Value=value.current, **{"Point Count": reroute_5.o.output - repeat_zone.iteration}).props(width=308.19)
                geometry_3.current >> geometry_3.next
                old_lower_curve_of_1_order_accurate >> value.next
                set_position = geometry_3.result >> g.SetPosition(position=value.result)
            delete_geometry = (
                set_position
                >> g.DeleteGeometry.point(selection=g.Index() >= reroute_5.o.output - reroute_7)
            )
            switch_2 = g.Compare.integer.equal(reroute_7, 0).o.result.switch.geometry(delete_geometry, reroute_6)
        with g.Frame("New count"):
            reroute_8 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=integer_math).props(width=19.0)
            switch_3 = reroute_8.o.output.switch.integer(reroute_4, (reroute_4.o.output - reroute_9).props(hide=True))
            switch_4 = reroute_8.o.output.switch.integer((reroute_2.o.output - reroute_9).props(hide=True), reroute_2)
        with g.Frame("Mode which doesn't preserve ends needed"):
            _sp_lower_degree_bezier_segment_minimal_intern = SPLowerDegreeBezierSegmentMinimalIntern(CP=realize_instances, Iterations=integer_math, **{"Fast / Accurate": True}).props(width=312.21)
        switch_2 >> geometry_2.input
        with g.Frame():
            reroute_10 = g.Reroute(input=switch_3).props(width=19.0)
            reroute_11 = g.Reroute(input=switch_4).props(width=19.0)
            sp_switch_u_and_v = SPSwitchUAndV(Enable=reroute, **{"U Count": reroute_11, "V Count": reroute_10}, Index=g.Index())
            (
                (SPGridMesh(**{"U Count": switch_4, "V Count": switch_3}).props(width=198.74) >> g.SetPosition(position=g.SampleIndex.point.vector(geometry_2.output, position, sp_switch_u_and_v.o.index))).props(hide=True)
                >> geometry_1
            )

        reroute_11 >> u_count_1
        reroute_10 >> v_count_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (1687.58, -221.27), "Frame.003", (("A", "Index.002", "Index"), ("B", "Integer Math.005", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (1903.31, -36.16), "Frame.003", (("A", "Reroute.011", "Output"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1902.21, -291.63), "Frame.003", (("Geometry", "Set Position.002", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (406.37, 245.14), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (3117.93, 214.41), None, (("Geometry", "Switch.005", "Output"), )),
            "Frame": ("NodeFrame", (-850.76, -195.85), None, ()),
            "Frame.001": ("NodeFrame", (359.15, 797.86), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -372.74), "Frame.003", ()),
            "Frame.003": ("NodeFrame", (552.18, -152.44), None, ()),
            "Frame.004": ("NodeFrame", (1186.41, 130.27), None, ()),
            "Frame.005": ("NodeFrame", (3429.53, 459.0), None, ()),
            "Group Input": ("NodeGroupInput", (-1151.1, 41.72), None, ()),
            "Group Output": ("NodeGroupOutput", (4341.77, 5.3), None, (("Geometry", "Set Position", "Geometry"), ("U Count", "Reroute.012", "Output"), ("V Count", "Reroute.013", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-332.84, 386.25), None, (("Index", "Index", "Index"), ("U Count", "Reroute.009", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (969.3, -225.65), "Frame.002", (("Point Count", "Integer Math.004", "Value"), ("Value", "Repeat Input.001", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (30.18, -36.26), "Frame.004", (("CP", "Realize Instances", "Geometry"), ("Iterations", "Integer Math.002", "Value"), )),
            "Group.008": ("GeometryNodeGroup", (208.53, -583.39), "Frame.005", (("Enable", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("U Count", "Reroute.012", "Output"), ("V Count", "Reroute.013", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-535.73, 203.85), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (30.31, -719.8), "Frame.005", ()),
            "Index.002": ("GeometryNodeInputIndex", (1499.12, -212.17), "Frame.003", ()),
            "Index.004": ("GeometryNodeInputIndex", (44.04, -293.23), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (123.64, -133.36), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (116.99, -329.02), "Frame.001", (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (416.4, -35.85), "Frame", (("Value", "Integer Math.003", "Value"), ("Value#1", "Group Input", "Iterations"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (200.1, -62.52), "Frame", (("Value", "Switch.004", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (695.67, -30.33), "Frame.002", (("Value", "Reroute.004", "Output"), ("Value#1", "Repeat Input.001", "Iteration"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (1498.86, -279.31), "Frame.003", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Position.002": ("GeometryNodeInputPosition", (30.36, -236.98), "Frame.002", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (582.72, 215.8), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (459.04, -97.54), "Frame.002", (("Geometry", "Reroute.008", "Output"), ("Iterations", "Reroute.011", "Output"), ("Value", "Sample Index.007", "Value"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1454.64, -129.43), "Frame.002", (("Geometry", "Repeat Input.001", "Geometry"), ("Value", "Group.003", "Value"), )),
            "Reroute": ("NodeReroute", (35.21, -367.26), "Frame.001", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.001": ("NodeReroute", (116.93, 542.1), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.002": ("NodeReroute", (126.51, 522.01), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.003": ("NodeReroute", (245.97, -75.2), "Frame.001", (("Input", "Reroute.006", "Output"), )),
            "Reroute.004": ("NodeReroute", (648.67, -317.36), "Frame.003", (("Input", "Switch", "Output"), )),
            "Reroute.005": ("NodeReroute", (-452.31, -50.8), None, (("Input", "Group Input", "U|V"), )),
            "Reroute.006": ("NodeReroute", (43.4, -76.43), "Frame.001", (("Input", "Reroute.005", "Output"), )),
            "Reroute.008": ("NodeReroute", (191.09, -55.17), "Frame.003", (("Input", "Realize Instances", "Geometry"), )),
            "Reroute.009": ("NodeReroute", (-467.75, -9.29), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.010": ("NodeReroute", (-460.03, -30.05), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.011": ("NodeReroute", (267.89, -155.43), "Frame.003", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.012": ("NodeReroute", (65.05, -546.18), "Frame.005", (("Input", "Switch.003", "Output"), )),
            "Reroute.013": ("NodeReroute", (46.43, -562.21), "Frame.005", (("Input", "Switch.002", "Output"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (377.97, -30.19), "Frame.005", (("U Count", "Switch.003", "Output"), ("V Count", "Switch.002", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (430.31, -322.03), "Frame.005", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Index", "Group.008", "Index"), ("Value", "Group Input", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (248.49, -114.49), "Frame.002", (("Geometry", "Reroute.008", "Output"), ("Index", "Index.004", "Index"), ("Value", "Position.002", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (668.51, -294.84), "Frame.005", (("Geometry", "SP - Grid Mesh", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1643.85, -98.99), "Frame.002", (("Geometry", "Repeat Output.001", "Geometry"), ("Position", "Repeat Output.001", "Value"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (237.46, 238.46), None, (("Geometry", "Group Input", "Geometry"), ("Group ID", "Switch.001", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (36.29, -91.32), None, (("False", "Reroute.009", "Output"), ("Switch", "Reroute.005", "Output"), ("True", "Reroute.010", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (29.32, 90.74), None, (("False", "Group.001", "Index V"), ("Switch", "Reroute.005", "Output"), ("True", "Group.001", "Index U"), )),
            "Switch.002": ("GeometryNodeSwitch", (310.45, -203.58), "Frame.001", (("False", "Reroute.002", "Output"), ("Switch", "Reroute.003", "Output"), ("True", "Integer Math.001", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (306.47, -35.82), "Frame.001", (("False", "Integer Math", "Value"), ("Switch", "Reroute.003", "Output"), ("True", "Reroute.001", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (30.14, -49.24), "Frame", (("False", "Group Input", "U Count"), ("Switch", "Group Input", "U|V"), ("True", "Group Input", "V Count"), )),
            "Switch.005": ("GeometryNodeSwitch", (2075.68, -355.11), "Frame.003", (("False", "Delete Geometry", "Geometry"), ("Switch", "Compare.003", "Result"), ("True", "Reroute.008", "Output"), )),
        }