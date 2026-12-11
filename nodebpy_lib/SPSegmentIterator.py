from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.SPWireInfo import SPWireInfo


class SPSegmentIterator(CustomGeometryGroup):
    _name = "SP - Segment Iterator"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_segment_iterator", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire_control_geom = tree.inputs.geometry("Wire Control Geom")
        closure = tree.inputs.closure("Closure")
        fallback_resolution = tree.inputs.integer("Fallback Resolution", 16, description="Which element to retrieve a value from on the geometry", min_value=1, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True)
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, min_value=0, max_value=10, structure_type="SINGLE", force_non_field=True)
        overwrite_knot = tree.inputs.boolean("Overwrite Knot", False, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry", description="Result of joining generated geometries from each iteration")

        sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": wire_control_geom})
        sp_wire_info = SPWireInfo(**{"Is Closed": sp_is_wire_closed}).props(width=318.16)
        with g.Frame("TO REMOVE"):
            curve_to_mesh = g.CurveToMesh(g.MeshToCurve(wire_control_geom).props(hide=True)).props(hide=True)
        reroute = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        reroute_1 = g.Reroute(input=sp_is_wire_closed.o.is_closed).props(width=19.0)
        sample_index = g.SampleIndex.point.integer(reroute, sp_wire_info.o.segment_count).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(sample_index).props(hide=True))
        geometry_1 = for_each.generated_items.geometry(name="Geometry")
        sp_isolate_segment = SPIsolateSegment(Wire=reroute, **{"Segment index": sp_wire_info.o.segment_index, "Segment Count": sample_index, "Closed Wire": reroute_1}, Segment=for_each.index).props(width=239.13)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Fallback Resolution": fallback_resolution, "Segment Count": sample_index}, Clamped=clamped, **{"On Closed Wire": g.Reroute(input=reroute_1.o.output).props(width=19.0), "Auto Knot Method": auto_knot_method, "Overwrite Knot": overwrite_knot}).props(width=180.0)
        evaluate_closure = g.EvaluateClosure(closure, define_signature=True)
        evaluate_closure.inputs.integer(for_each.index, "Index")
        evaluate_closure.inputs.geometry(sp_isolate_segment.o.segment, "Segment")
        evaluate_closure.inputs.bundle(sp_segment_info, "Segment Info")
        evaluate_closure.inputs.integer(sample_index, "Segment Count")
        geometry_2 = evaluate_closure.outputs.geometry("Geometry")
        geometry_2.output >> geometry_1.input

        geometry_1.output >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (34.99, -89.05), "Frame", (("Curve", "Mesh to Curve.002", "Curve"), )),
            "Evaluate Closure": ("NodeEvaluateClosure", (590.35, -0.31), None, (("Closure", "Group Input", "Closure"), ("Index", "For Each Geometry Element Input.001", "Index"), ("Segment", "Group.008", "Segment"), ("Segment Count", "Sample Index.003", "Value"), ("Segment Info", "Group.011", "Segment Info"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-547.45, -146.04), None, (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (923.98, -17.56), None, (("Geometry", "Evaluate Closure", "Geometry"), )),
            "Frame": ("NodeFrame", (-1450.59, 96.18), None, ()),
            "Group Input": ("NodeGroupInput", (-1766.97, 308.07), None, ()),
            "Group Output": ("NodeGroupOutput", (1115.93, -72.15), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "Group.008": ("GeometryNodeGroup", (-259.57, 45.66), None, (("Closed Wire", "Reroute.008", "Output"), ("Segment", "For Each Geometry Element Input.001", "Index"), ("Segment Count", "Sample Index.003", "Value"), ("Segment index", "Group.009", "Segment Index"), ("Wire", "Reroute.001", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (-1375.25, -132.26), None, (("Is Closed", "Group.010", "Is Closed"), )),
            "Group.010": ("GeometryNodeGroup", (-1563.66, -353.53), None, (("Wire Control Geom", "Group Input", "Wire Control Geom"), )),
            "Group.011": ("GeometryNodeGroup", (171.93, 420.59), None, (("Auto Knot Method", "Group Input", "Auto Knot Method"), ("Clamped", "Group Input", "Clamped"), ("Fallback Resolution", "Group Input", "Fallback Resolution"), ("On Closed Wire", "Reroute", "Output"), ("Overwrite Knot", "Group Input", "Overwrite Knot"), ("Segment CP", "Group.008", "Segment"), ("Segment Count", "Sample Index.003", "Value"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (30.2, -39.81), "Frame", (("Mesh", "Group Input", "Wire Control Geom"), )),
            "Points.001": ("GeometryNodePoints", (-721.22, -240.58), None, (("Count", "Sample Index.003", "Value"), )),
            "Reroute": ("NodeReroute", (-81.43, -404.6), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.001": ("NodeReroute", (-1002.16, -33.27), None, (("Input", "Curve to Mesh.001", "Mesh"), )),
            "Reroute.008": ("NodeReroute", (-420.78, -411.01), None, (("Input", "Group.010", "Is Closed"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-953.65, -50.45), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Group.009", "Segment Count"), )),
        }