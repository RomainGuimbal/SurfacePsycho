from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDNearestPointsOnSegment2 import OLDNearestPointsOnSegment2
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class PROTOCircleArcFillet(CustomGeometryGroup):
    _name = "PROTO circle arc fillet"
    _tree_properties = {"default_group_node_width": 180, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=200.0)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count}).props(width=160.0)
        with g.Frame("Initial Guess"):
            reroute = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute, g.Position(), g.DomainSize(reroute).o.point_count - 1)
        (
            SPCropSegment(Input=sp_isolate_segment.o.segment, **{"End 2": 0.7256637})
            >> geometry_1
        )
        _sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_isolate_segment.o.segment, "Use Custom Evaluation Points": True, "Custom Evaluation Points": 0.5, "Segment Info": SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment}).props(width=210.0)}).props(width=200.0)
        _old_nearest_points_on_segment_2 = OLDNearestPointsOnSegment2(Points=g.Points(position=sample_index), **{"Segment 1 CP": sp_isolate_segment.o.segment, "Segment 2 CP": sp_isolate_segment.o.inverted, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, _named_links=[("Initial Guess", 1.0)]).props(width=283.83)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (106.86, -219.12), "Frame", (("Geometry", "Reroute", "Output"), )),
            "Frame": ("NodeFrame", (665.39, 596.15), None, ()),
            "Group Input": ("NodeGroupInput", (-339.09, 13.66), None, ()),
            "Group Output": ("NodeGroupOutput", (3191.23, 89.35), None, (("Geometry", "SP - Crop Segment", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1753.91, 392.44), None, (("Clamped", "SP - Prepare Wire", "Clamped"), ("Points", "Points", "Points"), ("Segment 1 CP", "SP - Isolate segment", "Segment"), ("Segment 2 CP", "SP - Isolate segment", "Inverted"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (272.35, -234.17), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Points": ("GeometryNodePoints", (1520.71, 422.88), None, (("Position", "Sample Index", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (282.5, -163.58), "Frame", ()),
            "Reroute": ("NodeReroute", (35.21, -162.38), "Frame", (("Input", "SP - Isolate segment", "Segment"), )),
            "SP - Crop Segment": ("GeometryNodeGroup", (2696.07, 84.16), None, (("Input", "SP - Isolate segment", "Segment"), )),
            "SP - Evaluate Bezier Segment": ("GeometryNodeGroup", (1207.76, -96.6), None, (("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (198.84, 72.25), None, (("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (-109.49, 6.57), None, (("Wire", "Group Input", "Geometry"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (925.51, -246.25), None, (("Segment CP", "SP - Isolate segment", "Segment"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (517.63, -35.83), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
        }