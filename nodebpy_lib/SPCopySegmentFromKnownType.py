from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsolateControlGridSide import SPIsolateControlGridSide
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPRebuildNURBSSide import SPRebuildNURBSSide
from nodebpy_lib.SPRebuildSegmentOfBezierPatchTrim3DSpace import SPRebuildSegmentOfBezierPatchTrim3DSpace
from nodebpy_lib.utils.SPAutoSelectSegment import SPAutoSelectSegment
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPHasTrimFromMeshed import SPHasTrimFromMeshed
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPCopySegmentFromKnownType(CustomGeometryGroup):
    _name = "SP - Copy Segment from Known Type"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_copy_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_geom = tree.inputs.geometry("Meshed Geom")
        type = tree.inputs.integer("Type", 0)
        auto = tree.inputs.boolean("Auto", True, description="Selects nearest segment")
        target_segment = tree.inputs.integer("Target Segment", 0)
        auto_sample_position = tree.inputs.vector("Auto Sample Position", (0.0, 0.0, 0.0), hide_value=True, structure_type="SINGLE", default_input="POSITION", force_non_field=True)
        ignore_trim_contour = tree.inputs.boolean("Ignore Trim Contour", False, structure_type="SINGLE", force_non_field=True)
        segment_cp = tree.outputs.geometry("Segment CP")

        separate_components = g.SeparateComponents(meshed_geom).props(width=140.0)
        with g.Frame():
            with g.Frame("Consider trim"):
                boolean_math = SPHasTrimFromMeshed(**{"Meshed Geom": separate_components.o.mesh}).props(width=234.75).o.has_trim & (~ignore_trim_contour).props(hide=True)
            reroute = g.Reroute(input=type).props(width=19.0)
            with g.Frame():
                compare = g.Compare.integer.equal(reroute, SPObjectTypeID(**{"Object Type": "Nurbs Surface"}).props(width=160.0))
                compare_1 = g.Compare.integer.equal(reroute, SPObjectTypeID(**{"Object Type": "Bezier Surface"}).props(width=160.0))
                boolean_math_1 = (compare.o.result | compare_1).props(width=100.0, hide=True)
            with g.Frame("Flat or curve"):
                compare_2 = g.Compare.integer.equal(reroute, SPObjectTypeID(**{"Object Type": "Curve"}).props(width=160.0)).props(hide=True)
                boolean_math_2 = (g.Compare.integer.equal(reroute, SPObjectTypeID().props(width=160.0)).props(hide=True).o.result | compare_2).props(hide=True)
            boolean_math_3 = (boolean_math_1 & (~boolean_math).props(hide=True)).props(hide=True)
        with g.Frame():
            compare_3 = g.Compare.integer.equal(reroute, SPObjectTypeID(**{"Object Type": "Other"}).props(width=159.41))
            _warning = g.Warning(show=(boolean_math & g.Reroute(input=compare.o.result).props(width=19.0)).props(hide=True), message="NURBS trim not supported yet").props(width=305.06)
            _warning_1 = g.Warning(show=compare_3, message="Target is not an SP object").props(width=305.06)
        sp_auto_select_segment = SPAutoSelectSegment(Auto=auto, **{"Manual Index": target_segment, "Target Geometry": separate_components.o.mesh, "Sample Position": auto_sample_position}).props(width=230.01)
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Meshed Patch": separate_components.o.mesh}).props(width=321.62)
        reroute_1 = g.Reroute(input=separate_components.o.mesh).props(width=19.0)
        with g.Frame("NURBS natural boundary"):
            reroute_2 = g.Reroute(input=sp_auto_select_segment.o.segment_index).props(width=19.0)
            reroute_3 = g.Reroute(input=sp_rebuild_patch_control_geom.o.geom_info).props(width=19.0)
            separate_bundle = g.SeparateBundle(reroute_3)
            grid = separate_bundle.items.geometry("Grid", structure_type="")
            separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
            v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
            sp_isolate_control_grid_side = SPIsolateControlGridSide(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output}, Side=reroute_2).props(width=223.75)
            sp_rebuild_nurbs_side = SPRebuildNURBSSide(**{"Segment CP": sp_isolate_control_grid_side, "Geom Info": reroute_3}, Segment=reroute_2).props(width=237.16)
        reroute_4 = g.Reroute(input=sp_auto_select_segment.o.segment_index).props(width=19.0)
        with g.Frame("flatpatch and curve"):
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=SPRebuildContourControlGeom(**{"Target meshed Curve": reroute_1}).props(width=295.62), Segment=reroute_4).props(width=227.86)
        with g.Frame("Rebuilt trim segment"):
            sp_rebuild_segment_of_bezier_patch_trim_3d_space = SPRebuildSegmentOfBezierPatchTrim3DSpace(**{"Meshed Bezier patch": reroute_1}, Segment=reroute_4, **{"Grid Info": sp_rebuild_patch_control_geom.o.geom_info}).props(width=335.67)
        switch = boolean_math_2.switch.geometry(sp_rebuild_segment_of_bezier_patch_trim_3d_space, sp_isolate_segment_from_flat_list.o.segment).props(width=100.0, hide=True)
        boolean_math_3.switch.geometry(switch, sp_rebuild_nurbs_side) >> segment_cp

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (326.97, -225.34), "Frame.002", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Reroute", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (394.56, -120.91), "Frame.001", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (482.13, -221.64), "Frame.004", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1400.67, -925.09), "Frame.003", (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Boolean Math.009", "Boolean"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (296.61, -113.33), "Frame.005", (("Boolean", "Group.010", "Has Trim"), ("Boolean#1", "Boolean Math.008", "Boolean"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (105.58, -199.75), "Frame.005", (("Boolean", "Group Input", "Ignore Trim Contour"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (1170.57, -924.93), "Frame.003", (("Boolean", "Boolean Math.007", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (297.75, -30.18), "Frame.004", (("A", "Reroute.002", "Output"), ("B", "Group.008", "ID"), )),
            "Compare.001": ("FunctionNodeCompare", (225.85, -104.92), "Frame.001", (("A", "Reroute.002", "Output"), ("B", "Group.014", "ID"), )),
            "Compare.002": ("FunctionNodeCompare", (300.39, -31.89), "Frame.002", (("A", "Reroute.002", "Output"), ("B", "Group.009", "ID"), )),
            "Compare.003": ("FunctionNodeCompare", (295.5, -199.37), "Frame.004", (("A", "Reroute.002", "Output"), ("B", "Group.011", "ID"), )),
            "Compare.004": ("FunctionNodeCompare", (227.79, -139.4), "Frame.001", (("A", "Reroute.002", "Output"), ("B", "Group.015", "ID"), )),
            "Frame": ("NodeFrame", (-404.05, 111.62), None, ()),
            "Frame.001": ("NodeFrame", (481.19, -458.44), "Frame.003", ()),
            "Frame.002": ("NodeFrame", (1146.18, 1182.59), None, ()),
            "Frame.003": ("NodeFrame", (-789.31, 1800.0), None, ()),
            "Frame.004": ("NodeFrame", (465.31, -30.18), "Frame.003", ()),
            "Frame.005": ("NodeFrame", (531.48, -756.2), "Frame.003", ()),
            "Frame.007": ("NodeFrame", (-261.53, 346.27), None, ()),
            "Frame.010": ("NodeFrame", (-123.35, 621.04), None, ()),
            "Group": ("GeometryNodeGroup", (-1048.6, 26.84), None, (("Auto", "Group Input", "Auto"), ("Manual Index", "Group Input", "Target Segment"), ("Sample Position", "Group Input", "Auto Sample Position"), ("Target Geometry", "Separate Components", "Mesh"), )),
            "Group Input": ("NodeGroupInput", (-2010.79, 231.27), None, ()),
            "Group Output": ("NodeGroupOutput", (1799.18, 355.57), None, (("Segment CP", "Switch", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (313.47, -56.22), "Frame", (("Control Grid", "Separate Bundle.001", "Grid"), ("Side", "Reroute.003", "Output"), ("U Count", "Separate Bundle.001", "U Count"), ("V Count", "Separate Bundle.001", "V Count"), )),
            "Group.005": ("GeometryNodeGroup", (607.4, -207.49), "Frame", (("Geom Info", "Reroute.009", "Output"), ("Segment", "Reroute.003", "Output"), ("Segment CP", "Group.004", "Selection"), )),
            "Group.007": ("GeometryNodeGroup", (-1093.3, 373.64), None, (("Meshed Patch", "Separate Components", "Mesh"), )),
            "Group.008": ("GeometryNodeGroup", (41.03, -91.84), "Frame.004", ()),
            "Group.009": ("GeometryNodeGroup", (30.27, -50.06), "Frame.002", ()),
            "Group.010": ("GeometryNodeGroup", (30.28, -76.13), "Frame.005", (("Meshed Geom", "Separate Components", "Mesh"), )),
            "Group.011": ("GeometryNodeGroup", (30.25, -209.81), "Frame.004", ()),
            "Group.012": ("GeometryNodeGroup", (30.4, -56.32), "Frame.007", (("Target meshed Curve", "Reroute.001", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (35.43, -35.9), "Frame.001", ()),
            "Group.015": ("GeometryNodeGroup", (30.08, -147.49), "Frame.001", ()),
            "Group.018": ("GeometryNodeGroup", (30.34, -36.04), "Frame.010", (("Grid Info", "Group.007", "Geom Info"), ("Meshed Bezier patch", "Reroute.001", "Output"), ("Segment", "Reroute.015", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (408.86, -36.11), "Frame.007", (("Segment", "Reroute.015", "Output"), ("Wires", "Group.012", "Prepared Wires"), )),
            "Reroute": ("NodeReroute", (53.19, -260.19), "Frame.002", (("Input", "Compare", "Result"), )),
            "Reroute.001": ("NodeReroute", (-376.71, 517.51), None, (("Input", "Separate Components", "Mesh"), )),
            "Reroute.002": ("NodeReroute", (35.21, -785.31), "Frame.003", (("Input", "Group Input", "Type"), )),
            "Reroute.003": ("NodeReroute", (35.21, -337.81), "Frame", (("Input", "Group", "Segment Index"), )),
            "Reroute.009": ("NodeReroute", (39.21, -319.83), "Frame", (("Input", "Group.007", "Geom Info"), )),
            "Reroute.015": ("NodeReroute", (-399.15, 456.08), None, (("Input", "Group", "Segment Index"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (95.85, -105.95), "Frame", (("Bundle", "Reroute.009", "Output"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-1700.92, 688.59), None, (("Geometry", "Group Input", "Meshed Geom"), )),
            "Switch": ("GeometryNodeSwitch", (1514.45, 407.93), None, (("False", "Switch.004", "Output"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Group.005", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (988.23, 423.18), None, (("False", "Group.018", "Segment CP"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Group.019", "Segment"), )),
            "Warning": ("GeometryNodeWarning", (517.07, -192.8), "Frame.002", (("Show", "Boolean Math", "Boolean"), )),
            "Warning.001": ("GeometryNodeWarning", (523.34, -63.11), "Frame.002", (("Show", "Compare.002", "Result"), )),
        }