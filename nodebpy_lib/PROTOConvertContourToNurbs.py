from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPConvertSegmentToNURBS import SPConvertSegmentToNURBS
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator


class PROTOConvertContourToNurbs(CustomGeometryGroup):
    _name = "PROTO convert contour to nurbs"
    _tree_properties = {"default_group_node_width": 210, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        closure_zone = g.ClosureZone()
        closure_zone.inputs.integer("Index")
        segment = closure_zone.inputs.geometry("Segment")
        segment_info = closure_zone.inputs.bundle("Segment Info")
        closure_zone.inputs.integer("Segment Count")
        geometry_2 = closure_zone.outputs.geometry("Geometry")
        sp_convert_segment_to_nurbs = SPConvertSegmentToNURBS(CVs=segment.output, **{"Segment Info": segment_info.output}).props(width=254.72)
        sp_convert_segment_to_nurbs >> geometry_2.input
        for_each = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.point(geometry, group_id=g.MeshIsland().o.island_index).o.instances)
        geometry_3 = for_each.generated_items.geometry(name="Geometry")
        sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": SPPrepareWire(Wire=g.RealizeInstances(for_each.input.o.element)).props(width=254.72)}, Closure=closure_zone.closure).props(width=160.0)
        sp_segment_iterator >> geometry_3.input

        geometry_3.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (385.01, -513.81), None, ()),
            "Closure Output": ("NodeClosureOutput", (870.48, -519.83), None, (("Geometry", "Group.002", "CVs"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (245.83, -109.35), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1292.36, -98.19), None, (("Geometry", "SP - Segment Iterator", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-334.35, -194.79), None, ()),
            "Group Output": ("NodeGroupOutput", (1492.54, -168.58), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Group.002": ("GeometryNodeGroup", (586.2, -481.74), None, (("CVs", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "Group.003": ("GeometryNodeGroup", (698.48, -63.76), None, (("Wire", "Realize Instances", "Geometry"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-151.65, -248.45), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (461.73, -166.99), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "SP - Segment Iterator": ("GeometryNodeGroup", (1069.81, -135.41), None, (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Group.003", "Wire"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (40.91, -124.3), None, (("Geometry", "Group Input", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
        }