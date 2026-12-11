from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPGordonTrick import SPGordonTrick
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPOrder4SegmentsHeadToTail import SPOrder4SegmentsHeadToTail
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPatchInfo import SPPatchInfo
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPSideAlignedReparametrize(CustomGeometryGroup):
    _name = "SP - Side Aligned Reparametrize"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment_1 = tree.inputs.integer("Segment 1", 0, structure_type="SINGLE", force_non_field=True)
        segment_2 = tree.inputs.integer("Segment 2", 2, structure_type="SINGLE", force_non_field=True)
        segment_3 = tree.inputs.integer("Segment 3", 3, structure_type="SINGLE", force_non_field=True)
        segment_4 = tree.inputs.integer("Segment 4", 1, structure_type="SINGLE", force_non_field=True)
        additional_sample_u = tree.inputs.integer("Additional Sample U", 0, min_value=0, max_value=100, structure_type="SINGLE", force_non_field=True)
        additional_sample_v = tree.inputs.integer("Additional Sample V", 0, min_value=0, max_value=100, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_patch_info = SPPatchInfo(**{"Control Geom": geometry}).props(width=172.72)
        reroute = g.Reroute(input=(sp_patch_info.o.u_count + additional_sample_u).props(hide=True)).props(width=19.0)
        reroute_1 = g.Reroute(input=(sp_patch_info.o.v_count + additional_sample_v).props(hide=True)).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(sp_patch_info.o.trim_contour_cp, g.Compare.integer.equal(g.MeshIsland().o.island_index, 0))
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection, **{"Auto Close": True}).props(width=200.0)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=segment_4).props(width=160.0)
        sp_isolate_segment_1 = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=segment_2).props(width=160.0)
        sp_isolate_segment_2 = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=segment_3).props(width=160.0)
        sp_isolate_segment_3 = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=segment_1).props(width=160.0)
        sp_order_4_segments_head_to_tail = SPOrder4SegmentsHeadToTail(**{"Side 0": sp_isolate_segment_3.o.segment, "Side 1": sp_isolate_segment_1.o.segment, "Side 2": sp_isolate_segment_2.o.segment, "Side 3": sp_isolate_segment.o.segment}).props(width=276.1)
        sp_gordon_trick = SPGordonTrick(**{"U Count": reroute, "V Count": reroute_1, "Segment 1": sp_order_4_segments_head_to_tail.o.side_0, "Segment 2": sp_order_4_segments_head_to_tail.o.side_1, "Segment 3": sp_order_4_segments_head_to_tail.o.side_2, "Segment 4": sp_order_4_segments_head_to_tail.o.side_3})
        set_position = (
            SPGridMesh(**{"U Count": reroute_2, "V Count": reroute_3}).props(width=254.36)
            >> g.SetPosition(position=sp_gordon_trick)
        )
        sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": g.Reroute(input=sp_patch_info.o.control_grid).props(width=19.0), "U Count": g.Reroute(input=sp_patch_info.o.u_count).props(width=19.0), "V Count": g.Reroute(input=sp_patch_info.o.v_count).props(width=19.0), "UV Mesh": set_position}).props(width=254.36)
        sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=sp_evaluate_bezier_patch, **{"U Count": reroute_2, "V Count": reroute_3}).props(width=265.68)
        (
            SPPassTrough(Geom=sp_interpolate_bezier_patch_uniform, All=geometry).props(width=160.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-566.81, -210.65), None, (("A", "Mesh Island", "Island Index"), )),
            "Group Input": ("NodeGroupInput", (-1379.25, 235.54), None, ()),
            "Group Output": ("NodeGroupOutput", (2818.01, -342.93), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (1285.05, -757.76), None, (("Segment 1", "Group.006", "Side 0"), ("Segment 2", "Group.006", "Side 1"), ("Segment 3", "Group.006", "Side 2"), ("Segment 4", "Group.006", "Side 3"), ("U Count", "Reroute", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-1009.31, 345.13), None, (("Control Geom", "Group Input", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (739.77, -681.38), None, (("Side 0", "SP - Isolate Segment.003", "Segment"), ("Side 1", "SP - Isolate Segment.001", "Segment"), ("Side 2", "SP - Isolate Segment.002", "Segment"), ("Side 3", "SP - Isolate Segment", "Segment"), )),
            "Group.030": ("GeometryNodeGroup", (1939.35, -219.19), None, (("Control Grid", "Reroute.007", "Output"), ("U Count", "Reroute.021", "Output"), ("UV Mesh", "Set Position", "Geometry"), ("V Count", "Reroute.019", "Output"), )),
            "Group.031": ("GeometryNodeGroup", (1244.77, -456.2), None, (("U Count", "Reroute.002", "Output"), ("V Count", "Reroute.003", "Output"), )),
            "Group.033": ("GeometryNodeGroup", (2258.09, -298.49), None, (("Geometry", "Group.030", "3D Mesh"), ("U Count", "Reroute.002", "Output"), ("V Count", "Reroute.003", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (107.05, 135.77), None, (("Value", "Group.003", "U Count"), ("Value#1", "Group Input", "Additional Sample U"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (107.05, 100.37), None, (("Value", "Group.003", "V Count"), ("Value#1", "Group Input", "Additional Sample V"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-733.85, -262.74), None, ()),
            "Reroute": ("NodeReroute", (993.86, -396.43), None, (("Input", "Integer Math.003", "Value"), )),
            "Reroute.001": ("NodeReroute", (977.88, -417.18), None, (("Input", "Integer Math.004", "Value"), )),
            "Reroute.002": ("NodeReroute", (1150.48, -397.77), None, (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (1148.41, -419.06), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.007": ("NodeReroute", (255.98, 316.28), None, (("Input", "Group.003", "Control Grid"), )),
            "Reroute.019": ("NodeReroute", (237.97, 263.14), None, (("Input", "Group.003", "V Count"), )),
            "Reroute.021": ("NodeReroute", (245.75, 286.09), None, (("Input", "Group.003", "U Count"), )),
            "SP - Isolate Segment": ("GeometryNodeGroup", (429.15, -928.69), None, (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment", "Group Input", "Segment 4"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Isolate Segment.001": ("GeometryNodeGroup", (429.15, -419.7), None, (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment", "Group Input", "Segment 2"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Isolate Segment.002": ("GeometryNodeGroup", (429.15, -674.2), None, (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment", "Group Input", "Segment 3"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Isolate Segment.003": ("GeometryNodeGroup", (429.15, -165.21), None, (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment", "Group Input", "Segment 1"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (2576.66, -347.93), None, (("All", "Group Input", "Geometry"), ("Geom", "Group.033", "Geometry"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (-30.81, -296.25), None, (("Wire", "Separate Geometry", "Selection"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-368.24, -156.49), None, (("Geometry", "Group.003", "Trim Contour CP"), ("Selection", "Compare", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (1579.53, -449.46), None, (("Geometry", "Group.031", "Mesh"), ("Position", "Group.001", "Vector"), )),
        }