from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.utils.SPTrimParallelBezierPatch import SPTrimParallelBezierPatch
from nodebpy_lib.utils.index_utils.SPFlipGridIndex import SPFlipGridIndex
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPBezierPatchIsoparametric(CustomGeometryGroup):
    _name = "SP - Bezier Patch Isoparametric"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        direction_u_v = tree.inputs.boolean("Direction U/V", False, structure_type="SINGLE", force_non_field=True)
        parameter = tree.inputs.float("Parameter", 0.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        output = tree.outputs.geometry("Output")

        with g.Frame():
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": u_count}).props(width=160.0)
            switch = g.Reroute(input=direction_u_v).props(width=19.0).o.output.switch.integer(sp_grid_coordinates.o.index_u, sp_grid_coordinates.o.index_v)
            compare = g.Compare.integer.equal(switch, 0)
        reroute = g.Reroute(input=u_count).props(width=19.0)
        reroute_1 = g.Reroute(input=v_count).props(width=19.0)
        reroute_2 = g.Reroute(input=input).props(width=19.0)
        reroute_3 = g.Reroute(input=parameter).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute_2, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
        with g.Frame():
            sp_rotate_grid_index = SPRotateGridIndex(**{"Side offset": 1, "U Count": reroute_1, "V Count": reroute}).props(width=150.19)
            sp_rotate_grid_index_1 = SPRotateGridIndex(**{"Side offset": 3, "U Count": sp_rotate_grid_index.o.u_count, "V Count": sp_rotate_grid_index.o.v_count}).props(width=150.19)
            sp_trim_parallel_bezier_patch = SPTrimParallelBezierPatch(CP=sample_index.o.value.point.at(sp_rotate_grid_index.o.index).props(hide=True), **{"U Count": sp_rotate_grid_index.o.v_count, "V Count": sp_rotate_grid_index.o.u_count}, Factor=reroute_3).props(width=250.98)
            evaluate_at_index = sp_trim_parallel_bezier_patch.o.cp.point.at(sp_rotate_grid_index_1.o.index).props(hide=True)
        with g.Frame():
            reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
            evaluate_at_index_1 = sample_index.o.value.point.at(SPFlipGridIndex(**{"U Count": reroute_4})).props(hide=True)
            sp_trim_parallel_bezier_patch_1 = SPTrimParallelBezierPatch(CP=evaluate_at_index_1, **{"U Count": reroute, "V Count": reroute_1}, Factor=reroute_3).props(width=250.98)
            evaluate_at_index_2 = sp_trim_parallel_bezier_patch_1.o.cp.point.at(SPFlipGridIndex(**{"U Count": g.Reroute(input=reroute_4.o.output).props(width=19.0)})).props(hide=True)
        (
            g.SetPosition(geometry=reroute_2, selection=compare, position=direction_u_v.switch.vector(evaluate_at_index_2, evaluate_at_index))
            >> g.SeparateGeometry.point(selection=compare)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (894.77, -30.36), "Frame.002", (("A", "Switch.002", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (276.35, -111.88), "Frame.001", (("Index", "Group.001", "Index"), ("Value", "Sample Index.001", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (949.2, -85.83), "Frame.001", (("Index", "Group.008", "Index"), ("Value", "Group.006", "CP"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (305.91, -97.07), "Frame", (("Index", "SP - Flip Grid index.001", "Flipped index"), ("Value", "Sample Index.001", "Value"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (859.18, -108.34), "Frame", (("Index", "SP - Flip Grid index.002", "Flipped index"), ("Value", "Group.002", "CP"), )),
            "Frame": ("NodeFrame", (-317.55, 376.41), None, ()),
            "Frame.001": ("NodeFrame", (-418.24, -117.65), None, ()),
            "Frame.002": ("NodeFrame", (-323.98, -749.12), None, ()),
            "Group Input": ("NodeGroupInput", (-1347.79, 15.27), None, ()),
            "Group Output": ("NodeGroupOutput", (1739.94, 125.71), None, (("Output", "Separate Geometry", "Selection"), )),
            "Group.001": ("GeometryNodeGroup", (30.07, -205.69), "Frame.001", (("U Count", "Reroute.001", "Output"), ("V Count", "Reroute", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (513.06, -29.93), "Frame", (("CP", "Evaluate at Index.002", "Value"), ("Factor", "Reroute.007", "Output"), ("U Count", "Reroute", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (461.79, -115.12), "Frame.002", (("U Count", "Group Input", "U Count"), )),
            "Group.006": ("GeometryNodeGroup", (525.5, -50.21), "Frame.001", (("CP", "Evaluate at Index", "Value"), ("Factor", "Reroute.007", "Output"), ("U Count", "Group.001", "V Count"), ("V Count", "Group.001", "U Count"), )),
            "Group.008": ("GeometryNodeGroup", (618.31, -245.11), "Frame.001", (("U Count", "Group.001", "U Count"), ("V Count", "Group.001", "V Count"), )),
            "Index": ("GeometryNodeInputIndex", (-790.99, 53.65), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (-788.03, 91.64), None, ()),
            "Reroute": ("NodeReroute", (-618.14, -154.33), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.001": ("NodeReroute", (-618.14, -173.36), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.002": ("NodeReroute", (35.21, -49.18), "Frame.002", (("Input", "Group Input", "Direction U/V"), )),
            "Reroute.005": ("NodeReroute", (-688.74, 398.25), None, (("Input", "Group Input", "Input"), )),
            "Reroute.007": ("NodeReroute", (-618.14, -195.51), None, (("Input", "Group Input", "Parameter"), )),
            "Reroute.011": ("NodeReroute", (35.21, -376.12), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.016": ("NodeReroute", (549.7, -380.36), "Frame", (("Input", "Reroute.011", "Output"), )),
            "SP - Flip Grid index.001": ("GeometryNodeGroup", (78.03, -217.64), "Frame", (("U Count", "Reroute.011", "Output"), )),
            "SP - Flip Grid index.002": ("GeometryNodeGroup", (610.08, -219.14), "Frame", (("U Count", "Reroute.016", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-590.64, 108.91), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index", "Index"), ("Value", "Position.001", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1516.23, 78.35), None, (("Geometry", "Set Position", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (1106.47, 430.24), None, (("Geometry", "Reroute.005", "Output"), ("Position", "Switch.008", "Output"), ("Selection", "Compare", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (703.25, -46.88), "Frame.002", (("False", "Group.005", "Index U"), ("Switch", "Reroute.002", "Output"), ("True", "Group.005", "Index V"), )),
            "Switch.008": ("GeometryNodeSwitch", (879.91, 14.49), None, (("False", "Evaluate at Index.003", "Value"), ("Switch", "Group Input", "Direction U/V"), ("True", "Evaluate at Index.001", "Value"), )),
        }