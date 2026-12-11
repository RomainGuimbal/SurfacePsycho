from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOPrepareAndConnectBezierPatchInternFfff import PROTOPrepareAndConnectBezierPatchInternFfff
from nodebpy_lib.SPAutoSelectSideAndSegment import SPAutoSelectSideAndSegment
from nodebpy_lib.SPPassTrough import SPPassTrough


class PROTOConnectBezierPatchffff(CustomGeometryGroup):
    _name = "PROTO Connect Bezier Patchffff"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_connect_bezier_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target")
        auto = tree.inputs.boolean("Auto", False, structure_type="SINGLE", force_non_field=True)
        target_segment = tree.inputs.integer("Target Segment", 2, min_value=0, max_value=100)
        self_side = tree.inputs.integer("Self Side", 0, min_value=0, max_value=3)
        invert = tree.inputs.boolean("Invert", False, structure_type="SINGLE", force_non_field=True)
        continuity = tree.inputs.menu("Continuity", "G3", description="Level of continuity", expanded=True, optional_label=True)
        with tree.inputs.panel("Direction"):
            direction = tree.inputs.menu("Direction", "Perpendicular", optional_label=True)
            angle = tree.inputs.float("Angle", 0.0, subtype="ANGLE")
            angle_bias = tree.inputs.float("Angle Bias", 0.0, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        with tree.inputs.panel("Tension"):
            tension = tree.inputs.float("Tension", 1.0, min_value=0.0, max_value=5.0, subtype="FACTOR")
            bias = tree.inputs.float("Bias", 0.0, min_value=-1.0, max_value=1.0, subtype="FACTOR")
            bias_interpolation = tree.inputs.menu("Bias Interpolation", "Linear", optional_label=True, structure_type="SINGLE", force_non_field=True)
            additional_samples = tree.inputs.integer("Additional Samples", 0, min_value=0, max_value=24)
            debug_tension = tree.inputs.float("Debug Tension", -0.4)
        with tree.inputs.panel("Range", default_closed=True):
            portion = tree.inputs.vector("Portion", (1.0, 1.0), description="Min and max parameter of target to connect to", dimensions=2, min_value=0.0, max_value=1.0, subtype="FACTOR")
            perpendicular_offset = tree.inputs.float("Perpendicular Offset", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        with tree.inputs.panel("Advanced", default_closed=True):
            ignore_trim_contour = tree.inputs.boolean("Ignore Trim Contour", False, structure_type="SINGLE", force_non_field=True)
            keep_free_row = tree.inputs.boolean("Keep Free Row", True)
            prolongate_if_straight = tree.inputs.boolean("Prolongate if Straight", False, structure_type="SINGLE", force_non_field=True)
            flip_tangent = tree.inputs.boolean("Flip Tangent", False, structure_type="SINGLE", force_non_field=True)
            continuity_influence = tree.inputs.float("Continuity Influence", 1.0, description="Vertex group can be used to fade an edge", min_value=0.0, max_value=1.0, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            menu_switch = g.MenuSwitch.integer(continuity, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4})
            reroute = g.Reroute(input=tension).props(width=19.0)
            switch = menu_switch.o.g0.switch.float(tension).props(hide=True)
            compare = g.Compare.float.equal(switch, 0.0, 0.0).props(hide=True)
            boolean_math = (menu_switch.o.g0 | compare).props(hide=True)
            _reroute_1 = g.Reroute(input=switch).props(label="not this because gizmo", width=19.0)
            switch_1 = compare.o.result.switch.integer(menu_switch.o.output).props(hide=True)
        menu_switch_1 = g.MenuSwitch.integer(direction, {"Single Angle": 0, "Perpendicular": 1}).props(width=177.88)
        menu_switch_2 = g.MenuSwitch.integer(bias_interpolation, {"Linear": 0, "Smooth Step": 1, "Smoother Step": 2}).props(width=177.88)
        _menu_switch_3 = g.MenuSwitch.integer(items={"Angle": 0, "Perpendicular": 1, "Target Boundary": 2}).props(width=177.88)
        object_info = g.ObjectInfo(object=target, transform_space="RELATIVE")
        get_geometry_component = g.GetGeometryComponent(geometry=object_info.o.geometry, remove=False).props(hide=True)
        reroute_2 = g.Reroute(input=object_info.o.scale).props(width=19.0)
        with g.Frame("Skip if no target"):
            compare_1 = g.Compare(a=reroute_2, b=(0.0, 0.0, 0.0), epsilon=0.00001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
        reroute_3 = g.Reroute(input=geometry).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(reroute_3, g.NamedAttribute.float("Trim Contour").o.attribute)
        sp_auto_select_side_and_segment = SPAutoSelectSideAndSegment(Target=get_geometry_component.o.component, Self=separate_geometry.o.inverted, Auto=auto, **{"Taget Segment Manual": target_segment, "Side Manual": self_side}, Invert=invert).props(width=278.12)
        with g.Frame("Disable options if G0"):
            reroute_4 = g.Reroute(input=boolean_math).props(width=19.0)
            switch_2 = reroute_4.o.output.switch.integer(menu_switch_1.o.output).props(hide=True)
            switch_3 = reroute_4.o.output.switch.float(angle).props(hide=True)
            switch_4 = reroute_4.o.output.switch.float(angle_bias).props(hide=True)
            switch_5 = reroute_4.o.output.switch.float(bias).props(hide=True)
            switch_6 = reroute_4.o.output.switch.float(continuity_influence).props(hide=True)
            switch_7 = reroute_4.o.output.switch.integer(menu_switch_2.o.output).props(hide=True)
            switch_8 = reroute_4.o.output.switch.float(debug_tension).props(hide=True)
            switch_9 = reroute_4.o.output.switch.integer(additional_samples).props(hide=True)
        proto_prepare_and_connect_bezier_patch_intern_ffff = PROTOPrepareAndConnectBezierPatchInternFfff(Self=separate_geometry.o.inverted, **{"Self Side": sp_auto_select_side_and_segment.o.self_segment}, Invert=sp_auto_select_side_and_segment.o.invert, **{"Continuity Level": switch_1, "Object Transform": object_info.o.transform, "Meshed Target": g.Reroute(input=get_geometry_component.o.component).props(width=19.0), "Target Segment": sp_auto_select_side_and_segment.o.target_segment, "Target Rotation": g.Reroute(input=object_info.o.rotation).props(width=19.0), "Direction Method": switch_2}, Angle=switch_3, **{"Angle Bias": switch_4}, Tension=reroute, **{"Bias Interpolation Method": switch_7, "Tension Bias": switch_5, "Additional Samples": switch_9, "Debug Tension": switch_8}, Portion=portion, **{"Perpendicular Offset": perpendicular_offset, "Ignore Trim Contour": ignore_trim_contour, "Keep a Free Row": keep_free_row, "Prolongate If Straight": prolongate_if_straight, "Flip Tangent": flip_tangent, "Continuity Influence": switch_6}).props(width=326.21)
        join_geometry = g.JoinGeometry((proto_prepare_and_connect_bezier_patch_intern_ffff, separate_geometry.o.selection))
        (
            SPPassTrough(Geom=join_geometry, All=reroute_3, **{"Skip Condition": compare_1})
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(object_info.o.geometry, "Geometry")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (208.93, -240.81), "Frame.001", (("Boolean", "Menu Switch", "G0"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (30.04, -44.99), "Frame.004", (("A", "Reroute.008", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (214.06, -201.39), "Frame.001", (("A", "Switch", "Output"), )),
            "Frame": ("NodeFrame", (7032.39, -866.03), None, ()),
            "Frame.001": ("NodeFrame", (6559.94, -289.06), None, ()),
            "Frame.004": ("NodeFrame", (7928.47, -73.5), None, ()),
            "Get Geometry Component": ("GeometryNodeGetGeometryComponent", (6381.29, -157.2), None, (("Geometry", "Object Info", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (8878.6, 49.04), None, (("All", "Reroute.009", "Output"), ("Geom", "Join Geometry", "Geometry"), ("Skip Condition", "Compare", "Result"), )),
            "Group Input.007": ("NodeGroupInput", (5998.67, -177.35), None, ()),
            "Group Output": ("NodeGroupOutput", (9611.48, -483.48), None, (("Geometry", "Group", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (7864.51, -249.36), None, (("Additional Samples", "Switch.010", "Output"), ("Angle", "Switch.003", "Output"), ("Angle Bias", "Switch.004", "Output"), ("Bias Interpolation Method", "Switch.008", "Output"), ("Continuity Influence", "Switch.007", "Output"), ("Continuity Level", "Switch.001", "Output"), ("Debug Tension", "Switch.009", "Output"), ("Direction Method", "Switch.002", "Output"), ("Flip Tangent", "Group Input.007", "Flip Tangent"), ("Ignore Trim Contour", "Group Input.007", "Ignore Trim Contour"), ("Invert", "Group.004", "Invert"), ("Keep a Free Row", "Group Input.007", "Keep Free Row"), ("Meshed Target", "Reroute.011", "Output"), ("Object Transform", "Object Info", "Transform"), ("Perpendicular Offset", "Group Input.007", "Perpendicular Offset"), ("Portion", "Group Input.007", "Portion"), ("Prolongate If Straight", "Group Input.007", "Prolongate if Straight"), ("Self", "Separate Geometry.001", "Inverted"), ("Self Side", "Group.004", "Self Segment"), ("Target Rotation", "Reroute.010", "Output"), ("Target Segment", "Group.004", "Target Segment"), ("Tension", "Reroute.002", "Output"), ("Tension Bias", "Switch.005", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (6611.02, -21.67), None, (("Auto", "Group Input.007", "Auto"), ("Invert", "Group Input.007", "Invert"), ("Self", "Separate Geometry.001", "Inverted"), ("Side Manual", "Group Input.007", "Self Side"), ("Taget Segment Manual", "Group Input.007", "Target Segment"), ("Target", "Get Geometry Component", "Component"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (8691.21, 102.27), None, (("Geometry", "Group.001", "Output"), ("Geometry", "Separate Geometry.001", "Selection"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (30.14, -30.31), "Frame.001", (("Menu", "Group Input.007", "Continuity"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (6400.58, -906.27), None, (("Menu", "Group Input.007", "Direction"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (6400.58, -1099.16), None, (("Menu", "Group Input.007", "Bias Interpolation"), )),
            "Menu Switch.003": ("GeometryNodeMenuSwitch", (6135.4, -1001.42), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (6186.66, 204.67), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (6196.38, -11.16), None, (("Object", "Group Input.007", "Target"), )),
            "Reroute.001": ("NodeReroute", (35.21, -83.51), "Frame", (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.002": ("NodeReroute", (479.3, -191.77), "Frame.001", (("Input", "Group Input.007", "Tension"), )),
            "Reroute.003": ("NodeReroute", (449.43, -168.19), "Frame.001", (("Input", "Switch", "Output"), )),
            "Reroute.008": ("NodeReroute", (7286.82, -306.36), None, (("Input", "Object Info", "Scale"), )),
            "Reroute.009": ("NodeReroute", (6316.54, 20.43), None, (("Input", "Group Input.007", "Geometry"), )),
            "Reroute.010": ("NodeReroute", (7298.91, -290.12), None, (("Input", "Object Info", "Rotation"), )),
            "Reroute.011": ("NodeReroute", (7274.73, -322.59), None, (("Input", "Get Geometry Component", "Component"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (6358.69, 194.39), None, (("Geometry", "Reroute.009", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Switch": ("GeometryNodeSwitch", (214.77, -155.71), "Frame.001", (("False", "Group Input.007", "Tension"), ("Switch", "Menu Switch", "G0"), )),
            "Switch.001": ("GeometryNodeSwitch", (385.98, -111.17), "Frame.001", (("False", "Menu Switch", "Output"), ("Switch", "Compare.001", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (69.25, -45.31), "Frame", (("False", "Menu Switch.001", "Output"), ("Switch", "Reroute.001", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (69.25, -88.23), "Frame", (("False", "Group Input.007", "Angle"), ("Switch", "Reroute.001", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (69.25, -131.14), "Frame", (("False", "Group Input.007", "Angle Bias"), ("Switch", "Reroute.001", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (69.25, -216.98), "Frame", (("False", "Group Input.007", "Bias"), ("Switch", "Reroute.001", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (69.25, -345.74), "Frame", (("False", "Group Input.007", "Continuity Influence"), ("Switch", "Reroute.001", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (69.25, -174.06), "Frame", (("False", "Menu Switch.002", "Output"), ("Switch", "Reroute.001", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (69.25, -302.82), "Frame", (("False", "Group Input.007", "Debug Tension"), ("Switch", "Reroute.001", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (69.25, -259.9), "Frame", (("False", "Group Input.007", "Additional Samples"), ("Switch", "Reroute.001", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (6519.67, 275.07), None, (("Geometry", "Object Info", "Geometry"), )),
        }