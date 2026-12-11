from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCutWireWithSegment import SPCutWireWithSegment
from nodebpy_lib.SPExtendNURBSSegment import SPExtendNURBSSegment
from nodebpy_lib.SPNearestCurveOnBezierPatchIntern import SPNearestCurveOnBezierPatchIntern
from nodebpy_lib.SPPatchInfo import SPPatchInfo
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPProjectCurveOnBezierPatchIntern import SPProjectCurveOnBezierPatchIntern
from nodebpy_lib.SPRebuildSegment import SPRebuildSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class SPTrimPatchWithSegment(CustomGeometryGroup):
    _name = "SP - Trim Patch with Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_trim_patch_with_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        cutter = tree.inputs.object("Cutter", optional_label=True)
        cutter_segment = tree.inputs.integer("Cutter Segment", 0)
        keep_other_side = tree.inputs.boolean("Keep Other Side", False)
        direction = tree.inputs.menu("Direction", "Cutter Z Axis", expanded=True, optional_label=True)
        custom_direction = tree.inputs.vector("Custom Direction", (0.0, 0.0, 1.0), description="Becomes the output value if it is chosen by the menu input", subtype="TRANSLATION")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_patch_info = SPPatchInfo(**{"Control Geom": geometry}).props(width=172.72)
        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.geometry(sp_patch_info.o.control_grid, "Grid")
        combine_bundle.items.integer((sp_patch_info.o.u_count - 1).props(width=100.0, hide=True), "Degree U")
        combine_bundle.items.integer((sp_patch_info.o.v_count - 1).props(width=100.0, hide=True), "Degree V")
        combine_bundle.items.integer(sp_patch_info.o.u_count, "U Count")
        combine_bundle.items.integer(sp_patch_info.o.v_count, "V Count")
        combine_bundle.items.boolean(True, "Clamped U")
        combine_bundle.items.boolean(True, "Clamped V")
        combine_bundle.items.boolean(name="Cyclic U")
        combine_bundle.items.boolean(name="Cyclic V")
        object_info = g.ObjectInfo(object=cutter, transform_space="RELATIVE")
        menu_switch = g.MenuSwitch.vector(direction, {"Cutter Z Axis": g.RotateVector(rotation=object_info.o.rotation, vector=(0.0, 0.0, -1.0)), "Custom": custom_direction, "Nearest": (0.0, 0.0, 0.0)})
        sp_rebuild_segment = SPRebuildSegment(**{"Object Transform": object_info.o.transform, "Meshed Geom": object_info.o.geometry}, Segment=cutter_segment).props(width=180.0)
        sp_project_curve_on_bezier_patch_intern = SPProjectCurveOnBezierPatchIntern(**{"Curve CVs": sp_rebuild_segment.o.segment, "Patch Geom Info": combine_bundle.o.bundle}, Samples=32, Degree=3, **{"Max Iterations": 22, "Initial Patch Resolution": 16, "Project Direction": menu_switch.o.output}).props(width=260.0)
        sp_nearest_curve_on_bezier_patch_intern = SPNearestCurveOnBezierPatchIntern(**{"Curve CVs": sp_rebuild_segment.o.segment, "Geo Info": combine_bundle.o.bundle}, Tolerence=-5, **{"Max Iterations": 22}).props(width=260.0)
        store_named_attribute = (SPGridMesh().props(width=213.8) >> g.MeshToCurve.faces() >> g.CurveToMesh() >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
        switch = sp_patch_info.o.has_and_uses_trim_contour.switch.geometry(store_named_attribute, sp_patch_info.o.trim_contour_cp)
        sp_prepare_wire = SPPrepareWire(Wire=switch, **{"Auto Close": True}).props(width=180.0)
        switch_1 = menu_switch.o.nearest.switch.geometry(sp_project_curve_on_bezier_patch_intern.o.uv_curve, sp_nearest_curve_on_bezier_patch_intern.o.uv_curve)
        sp_extend_nurbs_segment = SPExtendNURBSSegment(**{"NURBS Segment": switch_1, "Segment Info": SPSegmentInfo(**{"Segment CP": switch_1}).props(width=180.0), "End 1": 2.0, "End 2": 2.0}).props(width=260.0)
        store_named_attribute_1 = (SPCutWireWithSegment(Cutter=sp_extend_nurbs_segment, Wire=sp_prepare_wire, **{"Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Keep Other Side": keep_other_side}, Iterations=10).props(width=200.0) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
        join_geometry = g.JoinGeometry((g.Reroute(input=sp_patch_info.o.control_grid).props(width=19.0), store_named_attribute_1))
        viewer = g.Viewer()
        viewer.items.geometry(switch_1, "Output")

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (606.45, 697.25), None, (("Degree U", "Integer Math", "Value"), ("Degree V", "Integer Math.001", "Value"), ("Grid", "Group.003", "Control Grid"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (723.16, -622.33), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group": ("GeometryNodeGroup", (984.6, 353.75), None, (("Curve CVs", "SP - Rebuild Segment", "Segment"), ("Patch Geom Info", "Combine Bundle", "Bundle"), ("Project Direction", "Menu Switch", "Output"), )),
            "Group Input": ("NodeGroupInput", (-676.71, -6.56), None, ()),
            "Group Output": ("NodeGroupOutput", (2976.06, 0.78), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (985.9, 65.27), None, (("Curve CVs", "SP - Rebuild Segment", "Segment"), ("Geo Info", "Combine Bundle", "Bundle"), )),
            "Group.002": ("GeometryNodeGroup", (1810.18, 182.51), None, (("NURBS Segment", "Switch.001", "Output"), ("Segment Info", "SP - Rebuild Segment.001", "Segment Info"), )),
            "Group.003": ("GeometryNodeGroup", (62.73, 428.0), None, (("Control Geom", "Group Input", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (2200.22, -40.67), None, (("Cutter", "Group.002", "Geometry"), ("Keep Other Side", "Group Input", "Keep Other Side"), ("Segment Count", "Group.009", "Segment Count"), ("Segment Index", "Group.009", "Segment Index"), ("Wire", "Group.009", "Wire"), )),
            "Group.007": ("GeometryNodeGroup", (311.29, -567.68), None, ()),
            "Group.009": ("GeometryNodeGroup", (1310.48, -274.8), None, (("Wire", "Switch", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (433.8, 533.46), None, (("Value", "Group.003", "U Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (432.48, 500.12), None, (("Value", "Group.003", "V Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2706.19, -6.71), None, (("Geometry", "Reroute", "Output"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (421.92, -225.17), None, (("Custom", "Group Input", "Custom Direction"), ("Cutter Z Axis", "Rotate Vector", "Vector"), ("Menu", "Group Input", "Direction"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (570.03, -631.21), None, (("Mesh", "Group.007", "Mesh"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-355.1, -267.16), None, (("Object", "Group Input", "Cutter"), )),
            "Reroute": ("NodeReroute", (1436.39, 395.05), None, (("Input", "Group.003", "Control Grid"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (20.88, -370.46), None, (("Rotation", "Object Info", "Rotation"), )),
            "SP - Rebuild Segment": ("GeometryNodeGroup", (50.01, 170.3), None, (("Meshed Geom", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), ("Segment", "Group Input", "Cutter Segment"), )),
            "SP - Rebuild Segment.001": ("GeometryNodeGroup", (1577.89, 77.93), None, (("Segment CP", "Switch.001", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (886.01, -584.54), None, (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (2444.62, -38.55), None, (("Geometry", "Group.005", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (1098.82, -465.02), None, (("False", "Store Named Attribute", "Geometry"), ("Switch", "Group.003", "Has and Uses Trim Contour"), ("True", "Group.003", "Trim Contour CP"), )),
            "Switch.001": ("GeometryNodeSwitch", (1329.36, 203.87), None, (("False", "Group", "UV Curve"), ("Switch", "Menu Switch", "Nearest"), ("True", "Group.001", "UV Curve"), )),
            "Viewer": ("GeometryNodeViewer", (1547.18, 309.65), None, (("Output", "Switch.001", "Output"), )),
        }