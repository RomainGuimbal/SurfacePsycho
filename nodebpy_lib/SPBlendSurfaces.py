from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBlendSurfaceIntern import SPBlendSurfaceIntern
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPSecondTargetFromMirror import SPSecondTargetFromMirror
from nodebpy_lib.utils.SPAutoSelectSegment import SPAutoSelectSegment


class SPBlendSurfaces(CustomGeometryGroup):
    _name = "SP - Blend Surfaces"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_blend_surfaces", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_1 = tree.inputs.object("Target 1", optional_label=True)
        target_2 = tree.inputs.object("Target 2", optional_label=True)
        auto = tree.inputs.boolean("Auto", False, structure_type="SINGLE", force_non_field=True)
        segment_1 = tree.inputs.integer("Segment 1", 0, min_value=0, max_value=100)
        segment_2 = tree.inputs.integer("Segment 2", 2, min_value=0, max_value=100)
        continuity_1 = tree.inputs.menu("Continuity 1", "G3", description="Level of continuity", expanded=True, optional_label=True)
        continuity_2 = tree.inputs.menu("Continuity 2", "G3", description="Level of continuity", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        tension_1 = tree.inputs.float("Tension 1", 1.0, min_value=0.0, max_value=10.0, subtype="FACTOR")
        tension_2 = tree.inputs.float("Tension 2", 1.0, min_value=0.0, max_value=10.0, subtype="FACTOR")
        invert = tree.inputs.boolean("Invert", False)
        with tree.inputs.panel("Advanced", default_closed=True):
            n_2nd_target_from_symmetry = tree.inputs.boolean("2nd Target From Symmetry", False, description="Use Mirror of 1st Target As 2nd Traget")
            mirror_axis = tree.inputs.menu("Mirror Axis", "X", expanded=True, optional_label=True)
            mirror_object = tree.inputs.object("Mirror Object", description="Optional", optional_label=True)
            portion_1 = tree.inputs.vector("Portion 1", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
            portion_2 = tree.inputs.vector("Portion 2", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
            prolongate_if_straight = tree.inputs.boolean("Prolongate if Straight", False)
            offset_parallel_1 = tree.inputs.float("Offset parallel 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
            offset_parallel_2 = tree.inputs.float("Offset parallel 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
            bias_angle = tree.inputs.float("Bias Angle", 0.0, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
            ignore_target_trim_contour_1 = tree.inputs.boolean("Ignore Target Trim Contour 1", False, structure_type="SINGLE", force_non_field=True)
            ignore_target_trim_contour_2 = tree.inputs.boolean("Ignore Target Trim Contour 2", False, structure_type="SINGLE", force_non_field=True)
            debug_tension_1 = tree.inputs.float("Debug Tension 1", 0.4)
            debug_tension_2 = tree.inputs.float("Debug Tension 2", 0.4)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_second_target_from_mirror = SPSecondTargetFromMirror(Object=target_1, Axis=mirror_axis, **{"Mirror Object": mirror_object}).props(width=269.17)
        with g.Frame():
            menu_switch = g.MenuSwitch.integer(continuity_1, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4}).props(hide=True)
            menu_switch_1 = g.MenuSwitch.integer(continuity_2, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4}).props(hide=True)
            reroute = g.Reroute(input=menu_switch.o.output).props(width=19.0)
            reroute_1 = g.Reroute(input=menu_switch_1.o.output).props(width=19.0)
            reroute_2 = g.Reroute(input=menu_switch_1.o.g0.switch.float(tension_2).props(hide=True)).props(width=19.0)
            reroute_3 = g.Reroute(input=menu_switch.o.g0.switch.float(tension_1).props(hide=True)).props(width=19.0)
        object_info = g.ObjectInfo(object=target_1, transform_space="RELATIVE")
        object_info_1 = g.ObjectInfo(object=target_2, transform_space="RELATIVE")
        with g.Frame("Auto"):
            reroute_4 = g.Reroute(input=auto).props(width=19.0)
            sp_auto_select_segment = SPAutoSelectSegment(Auto=reroute_4, **{"Manual Index": segment_1, "Target Geometry": object_info.o.geometry})
            switch = n_2nd_target_from_symmetry.switch.geometry(object_info_1.o.geometry, sp_second_target_from_mirror).props(hide=True)
            sp_auto_select_segment_1 = SPAutoSelectSegment(Auto=reroute_4, **{"Manual Index": segment_2, "Target Geometry": switch})
            join_strings = g.JoinStrings((g.String("Side 1 has index"), sp_auto_select_segment.o.segment_index.to_string().props(hide=True)), delimiter=" ")
            join_strings_1 = g.JoinStrings((g.String("Side 2 has index"), sp_auto_select_segment_1.o.segment_index.to_string().props(hide=True)), delimiter=" ")
            _warning = g.Warning.info(reroute_4, join_strings_1)
            _warning_1 = g.Warning.info(reroute_4, join_strings)
        reroute_5 = g.Reroute(input=geometry).props(width=19.0)
        reroute_6 = g.Reroute(input=object_info_1.o.scale).props(width=19.0)
        with g.Frame("Skip if no target"):
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), epsilon=0.00001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
            compare_1 = g.Compare(a=reroute_6, b=(0.0, 0.0, 0.0), epsilon=0.00001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
            boolean_math = compare.o.result & compare_1
        reroute_7 = g.Reroute(input=sp_auto_select_segment.o.segment_index).props(width=19.0)
        with g.Frame():
            reroute_8 = g.Reroute(input=n_2nd_target_from_symmetry).props(width=19.0)
            switch_1 = reroute_8.o.output.switch.boolean(invert, True)
            switch_2 = reroute_8.o.output.switch.geometry(object_info_1.o.geometry, sp_second_target_from_mirror)
            switch_3 = reroute_8.o.output.switch.integer(sp_auto_select_segment_1.o.segment_index, reroute_7)
            switch_4 = reroute_8.o.output.switch.matrix(object_info_1.o.transform, sp_second_target_from_mirror.o.transform)
            reroute_9 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            switch_5 = reroute_8.o.output.switch.float(g.Reroute(input=reroute_2.o.output).props(width=19.0), reroute_9)
        separate_geometry = g.SeparateGeometry.point(reroute_5, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        set_shade_smooth = (
            SPBlendSurfaceIntern(Transform=object_info.o.transform, Geometry=object_info.o.geometry, **{"Segment Index": reroute_7, "Portion 1": portion_1, "Portion 2": portion_2, "Prolongate if Straight": prolongate_if_straight, "Offset parallel 1": offset_parallel_1, "Offset parallel 2": offset_parallel_2, "Bias Angle": bias_angle, "Ignore Target Trim Contour 1": ignore_target_trim_contour_1, "Ignore Target Trim Contour 2": ignore_target_trim_contour_2, "Debug Tension 1": debug_tension_1, "Debug Tension 2": debug_tension_2}, _named_links=[("Output", reroute_9), ("Output", switch_1), ("Output", switch_4), ("Output", switch_2), ("Output", g.Reroute(input=switch_3).props(width=19.0)), ("Output", switch_5), ("Output", g.Reroute(input=reroute.o.output).props(width=19.0)), ("Output", g.Reroute(input=reroute_1.o.output).props(width=19.0))]).props(width=200.0)
            >> g.SetShadeSmooth.face()
        )
        (
            SPPassTrough(Geom=g.JoinGeometry((set_shade_smooth, separate_geometry.o.selection)), All=reroute_5, **{"Skip Condition": boolean_math}).props(width=236.83)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (293.32, -145.67), "Frame.004", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (36.28, -36.26), "Frame.004", (("A", "Object Info.004", "Scale"), )),
            "Compare.001": ("FunctionNodeCompare", (29.92, -298.08), "Frame.004", (("A", "Reroute.012", "Output"), )),
            "Frame": ("NodeFrame", (-987.35, -507.65), None, ()),
            "Frame.001": ("NodeFrame", (5.96, -146.65), None, ()),
            "Frame.002": ("NodeFrame", (-334.06, 1342.62), None, ()),
            "Frame.004": ("NodeFrame", (836.47, 956.15), None, ()),
            "Group": ("GeometryNodeGroup", (-820.77, -14.11), None, (("Axis", "Group Input", "Mirror Axis"), ("Mirror Object", "Group Input", "Mirror Object"), ("Object", "Group Input", "Target 1"), )),
            "Group Input": ("NodeGroupInput", (-1237.43, 32.61), None, ()),
            "Group Output": ("NodeGroupOutput", (2905.23, 123.88), None, (("Geometry", "Group.028", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (949.89, -57.72), None, (("Bias Angle", "Group Input.001", "Bias Angle"), ("Debug Tension 1", "Group Input.001", "Debug Tension 1"), ("Debug Tension 2", "Group Input.001", "Debug Tension 2"), ("Geometry", "Object Info.004", "Geometry"), ("Ignore Target Trim Contour 1", "Group Input.001", "Ignore Target Trim Contour 1"), ("Ignore Target Trim Contour 2", "Group Input.001", "Ignore Target Trim Contour 2"), ("Offset parallel 1", "Group Input.001", "Offset parallel 1"), ("Offset parallel 2", "Group Input.001", "Offset parallel 2"), ("Output", "Reroute.009", "Output"), ("Output#1", "Switch", "Output"), ("Output#2", "Switch.005", "Output"), ("Output#3", "Switch.002", "Output"), ("Output#4", "Reroute.010", "Output"), ("Output#5", "Switch.003", "Output"), ("Output#6", "Reroute.013", "Output"), ("Output#7", "Reroute.014", "Output"), ("Portion 1", "Group Input.001", "Portion 1"), ("Portion 2", "Group Input.001", "Portion 2"), ("Prolongate if Straight", "Group Input.001", "Prolongate if Straight"), ("Segment Index", "Reroute.004", "Output"), ("Transform", "Object Info.004", "Transform"), )),
            "Group.028": ("GeometryNodeGroup", (2605.98, 147.07), None, (("All", "Reroute.006", "Output"), ("Geom", "Join Geometry", "Geometry"), ("Skip Condition", "Boolean Math", "Boolean"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2335.94, 126.09), None, (("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Set Shade Smooth", "Mesh"), )),
            "Join Strings": ("GeometryNodeStringJoin", (586.33, -283.94), "Frame.002", (("Strings", "String", "String"), ("Strings", "Value to String.001", "String"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (580.28, -168.86), "Frame.002", (("Strings", "String.001", "String"), ("Strings", "Value to String", "String"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (30.08, -59.61), "Frame", (("Menu", "Group Input.002", "Continuity 1"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (30.16, -142.14), "Frame", (("Menu", "Group Input.002", "Continuity 2"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (1821.11, 188.03), None, ()),
            "Object Info.004": ("GeometryNodeObjectInfo", (-928.01, 599.29), None, (("Object", "Group Input.003", "Target 1"), )),
            "Object Info.008": ("GeometryNodeObjectInfo", (-926.62, 382.85), None, (("Object", "Group Input.003", "Target 2"), )),
            "Reroute": ("NodeReroute", (85.26, -362.77), "Frame.002", (("Input", "Group Input.003", "Auto"), )),
            "Reroute.001": ("NodeReroute", (407.03, -224.07), "Frame", (("Input", "Switch.007", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.28, -663.98), "Frame.001", (("Input", "Reroute.008", "Output"), )),
            "Reroute.004": ("NodeReroute", (9.1, 162.95), None, (("Input", "SP - Auto Segment Selector", "Segment Index"), )),
            "Reroute.005": ("NodeReroute", (35.21, -580.18), "Frame.001", (("Input", "Group Input", "2nd Target From Symmetry"), )),
            "Reroute.006": ("NodeReroute", (1937.51, 20.52), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.007": ("NodeReroute", (389.16, -59.19), "Frame", (("Input", "Menu Switch", "Output"), )),
            "Reroute.008": ("NodeReroute", (404.75, -261.11), "Frame", (("Input", "Switch.006", "Output"), )),
            "Reroute.009": ("NodeReroute", (36.76, -640.84), "Frame.001", (("Input", "Reroute.001", "Output"), )),
            "Reroute.010": ("NodeReroute", (671.83, -500.55), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.011": ("NodeReroute", (385.29, -88.35), "Frame", (("Input", "Menu Switch.001", "Output"), )),
            "Reroute.012": ("NodeReroute", (593.54, 246.94), None, (("Input", "Object Info.008", "Scale"), )),
            "Reroute.013": ("NodeReroute", (689.71, -530.7), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.014": ("NodeReroute", (699.89, -549.52), None, (("Input", "Reroute.011", "Output"), )),
            "SP - Auto Segment Selector": ("GeometryNodeGroup", (191.32, -231.83), "Frame.002", (("Auto", "Reroute", "Output"), ("Manual Index", "Group Input.003", "Segment 1"), ("Target Geometry", "Object Info.004", "Geometry"), )),
            "SP - Auto Segment Selector.001": ("GeometryNodeGroup", (194.2, -467.91), "Frame.002", (("Auto", "Reroute", "Output"), ("Manual Index", "Group Input.003", "Segment 2"), ("Target Geometry", "Switch.004", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (2047.57, 196.39), None, (("Geometry", "Reroute.006", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (2111.13, -8.32), None, (("Mesh", "Group.001", "Output"), )),
            "String": ("FunctionNodeInputString", (582.05, -96.51), "Frame.002", ()),
            "String.001": ("FunctionNodeInputString", (587.08, -36.02), "Frame.002", ()),
            "Switch": ("GeometryNodeSwitch", (134.92, -487.97), "Frame.001", (("False", "Group Input", "Invert"), ("Switch", "Reroute.005", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (134.92, -332.22), "Frame.001", (("False", "SP - Auto Segment Selector.001", "Segment Index"), ("Switch", "Reroute.005", "Output"), ("True", "Reroute.004", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (138.46, -181.2), "Frame.001", (("False", "Object Info.008", "Geometry"), ("Switch", "Reroute.005", "Output"), ("True", "Group", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (133.17, -641.72), "Frame.001", (("False", "Reroute.002", "Output"), ("Switch", "Reroute.005", "Output"), ("True", "Reroute.009", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (30.13, -549.94), "Frame.002", (("False", "Object Info.008", "Geometry"), ("Switch", "Group Input", "2nd Target From Symmetry"), ("True", "Group", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (138.3, -30.36), "Frame.001", (("False", "Object Info.008", "Transform"), ("Switch", "Reroute.005", "Output"), ("True", "Group", "Transform"), )),
            "Switch.006": ("GeometryNodeSwitch", (213.42, -250.37), "Frame", (("False", "Group Input.002", "Tension 2"), ("Switch", "Menu Switch.001", "G0"), )),
            "Switch.007": ("GeometryNodeSwitch", (215.42, -207.7), "Frame", (("False", "Group Input.002", "Tension 1"), ("Switch", "Menu Switch", "G0"), )),
            "Value to String": ("FunctionNodeValueToString", (389.47, -225.86), "Frame.002", (("Value", "SP - Auto Segment Selector", "Segment Index"), )),
            "Value to String.001": ("FunctionNodeValueToString", (391.64, -279.86), "Frame.002", (("Value", "SP - Auto Segment Selector.001", "Segment Index"), )),
            "Warning": ("GeometryNodeWarning", (768.64, -260.87), "Frame.002", (("Message", "Join Strings", "String"), ("Show", "Reroute", "Output"), )),
            "Warning.001": ("GeometryNodeWarning", (773.77, -155.15), "Frame.002", (("Message", "Join Strings.001", "String"), ("Show", "Reroute", "Output"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (542.44, -607.94),
                "parent": None,
                "links": [
                    ("Bias Angle", "Group.001", "Bias Angle"),
                    ("Debug Tension 1", "Group.001", "Debug Tension 1"),
                    ("Debug Tension 2", "Group.001", "Debug Tension 2"),
                    ("Ignore Target Trim Contour 1", "Group.001", "Ignore Target Trim Contour 1"),
                    ("Ignore Target Trim Contour 2", "Group.001", "Ignore Target Trim Contour 2"),
                    ("Offset parallel 1", "Group.001", "Offset parallel 1"),
                    ("Offset parallel 2", "Group.001", "Offset parallel 2"),
                    ("Portion 1", "Group.001", "Portion 1"),
                    ("Portion 2", "Group.001", "Portion 2"),
                    ("Prolongate if Straight", "Group.001", "Prolongate if Straight"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (-1188.04, -654.07),
                "parent": None,
                "links": [
                    ("Continuity 1", "Menu Switch", "Menu"),
                    ("Continuity 2", "Menu Switch.001", "Menu"),
                    ("Tension 1", "Switch.007", "False"),
                    ("Tension 2", "Switch.006", "False"),
                ],
            },
            {
                "name": "Group Input.003",
                "location": (-1213.18, 796.61),
                "parent": None,
                "links": [
                    ("Auto", "Reroute", "Input"),
                    ("Segment 1", "SP - Auto Segment Selector", "Manual Index"),
                    ("Segment 2", "SP - Auto Segment Selector.001", "Manual Index"),
                    ("Target 1", "Object Info.004", "Object"),
                    ("Target 2", "Object Info.008", "Object"),
                ],
            },
        ]