from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLowerOrderBezierPatchIntern import SPLowerOrderBezierPatchIntern
from nodebpy_lib.SPRaiseDegreeBezierPatchIntern import SPRaiseDegreeBezierPatchIntern


class SPRaiseOrLowerBezierPatchSingleDirection(CustomGeometryGroup):
    _name = "SP - Raise or Lower Bezier Patch Single Direction"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 300, "node_tool_idname": "geometry.sp_raise_or_lower_bezier_patch_single_direction", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        iteration = tree.inputs.integer("Iteration", 0)
        u_v = tree.inputs.boolean("U|V", False)
        output = tree.outputs.geometry("Output")
        u_count_1 = tree.outputs.integer("U Count", min_value=0)
        v_count_1 = tree.outputs.integer("V Count")

        integer_math = abs(iteration).props(width=100.0, hide=True)
        reroute = g.Reroute(input=g.Reroute(input=input).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=u_count).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=v_count).props(width=19.0)
        reroute_3 = g.Reroute(input=u_count).props(width=19.0)
        reroute_4 = g.Reroute(input=g.Reroute(input=v_count).props(width=19.0).o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=iteration).props(width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=input).props(width=19.0)
        sp_raise_degree_bezier_patch_intern = SPRaiseDegreeBezierPatchIntern(Geometry=reroute_6, **{"U Count": reroute_3, "V Count": reroute_2, "U|V": u_v}, Iterations=integer_math).props(width=274.49)
        sp_lower_order_bezier_patch_intern = SPLowerOrderBezierPatchIntern(Geometry=reroute_6, **{"U Count": reroute_3, "V Count": reroute_2, "U|V": u_v}, Iterations=integer_math).props(width=276.5)
        with g.Frame("Raise or Lower"):
            compare = reroute_5 < 0
            switch = compare.switch.geometry(sp_raise_degree_bezier_patch_intern, sp_lower_order_bezier_patch_intern).props(hide=True)
            switch_1 = compare.switch.integer(sp_raise_degree_bezier_patch_intern.o.u_count, sp_lower_order_bezier_patch_intern.o.u_count).props(hide=True)
            switch_2 = compare.switch.integer(sp_raise_degree_bezier_patch_intern.o.v_count, sp_lower_order_bezier_patch_intern.o.v_count).props(hide=True)
        with g.Frame("Skip"):
            compare_1 = g.Compare.integer.equal(reroute_5, 0)
            compare_1.o.result.switch.geometry(switch, reroute).props(hide=True) >> output
            (
                compare_1.o.result.switch.integer(switch_1, reroute_1).props(hide=True)
                >> u_count_1
            )
            (
                compare_1.o.result.switch.integer(switch_2, reroute_4).props(hide=True)
                >> v_count_1
            )
        viewer = g.Viewer()
        viewer.items.geometry(sp_lower_order_bezier_patch_intern.o.geometry, "Geometry")
        viewer.items.integer(sp_lower_order_bezier_patch_intern.o.v_count, "V Count")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (32.36, -36.2), "Frame", (("A", "Reroute.011", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.25, -36.22), "Frame.001", (("A", "Reroute.011", "Output"), )),
            "Frame": ("NodeFrame", (387.0, 150.92), None, ()),
            "Frame.001": ("NodeFrame", (603.53, 149.33), None, ()),
            "Group": ("GeometryNodeGroup", (57.28, 100.72), None, (("Geometry", "Reroute.013", "Output"), ("Iterations", "Integer Math", "Value"), ("U Count", "Reroute.006", "Output"), ("U|V", "Group Input", "U|V"), ("V Count", "Reroute.005", "Output"), )),
            "Group Input": ("NodeGroupInput", (-631.46, -4.74), None, ()),
            "Group Output": ("NodeGroupOutput", (870.5, -98.09), None, (("Output", "Switch.004", "Output"), ("U Count", "Switch.005", "Output"), ("V Count", "Switch.006", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (55.28, -182.99), None, (("Geometry", "Reroute.013", "Output"), ("Iterations", "Integer Math", "Value"), ("U Count", "Reroute.006", "Output"), ("U|V", "Group Input", "U|V"), ("V Count", "Reroute.005", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-146.39, -116.45), None, (("Value", "Group Input", "Iteration"), )),
            "Reroute": ("NodeReroute", (24.27, -453.6), None, (("Input", "Group Input", "Input"), )),
            "Reroute.001": ("NodeReroute", (16.8, -470.82), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.002": ("NodeReroute", (404.95, -457.14), None, (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (9.14, -488.45), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.004": ("NodeReroute", (411.35, -473.07), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.005": ("NodeReroute", (-35.98, -72.67), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.006": ("NodeReroute", (-33.81, -44.81), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.007": ("NodeReroute", (416.1, -489.83), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.009": ("NodeReroute", (-298.51, 125.29), None, (("Input", "Group Input", "Iteration"), )),
            "Reroute.011": ("NodeReroute", (352.44, 126.37), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.013": ("NodeReroute", (-8.62, -12.28), None, (("Input", "Group Input", "Input"), )),
            "Switch": ("GeometryNodeSwitch", (30.17, -214.42), "Frame", (("False", "Group", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Group.004", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (30.17, -262.8), "Frame", (("False", "Group", "U Count"), ("Switch", "Compare", "Result"), ("True", "Group.004", "U Count"), )),
            "Switch.002": ("GeometryNodeSwitch", (30.17, -311.18), "Frame", (("False", "Group", "V Count"), ("Switch", "Compare", "Result"), ("True", "Group.004", "V Count"), )),
            "Switch.004": ("GeometryNodeSwitch", (33.46, -210.93), "Frame.001", (("False", "Switch", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Reroute.002", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (33.46, -256.38), "Frame.001", (("False", "Switch.001", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Reroute.004", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (33.46, -301.83), "Frame.001", (("False", "Switch.002", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Reroute.007", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (455.34, -199.19), None, (("Geometry", "Group.004", "Geometry"), ("V Count", "Group.004", "V Count"), )),
        }