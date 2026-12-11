from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRaiseDegreeBezierPatchIntern import SPRaiseDegreeBezierPatchIntern
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.SPSmoothShadingPassThrough import SPSmoothShadingPassThrough
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPConnectPatchToBezierCurveIntern(CustomGeometryGroup):
    _name = "SP - Connect Patch to Bezier Curve [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 270, "node_tool_idname": "geometry.sp_bezier_patch_continuities_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        self = tree.inputs.geometry("Self")
        target_geom_info = tree.inputs.bundle("Target Geom Info")
        self_side = tree.inputs.integer("Self Side", 0, min_value=-3, max_value=3, structure_type="SINGLE", force_non_field=True)
        invert = tree.inputs.boolean("Invert", True, structure_type="SINGLE", force_non_field=True)
        portion_end_1 = tree.inputs.float("Portion end 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_end_2 = tree.inputs.float("Portion end 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        self_1 = tree.outputs.geometry("Self")

        boolean_math = g.BooleanMath.l_or(self_side % 2).props(label="To convert", width=100.0)
        reroute = g.Reroute(input=self).props(width=19.0)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute}).props(width=254.48)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(target_geom_info)
        grid = separate_bundle.items.geometry("Grid", structure_type="")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        switch = boolean_math.o.boolean.switch.integer(sp_retrieve_grid_size.o.u_count, sp_retrieve_grid_size.o.v_count).props(hide=True)
        reroute_2 = g.Reroute(input=switch).props(label="Seem direction", width=19.0)
        with g.Frame("Match Degree"):
            reroute_3 = g.Reroute(input=boolean_math.o.boolean).props(width=19.0)
            with g.Frame("Seem direction count adapt"):
                integer_math = reroute_2.o.output - u_count.output
                integer_math_1 = abs(integer_math.min(0)).props(width=100.0, hide=True)
                integer_math_2 = integer_math.max(0)
            sp_raise_degree_bezier_patch_intern = SPRaiseDegreeBezierPatchIntern(Geometry=reroute_1, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "U|V": reroute_3}, Iterations=integer_math_1).props(width=142.65)
            sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=grid.output, Iterations=integer_math_2).props(width=240.0)
            sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=sp_raise_degree_bezier_segment, **{"End 1": g.Reroute(input=portion_end_2).props(width=19.0), "End 2": g.Reroute(input=portion_end_1).props(width=19.0)}).props(width=304.58)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": sp_raise_degree_bezier_patch_intern.o.u_count})
        with g.Frame():
            sp_rotate_grid_index = SPRotateGridIndex(**{"Side offset": self_side, "U Count": sp_raise_degree_bezier_patch_intern.o.u_count, "V Count": sp_raise_degree_bezier_patch_intern.o.v_count}).props(width=259.7)
            sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": sp_rotate_grid_index.o.u_count}, Index=sp_rotate_grid_index.o.index)
        switch_1 = reroute_3.o.output.switch.integer(sp_grid_coordinates.o.index_u, sp_grid_coordinates.o.index_v)
        reroute_4 = g.Reroute(input=switch_1).props(width=19.0)
        integer_math_3 = ((reroute_2.o.output.max(u_count.output).props(hide=True) - 1).props(hide=True) - reroute_4).props(hide=True)
        switch_2 = g.Reroute(input=invert).props(width=19.0).o.output.switch.integer(reroute_4, integer_math_3)
        sample_index = (sp_trim_range_bezier_segment_intern >> g.SampleIndex.point.vector(value=g.Position(), index=switch_2)).props(hide=True)
        (
            (SPSmoothShadingPassThrough(New=sp_raise_degree_bezier_patch_intern, Reference=reroute_1) >> g.SetPosition(selection=g.Compare.integer.equal(sp_grid_coordinates_1.o.index_v, 0).props(hide=True), position=sample_index)).props(hide_inputs=["Offset"])
            >> self_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(grid.output, "Grid")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-5307.99, 275.51), None, (("Boolean", "Integer Math.016", "Value"), )),
            "Compare.011": ("FunctionNodeCompare", (-2592.22, 178.54), None, (("A", "Group.018", "Index V"), )),
            "Frame.002": ("NodeFrame", (30.18, -171.53), "Frame.013", ()),
            "Frame.007": ("NodeFrame", (-3598.94, 254.12), None, ()),
            "Frame.013": ("NodeFrame", (-4834.06, 498.21), None, ()),
            "Group": ("GeometryNodeGroup", (-5464.47, 419.59), None, (("Mesh Grid", "Reroute.008", "Output"), )),
            "Group Input": ("NodeGroupInput", (-5743.99, 19.12), None, ()),
            "Group Output": ("NodeGroupOutput", (-2202.23, 181.29), None, (("Self", "Set Position.001", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (726.13, -36.26), "Frame.013", (("Geometry", "Reroute.002", "Output"), ("Iterations", "Integer Math.008", "Value"), ("U Count", "Group", "U Count"), ("U|V", "Reroute.004", "Output"), ("V Count", "Group", "V Count"), )),
            "Group.007": ("GeometryNodeGroup", (446.79, -537.46), "Frame.013", (("Geometry", "Separate Bundle.001", "Grid"), ("Iterations", "Integer Math.009", "Value"), )),
            "Group.009": ("GeometryNodeGroup", (734.11, -578.03), "Frame.013", (("End 1", "Reroute.006", "Output"), ("End 2", "Reroute.005", "Output"), ("Geometry", "Group.007", "Geometry"), )),
            "Group.018": ("GeometryNodeGroup", (359.02, -30.29), "Frame.007", (("Index", "Group.032", "Index"), ("U Count", "Group.032", "U Count"), )),
            "Group.019": ("GeometryNodeGroup", (-3612.26, -184.67), None, (("U Count", "Group.005", "U Count"), )),
            "Group.032": ("GeometryNodeGroup", (30.22, -59.9), "Frame.007", (("Side offset", "Group Input", "Self Side"), ("U Count", "Group.005", "U Count"), ("V Count", "Group.005", "V Count"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-3007.42, -421.13), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-4872.75, -428.24), None, (("Value", "Integer Math.010", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (30.24, -121.38), "Frame.002", (("Value", "Reroute", "Output"), ("Value#1", "Separate Bundle.001", "U Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (199.84, -36.2), "Frame.002", (("Value", "Integer Math.006", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (362.64, -61.67), "Frame.002", (("Value", "Integer Math.007", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (199.69, -182.36), "Frame.002", (("Value", "Integer Math.006", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (-4872.19, -391.0), None, (("Value", "Reroute", "Output"), ("Value#1", "Separate Bundle.001", "U Count"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (-5463.51, 279.74), None, (("Value", "Group Input", "Self Side"), )),
            "Position": ("GeometryNodeInputPosition", (-2842.85, -211.07), None, ()),
            "Reroute": ("NodeReroute", (-4954.38, 286.0), None, (("Input", "Switch.011", "Output"), )),
            "Reroute.001": ("NodeReroute", (-3032.53, -372.9), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.002": ("NodeReroute", (-4226.77, 523.29), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.003": ("NodeReroute", (-4842.35, -302.29), None, (("Input", "Group Input", "Invert"), )),
            "Reroute.004": ("NodeReroute", (668.9, -231.85), "Frame.013", (("Input", "Boolean Math.002", "Boolean"), )),
            "Reroute.005": ("NodeReroute", (407.17, -703.43), "Frame.013", (("Input", "Group Input", "Portion end 1"), )),
            "Reroute.006": ("NodeReroute", (411.46, -725.42), "Frame.013", (("Input", "Group Input", "Portion end 2"), )),
            "Reroute.008": ("NodeReroute", (-5518.84, 523.29), None, (("Input", "Group Input", "Self"), )),
            "SP - Smooth Shading Pass Through": ("GeometryNodeGroup", (-3464.52, 466.52), None, (("New", "Group.005", "Geometry"), ("Reference", "Reroute.002", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (-2609.83, -100.61), None, (("Geometry", "Group.009", "Geometry"), ("Index", "Switch", "Output"), ("Value", "Position", "Position"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-5363.85, 89.21), None, (("Bundle", "Group Input", "Target Geom Info"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (-2389.26, 220.43), None, (("Geometry", "SP - Smooth Shading Pass Through", "New"), ("Position", "Sample Index.007", "Value"), ("Selection", "Compare.011", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (-2844.18, -271.87), None, (("False", "Reroute.001", "Output"), ("Switch", "Reroute.003", "Output"), ("True", "Integer Math", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (-3412.6, -137.18), None, (("False", "Group.019", "Index U"), ("Switch", "Reroute.004", "Output"), ("True", "Group.019", "Index V"), )),
            "Switch.011": ("GeometryNodeSwitch", (-5149.49, 294.55), None, (("False", "Group", "U Count"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Group", "V Count"), )),
            "Viewer": ("GeometryNodeViewer", (-5159.52, 206.74), None, (("Grid", "Separate Bundle.001", "Grid"), )),
        }