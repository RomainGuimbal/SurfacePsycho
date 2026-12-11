from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPMirrorTrimContour import SPMirrorTrimContour
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.SPSymmetrizeCurveOrFlatPatchIntern import SPSymmetrizeCurveOrFlatPatchIntern
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.index_utils.SPFlipGridIndex import SPFlipGridIndex
from nodebpy_lib.utils.math_utils.ProjectPointOnAxisPlane import ProjectPointOnAxisPlane
from nodebpy_lib.utils.math_utils.SPMirrorPoint import SPMirrorPoint
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPSymmetrize(CustomGeometryGroup):
    _name = "SP - Symmetrize"
    _color_tag = "GEOMETRY"
    _tree_properties = {"is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        axis = tree.inputs.menu("Axis", "X", description="Symmetry plane perpendicular to axis", expanded=True, optional_label=True)
        mirror_object = tree.inputs.object("Mirror Object", description="Self if not specified")
        type = tree.inputs.menu("Type", "Grid Patch", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        mode = tree.inputs.menu("Mode", "Mirror", expanded=True, optional_label=True)
        flip = tree.inputs.boolean("Flip", False, structure_type="SINGLE", force_non_field=True)
        hard_split = tree.inputs.boolean("Hard Split", True, structure_type="SINGLE", force_non_field=True)
        clipping = tree.inputs.boolean("Clipping", True, structure_type="SINGLE", force_non_field=True)
        merge_distance = tree.inputs.float("Merge Distance", 0.001, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        side = tree.inputs.menu("Side", "U Min", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Trim Contour", default_closed=True):
            trim_contour = tree.inputs.boolean("Trim Contour", True, structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
            axis_1 = tree.inputs.menu("Axis", "U", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
            mirror_position = tree.inputs.vector("Mirror Position", (0.5, 0.5), dimensions=2, structure_type="SINGLE", force_non_field=True)
            angle = tree.inputs.float("Angle", 0.0, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
            hard_split_1 = tree.inputs.boolean("Hard Split", False, structure_type="SINGLE", force_non_field=True)
            merge_distance_1 = tree.inputs.float("Merge distance", 0.001, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
            clipping_1 = tree.inputs.boolean("Clipping", True, structure_type="SINGLE", force_non_field=True)
            switch_side = tree.inputs.boolean("Switch Side", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(axis, {"X": 0, "Y": 1, "Z": 2}).props(hide=True)
        menu_switch_1 = g.MenuSwitch.boolean(type, {"Grid Patch": False, "Curve or FlatPatch": True})
        with g.Frame("Deactivate panel"):
            reroute = g.Reroute(input=menu_switch_1.o.output).props(width=19.0)
            switch = reroute.o.output.switch.menu("Mirror", mode).props(hide=True)
            switch_1 = reroute.o.output.switch.menu(axis_1, "U").props(hide=True)
            switch_2 = reroute.o.output.switch.boolean(trim_contour).props(hide=True)
            switch_3 = reroute.o.output.switch.boolean(hard_split_1).props(hide=True)
            switch_4 = reroute.o.output.switch.float(angle).props(hide=True)
            switch_5 = reroute.o.output.switch.vector(mirror_position, (0.0, 0.0, 0.0)).props(hide=True)
            switch_6 = reroute.o.output.switch.float(merge_distance_1).props(hide=True)
            switch_7 = reroute.o.output.switch.boolean(clipping_1).props(hide=True)
            switch_8 = reroute.o.output.switch.boolean(switch_side).props(hide=True)
        reroute_1 = g.Reroute(input=mirror_object).props(width=19.0)
        reroute_2 = g.Reroute(input=geometry).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(reroute_2, g.NamedAttribute.float("Trim Contour").o.attribute)
        with g.Frame("Control Grid"):
            menu_switch_2 = g.MenuSwitch.integer(side, {"U Min": 3, "U Max": 1, "V Min": 0, "V Max": 2})
            reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_5 = g.Reroute(input=menu_switch.o.output).props(width=19.0)
            with g.Frame():
                object_info = g.ObjectInfo(object=reroute_4, transform_space="RELATIVE")
                project_point_on_axis_plane = ProjectPointOnAxisPlane(**{"Object Matrix": object_info.o.transform}, Axis=reroute_5, Point=g.Position()).props(width=199.16)
            reroute_6 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_6})
            with g.Frame("half"):
                sp_rotate_grid_index = SPRotateGridIndex(Index=g.Index(), **{"Side offset": menu_switch_2.o.output, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=196.25)
                sp_grid_coordinates = SPGridCoordinates(**{"U Count": sp_rotate_grid_index.o.u_count}, Index=sp_rotate_grid_index.o.index)
                integer_math = sp_rotate_grid_index.o.v_count // 2
                compare = integer_math <= sp_grid_coordinates.o.index_v
            with g.Frame("Index mid row"):
                boolean_math = g.BooleanMath.l_not((menu_switch_2.o.output % 2).props(hide=True)).props(width=100.0, hide=True)
                sp_flip_grid_index = SPFlipGridIndex(**{"U Count": sp_retrieve_grid_size.o.u_count}, Index=g.Index()).props(width=186.73)
                sp_rotate_grid_index_1 = SPRotateGridIndex(Index=sp_flip_grid_index, **{"Side offset": g.IntegerMath(value=boolean_math, value_001=boolean_math).props(hide=True), "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=259.7)
            with g.Frame():
                index_switch = g.IndexSwitch.vector(reroute_5, ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))).props(hide=True)
                sp_mirror_point = SPMirrorPoint(Point=g.Position().o.position.point.at(sp_rotate_grid_index_1.o.index), **{"Plane Normal": index_switch.o.output.rotate(object_info.o.rotation).props(hide=True), "Plane Origin": g.Reroute(input=object_info.o.location).props(width=19.0)}).props(width=294.53)
            with g.Frame("Mid row"):
                boolean_math_1 = g.BooleanMath(boolean=sp_rotate_grid_index.o.v_count % 2, boolean_001=g.Compare.integer.equal(sp_grid_coordinates.o.index_v, integer_math))
            set_position = g.SetPosition(geometry=reroute_6, selection=g.Reroute(input=compare).props(width=19.0), position=boolean_math_1.o.boolean.switch.vector(sp_mirror_point, project_point_on_axis_plane))
        with g.Frame("Mirror trim"):
            reroute_7 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
            sp_mirror_trim_contour = SPMirrorTrimContour(Geometry=reroute_7, Axis=g.MenuSwitch.integer(switch_1, {"U": 0, "V": 1}).o.output, U=switch_5.x, V=switch_5.y, Angle=switch_4, **{"Hard Split": switch_3, "Merge distance": switch_6}, Clipping=switch_7, Flip=switch_8).props(width=227.11)
            switch_9 = switch_2.switch.geometry(reroute_7, sp_mirror_trim_contour)
        menu_switch_3 = g.MenuSwitch.integer(switch, {"Mirror": (0, "Mirror and bisect"), "Points": (1, "Symmetrize all control points"), "Segment": (2, "Symmetrize selected segment")}).props(hide=True)
        sp_symmetrize_curve_or_flatpatch_intern = SPSymmetrizeCurveOrFlatPatchIntern(Input=reroute_3, Axis=menu_switch.o.output, **{"Mirror Object": reroute_1}, Flip=flip, Mode=menu_switch_3.o.output, Segment=segment, **{"Hard Split": hard_split}, Clipping=clipping, **{"Merge Distance": merge_distance}).props(width=280.0)
        switch_10 = menu_switch_1.o.output.switch.geometry(g.JoinGeometry((set_position, switch_9)), sp_symmetrize_curve_or_flatpatch_intern)
        SPPassTrough(Geom=switch_10, All=reroute_3).props(width=199.85) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (243.93, -268.62), "Frame.002", (("Boolean", "Integer Math.003", "Value"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (229.28, -38.47), "Frame.010", (("Boolean", "Integer Math.001", "Value"), ("Boolean#1", "Compare.003", "Result"), )),
            "Compare.003": ("FunctionNodeCompare", (34.32, -192.83), "Frame.010", (("A", "Group.014", "Index V"), ("B", "Integer Math.009", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (741.61, -239.99), "Frame.008", (("A", "Integer Math.009", "Value"), ("B", "Group.014", "Index V"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (254.51, -39.98), "Frame.011", (("Index", "Group.022", "Index"), ("Value", "Position.002", "Position"), )),
            "Frame": ("NodeFrame", (172.17, 318.26), None, ()),
            "Frame.001": ("NodeFrame", (1381.5, 1913.89), None, ()),
            "Frame.002": ("NodeFrame", (849.97, -782.62), "Frame.001", ()),
            "Frame.005": ("NodeFrame", (2606.82, 477.04), None, ()),
            "Frame.008": ("NodeFrame", (736.67, -196.04), "Frame.001", ()),
            "Frame.009": ("NodeFrame", (1694.38, -604.25), "Frame.001", ()),
            "Frame.010": ("NodeFrame", (1723.5, -36.04), "Frame.001", ()),
            "Frame.011": ("NodeFrame", (1674.26, -954.19), "Frame.001", ()),
            "Group": ("GeometryNodeGroup", (494.42, -142.18), "Frame.005", (("Angle", "Switch.006", "Output"), ("Axis", "Menu Switch.003", "Output"), ("Clipping", "Switch.009", "Output"), ("Flip", "Switch.010", "Output"), ("Geometry", "Reroute.006", "Output"), ("Hard Split", "Switch.005", "Output"), ("Merge distance", "Switch.008", "Output"), ("U", "Separate XYZ", "X"), ("V", "Separate XYZ", "Y"), )),
            "Group Input": ("NodeGroupInput", (-491.52, -256.98), None, ()),
            "Group Output": ("NodeGroupOutput", (6096.59, -332.91), None, (("Geometry", "Group.001", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (5814.8, -331.9), None, (("All", "Reroute.002", "Output"), ("Geom", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (5058.27, -442.61), None, (("Axis", "Menu Switch", "Output"), ("Clipping", "Group Input", "Clipping"), ("Flip", "Group Input", "Flip"), ("Hard Split", "Group Input", "Hard Split"), ("Input", "Reroute.002", "Output"), ("Merge Distance", "Group Input", "Merge Distance"), ("Mirror Object", "Reroute.001", "Output"), ("Mode", "Menu Switch.002", "Output"), ("Segment", "Group Input", "Segment"), )),
            "Group.010": ("GeometryNodeGroup", (263.61, -245.61), "Frame.008", (("Index", "Index.002", "Index"), ("Side offset", "Menu Switch.006", "Output"), ("U Count", "Group.012", "U Count"), ("V Count", "Group.012", "V Count"), )),
            "Group.011": ("GeometryNodeGroup", (199.17, -56.13), "Frame.002", (("Index", "Index.003", "Index"), ("U Count", "Group.012", "U Count"), )),
            "Group.012": ("GeometryNodeGroup", (169.55, -1056.26), "Frame.001", (("Mesh Grid", "Reroute.014", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (536.39, -55.93), "Frame.008", (("Index", "Group.010", "Index"), ("U Count", "Group.010", "U Count"), )),
            "Group.015": ("GeometryNodeGroup", (404.08, -50.26), "Frame.009", (("Axis", "Reroute.019", "Output"), ("Object Matrix", "Object Info.006", "Transform"), ("Point", "Position.003", "Position"), )),
            "Group.016": ("GeometryNodeGroup", (433.67, -50.41), "Frame.011", (("Plane Normal", "Rotate Vector", "Vector"), ("Plane Origin", "Reroute.020", "Output"), ("Point", "Evaluate at Index.001", "Value"), )),
            "Group.022": ("GeometryNodeGroup", (417.36, -184.53), "Frame.002", (("Index", "Group.011", "Flipped index"), ("Side offset", "Integer Math.008", "Value"), ("U Count", "Group.012", "U Count"), ("V Count", "Group.012", "V Count"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (36.19, -214.43), "Frame.011", (("Index", "Reroute.019", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (30.2, -284.72), "Frame.008", ()),
            "Index.003": ("GeometryNodeInputIndex", (29.92, -45.66), "Frame.002", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.11, -36.23), "Frame.010", (("Value", "Group.010", "V Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (223.53, -228.56), "Frame.002", (("Value", "Menu Switch.006", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (218.55, -309.17), "Frame.002", (("Value", "Boolean Math.003", "Boolean"), ("Value#1", "Boolean Math.003", "Boolean"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (539.08, -315.75), "Frame.008", (("Value", "Group.010", "V Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5036.41, 517.65), None, (("Geometry", "Set Position.001", "Geometry"), ("Geometry", "Switch.002", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (729.7, -732.08), None, (("Menu", "Group Input", "Axis"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-302.82, -93.51), None, (("Menu", "Group Input", "Type"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (717.27, -805.33), None, (("Menu", "Switch.001", "Output"), )),
            "Menu Switch.003": ("GeometryNodeMenuSwitch", (168.36, -392.27), "Frame.005", (("Menu", "Switch.003", "Output"), )),
            "Menu Switch.006": ("GeometryNodeMenuSwitch", (173.86, -766.09), "Frame.001", (("Menu", "Group Input", "Side"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (718.93, 489.46), None, ()),
            "Object Info.006": ("GeometryNodeObjectInfo", (30.29, -84.92), "Frame.009", (("Object", "Reroute.017", "Output"), )),
            "Position.002": ("GeometryNodeInputPosition", (30.34, -79.49), "Frame.011", ()),
            "Position.003": ("GeometryNodeInputPosition", (215.46, -153.35), "Frame.009", ()),
            "Reroute": ("NodeReroute", (35.21, -135.49), "Frame", (("Input", "Menu Switch.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (870.82, -696.05), None, (("Input", "Group Input", "Mirror Object"), )),
            "Reroute.002": ("NodeReroute", (5003.03, -423.61), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.003": ("NodeReroute", (391.23, -301.59), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.006": ("NodeReroute", (381.78, -123.87), "Frame.005", (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.014": ("NodeReroute", (35.21, -1325.47), "Frame.001", (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.017": ("NodeReroute", (1421.51, -1321.56), "Frame.001", (("Input", "Reroute.001", "Output"), )),
            "Reroute.018": ("NodeReroute", (2401.78, -475.17), "Frame.001", (("Input", "Compare.004", "Result"), )),
            "Reroute.019": ("NodeReroute", (1444.54, -1337.86), "Frame.001", (("Input", "Menu Switch", "Output"), )),
            "Reroute.020": ("NodeReroute", (250.68, -198.68), "Frame.011", (("Input", "Object Info.006", "Location"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (250.57, -225.4), "Frame.011", (("Rotation", "Object Info.006", "Rotation"), ("Vector", "Index Switch", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1002.49, 538.58), None, (("Geometry", "Reroute.003", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (29.92, -124.02), "Frame.005", (("Vector", "Switch.007", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (3032.85, -835.73), "Frame.001", (("Geometry", "Reroute.014", "Output"), ("Position", "Switch.013", "Output"), ("Selection", "Reroute.018", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (5585.26, -138.1), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Menu Switch.001", "Output"), ("True", "Group.002", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (79.13, -391.73), "Frame", (("Switch", "Reroute", "Output"), ("True", "Group Input", "Mode"), )),
            "Switch.002": ("GeometryNodeSwitch", (766.38, -36.07), "Frame.005", (("False", "Reroute.006", "Output"), ("Switch", "Switch.004", "Output"), ("True", "Group", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (74.88, -89.15), "Frame", (("False", "Group Input", "Axis#1"), ("Switch", "Reroute", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (77.57, -45.29), "Frame", (("False", "Group Input", "Trim Contour"), ("Switch", "Reroute", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (74.88, -217.52), "Frame", (("False", "Group Input", "Hard Split#1"), ("Switch", "Reroute", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (74.88, -174.73), "Frame", (("False", "Group Input", "Angle"), ("Switch", "Reroute", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (74.88, -131.94), "Frame", (("False", "Group Input", "Mirror Position"), ("Switch", "Reroute", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (74.88, -260.31), "Frame", (("False", "Group Input", "Merge distance"), ("Switch", "Reroute", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (74.88, -303.1), "Frame", (("False", "Group Input", "Clipping#1"), ("Switch", "Reroute", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (74.88, -345.89), "Frame", (("False", "Group Input", "Switch Side"), ("Switch", "Reroute", "Output"), )),
            "Switch.013": ("GeometryNodeSwitch", (2655.29, -811.46), "Frame.001", (("False", "Group.016", "Result"), ("Switch", "Boolean Math.005", "Boolean"), ("True", "Group.015", "Vector"), )),
        }