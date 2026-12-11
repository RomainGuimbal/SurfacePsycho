from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.shapes.SPCrownControlIntern import SPCrownControlIntern
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.math_utils.SPMeanPlane import SPMeanPlane


class SPCrownCurve(CustomGeometryGroup):
    _name = "SP - Crown Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_crown_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        ratio = tree.inputs.float("Ratio", 0.1, min_value=0.0, max_value=1.0, hide_value=True, subtype="FACTOR")
        bias = tree.inputs.float("Bias", 0.0, description="Amount of mixing between the A and B inputs", min_value=-1.0, max_value=1.0, subtype="FACTOR")
        spread = tree.inputs.float("Spread", 0.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=180.0)
            sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=segment).props(width=230.0)
        with g.Frame():
            position = g.Position()
            reroute = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
            sp_mean_plane = SPMeanPlane(Geometry=reroute)
            sample_index = g.SampleIndex.point.vector(reroute, position).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute, position, (g.DomainSize(reroute).props(hide=True).o.point_count - 1).props(hide=True)).props(hide=True)
        sp_crown_control_intern = SPCrownControlIntern(**{"End 1": sample_index, "End 2": sample_index_1}, Normal=sp_mean_plane.o.normal, Ratio=ratio, Bias=bias, Spread=spread).props(width=226.19)
        set_position = g.SetPosition(geometry=g.MeshLine(sp_crown_control_intern.o.point_count).props(hide=True), position=sp_crown_control_intern.o.position)
        (
            g.JoinGeometry((set_position, sp_isolate_segment.o.inverted))
            >> g.MergeByDistance()
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (52.42, -121.23), "Frame.001", (("Geometry", "Reroute", "Output"), )),
            "Frame": ("NodeFrame", (-746.47, 391.24), None, ()),
            "Frame.001": ("NodeFrame", (-170.16, 242.52), None, ()),
            "Group": ("GeometryNodeGroup", (487.04, 62.67), None, (("Bias", "Group Input", "Bias"), ("End 1", "Sample Index", "Value"), ("End 2", "Sample Index.001", "Value"), ("Normal", "SP - Mean Plane", "Normal"), ("Ratio", "Group Input", "Ratio"), ("Spread", "Group Input", "Spread"), )),
            "Group Input": ("NodeGroupInput", (-1021.3, -33.76), None, ()),
            "Group Output": ("NodeGroupOutput", (1488.74, 323.08), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (233.88, -127.15), "Frame.001", (("Value", "Domain Size", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1099.16, 336.53), None, (("Geometry", "SP - Isolate segment", "Inverted"), ("Geometry", "Set Position.002", "Geometry"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1292.04, 358.37), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (782.92, 44.57), None, (("Count", "Group", "Point Count"), )),
            "Position": ("GeometryNodeInputPosition", (230.61, -38.16), "Frame.001", ()),
            "Reroute": ("NodeReroute", (35.21, -48.37), "Frame.001", (("Input", "SP - Isolate segment", "Segment"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (274.09, -30.26), "Frame", (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment", "Group Input", "Segment"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Mean Plane": ("GeometryNodeGroup", (387.45, -174.56), "Frame.001", (("Geometry", "Reroute", "Output"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (30.0, -48.47), "Frame", (("Wire", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (418.14, -39.19), "Frame.001", (("Geometry", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (418.79, -94.55), "Frame.001", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (956.27, 65.25), None, (("Geometry", "Mesh Line.002", "Mesh"), ("Position", "Group", "Position"), )),
        }