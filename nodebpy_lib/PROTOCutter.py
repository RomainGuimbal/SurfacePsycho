from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCutWireWithSegment import SPCutWireWithSegment
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPWireSegmentIntersection import SPWireSegmentIntersection


class PROTOCutter(CustomGeometryGroup):
    _name = "PROTO cutter"
    _tree_properties = {"default_group_node_width": 120, "node_tool_idname": "geometry.proto_cutter", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        switch = tree.inputs.boolean("Switch", False)
        object = tree.inputs.object("Object", optional_label=True)
        switch_1 = tree.inputs.boolean("Switch", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=180.0)
        _boolean_math = g.Compare.integer.equal(g.Index(), 0).o.result | False
        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry}).props(width=180.0)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom).props(width=230.0)
        remove_named_attribute = g.RemoveNamedAttribute(geometry=sp_isolate_segment_from_flat_list.o.segment, name="Weight").props(width=170.0)
        sp_prepare_wire_1 = SPPrepareWire(Wire=geometry, **{"Auto Close": True}).props(width=200.0)
        (
            SPCutWireWithSegment(Cutter=sp_isolate_segment_from_flat_list.o.segment, Wire=sp_prepare_wire_1, **{"Segment Index": sp_prepare_wire_1.o.segment_index, "Segment Count": sp_prepare_wire_1.o.segment_count}).props(width=200.0)
            >> geometry_1
        )
        sp_wire_segment_intersection = SPWireSegmentIntersection(**{"Cutter Segment": switch_1.switch.geometry(object_info.o.geometry, remove_named_attribute), "Cutted Wire": sp_prepare_wire, "Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count}, Iterations=12).props(width=253.36)
        separate_geometry = g.SeparateGeometry.instance(sp_wire_segment_intersection.o.cutted_fragments, g.Index().o.index % 2)
        separate_geometry_1 = (
            sp_wire_segment_intersection
            >> g.SeparateGeometry.instance(selection=g.Index().o.index % 2)
        )
        _merge_by_distance = (
            switch.switch.geometry(g.JoinGeometry((separate_geometry.o.selection, separate_geometry_1.o.selection)), g.JoinGeometry((separate_geometry.o.inverted, separate_geometry_1.o.selection)))
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.MergeByDistance()
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1946.66, -1353.61), None, (("Boolean", "Compare.002", "Result"), )),
            "Compare.002": ("FunctionNodeCompare", (1776.49, -1355.57), None, (("A", "Index.002", "Index"), )),
            "Group": ("GeometryNodeGroup", (-273.05, -1035.37), None, (("Cutted Wire", "Group.006", "Wire"), ("Cutter Segment", "Switch.001", "Output"), ("Segment Count", "Group.006", "Segment Count"), ("Segment index", "Group.006", "Segment Index"), )),
            "Group Input": ("NodeGroupInput", (-1911.86, -836.19), None, ()),
            "Group Output": ("NodeGroupOutput", (2277.2, -784.75), None, (("Geometry", "Group.003", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (-821.3, -533.72), None, (("Cutter", "Group.014", "Segment"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment Index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "Group.006": ("GeometryNodeGroup", (-823.4, -888.62), None, (("Wire", "Group Input", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (-1404.72, -1388.28), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.014": ("GeometryNodeGroup", (-1195.69, -1380.74), None, (("Wires", "Group.007", "Prepared Wires"), )),
            "Index": ("GeometryNodeInputIndex", (70.14, -716.25), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (27.67, -1373.35), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (1596.13, -1417.93), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (230.38, -719.21), None, (("Value", "Index", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (187.91, -1376.31), None, (("Value", "Index.001", "Index"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (790.43, -1197.21), None, (("Geometry", "Separate Geometry.001", "Selection"), ("Geometry", "Separate Geometry.002", "Selection"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (789.41, -1271.71), None, (("Geometry", "Separate Geometry.001", "Inverted"), ("Geometry", "Separate Geometry.002", "Selection"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1977.18, -1118.44), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-1629.88, -1087.56), None, (("Object", "Group Input", "Object"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (1284.69, -1134.08), None, (("Geometry", "Switch", "Output"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (-750.48, -1413.92), None, (("Geometry", "Group.014", "Segment"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (-1227.22, -596.21), None, (("Wire", "Group Input", "Geometry"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (457.73, -725.54), None, (("Geometry", "Group", "Cutted Fragments"), ("Selection", "Integer Math", "Value"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (456.93, -1198.59), None, (("Geometry", "Group", "Cutter Fragments"), ("Selection", "Integer Math.001", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (1048.6, -1109.78), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Group Input", "Switch"), ("True", "Join Geometry.001", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (-556.25, -1249.97), None, (("False", "Object Info", "Geometry"), ("Switch", "Group Input", "Switch#1"), ("True", "Remove Named Attribute", "Geometry"), )),
        }