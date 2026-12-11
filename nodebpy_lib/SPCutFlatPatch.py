from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPCutWireWithSegment import SPCutWireWithSegment
from nodebpy_lib.SPDisplayWireInwardOrientation import SPDisplayWireInwardOrientation
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRealizeNURBSSegmentInfo import SPRealizeNURBSSegmentInfo
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.utils.SPAre2DBoundingBoxIntersecting import SPAre2DBoundingBoxIntersecting


class SPCutFlatPatch(CustomGeometryGroup):
    _name = "SP - Cut FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_cut_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        cutter_curve = tree.inputs.object("Cutter Curve", optional_label=True)
        keep_other_side = tree.inputs.boolean("Keep Other Side", False)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -5, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_display_wire_inward_orientation = SPDisplayWireInwardOrientation().props(width=373.57)
        object_info = g.ObjectInfo(object=cutter_curve, transform_space="RELATIVE")
        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry}).props(width=220.0)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom).props(width=230.0)
        remove_named_attribute = g.RemoveNamedAttribute(geometry=sp_isolate_segment_from_flat_list.o.segment, pattern_mode="Wildcard", name="*").props(warning_propagation="NONE")
        reroute = g.Reroute(input=geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=sp_isolate_segment_from_flat_list.o.segment).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_isolate_segment_from_flat_list.o.segment_info).props(width=19.0)
        sp_realize_nurbs_segment_info = SPRealizeNURBSSegmentInfo(Segment=remove_named_attribute, **{"Segment Info": reroute_2}).props(width=250.07)
        _sp_curve_meshing = SPCurveMeshing(Geometry=reroute_1)
        separate_bundle = g.SeparateBundle(reroute_2)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        for_each = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.point(geometry, group_id=g.MeshIsland().o.island_index).o.instances)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        sp_prepare_wire = SPPrepareWire(Wire=g.RealizeInstances(for_each.input.o.element), **{"Auto Close": True}).props(width=180.0)
        switch = g.Compare.integer.equal(segment_type.output, 1).props(width=100.0, hide=True).o.result.switch.geometry(remove_named_attribute, sp_realize_nurbs_segment_info)
        sp_cut_wire_with_segment = SPCutWireWithSegment(Cutter=switch, Wire=sp_prepare_wire, **{"Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Is Closed": sp_prepare_wire.o.is_closed, "Keep Other Side": keep_other_side}, Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}).props(width=200.0)
        sp_cut_wire_with_segment >> geometry_2.input
        remove_named_attribute_1 = g.RemoveNamedAttribute(geometry=geometry_2.output, name="Type")
        with g.Frame("Skip"):
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
            sp_are_2d_bounding_box_intersecting = SPAre2DBoundingBoxIntersecting(_named_links=[("Geometry", reroute_3), ("Geometry", sp_isolate_segment_from_flat_list.o.segment)]).props(width=292.69)
            boolean_math = (compare.o.result | (~sp_are_2d_bounding_box_intersecting.o.intersects).props(width=100.0, hide=True)).props(hide=True)
            boolean_math.switch.geometry(remove_named_attribute_1, reroute_3) >> geometry_1
        viewer = g.Viewer()
        viewer.items.geometry(reroute_1, "Segment")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (500.82, -112.2), "Frame.004", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (474.73, -198.02), "Frame.004", (("Boolean", "Group.010", "Intersects"), )),
            "Compare": ("FunctionNodeCompare", (-1431.62, -1281.39), None, (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.002": ("FunctionNodeCompare", (322.72, -84.93), "Frame.004", (("A", "Object Info", "Scale"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-1498.25, -693.9), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (-538.36, -797.08), None, (("Geometry", "Group.003", "Geometry"), )),
            "Frame.004": ("NodeFrame", (-495.14, -1108.02), None, ()),
            "Group Input": ("NodeGroupInput", (-2807.44, -884.66), None, ()),
            "Group Output": ("NodeGroupOutput", (561.22, -1246.84), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-1597.42, -1380.86), None, (("Segment", "Remove Named Attribute.001", "Geometry"), ("Segment Info", "Reroute.003", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-806.08, -779.84), None, (("Cutter", "Switch", "Output"), ("Is Closed", "Group.006", "Is Closed"), ("Iterations", "Group Input", "Iterations"), ("Keep Other Side", "Group Input", "Keep Other Side"), ("Segment Count", "Group.006", "Segment Count"), ("Segment Index", "Group.006", "Segment Index"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), ("Wire", "Group.006", "Wire"), )),
            "Group.004": ("GeometryNodeGroup", (-1252.38, -1585.66), None, ()),
            "Group.006": ("GeometryNodeGroup", (-1148.99, -639.96), None, (("Wire", "Realize Instances", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (-2379.12, -1333.61), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (121.96, -197.03), "Frame.004", (("Geometry", "Reroute.001", "Output"), ("Geometry#1", "Group.014", "Segment"), )),
            "Group.014": ("GeometryNodeGroup", (-2135.21, -1336.25), None, (("Wires", "Group.007", "Prepared Wires"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-1862.21, -751.77), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (-2586.95, -1094.58), None, (("Object", "Group Input", "Cutter Curve"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (-1326.33, -734.74), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (-303.33, -975.96), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (-1841.73, -1298.52), None, (("Geometry", "Group.014", "Segment"), )),
            "Reroute": ("NodeReroute", (-1485.87, -925.13), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (35.21, -165.24), "Frame.004", (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (-1839.54, -1622.35), None, (("Input", "Group.014", "Segment"), )),
            "Reroute.003": ("NodeReroute", (-1652.51, -1457.09), None, (("Input", "Group.014", "Segment Info"), )),
            "SP - Curve Meshing": ("GeometryNodeGroup", (-1771.8, -1652.42), None, (("Geometry", "Reroute.002", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1590.34, -1280.81), None, (("Bundle", "Reroute.003", "Output"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-1687.49, -730.37), None, (("Geometry", "Group Input", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Switch": ("GeometryNodeSwitch", (-1283.83, -1223.54), None, (("False", "Remove Named Attribute.001", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Group.002", "Segment"), )),
            "Switch.001": ("GeometryNodeSwitch", (699.86, -35.98), "Frame.004", (("False", "Remove Named Attribute", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Reroute.001", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (-1511.72, -1602.74), None, (("Segment", "Reroute.002", "Output"), )),
        }