from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPConvertSegmentToNURBS import SPConvertSegmentToNURBS
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator


class SPConvertWireToNURBS(CustomGeometryGroup):
    _name = "SP - Convert Wire to NURBS"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        as_beziers = tree.inputs.boolean("As Beziers", False)
        geometry_1 = tree.outputs.geometry("Geometry", description="Result of joining generated geometries from each iteration")

        closure_zone = g.ClosureZone()
        closure_zone.inputs.integer("Index")
        segment = closure_zone.inputs.geometry("Segment")
        segment_info = closure_zone.inputs.bundle("Segment Info")
        closure_zone.inputs.integer("Segment Count")
        geometry_2 = closure_zone.outputs.geometry("Geometry")
        sp_convert_segment_to_nurbs = SPConvertSegmentToNURBS(CVs=segment.output, **{"Segment Info": segment_info.output, "As Beziers": as_beziers}).props(width=254.72)
        sp_convert_segment_to_nurbs >> geometry_2.input
        (
            SPSegmentIterator(**{"Wire Control Geom": SPPrepareWire(Wire=geometry).props(width=254.72)}, Closure=closure_zone.closure).props(width=160.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (-378.87, -175.01), None, ()),
            "Closure Output": ("NodeClosureOutput", (172.5, -185.99), None, (("Geometry", "Group.003", "CVs"), )),
            "Group Input": ("NodeGroupInput", (-541.21, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (579.46, 0.0), None, (("Geometry", "SP - Segment Iterator", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (-152.18, -164.07), None, (("As Beziers", "Group Input", "As Beziers"), ("CVs", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "Group.004": ("GeometryNodeGroup", (-149.87, 202.87), None, (("Wire", "Group Input", "Geometry"), )),
            "SP - Segment Iterator": ("GeometryNodeGroup", (359.46, 130.52), None, (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Group.004", "Wire"), )),
        }