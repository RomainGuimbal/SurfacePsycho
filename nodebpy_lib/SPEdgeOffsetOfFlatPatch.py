from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCutWireWithSegment import SPCutWireWithSegment
from nodebpy_lib.SPExtendNURBSSegment import SPExtendNURBSSegment
from nodebpy_lib.SPOffsetSegmentIntern import SPOffsetSegmentIntern
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPEdgeOffsetOfFlatPatch(CustomGeometryGroup):
    _name = "SP - Edge Offset of Flat Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        distance = tree.inputs.float("Distance", 0.1, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        resolution = tree.inputs.integer("Resolution", 16, description="Which element to retrieve a value from on the geometry", min_value=1, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 3, min_value=1, max_value=25, structure_type="SINGLE", force_non_field=True)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -4, structure_type="SINGLE", force_non_field=True)
        keep_other_side = tree.inputs.boolean("Keep Other Side", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.point(geometry, g.Compare.integer.equal(g.MeshIsland().o.island_index, 0))
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection, **{"Auto Close": True}).props(width=200.0)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=segment).props(width=240.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Fallback Resolution": resolution}, Clamped=sp_prepare_wire.o.clamped).props(width=210.0)
        sp_offset_segment_intern = SPOffsetSegmentIntern(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Info": sp_segment_info}, Distance=distance, Degree=degree).props(width=240.0)
        value = g.Value(3.0)
        sp_extend_nurbs_segment = SPExtendNURBSSegment(**{"NURBS Segment": sp_offset_segment_intern, "Segment Info": SPSegmentInfo(**{"Segment CP": sp_offset_segment_intern}).props(width=210.0), "End 1": value, "End 2": value}).props(width=240.0)
        sp_cut_wire_with_segment = SPCutWireWithSegment(Cutter=sp_extend_nurbs_segment, Wire=sp_prepare_wire, **{"Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Is Closed": sp_prepare_wire.o.is_closed, "Keep Other Side": keep_other_side, "Tolerance Exponent": tolerance_exponent}).props(width=200.0)
        switch = g.Compare.float.equal(distance, 0.0, 0.0).o.result.switch.geometry(g.JoinGeometry((sp_cut_wire_with_segment, separate_geometry.o.inverted)), geometry)
        SPPassTrough(Geom=switch, All=geometry).props(width=160.0) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (2225.71, 297.48), None, (("A", "Group Input", "Distance"), )),
            "Compare.001": ("FunctionNodeCompare", (-207.14, 220.79), None, (("A", "Mesh Island", "Island Index"), )),
            "Group Input": ("NodeGroupInput", (-473.24, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (3277.09, -21.87), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (1062.39, -297.53), None, (("Degree", "Group Input", "Degree"), ("Distance", "Group Input", "Distance"), ("Segment CP", "Group.002", "Segment"), ("Segment Info", "Group.004", "Segment Info"), )),
            "Group.002": ("GeometryNodeGroup", (645.39, 88.12), None, (("Closed Wire", "Group.003", "Is Closed"), ("Segment", "Group Input", "Segment"), ("Segment Count", "Group.003", "Segment Count"), ("Segment index", "Group.003", "Segment Index"), ("Wire", "Group.003", "Wire"), )),
            "Group.003": ("GeometryNodeGroup", (178.65, 423.53), None, (("Wire", "Separate Geometry", "Selection"), )),
            "Group.004": ("GeometryNodeGroup", (741.96, -264.4), None, (("Clamped", "Group.003", "Clamped"), ("Fallback Resolution", "Group Input", "Resolution"), ("Segment CP", "Group.002", "Segment"), )),
            "Group.005": ("GeometryNodeGroup", (1673.06, -249.4), None, (("End 1", "Value", "Value"), ("End 2", "Value", "Value"), ("NURBS Segment", "Group.001", "Segment CP"), ("Segment Info", "Group.006", "Segment Info"), )),
            "Group.006": ("GeometryNodeGroup", (1365.22, -380.58), None, (("Segment CP", "Group.001", "Segment CP"), )),
            "Group.007": ("GeometryNodeGroup", (2218.35, 44.29), None, (("Cutter", "Group.005", "Geometry"), ("Is Closed", "Group.003", "Is Closed"), ("Keep Other Side", "Group Input", "Keep Other Side"), ("Segment Count", "Group.003", "Segment Count"), ("Segment Index", "Group.003", "Segment Index"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), ("Wire", "Group.003", "Wire"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2470.57, 26.52), None, (("Geometry", "Group.007", "Geometry"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-402.67, 167.37), None, ()),
            "SP - Pass Trough": ("GeometryNodeGroup", (2922.94, 97.83), None, (("All", "Group Input", "Geometry"), ("Geom", "Switch.001", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-27.23, 175.99), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (2725.72, 186.49), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Group Input", "Geometry"), )),
            "Value": ("ShaderNodeValue", (1365.29, -238.05), None, ()),
        }