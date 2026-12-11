from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveOverlays import SPCurveOverlays
from nodebpy_lib.SPMeshWire import SPMeshWire
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPStoreCurveAttributes import SPStoreCurveAttributes
from nodebpy_lib.utils.InstancesPassThrough import InstancesPassThrough


class SPCurveMeshing(CustomGeometryGroup):
    _name = "SP - Curve Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_curve_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution = tree.inputs.integer("Resolution", 32, min_value=1, max_value=256, structure_type="SINGLE", subtype="", force_non_field=True)
        control_polygon = tree.inputs.boolean("Control Polygon", False)
        with tree.inputs.panel("Combs", default_closed=True):
            combs = tree.inputs.boolean("Combs", False, structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
            scale = tree.inputs.float("Scale", 0.1, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
            outer_curve = tree.inputs.boolean("Outer Curve", True, structure_type="SINGLE", force_non_field=True)
            compress = tree.inputs.boolean("Compress", False, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Advanced", default_closed=True):
            segment_index = tree.inputs.boolean("Segment Index", False, structure_type="SINGLE", force_non_field=True)
            with tree.inputs.panel("NURBS Options"):
                unclamped_single_segment = tree.inputs.boolean("Unclamped single segment", False, structure_type="SINGLE", force_non_field=True)
                auto_knot_method = tree.inputs.menu("Auto Knot Method", "Uniform", description="For NURBS segments only", optional_label=True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        combine_bundle = g.CombineBundle()
        combine_bundle.items.boolean(combs, "Combs")
        combine_bundle.items.float(scale, "Scale")
        combine_bundle.items.boolean(outer_curve, "Outer Curve")
        combine_bundle.items.boolean(compress, "Compress")
        menu_switch = g.MenuSwitch.integer(auto_knot_method, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3}).props(hide=True)
        separate_components = g.SeparateComponents(geometry).props(width=140.0)
        sp_prepare_wire = SPPrepareWire(Wire=separate_components.o.mesh, **{"Unclamped single segment": unclamped_single_segment}).props(width=259.48)
        sp_mesh_wire = SPMeshWire(**{"Control Geom": sp_prepare_wire, "Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count}, Resolution=resolution, Clamped=sp_prepare_wire.o.clamped, **{"Closed Wire": sp_prepare_wire.o.is_closed, "Auto Knot Method": menu_switch.o.output, "Lines as 2 points": True, "Unclamped single segment": unclamped_single_segment, "Combs Parameters": combine_bundle.o.bundle}).props(width=259.48)
        sp_store_curve_attributes = SPStoreCurveAttributes(**{"Meshed Wire": sp_mesh_wire.o.meshed_wire}, Wire=sp_prepare_wire, **{"Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, IsClosed=sp_prepare_wire.o.is_closed, **{"Knot Support": sp_mesh_wire.o.knot_support}, Attributes=sp_mesh_wire.o.attributes).props(width=229.99)
        reroute = g.Reroute(input=separate_components.o.instances).props(width=19.0)
        sp_curve_overlays = SPCurveOverlays(**{"Inherited Viewers": reroute, "Segment Indices": segment_index}, Bundle=sp_mesh_wire.o.attributes, _named_links=[("Control polygon", control_polygon), ("Control polygon", separate_components.o.mesh), ("Combs", sp_mesh_wire.o.wire_combs), ("Combs", combs)]).props(width=200.41)
        (
            InstancesPassThrough(Geom=g.JoinGeometry((sp_store_curve_attributes, sp_curve_overlays)), All=reroute).props(width=160.0)
            >> geometry_1
        )
        sample_index = g.SampleIndex.point.boolean(separate_components.o.mesh, g.MeshIsland().o.island_count > 1)
        _warning = g.Warning(show=sample_index, message="A curve object must contain only one wire").props(width=255.92)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (942.65, -1422.05), None, (("Combs", "Group Input", "Combs"), ("Compress", "Group Input", "Compress"), ("Outer Curve", "Group Input", "Outer Curve"), ("Scale", "Group Input", "Scale"), )),
            "Compare": ("FunctionNodeCompare", (924.52, -460.2), None, (("A", "Mesh Island", "Island Count"), )),
            "Group": ("GeometryNodeGroup", (1866.0, -894.99), None, (("Attributes", "Group.003", "Attributes"), ("Clamped", "Group.006", "Clamped"), ("IsClosed", "Group.006", "Is Closed"), ("Knot Support", "Group.003", "Knot Support"), ("Meshed Wire", "Group.003", "Meshed Wire"), ("Segment Count", "Group.006", "Segment Count"), ("Wire", "Group.006", "Wire"), )),
            "Group Input": ("NodeGroupInput", (333.74, -830.27), None, ()),
            "Group Output": ("NodeGroupOutput", (2660.72, -826.06), None, (("Geometry", "Material Pass Through", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1882.97, -579.78), None, (("Bundle", "Group.003", "Attributes"), ("Combs", "Group.003", "Wire Combs"), ("Combs#1", "Group Input", "Combs"), ("Control polygon", "Group Input", "Control Polygon"), ("Control polygon#1", "Separate Components", "Mesh"), ("Inherited Viewers", "Reroute", "Output"), ("Segment Indices", "Group Input", "Segment Index"), )),
            "Group.003": ("GeometryNodeGroup", (1438.07, -1065.94), None, (("Auto Knot Method", "Menu Switch.001", "Output"), ("Clamped", "Group.006", "Clamped"), ("Closed Wire", "Group.006", "Is Closed"), ("Combs Parameters", "Combine Bundle", "Bundle"), ("Control Geom", "Group.006", "Wire"), ("Resolution", "Group Input", "Resolution"), ("Segment Count", "Group.006", "Segment Count"), ("Segment Index", "Group.006", "Segment Index"), ("Unclamped single segment", "Group Input", "Unclamped single segment"), )),
            "Group.006": ("GeometryNodeGroup", (1080.13, -910.92), None, (("Unclamped single segment", "Group Input", "Unclamped single segment"), ("Wire", "Separate Components", "Mesh"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2247.54, -801.88), None, (("Geometry", "Group", "Geometry"), ("Geometry", "Group.001", "Instances"), )),
            "Material Pass Through": ("GeometryNodeGroup", (2411.67, -790.12), None, (("All", "Reroute", "Output"), ("Geom", "Join Geometry", "Geometry"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (941.29, -1346.03), None, (("Menu", "Group Input", "Auto Knot Method"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (765.76, -485.16), None, ()),
            "Reroute": ("NodeReroute", (1814.78, -821.07), None, (("Input", "Separate Components", "Instances"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1107.97, -488.42), None, (("Geometry", "Separate Components", "Mesh"), ("Value", "Compare", "Result"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (603.76, -663.1), None, (("Geometry", "Group Input", "Geometry"), )),
            "Warning": ("GeometryNodeWarning", (1278.66, -503.22), None, (("Show", "Sample Index", "Value"), )),
        }