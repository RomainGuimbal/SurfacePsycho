from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSweepIntern import SPSweepIntern
from nodebpy_lib.SPSweepTargetInfo import SPSweepTargetInfo


class SPSweep(CustomGeometryGroup):
    _name = "SP - Sweep"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.sp_sweep", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        profile = tree.inputs.object("Profile", optional_label=True)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        path = tree.inputs.object("Path", optional_label=True)
        segment_1 = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        direction = tree.inputs.menu("Direction", "Normal", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        method = tree.inputs.menu("Method", "Fast", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        samples = tree.inputs.integer("Samples", 64, min_value=2)
        twist = tree.inputs.float("Twist", 0.0, description="Angle to rotate the input vector by", structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 3, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Profile"):
            sp_sweep_target_info = SPSweepTargetInfo(Object=profile, Segment=segment).props(width=180.0)
        with g.Frame("Path"):
            object_info = g.ObjectInfo(path)
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry}).props(width=295.0)
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=segment_1).props(width=296.97)
        with g.Frame():
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), epsilon=0.00001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            boolean_math = (compare.o.result | (~sp_sweep_target_info.o.is_target_present).props(hide=True)).props(hide=True)
        menu_switch = g.MenuSwitch.boolean(g.Reroute(input=method).props(width=19.0), {"Fast": False, "Accurate": True})
        sp_sweep_intern = SPSweepIntern(Direction=g.Reroute(input=direction).props(width=19.0), Accurate=g.Reroute(input=menu_switch.o.output).props(width=19.0), Samples=samples, Twist=twist, **{"Degree V": degree_v}, Transform=sp_sweep_target_info.o.transform, Location=sp_sweep_target_info.o.location, _named_links=[("Segment", sp_sweep_target_info.o.segment), ("Segment Info", sp_sweep_target_info.o.segment_info), ("Segment", sp_isolate_segment_from_flat_list.o.segment), ("Segment Info", sp_isolate_segment_from_flat_list.o.segment_info)]).props(width=200.0)
        (
            SPPassTrough(Geom=sp_sweep_intern, All=geometry, **{"Skip Condition": boolean_math}).props(width=160.0)
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(sp_sweep_target_info.o.segment, "Segment")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (238.65, -50.94), "Frame", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (30.22, -83.46), "Frame", (("Boolean", "Group.038", "Is Target Present"), )),
            "Compare.002": ("FunctionNodeCompare", (32.02, -39.35), "Frame", (("A", "Object Info.007", "Scale"), )),
            "Frame": ("NodeFrame", (-966.71, -303.83), None, ()),
            "Frame.001": ("NodeFrame", (-1678.24, -295.91), None, ()),
            "Frame.002": ("NodeFrame", (-1539.0, -907.38), None, ()),
            "Group Input": ("NodeGroupInput", (-1994.41, -441.3), None, ()),
            "Group Output": ("NodeGroupOutput", (233.89, -363.49), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (-329.24, -525.59), None, (("Accurate", "Reroute.002", "Output"), ("Degree V", "Group Input", "Degree V"), ("Direction", "Reroute.001", "Output"), ("Location", "Group.038", "Location"), ("Samples", "Group Input", "Samples"), ("Segment", "Group.038", "Segment"), ("Segment Info", "Group.038", "Segment Info"), ("Segment Info#1", "Group.030", "Segment Info"), ("Segment#1", "Group.030", "Segment"), ("Transform", "Group.038", "Transform"), ("Twist", "Group Input", "Twist"), )),
            "Group.030": ("GeometryNodeGroup", (705.47, -119.92), "Frame.002", (("Segment", "Group Input", "Segment#1"), ("Wires", "SP - Rebuild Contour Control Geom", "Prepared Wires"), )),
            "Group.038": ("GeometryNodeGroup", (30.1, -35.85), "Frame.001", (("Object", "Group Input", "Profile"), ("Segment", "Group Input", "Segment"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-1008.78, -705.99), None, (("Menu", "Reroute", "Output"), )),
            "Object Info.007": ("GeometryNodeObjectInfo", (29.99, -36.18), "Frame.002", (("Object", "Group Input", "Path"), )),
            "Reroute": ("NodeReroute", (-1065.02, -614.22), None, (("Input", "Group Input", "Method"), )),
            "Reroute.001": ("NodeReroute", (-1063.45, -592.23), None, (("Input", "Group Input", "Direction"), )),
            "Reroute.002": ("NodeReroute", (-831.08, -622.58), None, (("Input", "Menu Switch.001", "Output"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (23.31, -358.42), None, (("All", "Group Input", "Geometry"), ("Geom", "Group.001", "CP Grid"), ("Skip Condition", "Boolean Math", "Boolean"), )),
            "SP - Rebuild Contour Control Geom": ("GeometryNodeGroup", (372.89, -147.59), "Frame.002", (("Target meshed Curve", "Object Info.007", "Geometry"), )),
            "Viewer": ("GeometryNodeViewer", (-1345.05, -249.29), None, (("Segment", "Group.038", "Segment"), )),
        }