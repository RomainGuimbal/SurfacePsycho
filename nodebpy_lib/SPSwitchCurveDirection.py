from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPReverseSegment import SPReverseSegment
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.utils.attribute_utils.SPRetrieveSegmentKnot import SPRetrieveSegmentKnot
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPSwitchCurveDirection(CustomGeometryGroup):
    _name = "SP - Switch Curve Direction"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_switch_curve_direction", "show_modifier_manage_panel": False, "is_modifier": True, "is_mode_edit": True, "is_type_mesh": True}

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
        named_attribute = g.NamedAttribute.integer("Degree")
        curve_to_mesh = g.MeshToCurve(geometry) >> g.ReverseCurve() >> g.CurveToMesh()
        sp_retrieve_segment_knot = SPRetrieveSegmentKnot(Segment=geometry).props(width=270.17)
        sp_reverse_segment = SPReverseSegment(Segment=segment.output, **{"Segment Info": segment_info.output}).props(width=270.17)
        sp_reverse_segment >> geometry_2.input
        curve_to_mesh_1 = ((SPSegmentIterator(**{"Wire Control Geom": SPPrepareWire(Wire=geometry).props(width=200.0)}, Closure=closure_zone.closure).props(width=160.0) >> g.MergeByDistance(distance=0.00001) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        SPPassTrough(Geom=curve_to_mesh_1, All=geometry).props(width=175.0) >> geometry_1
        switch = g.Compare.integer.equal(g.Index(), 0).o.result.switch.integer(true=g.SampleIndex.point.integer(geometry, named_attribute.o.attribute).props(hide=True))
        store_named_attribute = g.StoreNamedAttribute.point.integer(curve_to_mesh, name="Degree", value=switch).props(width=140.0)
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": store_named_attribute, "Knot support": geometry, "Unique Knot": sp_retrieve_segment_knot.o.custom_knot_unique}, Multiplicity=sp_retrieve_segment_knot.o.custom_multiplicity).props(width=175.0)
        switch_1 = sp_retrieve_segment_knot.o.custom_knot_exists.switch.geometry(store_named_attribute, sp_store_segment_knot)
        switch_2 = g.SampleIndex.point.boolean(geometry, named_attribute.o.exists).props(hide=True).o.value.switch.geometry(curve_to_mesh, switch_1)
        _switch_3 = g.Switch.geometry(True, switch_2)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (640.84, -895.27), None, ()),
            "Closure Output": ("NodeClosureOutput", (1166.67, -927.36), None, (("Geometry", "SP - Store Segment Knot.002", "Geometry"), )),
            "Compare": ("FunctionNodeCompare", (564.86, 141.95), None, (("A", "Index", "Index"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1747.1, -820.58), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (384.3, -32.97), None, (("Curve", "Reverse Curve", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-211.6, -150.55), None, ()),
            "Group Output": ("NodeGroupOutput", (2302.48, -292.47), None, (("Geometry", "SP - Store Segment Knot.003", "Geom"), )),
            "Index": ("GeometryNodeInputIndex", (389.68, 142.57), None, ()),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1592.27, -757.58), None, (("Geometry", "SP - Segment Iterator", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1754.75, -750.86), None, (("Mesh", "Merge by Distance", "Geometry"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (72.84, -31.18), None, (("Mesh", "Group Input", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (221.16, -605.49), None, ()),
            "Reverse Curve": ("GeometryNodeReverseCurve", (227.82, -33.87), None, (("Curve", "Mesh to Curve.001", "Curve"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (299.23, -822.67), None, (("Wire", "Group Input", "Geometry"), )),
            "SP - Segment Iterator": ("GeometryNodeGroup", (1371.6, -810.8), None, (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "SP - Prepare Wire", "Wire"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (1258.24, -238.03), None, (("Knot support", "Group Input", "Geometry"), ("Multiplicity", "SP - Store Segment Knot.001", "Custom Multiplicity"), ("Segment CP", "Store Named Attribute", "Geometry"), ("Unique Knot", "SP - Store Segment Knot.001", "Custom Knot Unique"), )),
            "SP - Store Segment Knot.001": ("GeometryNodeGroup", (337.68, -273.2), None, (("Segment", "Group Input", "Geometry"), )),
            "SP - Store Segment Knot.002": ("GeometryNodeGroup", (848.3, -924.89), None, (("Segment", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "SP - Store Segment Knot.003": ("GeometryNodeGroup", (2076.88, -506.58), None, (("All", "Group Input", "Geometry"), ("Geom", "Curve to Mesh", "Mesh"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (489.73, -622.15), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (487.82, -674.02), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Named Attribute", "Exists"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1074.89, 35.61), None, (("Geometry", "Curve to Mesh.001", "Mesh"), ("Value", "Switch.002", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1854.36, -259.36), None, (("False", "Curve to Mesh.001", "Mesh"), ("Switch", "Sample Index.001", "Value"), ("True", "Switch.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1494.53, -100.06), None, (("False", "Store Named Attribute", "Geometry"), ("Switch", "SP - Store Segment Knot.001", "Custom knot exists"), ("True", "SP - Store Segment Knot", "Segment CP"), )),
            "Switch.002": ("GeometryNodeSwitch", (727.7, -367.7), None, (("Switch", "Compare", "Result"), ("True", "Sample Index", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (2119.48, -110.71), None, (("False", "Switch", "Output"), )),
        }