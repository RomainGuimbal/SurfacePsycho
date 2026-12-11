from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCoonPatchIntern import SPCoonPatchIntern
from nodebpy_lib.SPIsolateControlGridSide import SPIsolateControlGridSide
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPCoonPatch(CustomGeometryGroup):
    _name = "SP - Coon Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_coon_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        domain_size = g.DomainSize(separate_geometry.o.inverted).props(hide_outputs=["Point Count", "Edge Count", "Face Corner Count"])
        compare = domain_size.o.face_count <= 0
        with g.Frame("Contour"):
            curve_to_mesh = g.CurveToMesh(g.MeshToCurve(separate_geometry.o.inverted).props(hide=True)).props(hide=True)
            sp_prepare_wire = SPPrepareWire(Wire=curve_to_mesh, **{"Auto Close": True}).props(width=180.0)
            sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}).props(width=160.0)
            sp_isolate_segment_1 = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=2).props(width=160.0)
            sp_isolate_segment_2 = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=1).props(width=160.0)
            sp_isolate_segment_3 = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=3).props(width=160.0)
        with g.Frame("Grid"):
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=160.0)
            sp_isolate_control_grid_side = SPIsolateControlGridSide(**{"Control Grid": separate_geometry.o.inverted, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=295.0)
            sp_isolate_control_grid_side_1 = SPIsolateControlGridSide(**{"Control Grid": separate_geometry.o.inverted, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}, Side=1).props(width=295.0)
            sp_isolate_control_grid_side_2 = SPIsolateControlGridSide(**{"Control Grid": separate_geometry.o.inverted, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}, Side=2).props(width=295.0)
            sp_isolate_control_grid_side_3 = SPIsolateControlGridSide(**{"Control Grid": separate_geometry.o.inverted, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}, Side=3).props(width=295.0)
            sp_switch_curve_direction = SPSwitchCurveDirection(Geometry=sp_isolate_control_grid_side_2)
            sp_switch_curve_direction_1 = SPSwitchCurveDirection(Geometry=sp_isolate_control_grid_side_3)
        with g.Frame():
            sp_coon_patch_intern = SPCoonPatchIntern(**{"Segment 1": compare.switch.geometry(sp_isolate_control_grid_side, sp_isolate_segment.o.segment), "Segment 2": compare.switch.geometry(sp_isolate_control_grid_side_1, sp_isolate_segment_2.o.segment), "Segment 3": compare.switch.geometry(sp_switch_curve_direction, sp_isolate_segment_1.o.segment), "Segment 4": compare.switch.geometry(sp_switch_curve_direction_1, sp_isolate_segment_3.o.segment)}).props(width=220.0)
        join_geometry = g.JoinGeometry((sp_coon_patch_intern, separate_geometry.o.selection))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (1956.34, 1005.03), None, (("A", "Domain Size", "Face Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (30.22, -475.75), "Frame.003", (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1802.92, 980.88), None, (("Geometry", "Separate Geometry.004", "Inverted"), )),
            "Frame": ("NodeFrame", (1457.47, 697.8), None, ()),
            "Frame.001": ("NodeFrame", (2572.41, 699.35), None, ()),
            "Frame.003": ("NodeFrame", (1436.29, -130.73), None, ()),
            "Group Input": ("NodeGroupInput", (399.37, -257.46), None, ()),
            "Group Output": ("NodeGroupOutput", (3637.33, -42.18), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (243.06, -225.42), "Frame.001", (("Segment 1", "Switch.004", "Output"), ("Segment 2", "Switch.005", "Output"), ("Segment 3", "Switch.006", "Output"), ("Segment 4", "Switch.007", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3444.33, -22.66), None, (("Geometry", "Group.002", "Geometry"), ("Geometry", "Separate Geometry.004", "Selection"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (31.02, -420.71), "Frame.003", (("Mesh", "Separate Geometry.004", "Inverted"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (491.16, -46.06), None, ()),
            "SP - Isolate segment": ("GeometryNodeGroup", (582.97, -36.11), "Frame.003", (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Isolate segment.001": ("GeometryNodeGroup", (582.97, -537.17), "Frame.003", (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Isolate segment.002": ("GeometryNodeGroup", (582.97, -286.64), "Frame.003", (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Isolate segment.003": ("GeometryNodeGroup", (582.97, -787.7), "Frame.003", (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (244.17, -295.37), "Frame.003", (("Wire", "Curve to Mesh", "Mesh"), )),
            "SP - Rebuild Contour Control Geom.001": ("GeometryNodeGroup", (309.76, -35.96), "Frame", (("Control Grid", "Separate Geometry.004", "Inverted"), ("U Count", "SP - Retrieve Grid Size", "U Count"), ("V Count", "SP - Retrieve Grid Size", "V Count"), )),
            "SP - Rebuild Contour Control Geom.002": ("GeometryNodeGroup", (309.76, -215.91), "Frame", (("Control Grid", "Separate Geometry.004", "Inverted"), ("U Count", "SP - Retrieve Grid Size", "U Count"), ("V Count", "SP - Retrieve Grid Size", "V Count"), )),
            "SP - Rebuild Contour Control Geom.003": ("GeometryNodeGroup", (309.76, -395.87), "Frame", (("Control Grid", "Separate Geometry.004", "Inverted"), ("U Count", "SP - Retrieve Grid Size", "U Count"), ("V Count", "SP - Retrieve Grid Size", "V Count"), )),
            "SP - Rebuild Contour Control Geom.004": ("GeometryNodeGroup", (309.76, -575.82), "Frame", (("Control Grid", "Separate Geometry.004", "Inverted"), ("U Count", "SP - Retrieve Grid Size", "U Count"), ("V Count", "SP - Retrieve Grid Size", "V Count"), )),
            "SP - Retrieve Grid Size": ("GeometryNodeGroup", (29.95, -391.72), "Frame", (("Mesh Grid", "Separate Geometry.004", "Inverted"), )),
            "SP - Switch Curve Direction.001": ("GeometryNodeGroup", (644.71, -435.39), "Frame", (("Geometry", "SP - Rebuild Contour Control Geom.003", "Selection"), )),
            "SP - Switch Curve Direction.002": ("GeometryNodeGroup", (644.21, -565.43), "Frame", (("Geometry", "SP - Rebuild Contour Control Geom.004", "Selection"), )),
            "Separate Geometry.004": ("GeometryNodeSeparateGeometry", (679.02, -20.04), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Switch.004": ("GeometryNodeSwitch", (30.38, -30.25), "Frame.001", (("False", "SP - Rebuild Contour Control Geom.001", "Selection"), ("Switch", "Compare", "Result"), ("True", "SP - Isolate segment", "Segment"), )),
            "Switch.005": ("GeometryNodeSwitch", (30.38, -196.87), "Frame.001", (("False", "SP - Rebuild Contour Control Geom.002", "Selection"), ("Switch", "Compare", "Result"), ("True", "SP - Isolate segment.002", "Segment"), )),
            "Switch.006": ("GeometryNodeSwitch", (30.38, -363.5), "Frame.001", (("False", "SP - Switch Curve Direction.001", "Geometry"), ("Switch", "Compare", "Result"), ("True", "SP - Isolate segment.001", "Segment"), )),
            "Switch.007": ("GeometryNodeSwitch", (30.38, -530.12), "Frame.001", (("False", "SP - Switch Curve Direction.002", "Geometry"), ("Switch", "Compare", "Result"), ("True", "SP - Isolate segment.003", "Segment"), )),
        }