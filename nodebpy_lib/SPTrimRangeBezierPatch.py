from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPTrimParallelBezierPatch import SPTrimParallelBezierPatch
from nodebpy_lib.utils.index_utils.SPFlipGridIndex import SPFlipGridIndex


class SPTrimRangeBezierPatch(CustomGeometryGroup):
    _name = "SP - Trim range Bezier Patch"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_trim_range_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.vector("CP", (0.0, 0.0, 0.0), hide_value=True)
        start_parameter = tree.inputs.float("Start Parameter", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        end_parameter = tree.inputs.float("End Parameter", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        cp_1 = tree.outputs.vector("CP")

        with g.Frame("Avoid 0 division"):
            reroute = g.Reroute(input=start_parameter).props(width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_2 = g.Reroute(input=end_parameter).props(width=19.0)
            with g.Frame("Switch if t2 is closer to 1 than t1"):
                compare = (abs((reroute_2.o.output - 1.0).props(hide=True)).props(hide=True) > abs((reroute.o.output - 1.0).props(hide=True)).props(hide=True)).props(width=100.0, hide=True)
            reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_4 = g.Reroute(input=compare).props(width=19.0)
            switch = reroute_4.o.output.switch.float(reroute_3, reroute_1)
            switch_1 = reroute_4.o.output.switch.float(reroute_1, reroute_3)
        reroute_5 = g.Reroute(input=u_count).props(width=19.0)
        reroute_6 = g.Reroute(input=v_count).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=u_count).props(width=19.0).o.output).props(width=19.0)
        sp_flip_grid_index = SPFlipGridIndex(Enable=(~g.Reroute(input=reroute_4.o.output).props(width=19.0).o.output).props(hide=True), **{"U Count": g.Reroute(input=reroute_7.o.output).props(width=19.0)})
        with g.Frame("b-a / 1-a"):
            reroute_8 = g.Reroute(input=switch_1).props(label="a", width=19.0)
            math_1 = (g.Reroute(input=switch).props(label="b", width=19.0).o.output - reroute_8).props(hide=True)
            math_2 = (math_1 / (1.0 - reroute_8).props(hide=True)).props(hide=True)
        sp_trim_parallel_bezier_patch = SPTrimParallelBezierPatch(CP=cp, **{"U Count": reroute_5, "V Count": reroute_6}, Factor=switch_1).props(width=250.98)
        sp_trim_parallel_bezier_patch_1 = SPTrimParallelBezierPatch(CP=sp_trim_parallel_bezier_patch.o.cp.point.at(SPFlipGridIndex(**{"U Count": reroute_7})), **{"U Count": g.Reroute(input=reroute_5.o.output).props(width=19.0), "V Count": g.Reroute(input=reroute_6.o.output).props(width=19.0)}, Factor=(1.0 - math_2).props(hide=True)).props(width=249.11)
        sp_trim_parallel_bezier_patch_1.o.cp.point.at(sp_flip_grid_index) >> cp_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (677.26, -386.17), None, (("Boolean", "Reroute.015", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (370.44, -66.09), "Frame.002", (("A", "Math.005", "Value"), ("B", "Math.006", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (558.38, -174.49), None, (("Index", "SP - Flip Grid index.001", "Flipped index"), ("Value", "Group.002", "CP"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1074.97, -165.74), None, (("Index", "SP - Flip Grid index.002", "Flipped index"), ("Value", "Group.003", "CP"), )),
            "Frame": ("NodeFrame", (81.45, 99.65), None, ()),
            "Frame.001": ("NodeFrame", (-1038.28, 163.09), None, ()),
            "Frame.002": ("NodeFrame", (92.75, -42.56), "Frame.001", ()),
            "Group Input": ("NodeGroupInput", (-1424.79, -226.05), None, ()),
            "Group Output": ("NodeGroupOutput", (1302.46, -203.63), None, (("CP", "Evaluate at Index.001", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (219.77, -149.42), None, (("CP", "Group Input", "CP"), ("Factor", "Switch.002", "Output"), ("U Count", "Reroute.009", "Output"), ("V Count", "Reroute.010", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (762.25, -149.42), None, (("CP", "Evaluate at Index", "Value"), ("Factor", "Math.001", "Value"), ("U Count", "Reroute.014", "Output"), ("V Count", "Reroute.013", "Output"), )),
            "Math": ("ShaderNodeMath", (33.58, -40.14), "Frame.002", (("Value", "Reroute.005", "Output"), )),
            "Math.001": ("ShaderNodeMath", (557.05, 19.01), None, (("Value#1", "Math.008", "Value"), )),
            "Math.002": ("ShaderNodeMath", (30.2, -76.5), "Frame.002", (("Value", "Reroute.007", "Output"), )),
            "Math.005": ("ShaderNodeMath", (188.44, -79.61), "Frame.002", (("Value", "Math.002", "Value"), )),
            "Math.006": ("ShaderNodeMath", (188.44, -42.14), "Frame.002", (("Value", "Math", "Value"), )),
            "Math.008": ("ShaderNodeMath", (278.23, -65.64), "Frame", (("Value", "Math.010", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.009": ("ShaderNodeMath", (111.87, -88.0), "Frame", (("Value#1", "Reroute.003", "Output"), )),
            "Math.010": ("ShaderNodeMath", (113.51, -48.99), "Frame", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Reroute": ("NodeReroute", (626.93, -218.05), "Frame.001", (("Input", "Reroute.007", "Output"), )),
            "Reroute.001": ("NodeReroute", (579.35, -203.35), "Frame.001", (("Input", "Reroute.005", "Output"), )),
            "Reroute.002": ("NodeReroute", (648.05, -122.38), "Frame.001", (("Input", "Compare.001", "Result"), )),
            "Reroute.003": ("NodeReroute", (43.08, -41.06), "Frame", (("Input", "Switch.002", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -117.1), "Frame", (("Input", "Switch.001", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -199.21), "Frame.001", (("Input", "Group Input", "Start Parameter"), )),
            "Reroute.007": ("NodeReroute", (45.45, -219.34), "Frame.001", (("Input", "Group Input", "End Parameter"), )),
            "Reroute.009": ("NodeReroute", (139.22, -340.78), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.010": ("NodeReroute", (140.35, -360.93), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.011": ("NodeReroute", (298.17, -577.17), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.012": ("NodeReroute", (-250.63, -579.33), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.013": ("NodeReroute", (701.39, -361.41), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.014": ("NodeReroute", (697.42, -341.53), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.015": ("NodeReroute", (-373.98, -393.27), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.016": ("NodeReroute", (788.48, -581.4), None, (("Input", "Reroute.011", "Output"), )),
            "SP - Flip Grid index.001": ("GeometryNodeGroup", (341.0, -418.68), None, (("U Count", "Reroute.011", "Output"), )),
            "SP - Flip Grid index.002": ("GeometryNodeGroup", (848.86, -420.18), None, (("Enable", "Boolean Math.001", "Boolean"), ("U Count", "Reroute.016", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (717.13, -189.91), "Frame.001", (("False", "Reroute", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Reroute.001", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (716.2, -36.19), "Frame.001", (("False", "Reroute.001", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Reroute", "Output"), )),
        }