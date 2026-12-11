from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLowerOrderAccurate import SPLowerOrderAccurate
from nodebpy_lib.SPLowerOrderFast import SPLowerOrderFast


class SPLowerDegreeBezierSegment(CustomGeometryGroup):
    _name = "SP - Lower Degree Bezier Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_lower_degree_bezier_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        iterations = tree.inputs.integer("Iterations", 0, structure_type="SINGLE", force_non_field=True)
        wire_segment_count = tree.inputs.integer("Wire Segment Count", 0, structure_type="SINGLE", force_non_field=True)
        method = tree.inputs.menu("Method", "Fast", optional_label=True)
        output = tree.outputs.geometry("Output")

        domain_size = g.DomainSize(cp).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        index = g.Index()
        compare = g.Compare.integer.equal(index, 0)
        integer_math = iterations.min(domain_size.o.point_count - 2)
        compare_1 = g.Compare.integer.equal(index, (integer_math - (integer_math + 1).props(hide=True)).props(hide=True)).props(hide=True)
        boolean_math = (compare.o.result | compare_1).props(hide=True)
        reroute = g.Reroute(input=cp).props(width=19.0)
        reroute_1 = g.Reroute(input=integer_math).props(width=19.0)
        sp_lower_order_accurate = SPLowerOrderAccurate(Geometry=reroute, Iterations=reroute_1, **{"Point Count": domain_size.o.point_count}).props(width=281.87)
        sample_index = g.SampleIndex.point.vector(reroute, g.Position(), compare.o.result.switch.integer((domain_size.o.point_count - 1).props(hide=True)))
        set_position = g.SetPosition(geometry=sp_lower_order_accurate, selection=boolean_math, position=sample_index).props(hide_inputs=["Offset"])
        set_position_1 = (SPLowerOrderFast(Geometry=reroute, Iterations=reroute_1, **{"Point Count": domain_size.o.point_count}).props(width=287.36) >> g.SetPosition(selection=boolean_math, position=sample_index)).props(hide_inputs=["Offset"])
        switch = (wire_segment_count > 1).props(hide=True).switch.geometry(sp_lower_order_accurate, set_position).props(hide=True)
        (
            g.MenuSwitch.boolean(method, {"Accurate": False, "Fast": True}).o.output.switch.geometry(switch, set_position_1)
            >> output
        )
        viewer = g.Viewer()
        viewer.items.geometry(name="Geometry")
        viewer.items.float(name="Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (892.9, -1487.04), None, (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Compare.003": ("FunctionNodeCompare", (1477.32, -1069.82), None, (("A", "Group Input", "Wire Segment Count"), )),
            "Compare.004": ("FunctionNodeCompare", (567.25, -1423.96), None, (("A", "Index.001", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (568.14, -1592.89), None, (("A", "Index.001", "Index"), ("B", "Integer Math.004", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-270.96, -1506.18), None, (("Geometry", "Group Input", "CP"), )),
            "Group Input": ("NodeGroupInput", (-569.2, -824.18), None, ()),
            "Group Output": ("NodeGroupOutput", (2058.72, -978.15), None, (("Output", "Switch.003", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (487.86, -1204.77), None, (("Geometry", "Reroute.007", "Output"), ("Iterations", "Reroute.008", "Output"), ("Point Count", "Domain Size", "Point Count"), )),
            "Group.005": ("GeometryNodeGroup", (498.98, -1015.99), None, (("Geometry", "Reroute.007", "Output"), ("Iterations", "Reroute.008", "Output"), ("Point Count", "Domain Size", "Point Count"), )),
            "Index.001": ("GeometryNodeInputIndex", (380.23, -1480.37), None, ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (137.97, -1353.67), None, (("Value", "Group Input", "Iterations"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (131.54, -1485.84), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (375.61, -1605.69), None, (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (376.86, -1643.82), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (588.88, -1883.46), None, (("Value", "Domain Size", "Point Count"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (1490.22, -866.17), None, (("Menu", "Group Input", "Method"), )),
            "Position.002": ("GeometryNodeInputPosition", (777.73, -1736.77), None, ()),
            "Reroute.007": ("NodeReroute", (422.27, -1195.41), None, (("Input", "Group Input", "CP"), )),
            "Reroute.008": ("NodeReroute", (441.24, -1271.25), None, (("Input", "Integer Math.001", "Value"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (973.43, -1655.09), None, (("Geometry", "Reroute.007", "Output"), ("Index", "Switch.001", "Output"), ("Value", "Position.002", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (1261.49, -1156.01), None, (("Geometry", "Group.005", "Geometry"), ("Position", "Sample Index.005", "Value"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1249.44, -1400.07), None, (("Geometry", "Group.001", "Geometry"), ("Position", "Sample Index.005", "Value"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Switch.001": ("GeometryNodeSwitch", (779.95, -1799.41), None, (("False", "Integer Math.006", "Value"), ("Switch", "Compare.004", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (1728.58, -991.99), None, (("False", "Switch.006", "Output"), ("Switch", "Menu Switch", "Output"), ("True", "Set Position.001", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (1478.58, -1106.54), None, (("False", "Group.005", "Geometry"), ("Switch", "Compare.003", "Result"), ("True", "Set Position", "Geometry"), )),
            "Viewer": ("GeometryNodeViewer", (827.6, -830.15), None, ()),
        }